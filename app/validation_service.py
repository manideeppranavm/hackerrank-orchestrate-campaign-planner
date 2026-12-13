"""Deterministic validation of resolved case plans."""

from __future__ import annotations

from decimal import Decimal
import re

from .models import CaseContext, CasePlan, ValidatedRequest, ValidationIssue, ValidationResult


_FREE_DELIVERY = re.compile(r"\b(?:free|complimentary|no[- ]cost|zero[- ]cost)\s+(?:delivery|shipping)\b", re.I)


class ValidationService:
    """Verify plan contracts and constraints independently of plan creation."""

    def validate_plan(
        self,
        request: ValidatedRequest,
        plan: CasePlan,
        context: CaseContext | None = None,
        *,
        require_agent_deliverables: bool = False,
    ) -> ValidationResult:
        issues: list[ValidationIssue] = []
        if plan.case_id != request.case_id:
            issues.append(
                ValidationIssue(
                    code="case_id_mismatch",
                    case_id=plan.case_id,
                    message="Plan case_id does not match the validated request.",
                )
            )

        total = Decimal("0")
        allocation_keys: set[tuple[str, str]] = set()
        valid_pairs = self._valid_pairs(context)
        eligible_pairs = self._eligible_pairs(context)
        for allocation in plan.allocations:
            key = (allocation.ad_variant_id, allocation.scope_id)
            if key in allocation_keys:
                issues.append(
                    ValidationIssue(
                        code="duplicate_allocation",
                        case_id=request.case_id,
                        message=f"Allocation {key!r} appears more than once.",
                    )
                )
            allocation_keys.add(key)
            if allocation.allocation_usd < 0:
                issues.append(
                    ValidationIssue(
                        code="negative_allocation",
                        case_id=request.case_id,
                        message=f"Allocation {key!r} is negative.",
                    )
                )
            if context is not None and key not in valid_pairs:
                issues.append(
                    ValidationIssue(
                        code="unknown_allocation_pair",
                        case_id=request.case_id,
                        message=f"Allocation {key!r} was not found in the case context.",
                    )
                )
            if context is not None and key not in eligible_pairs:
                issues.append(
                    ValidationIssue(
                        code="ineligible_allocation",
                        case_id=request.case_id,
                        message=f"Allocation {key!r} is not eligible.",
                    )
                )
            total += allocation.allocation_usd

        if total > request.budget_usd:
            issues.append(
                ValidationIssue(
                    code="budget_exceeded",
                    case_id=request.case_id,
                    message="Total allocations exceed the request budget.",
                )
            )
        expected_unallocated = request.budget_usd - total
        if plan.unallocated_budget_usd != expected_unallocated:
            issues.append(
                ValidationIssue(
                    code="unallocated_budget_mismatch",
                    case_id=request.case_id,
                    message="Unallocated budget does not reconcile with allocations.",
                )
            )
        if not plan.evidence_refs and plan.allocations:
            issues.append(
                ValidationIssue(
                    code="missing_evidence_references",
                    case_id=request.case_id,
                    message="A funded plan must cite supporting evidence.",
                    severity="warning",
                )
            )
        if context is not None:
            known_ads = {ad.ad_id for ad in context.ads}
            known_sources = self.known_sources(context)
            arms_by_comparison: dict[str, set[str]] = {}
            for arm in context.comparisons:
                arms_by_comparison.setdefault(arm.comparison_id, set()).add(arm.arm_id)
            for comparison in plan.comparisons:
                if comparison.status == "analyzed" and (
                    set(comparison.arms) != arms_by_comparison.get(comparison.comparison_id)
                    or not comparison.finding
                ):
                    issues.append(ValidationIssue(
                        code="unsupported_completed_comparison",
                        case_id=request.case_id,
                        message=f"Comparison {comparison.comparison_id!r} needs the recorded arms and a finding.",
                    ))
            for recommendation in plan.creative_recommendations:
                if recommendation.ad_variant_id and recommendation.ad_variant_id not in known_ads:
                    issues.append(
                        ValidationIssue(
                            code="unknown_creative_ad",
                            case_id=request.case_id,
                            message=f"Creative recommendation references unknown ad {recommendation.ad_variant_id!r}.",
                        )
                    )
            for reference in plan.evidence_refs:
                if reference.source_id not in known_sources:
                    issues.append(
                        ValidationIssue(
                            code="unknown_evidence_reference",
                            case_id=request.case_id,
                            message=f"Evidence reference {reference.source_id!r} was not retrieved for the case.",
                        )
                    )
            proposed_text = [
                item.proposed_change for item in plan.creative_recommendations
            ] + [
                text for item in plan.comparisons if item.status == "proposed"
                for text in (*item.arms, *item.varied, item.decision_rule or "")
            ]
            client_offer_text = [context.brief.content, *(ad.ad_copy or "" for ad in context.ads
                                 if ad.campaign_id == request.campaign_id)]
            if any(map(_FREE_DELIVERY.search, proposed_text)) and not any(
                map(_FREE_DELIVERY.search, client_offer_text)
            ):
                issues.append(ValidationIssue(
                    code="unsupported_delivery_offer", case_id=request.case_id,
                    message="Proposed client copy and test arms require client evidence for free delivery. "
                    "Use a supported delivery message instead.",
                ))

        if require_agent_deliverables:
            issues.extend(self._check_requested_deliverables(request, plan))
        status = "valid" if not any(issue.severity == "error" for issue in issues) else "invalid"
        return ValidationResult(status=status, issues=issues)

    @staticmethod
    def requested_deliverables(request: ValidatedRequest) -> tuple[bool, bool]:
        question = request.question
        edit_requested = re.search(
            r"\b(?:opening[- ]shot test|opening edit|write a testable sentence)\b", question, re.I
        )
        test_requested = edit_requested or re.search(
            r"\b(?:specify a follow-up|two-arm [^.]{0,60}\btest|"
            r"(?:propose|draft|design|recommend)\s+(?:a|an)\s+[^.]{0,60}\btest)\b",
            question, re.I,
        )
        return bool(edit_requested), bool(test_requested)

    @staticmethod
    def _check_requested_deliverables(request: ValidatedRequest, plan: CasePlan) -> list[ValidationIssue]:
        edit_requested, test_requested = ValidationService.requested_deliverables(request)
        issues = []
        if edit_requested and not plan.creative_recommendations:
            issues.append(ValidationIssue(
                code="missing_requested_creative", case_id=request.case_id,
                message="Put the requested edit or copy in creative_recommendations.",
            ))
        if test_requested and not any(
            item.status == "proposed" and item.comparison_id is None and (item.decision_rule or "").strip()
            for item in plan.comparisons
        ):
            issues.append(ValidationIssue(
                code="missing_requested_test", case_id=request.case_id,
                message="Include the requested proposed comparison with no completed ID and a decision rule.",
            ))
        return issues

    @staticmethod
    def _valid_pairs(context: CaseContext | None) -> set[tuple[str, str]]:
        if context is None:
            return set()
        return {(delivery.ad_id, delivery.scope_id) for delivery in context.deliveries}

    @staticmethod
    def _eligible_pairs(context: CaseContext | None) -> set[tuple[str, str]]:
        if context is None:
            return set()
        eligible_scopes = {scope.scope_id for scope in context.scopes if scope.eligible}
        campaign_id = context.request.campaign_id
        campaign_ads = {ad.ad_id for ad in context.ads if ad.campaign_id == campaign_id}
        return {
            (delivery.ad_id, delivery.scope_id)
            for delivery in context.deliveries
            if delivery.scope_id in eligible_scopes and delivery.ad_id in campaign_ads
        }

    @staticmethod
    def known_sources(context: CaseContext) -> set[str]:
        return {
            context.request.case_id,
            context.brief.campaign_id,
            *(scope.scope_id for scope in context.scopes),
            *(ad.ad_id for ad in context.ads),
            *(ad.ad_id for ad in context.peer_ads),
            *(delivery.delivery_id for delivery in context.deliveries),
            *(report.report_id for report in context.outcome_reports),
            *(report.report_id for report in context.secondary_reports),
            *(comparison.comparison_id for comparison in context.comparisons),
            *(segment.segment_report_id for segment in context.video_segments),
            *(limit.limit_id for limit in context.ad_limits),
        }

