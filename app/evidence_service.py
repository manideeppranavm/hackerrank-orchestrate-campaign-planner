"""Read-only retrieval of the records needed to analyze one case."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any, Optional

from .data_sources import BriefDataSource, DatasetPaths, SQLiteDataSource
from .models import (
    AdLimit,
    AdVariant,
    Campaign,
    CaseContext,
    CaseScope,
    ComparisonEvidence,
    Client,
    Delivery,
    EvidenceReference,
    EvidenceSnapshot,
    OutcomeReport,
    SecondaryReport,
    VideoSegmentMetric,
    ValidatedRequest,
)


class EvidenceService:
    """Load raw campaign evidence without interpreting or ranking it."""

    def __init__(
        self,
        paths: DatasetPaths,
        sqlite: Optional[SQLiteDataSource] = None,
        briefs: Optional[BriefDataSource] = None,
    ):
        self.paths = paths
        self.sqlite = sqlite or SQLiteDataSource()
        self.briefs = briefs or BriefDataSource(paths.briefs_dir)

    def load_case_context(self, request: ValidatedRequest) -> CaseContext:
        self.paths.validate()
        brief = self.briefs.load(request.campaign_id)
        client_name = Path(brief.path).stem.replace("-", " ").title()
        campaign = Campaign(
            campaign_id=request.campaign_id,
            client=Client(client_id=client_name.lower().replace(" ", "-"), name=client_name),
            name=client_name,
            brief_path=brief.path,
        )

        scope_rows = self.sqlite.fetch_all(
            self.paths.sqlite_path("case_scopes.sqlite"),
            "case_scopes",
            '"case_id" = ?',
            [request.case_id],
        )
        scopes = [self._scope(row) for row in scope_rows]
        scope_ids = [scope.scope_id for scope in scopes]

        delivery_rows = self.sqlite.fetch_by_ids(
            self.paths.sqlite_path("delivery_report.sqlite"),
            "delivery_report",
            "scope_id",
            scope_ids,
        )
        deliveries = [
            self._delivery(row)
            for row in delivery_rows
            if self._date(row["delivery_date"]) <= request.as_of
        ]
        delivery_ids = [delivery.delivery_id for delivery in deliveries]
        ad_ids = sorted({delivery.ad_id for delivery in deliveries})

        ads = [
            self._ad(row)
            for row in self.sqlite.fetch_by_ids(
                self.paths.sqlite_path("ads.sqlite"), "ads", "ad_id", ad_ids
            )
        ]
        peer_ads = [
            self._ad(row)
            for row in self.sqlite.fetch_all(
                self.paths.sqlite_path("ads.sqlite"),
                "ads",
                '"campaign_id" = ? AND "ad_source" = ?',
                [request.campaign_id, "peer"],
            )
        ]
        outcome_reports = [
            self._outcome(row)
            for row in self.sqlite.fetch_by_ids(
                self.paths.sqlite_path("outcome_reports.sqlite"),
                "outcome_reports",
                "delivery_id",
                delivery_ids,
            )
            if self._date(row["reported_on"]) <= request.as_of
        ]
        secondary_reports = [
            self._secondary(row)
            for row in self.sqlite.fetch_by_ids(
                self.paths.sqlite_path("secondary_reports.sqlite"),
                "secondary_reports",
                "delivery_id",
                delivery_ids,
            )
            if self._date(row["reported_on"]) <= request.as_of
        ]
        comparisons = self._completed_comparisons(delivery_ids, request.as_of)
        video_segments = [
            self._video_segment(row)
            for row in self.sqlite.fetch_by_ids(
                self.paths.sqlite_path("video_segment_metrics.sqlite"),
                "video_segment_metrics",
                "delivery_id",
                delivery_ids,
            )
            if self._date(row["reported_on"]) <= request.as_of
        ]
        ad_limits = [
            self._ad_limit(row)
            for row in self.sqlite.fetch_by_ids(
                self.paths.sqlite_path("ad_limits.sqlite"),
                "ad_limits",
                "scope_id",
                scope_ids,
            )
            if self._date(row["reported_on"]) <= request.as_of
        ]

        return CaseContext(
            request=request,
            campaign=campaign,
            brief=brief,
            scopes=scopes,
            ads=ads,
            peer_ads=peer_ads,
            deliveries=deliveries,
            outcome_reports=outcome_reports,
            secondary_reports=secondary_reports,
            comparisons=comparisons,
            video_segments=video_segments,
            ad_limits=ad_limits,
        )

    def normalize_evidence(self, context: CaseContext) -> list[EvidenceSnapshot]:
        """Return only evidence knowable at the request's as_of cutoff."""

        cutoff = context.request.as_of
        outcomes_by_delivery: dict[str, list[OutcomeReport]] = {}
        secondary_by_delivery: dict[str, list[SecondaryReport]] = {}
        for report in context.outcome_reports:
            if report.reported_on <= cutoff:
                outcomes_by_delivery.setdefault(report.delivery_id, []).append(report)
        for report in context.secondary_reports:
            if report.reported_on <= cutoff:
                secondary_by_delivery.setdefault(report.delivery_id, []).append(report)

        snapshots: list[EvidenceSnapshot] = []
        for delivery in context.deliveries:
            outcome_reports = outcomes_by_delivery.get(delivery.delivery_id, [])
            secondary_reports = secondary_by_delivery.get(delivery.delivery_id, [])
            settled_outcomes = [
                report
                for report in outcome_reports
                if report.count is not None
                and (report.settles_on is None or report.settles_on <= cutoff)
            ]
            settled_secondary = [
                report
                for report in secondary_reports
                if report.numerator is not None
                and report.denominator is not None
                and (report.settles_on is None or report.settles_on <= cutoff)
            ]
            pending_outcome_source_ids = [
                report.report_id
                for report in outcome_reports
                if report.count is None
                or (report.settles_on is not None and report.settles_on > cutoff)
            ]
            pending_secondary_source_ids = [
                report.report_id
                for report in secondary_reports
                if report.numerator is None
                or report.denominator is None
                or (report.settles_on is not None and report.settles_on > cutoff)
            ]
            pending_source_ids = pending_outcome_source_ids + pending_secondary_source_ids

            if settled_outcomes or settled_secondary:
                status = "partial_window" if pending_source_ids else "confirmed"
            elif pending_source_ids:
                status = "pending"
            else:
                status = "unavailable"

            references = [
                EvidenceReference(
                    source_id=report.report_id,
                    detail=f"Report available by {cutoff.isoformat()} for delivery {delivery.delivery_id}.",
                )
                for report in (*settled_outcomes, *settled_secondary)
            ]
            snapshots.append(
                EvidenceSnapshot(
                    delivery=delivery,
                    outcome_reports=settled_outcomes,
                    secondary_reports=settled_secondary,
                    status=status,
                    pending_source_ids=pending_source_ids,
                    pending_outcome_source_ids=pending_outcome_source_ids,
                    pending_secondary_source_ids=pending_secondary_source_ids,
                    references=references,
                )
            )
        return snapshots

    @staticmethod
    def _date(value: Any) -> date:
        return date.fromisoformat(str(value))

    @staticmethod
    def _decimal(value: Any) -> Optional[Decimal]:
        return None if value is None else Decimal(str(value))

    @staticmethod
    def _int(value: Any) -> Optional[int]:
        return None if value is None else int(value)

    def _scope(self, row: dict[str, Any]) -> CaseScope:
        return CaseScope(
            scope_id=row["scope_id"],
            case_id=row["case_id"],
            country=row.get("country"),
            region=row.get("region"),
            audience=row.get("audience"),
            platform=row.get("platform"),
            channel=row.get("channel"),
            device=row.get("device"),
            os=row.get("os"),
            language=row.get("language"),
            age_band=row.get("age_band"),
            eligible=bool(row["eligible"]),
            max_spend_usd=self._decimal(row.get("max_spend_usd")),
        )

    def _ad(self, row: dict[str, Any]) -> AdVariant:
        return AdVariant(
            ad_id=row["ad_id"],
            campaign_id=row["campaign_id"],
            ad_copy=row.get("ad_copy"),
            cta=row.get("cta"),
            media_path=row.get("media_path") or None,
            ad_source=row.get("ad_source"),
            brand=row.get("brand"),
        )

    def _delivery(self, row: dict[str, Any]) -> Delivery:
        return Delivery(
            delivery_id=row["delivery_id"],
            scope_id=row["scope_id"],
            delivery_date=self._date(row["delivery_date"]),
            impressions=self._int(row.get("impressions")),
            clicks=self._int(row.get("clicks")),
            interactions=self._int(row.get("interactions")),
            video_starts=self._int(row.get("video_starts")),
            spend_usd=Decimal(str(row["spend_usd"])),
            ad_id=row["ad_id"],
        )

    def _outcome(self, row: dict[str, Any]) -> OutcomeReport:
        return OutcomeReport(
            report_id=row["report_id"],
            delivery_id=row["delivery_id"],
            event=row["event"],
            stage=row.get("stage"),
            count=self._int(row.get("count")),
            reported_on=self._date(row["reported_on"]),
            settles_on=self._date(row["settles_on"]) if row.get("settles_on") else None,
            measurement_definition=row.get("measurement_definition"),
        )

    def _secondary(self, row: dict[str, Any]) -> SecondaryReport:
        return SecondaryReport(
            report_id=row["report_id"],
            delivery_id=row["delivery_id"],
            metric=row["metric"],
            numerator=self._int(row.get("numerator")),
            denominator=self._int(row.get("denominator")),
            window_days=self._int(row.get("window_days")),
            reported_on=self._date(row["reported_on"]),
            settles_on=self._date(row["settles_on"]) if row.get("settles_on") else None,
        )

    def _completed_comparisons(
        self, delivery_ids: list[str], cutoff: date
    ) -> list[ComparisonEvidence]:
        path = self.paths.sqlite_path("ab_tests.sqlite")
        linked = self.sqlite.fetch_by_ids(path, "ab_tests", "delivery_id", delivery_ids)
        comparison_ids = sorted({row["comparison_id"] for row in linked})
        rows = self.sqlite.fetch_by_ids(path, "ab_tests", "comparison_id", comparison_ids)
        deliveries = set(delivery_ids)
        groups: dict[str, list[ComparisonEvidence]] = {}
        for row in rows:
            comparison = self._comparison(row)
            groups.setdefault(comparison.comparison_id, []).append(comparison)
        return [
            arm
            for group in groups.values()
            if len({arm.arm_id for arm in group}) >= 2
            and all(arm.delivery_id in deliveries and arm.reported_on <= cutoff for arm in group)
            for arm in group
        ]

    def _comparison(self, row: dict[str, Any]) -> ComparisonEvidence:
        return ComparisonEvidence(
            comparison_id=row["comparison_id"],
            arm_id=row["arm_id"],
            delivery_id=row["delivery_id"],
            assignment_method=row.get("assignment_method"),
            changed_element=row.get("changed_element"),
            held_fixed=row.get("held_fixed"),
            reported_on=self._date(row["reported_on"]),
        )

    def _video_segment(self, row: dict[str, Any]) -> VideoSegmentMetric:
        return VideoSegmentMetric(
            segment_report_id=row["segment_report_id"],
            delivery_id=row["delivery_id"],
            segment_start_ms=int(row["segment_start_ms"]),
            segment_end_ms=int(row["segment_end_ms"]),
            playbacks_at_start=int(row["playbacks_at_start"]),
            playbacks_at_end=int(row["playbacks_at_end"]),
            cta_clicks=self._int(row.get("cta_clicks")),
            reported_on=self._date(row["reported_on"]),
        )

    def _ad_limit(self, row: dict[str, Any]) -> AdLimit:
        return AdLimit(
            limit_id=row["limit_id"],
            scope_id=row["scope_id"],
            ad_id=row["ad_id"],
            max_spend_usd=self._decimal(row.get("max_spend_usd")),
            remaining_capacity=self._int(row.get("remaining_capacity")),
            effective_on=self._date(row["effective_on"]),
            reported_on=self._date(row["reported_on"]),
            reason=row.get("reason"),
        )

