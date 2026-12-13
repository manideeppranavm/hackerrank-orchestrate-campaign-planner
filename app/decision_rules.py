"""Deterministic metric and funding-option rules."""

from __future__ import annotations

from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from typing import Iterable

from .models import (
    AdverseEventScenario,
    Allocation,
    CaseContext,
    EligibleFundingOption,
    EvidenceReference,
    EvidenceSnapshot,
    FundingOption,
    MetricResult,
    ValidatedRequest,
)


_PERCENT_QUANTUM = Decimal("0.01")


class DecisionRules:
    """Pure rules shared by the planner tools and the evaluator."""

    def build_funding_options(
        self,
        context: CaseContext,
        snapshots: list[EvidenceSnapshot],
    ) -> list[FundingOption]:
        ads_by_id = {ad.ad_id: ad for ad in context.ads}
        scopes_by_id = {scope.scope_id: scope for scope in context.scopes}
        deliveries_by_pair: dict[tuple[str, str], list] = defaultdict(list)
        snapshots_by_delivery = {snapshot.delivery.delivery_id: snapshot for snapshot in snapshots}
        evidence_by_pair: dict[tuple[str, str], list[EvidenceSnapshot]] = defaultdict(list)

        for delivery in context.deliveries:
            pair = (delivery.scope_id, delivery.ad_id)
            deliveries_by_pair[pair].append(delivery)
            if delivery.delivery_id in snapshots_by_delivery:
                evidence_by_pair[pair].append(snapshots_by_delivery[delivery.delivery_id])

        limits_by_pair: dict[tuple[str, str], list] = defaultdict(list)
        for limit in context.ad_limits:
            limits_by_pair[(limit.scope_id, limit.ad_id)].append(limit)

        options: list[FundingOption] = []
        for scope_id, ad_id in sorted(deliveries_by_pair):
            scope = scopes_by_id.get(scope_id)
            ad = ads_by_id.get(ad_id)
            if scope is None or ad is None:
                continue
            options.append(
                FundingOption(
                    ad=ad,
                    scope=scope,
                    deliveries=deliveries_by_pair[(scope_id, ad_id)],
                    limits=limits_by_pair[(scope_id, ad_id)],
                    evidence=evidence_by_pair[(scope_id, ad_id)],
                )
            )
        return options

    def calculate_metrics(
        self,
        request: ValidatedRequest,
        option: FundingOption,
    ) -> tuple[MetricResult, MetricResult]:
        primary_reports = self._latest_outcome_reports(option, request.success_event)
        secondary_reports = self._latest_secondary_reports(option, request.secondary_metric)
        spend = sum((delivery.spend_usd for delivery in option.deliveries), Decimal("0"))
        qualifying = sum((Decimal(report.count) for report in primary_reports), Decimal("0"))
        primary_status = self._status(option.evidence, bool(primary_reports), "outcome")

        if request.objective == "cost_per_outcome":
            primary_value = spend / qualifying if qualifying else None
            if primary_value is None and primary_status != "pending":
                primary_status = "unavailable"
            primary_unit = "USD"
            primary_name = "cost_per_outcome"
        elif request.objective == "max_confirmed_outcomes":
            primary_value = qualifying if primary_reports else None
            primary_unit = "count"
            primary_name = "max_confirmed_outcomes"
        else:
            if request.outcome_value_usd is None:
                primary_value = None
            else:
                incentive_cost = request.incentive_cost_usd or Decimal("0")
                primary_value = qualifying * (
                    request.outcome_value_usd - incentive_cost
                ) - spend
            primary_unit = "USD"
            primary_name = "net_value"

        primary = MetricResult(
            name=primary_name,
            value=primary_value,
            unit=primary_unit,
            status=primary_status,
            role="primary",
            ad_variant_id=option.ad.ad_id,
            scope_id=option.scope.scope_id,
            numerator=qualifying if primary_reports else None,
            denominator=spend if primary_reports else None,
            references=self._references(primary_reports),
        )

        secondary_numerator = sum(
            (Decimal(report.numerator) for report in secondary_reports), Decimal("0")
        )
        secondary_denominator = sum(
            (Decimal(report.denominator) for report in secondary_reports), Decimal("0")
        )
        secondary_status = self._status(option.evidence, bool(secondary_reports), "secondary")
        secondary_value = (
            (secondary_numerator / secondary_denominator * Decimal("100"))
            if secondary_reports and secondary_denominator
            else None
        )
        if secondary_value is None and secondary_status != "pending":
            secondary_status = "unavailable"
        secondary = MetricResult(
            name=request.secondary_metric,
            value=self._round_percent(secondary_value),
            unit="percent",
            status=secondary_status,
            role="secondary",
            ad_variant_id=option.ad.ad_id,
            scope_id=option.scope.scope_id,
            numerator=secondary_numerator if secondary_reports else None,
            denominator=secondary_denominator if secondary_reports else None,
            operator=request.secondary_operator,
            limit=request.secondary_limit_pct,
            meets_limit=(
                self.meets_limit(secondary_value, request.secondary_operator, request.secondary_limit_pct)
                if secondary_value is not None
                else None
            ),
            references=self._references(secondary_reports),
        )
        return primary, secondary

    def calculate_adverse_event_scenario(
        self,
        event_name: str,
        numerator: int | Decimal,
        denominator: int | Decimal,
        additional_events: int,
        operator: str,
        limit: Decimal,
    ) -> AdverseEventScenario:
        numerator_after = Decimal(numerator) + Decimal(additional_events)
        denominator_after = Decimal(denominator)
        rate_after = (
            numerator_after / denominator_after * Decimal("100")
            if denominator_after
            else None
        )
        return AdverseEventScenario(
            event_name=event_name,
            additional_events=additional_events,
            numerator_after=numerator_after,
            denominator_after=denominator_after,
            rate_after_pct=self._round_percent(rate_after),
            operator=operator,
            limit=limit,
            meets_limit=self.meets_limit(rate_after, operator, limit),
        )

    def filter_eligible_options(
        self,
        request: ValidatedRequest,
        options: list[FundingOption],
    ) -> list[EligibleFundingOption]:
        eligible: list[EligibleFundingOption] = []
        for option in options:
            primary, secondary = self.calculate_metrics(request, option)
            reasons: list[str] = []
            if not option.scope.eligible:
                reasons.append("scope_ineligible")
            if option.ad.campaign_id != request.campaign_id:
                reasons.append("ad_campaign_mismatch")
            if secondary.meets_limit is not True:
                reasons.append("secondary_limit_not_confirmed")
            if primary.value is None:
                reasons.append("primary_metric_unavailable")

            caps = [
                cap
                for cap in [
                    option.scope.max_spend_usd,
                    *(limit.max_spend_usd for limit in option.limits),
                ]
                if cap is not None
            ]
            available_spend = min(caps) if caps else request.budget_usd
            if available_spend <= 0:
                reasons.append("no_available_spend")

            if not reasons:
                eligible.append(
                    EligibleFundingOption(
                        option=option,
                        available_spend_usd=available_spend,
                        primary_metric=primary,
                        secondary_metric=secondary,
                    )
                )
        return eligible

    def allocate_budget(
        self,
        request: ValidatedRequest,
        options: list[EligibleFundingOption],
    ) -> list[Allocation]:
        def sort_value(option: EligibleFundingOption) -> Decimal:
            value = option.primary_metric.value if option.primary_metric else None
            if value is None:
                return Decimal("Infinity")
            if request.objective == "net_value":
                spend = option.primary_metric.denominator
                return -value / spend if spend is not None and spend > 0 else Decimal("Infinity")
            return value if request.objective == "cost_per_outcome" else -value

        ordered = sorted(
            options,
            key=lambda option: (
                sort_value(option),
                option.option.ad.ad_id,
                option.option.scope.scope_id,
            ),
        )
        remaining = request.budget_usd
        spent_by_scope: dict[str, Decimal] = defaultdict(Decimal)
        allocations: list[Allocation] = []
        for option in ordered:
            if remaining <= 0:
                break
            scope = option.option.scope
            amount = min(remaining, option.available_spend_usd)
            if scope.max_spend_usd is not None:
                amount = min(amount, scope.max_spend_usd - spent_by_scope[scope.scope_id])
            if amount <= 0:
                continue
            allocations.append(
                Allocation(
                    ad_variant_id=option.option.ad.ad_id,
                    scope_id=option.option.scope.scope_id,
                    allocation_usd=amount,
                )
            )
            remaining -= amount
            spent_by_scope[scope.scope_id] += amount
        return allocations

    @staticmethod
    def meets_limit(value: Decimal | None, operator: str, limit: Decimal) -> bool | None:
        if value is None:
            return None
        if operator == "<=":
            return value <= limit
        if operator == ">=":
            return value >= limit
        raise ValueError(f"Unsupported comparison operator: {operator!r}")

    @staticmethod
    def _round_percent(value: Decimal | None) -> Decimal | None:
        return value.quantize(_PERCENT_QUANTUM, rounding=ROUND_HALF_UP) if value is not None else None

    @staticmethod
    def _status(
        snapshots: list[EvidenceSnapshot],
        has_reports: bool,
        report_kind: str,
    ) -> str:
        if report_kind == "outcome":
            has_pending = any(snapshot.pending_outcome_source_ids for snapshot in snapshots)
        elif report_kind == "secondary":
            has_pending = any(snapshot.pending_secondary_source_ids for snapshot in snapshots)
        else:
            raise ValueError(f"Unsupported report kind: {report_kind!r}")
        if has_reports and has_pending:
            return "partial_window"
        if has_reports:
            return "confirmed"
        if has_pending:
            return "pending"
        return "unavailable"

    @staticmethod
    def _latest_outcome_reports(option: FundingOption, event: str):
        reports = []
        for snapshot in option.evidence:
            matching = [report for report in snapshot.outcome_reports if report.event == event]
            if matching:
                reports.append(max(matching, key=lambda report: report.reported_on))
        return reports

    @staticmethod
    def _latest_secondary_reports(option: FundingOption, metric: str):
        reports = []
        for snapshot in option.evidence:
            matching = [report for report in snapshot.secondary_reports if report.metric == metric]
            if matching:
                reports.append(max(matching, key=lambda report: report.reported_on))
        return reports

    @staticmethod
    def _references(reports: Iterable) -> list[EvidenceReference]:
        return [
            EvidenceReference(source_id=report.report_id, detail="Settled report used in metric calculation.")
            for report in reports
        ]

