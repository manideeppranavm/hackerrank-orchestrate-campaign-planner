"""LangChain tools exposing deterministic case capabilities to the Gemini agent."""

from __future__ import annotations

import json
from base64 import b64encode
from decimal import Decimal, ROUND_FLOOR
from mimetypes import guess_type
from typing import TYPE_CHECKING, Mapping

from langchain_core.tools import StructuredTool, ToolException

from .data_sources import MediaDataSource
from .evidence_service import EvidenceService
from .models import FundingOption, ValidatedRequest
from .output import _json_value

if TYPE_CHECKING:
    from .case_service import CaseAnalysisService


def _json_text(value: object) -> str:
    return json.dumps(_json_value(value), ensure_ascii=False, separators=(",", ":"))


def build_case_analysis_tools(
    requests: Mapping[str, ValidatedRequest],
    evidence: EvidenceService,
    case_service: CaseAnalysisService,
) -> list[StructuredTool]:
    """Build stable, case-scoped tools for one planner run."""

    def get_request(case_id: str) -> str:
        request = requests.get(case_id)
        if request is None:
            raise ToolException(f"Unknown case_id: {case_id}. Use the case ID from the request.")
        return _json_text(request)

    def get_case_evidence(case_id: str) -> str:
        request = requests.get(case_id)
        if request is None:
            raise ToolException(f"Unknown case_id: {case_id}. Use the case ID from the request.")
        context = evidence.load_case_context(request)
        snapshots = evidence.normalize_evidence(context)
        by_delivery = {snapshot.delivery.delivery_id: snapshot for snapshot in snapshots}
        ads = {ad.ad_id: ad for ad in context.ads}
        scopes = {scope.scope_id: scope for scope in context.scopes}
        outcome_sources = [
            {
                "delivery_id": snapshot.delivery.delivery_id,
                "ad_id": snapshot.delivery.ad_id,
                "scope": scopes[snapshot.delivery.scope_id],
                "confirmed_outcomes": [
                    report for report in snapshot.outcome_reports
                    if report.event == request.success_event
                ],
                "secondary_limits": [
                    {
                        "report_id": report.report_id,
                        "observed_events": report.numerator,
                        "reviewed_cohort": report.denominator,
                        "max_events": int((Decimal(report.denominator) * request.secondary_limit_pct / 100)
                                          .to_integral_value(rounding=ROUND_FLOOR)),
                    }
                    for report in snapshot.secondary_reports
                    if report.metric == request.secondary_metric and report.denominator
                    and request.secondary_operator == "<="
                ],
            }
            for snapshot in snapshots
        ]
        comparison_metrics = []
        for arm in context.comparisons:
            snapshot = by_delivery.get(arm.delivery_id)
            if snapshot is None:
                comparison_metrics.append({"arm": arm, "status": "unavailable_at_cutoff"})
                continue
            delivery = snapshot.delivery
            option = FundingOption(
                ad=ads[delivery.ad_id],
                scope=scopes[delivery.scope_id],
                deliveries=[delivery],
                evidence=[snapshot],
            )
            primary, secondary = case_service.rules.calculate_metrics(request, option)
            comparison_metrics.append({"arm": arm, "primary": primary, "secondary": secondary})
        return _json_text(
            {
                "campaign": context.campaign,
                "brief": context.brief,
                "scopes": context.scopes,
                "ads": context.ads,
                "peer_ads": context.peer_ads,
                "deliveries": context.deliveries,
                "comparisons": context.comparisons,
                "comparison_metrics_by_delivery": comparison_metrics,
                "video_segments": context.video_segments,
                "evidence": snapshots,
                "ad_limits": context.ad_limits,
                "allowed_citation_ids": sorted(case_service.validation.known_sources(context)),
                "outcome_sources": outcome_sources,
                "video_click_rates": [
                    {"segment": item, "cta_clicks_per_100_playbacks_at_start":
                     round(100 * Decimal(item.cta_clicks) / item.playbacks_at_start, 2)}
                    for item in context.video_segments if item.playbacks_at_start and item.cta_clicks is not None
                ],
            }
        )

    def get_deterministic_decision(case_id: str) -> str:
        request = requests.get(case_id)
        if request is None:
            raise ToolException(f"Unknown case_id: {case_id}. Use the case ID from the request.")
        result = case_service.process(request)
        payload = _json_value(result)
        question = request.question.casefold()
        if result.plan and result.plan.allocations and ("order starts" in question or "could still expand" in question):
            context = evidence.load_case_context(request)
            options = case_service.rules.build_funding_options(context, evidence.normalize_evidence(context))
            funded = {(a.ad_variant_id, a.scope_id): a.allocation_usd for a in result.plan.allocations}
            details = []
            for eligible in case_service.rules.filter_eligible_options(request, options):
                option = eligible.option
                key = (option.ad.ad_id, option.scope.scope_id)
                if key not in funded:
                    continue
                metric = eligible.primary_metric
                scope_cap = option.scope.max_spend_usd
                headroom = eligible.available_spend_usd - funded[key]
                if scope_cap is not None:
                    headroom = min(headroom, scope_cap - sum(amount for (_, scope), amount in funded.items() if scope == key[1]))
                order_starts = {
                    snapshot.delivery.delivery_id: max(
                        (r for r in snapshot.outcome_reports if r.event == "first_app_order_started"),
                        key=lambda r: (r.reported_on, r.report_id),
                        default=None,
                    )
                    for snapshot in option.evidence
                }
                observed_starts = (
                    sum(report.count for report in order_starts.values())
                    if all(report is not None and report.count is not None for report in order_starts.values())
                    else None
                )
                details.append({
                    "ad_id": key[0], "scope_id": key[1], "region": option.scope.region,
                    "primary_metric": metric, "additional_capacity_usd": max(Decimal(0), headroom),
                    "observed_order_starts": observed_starts,
                    "qualifying_outcomes_per_100_order_starts":
                        round(100 * metric.numerator / observed_starts, 2)
                        if observed_starts and metric.status == "confirmed" and metric.numerator is not None
                        else None,
                    "delivery_funnel": [
                        {"delivery_id": snapshot.delivery.delivery_id,
                         "reports": [r for r in snapshot.outcome_reports
                                     if r.stage == "funnel" or r.event == request.success_event]}
                        for snapshot in option.evidence
                    ],
                })
            payload["funded_comparison"] = details
        if (
            "one of" in question
            and "failed" in question
            and "held fixed" in question
            and result.plan is not None
            and isinstance(payload, dict)
        ):
            allocations = {
                (item.ad_variant_id, item.scope_id)
                for item in result.plan.allocations
            }
            scenarios = []
            for metric in result.plan.decision_metrics:
                if (
                    metric.role != "secondary"
                    or metric.status != "confirmed"
                    or metric.numerator is None
                    or metric.denominator is None
                    or metric.numerator < 1
                    or metric.denominator <= 0
                    or metric.operator is None
                    or metric.limit is None
                    or (metric.ad_variant_id, metric.scope_id) not in allocations
                ):
                    continue
                scenario = case_service.rules.calculate_adverse_event_scenario(
                    "one verified success lost with cohort size held fixed",
                    metric.numerator,
                    metric.denominator,
                    -1,
                    metric.operator,
                    metric.limit,
                )
                scenarios.append({
                    "ad_variant_id": metric.ad_variant_id,
                    "scope_id": metric.scope_id,
                    "metric_name": metric.name,
                    "observed_numerator": metric.numerator,
                    "denominator": metric.denominator,
                    "observed_rate_pct": metric.value,
                    "scenario": scenario,
                })
            payload["one_loss_scenarios"] = scenarios
        if "volume leader" in request.question.casefold() and result.plan is not None:
            context = evidence.load_case_context(request)
            regions = {scope.scope_id: scope.region for scope in context.scopes}
            metrics = result.plan.decision_metrics
            primary = [
                item for item in metrics
                if item.role == "primary" and item.status == "confirmed" and item.numerator is not None
            ]
            by_scope: dict[str, list] = {}
            for item in primary:
                by_scope.setdefault(item.scope_id, []).append(item)
            leaders = []
            for scope_id, items in by_scope.items():
                largest = max(item.numerator for item in items)
                for item in items:
                    if item.numerator != largest:
                        continue
                    secondary = next((
                        candidate for candidate in metrics
                        if candidate.role == "secondary"
                        and candidate.ad_variant_id == item.ad_variant_id
                        and candidate.scope_id == scope_id
                    ), None)
                    value = secondary.value if secondary else None
                    limit = secondary.limit if secondary else None
                    leaders.append({
                        "region": regions.get(scope_id),
                        "scope_id": scope_id,
                        "ad_variant_id": item.ad_variant_id,
                        "confirmed_outcomes": item.numerator,
                        "secondary_value_pct": value,
                        "secondary_limit_pct": limit,
                        "gap_percentage_points": value - limit if value is not None and limit is not None else None,
                    })
            if isinstance(payload, dict):
                payload["volume_leaders"] = leaders
        return _json_text(payload)

    def inspect_creative(case_id: str, ad_id: str | None = None) -> str:
        request = requests.get(case_id)
        if request is None:
            raise ToolException(f"Unknown case_id: {case_id}. Use the case ID from the request.")
        context = evidence.load_case_context(request)
        all_ads = [*context.ads, *context.peer_ads]
        ads = [ad for ad in all_ads if ad_id is None or ad.ad_id == ad_id]
        if ad_id is not None and not ads:
            raise ToolException(f"Unknown ad ID {ad_id!r}. Available ads: {', '.join(ad.ad_id for ad in all_ads)}.")
        delivery_ids = {
            delivery.delivery_id
            for delivery in context.deliveries
            if ad_id is None or delivery.ad_id == ad_id
        }
        return _json_text(
            {
                "ads": ads,
                "related_delivery_ids": sorted(delivery_ids),
                "creative_evidence": [
                    reference
                    for snapshot in evidence.normalize_evidence(context)
                    for reference in snapshot.references
                    if ad_id is None or snapshot.delivery.ad_id == ad_id
                ],
            }
        )

    def inspect_media(case_id: str, ad_id: str) -> list[dict[str, str]]:
        request = requests.get(case_id)
        if request is None:
            raise ToolException(f"Unknown case_id: {case_id}. Use the case ID from the request.")
        context = evidence.load_case_context(request)
        ad = next((ad for ad in (*context.ads, *context.peer_ads) if ad.ad_id == ad_id), None)
        if ad is None:
            raise ToolException(f"Unknown ad ID {ad_id!r}. Retrieve the case evidence before inspecting media.")
        path = MediaDataSource(evidence.paths.dataset_dir).resolve(ad.media_path)
        mime = guess_type(path.name)[0] if path is not None else None
        if not mime or mime.split("/")[0] not in {"image", "video"} or path.stat().st_size > 5_000_000:
            return [{"type": "text", "text": f"Media unavailable for {ad_id}. Do not infer its content."}]
        return [
            {"type": "text", "text": f"Original creative for {ad_id}. Video timestamps start at zero."},
            {"type": "file", "mime_type": mime,
             "base64": b64encode(path.read_bytes()).decode("ascii")},
        ]

    tools = [
        StructuredTool.from_function(
            func=inspect_media,
            description="Open the actual image or video for one case ad. Cite visible details or original video timestamps.",
        ),
        StructuredTool.from_function(
            func=get_request,
            name="get_request",
            description="Retrieve the validated request fields and natural-language question for a case.",
        ),
        StructuredTool.from_function(
            func=get_case_evidence,
            name="get_case_evidence",
            description="Retrieve the campaign brief, scopes, campaign and peer ads, deliveries, limits, and cutoff-aware evidence for a case.",
        ),
        StructuredTool.from_function(
            func=get_deterministic_decision,
            name="get_deterministic_decision",
            description="Run deterministic metrics, eligibility, allocation, plan resolution, and validation for a case.",
        ),
        StructuredTool.from_function(
            func=inspect_creative,
            name="inspect_creative",
            description="Inspect campaign or peer ad copy, CTA, media path, related deliveries, and cutoff-aware creative evidence.",
        ),
    ]
    for tool in tools:
        tool.handle_tool_error = True
    return tools

