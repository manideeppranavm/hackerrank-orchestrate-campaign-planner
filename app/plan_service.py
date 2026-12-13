"""Assemble an internal case plan from already-computed decisions."""

from __future__ import annotations

import re
from decimal import Decimal

from .models import CasePlan, EvidenceReference, ValidatedRequest
from .schemas import PlanResolutionInput


class PlanResolutionService:
    """Build a plan without performing new evidence or metric calculations."""

    @staticmethod
    def observed_spend_rationale(request: ValidatedRequest, plan: CasePlan) -> str | None:
        if not re.search(r"\bper\s+\$100\s+of observed ad spend\b", request.question, re.I):
            return None
        metrics = {
            (metric.ad_variant_id, metric.scope_id): metric
            for metric in plan.decision_metrics if metric.role == "primary"
        }
        rates = []
        for allocation in plan.allocations:
            metric = metrics.get((allocation.ad_variant_id, allocation.scope_id))
            if metric and metric.status == "confirmed" and metric.numerator is not None and metric.denominator and metric.denominator > 0:
                rates.append((100 * metric.numerator / metric.denominator,
                              allocation.ad_variant_id, allocation.scope_id))
        if not rates:
            return f"No funded placement has a confirmed rate per $100 of observed ad spend. ${plan.unallocated_budget_usd:.2f} unallocated."
        label = "Gift claims" if request.success_event == "confirmed_eligible_gift_claim" else "Confirmed outcomes"
        ranked = sorted(rates, key=lambda item: (-item[0], item[1], item[2]))
        details = ", ".join(f"{ad}/{scope} {rate:.2f}" for rate, ad, scope in ranked)
        return (
            f"{label} per $100 observed spend, highest first: {details}. "
            f"Funded within the secondary limit and caps. ${plan.unallocated_budget_usd:.2f} unallocated."
        )

    def resolve(self, request: PlanResolutionInput) -> CasePlan:
        allocated = sum(
            (allocation.allocation_usd for allocation in request.allocations),
            Decimal("0"),
        )
        if allocated < 0:
            raise ValueError("Total allocation cannot be negative.")
        if allocated > request.request.budget_usd:
            raise ValueError("Total allocation exceeds the request budget.")

        unallocated = request.request.budget_usd - allocated
        rationale = self._rationale(request, allocated, unallocated)
        return CasePlan(
            case_id=request.request.case_id,
            allocations=request.allocations,
            unallocated_budget_usd=unallocated,
            decision_metrics=request.decision_metrics,
            creative_recommendations=request.creative_recommendations,
            comparisons=request.comparisons,
            evidence_refs=self._deduplicate_references(request.evidence_refs),
            rationale=rationale,
        )

    @staticmethod
    def _deduplicate_references(
        references: list[EvidenceReference],
    ) -> list[EvidenceReference]:
        unique: dict[str, EvidenceReference] = {}
        for reference in references:
            unique.setdefault(reference.source_id, reference)
        return list(unique.values())

    @staticmethod
    def _rationale(
        request: PlanResolutionInput,
        allocated: Decimal,
        unallocated: Decimal,
    ) -> str:
        if request.allocations:
            return (
                f"Fund {len(request.allocations)} eligible placement(s) with "
                f"${allocated:.2f} of the ${request.request.budget_usd:.2f} budget; "
                f"${unallocated:.2f} remains unallocated."
            )
        return (
            f"Do not fund a placement from the ${request.request.budget_usd:.2f} budget "
            "until an eligible, supported option is available."
        )

