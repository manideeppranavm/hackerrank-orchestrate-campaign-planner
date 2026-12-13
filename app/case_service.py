"""Single-case orchestration for the currently implemented decision flow."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, datetime, timedelta
from decimal import Decimal
import re
from uuid import uuid4

from .agent_tools import build_case_analysis_tools
from .agents.case_analysis_agent import AgentNarrative, CaseAnalysisAgent, ToolTraceCallback
from .data_sources import DatasetPaths
from .decision_rules import DecisionRules
from .evidence_service import EvidenceService
from .models import (
    CaseResult,
    ComparisonResult,
    CreativeRecommendation,
    EvidenceReference,
    TraceEvent,
    ValidatedRequest,
)
from .plan_service import PlanResolutionService
from .schemas import PlanResolutionInput
from .tracer import AsyncTracer
from .validation_service import ValidationService


class CaseAnalysisService:
    """Resolve one validated request into a validated CaseResult."""

    def __init__(
        self,
        paths: DatasetPaths,
        evidence: EvidenceService | None = None,
        rules: DecisionRules | None = None,
        plans: PlanResolutionService | None = None,
        validation: ValidationService | None = None,
        tracer: AsyncTracer | None = None,
        planner: CaseAnalysisAgent | None = None,
    ):
        self.evidence = evidence or EvidenceService(paths)
        self.rules = rules or DecisionRules()
        self.plans = plans or PlanResolutionService()
        self.validation = validation or ValidationService()
        self.tracer = tracer
        self.planner = planner

    def process(
        self,
        request: ValidatedRequest,
        input_index: int = 0,
        parent_run_id: str | None = None,
        previous_attempt: CaseResult | None = None,
    ) -> CaseResult:
        run_id = str(uuid4())
        sequence = 0
        try:
            self._trace(run_id, parent_run_id, request.case_id, sequence, "case_start", "started")
            sequence += 1
            narrative = self._run_agent(request, run_id, parent_run_id, sequence, previous_attempt)
            sequence += 1
            context = self.evidence.load_case_context(request)
            snapshots = self.evidence.normalize_evidence(context)
            self._trace(run_id, parent_run_id, request.case_id, sequence, "evidence_loaded", "success")
            sequence += 1

            options = self.rules.build_funding_options(context, snapshots)
            eligible = self.rules.filter_eligible_options(request, options)
            allocations = self.rules.allocate_budget(request, eligible)
            metrics = []
            references = [EvidenceReference(
                request.case_id,
                f"Request budget: USD {request.budget_usd}. Evidence cutoff: {request.as_of.isoformat()}.",
            )]
            funded = {(item.ad_variant_id, item.scope_id) for item in allocations}
            for option in options:
                primary, secondary = self.rules.calculate_metrics(request, option)
                metrics.extend([primary, secondary])
                references.extend(primary.references)
                references.extend(secondary.references)
                if (option.ad.ad_id, option.scope.scope_id) in funded:
                    references.append(EvidenceReference(
                        option.scope.scope_id,
                        f"Eligible scope for {option.ad.ad_id}. Scope cap: "
                        f"{option.scope.max_spend_usd if option.scope.max_spend_usd is not None else 'unspecified'}.",
                    ))
                    references.extend(
                        EvidenceReference(delivery.delivery_id, f"Observed delivery for {option.ad.ad_id}.")
                        for delivery in option.deliveries
                    )
                    references.extend(
                        EvidenceReference(limit.limit_id, f"Retrieved limit for {option.ad.ad_id}.")
                        for limit in option.limits
                    )
            creative, comparisons, agent_references = self._agent_plan_parts(narrative)
            comparisons = [
                replace(item, evidence_refs=[
                    EvidenceReference(item.comparison_id, "Recorded experiment for the reported finding."),
                    *(EvidenceReference(arm.delivery_id, f"Delivery for recorded arm {arm.arm_id}.")
                      for arm in context.comparisons if arm.comparison_id == item.comparison_id),
                ])
                if item.status == "analyzed" and any(
                    arm.comparison_id == item.comparison_id for arm in context.comparisons
                ) else item
                for item in comparisons
            ]
            references.extend(ref for item in comparisons for ref in item.evidence_refs)
            references.extend(agent_references)
            self._trace(run_id, parent_run_id, request.case_id, sequence, "decision_rules", "success")
            sequence += 1

            plan = self.plans.resolve(
                PlanResolutionInput(
                    request=request,
                    allocations=allocations,
                    decision_metrics=metrics,
                    creative_recommendations=creative,
                    comparisons=comparisons,
                    evidence_refs=references,
                )
            )
            if narrative is not None and narrative.rationale.strip():
                plan = replace(plan, rationale=narrative.rationale.strip())
            spend_rationale = self.plans.observed_spend_rationale(request, plan)
            if spend_rationale is not None:
                plan = replace(plan, rationale=spend_rationale)
            if narrative is not None:
                plan = replace(plan, comparisons=self._test_feasibility(request, plan, narrative))
            validation = self.validation.validate_plan(
                request, plan, context, require_agent_deliverables=narrative is not None
            )
            self._trace(
                run_id, parent_run_id, request.case_id, sequence, "plan_validation",
                validation.status, "; ".join(
                    f"{issue.severity} [{issue.code}]: {issue.message}"
                    for issue in validation.issues
                ) or None,
            )
            sequence += 1
            status = "success" if validation.status == "valid" else "invalid"
            return CaseResult(
                input_index=input_index,
                case_id=request.case_id,
                status=status,
                plan=plan,
                validation=validation,
                trace_reference=run_id,
            )
        except Exception as exc:
            self._trace(run_id, parent_run_id, request.case_id, sequence, "case_execution", "failed", type(exc).__name__)
            return CaseResult(
                input_index=input_index,
                case_id=request.case_id,
                status="failed",
                error_code=type(exc).__name__,
                error_detail=str(exc) if type(exc).__name__ == "StructuredOutputValidationError" else None,
                trace_reference=run_id,
            )

    def _run_agent(
        self,
        request: ValidatedRequest,
        run_id: str,
        parent_run_id: str | None,
        sequence: int,
        previous_attempt: CaseResult | None,
    ) -> AgentNarrative | None:
        if self.planner is None:
            return None

        retry_context = ""
        creative_required, test_required = self.validation.requested_deliverables(request)
        required = ""
        if creative_required:
            required += " Include the requested creative edit as its own recommendation. If asked for a timestamp, name the exact moment in the original video that supports the edit."
        if test_required:
            required += " Include the requested proposed test even when discussing a completed comparison. Give distinct arms, what changes, what stays fixed, and the outcome and limit that would change the decision."
        if previous_attempt is not None:
            issues = previous_attempt.validation.issues if previous_attempt.validation else []
            references = previous_attempt.plan.evidence_refs if previous_attempt.plan else []
            retry_context = (
                f" Previous attempt failed ({previous_attempt.error_code or previous_attempt.status}). "
                f"Response error: {previous_attempt.error_detail or 'none'}. "
                f"Validation issues: {[(issue.code, issue.message) for issue in issues]}. "
                f"Previous citations: {[(ref.source_id, ref.detail) for ref in references]}. "
                "Treat previous citations as unverified. Recheck them with the evidence tool "
                "and correct the validation issues. Drop unverified citations instead of guessing "
                "a corrected ID. Apply this to citations nested inside creative recommendations too."
            )

        try:
            deterministic_delegate = CaseAnalysisService(
                paths=DatasetPaths.from_repo_root(self.evidence.paths.repo_root),
                evidence=self.evidence,
                rules=self.rules,
                plans=self.plans,
                validation=self.validation,
                tracer=None,
            )
            tools = build_case_analysis_tools(
                {request.case_id: request}, self.evidence, deterministic_delegate
            )
            agent = self.planner.build(tools)
            if self.tracer is not None:
                self.planner.trace_callback = ToolTraceCallback(
                    self.tracer, run_id, parent_run_id, request.case_id
                )
            narrative = self.planner.invoke(
                agent,
                [
                    {
                        "role": "user",
                        "content": (
                            f"Analyze case {request.case_id}. Retrieve the request and evidence, "
                            "and use the deterministic decision results. Write one or two short "
                            "sentences explaining why the evidence leads to the funding decision. "
                            "Name the deciding result, constraint, or uncertainty, such as why a "
                            "pending result cannot change the decision. Mention unused budget if "
                            "it helps explain the choice. Leave out tool calls, data formats, "
                            "source lists, and repeated numbers. Aim for 150 characters and "
                            "keep the rationale at or below 256 characters. "
                            "Prioritize direct answers to requested calculations and evidence questions "
                            "over recapping budget totals. Use outcome_sources to match counts to "
                            "delivery, market and audience together. If two deliveries have the same "
                            "count, match the requested market before choosing one. For a maximum "
                            "event count, use the reviewed cohort's max_events and distinguish the "
                            "highest-volume creative from the funding winner. Use funded_comparison "
                            "for requested funnel shares, cost per qualifying outcome and remaining "
                            "booking capacity. For video, match each segment's timestamps and use "
                            "video_click_rates for CTA clicks per 100 segment starts. State zero NEW "
                            "spend when no further booking is allowed; historical spend is separate. "
                            "When the request asks for a comparison or test, explain what the evidence "
                            "shows and what would change the decision after the test settles. "
                            "Return relevant creative recommendations, comparisons, and source IDs. "
                            "Populate the structured creative and comparison fields when applicable; "
                            "a finding in the rationale does not replace a comparison entry. "
                            "Use analyzed only for a recorded experiment returned by the evidence tool, "
                            "with its exact comparison ID and arm IDs. Describe observational contrasts "
                            "such as video-segment click rates in the rationale with source citations. "
                            "For an explicitly requested follow-up, include a proposed comparison "
                            "with status='proposed', comparison_id=null, two arms and a nonblank "
                            "decision_rule, even when the budget is zero or spend is already assigned. "
                            "Put requested creative edits or copy in "
                            "creative_recommendations. "
                            "For a completed comparison, explain both arms' primary and secondary "
                            "metrics and whether they change the recommendation. "
                            "Treat unavailable outcomes as unknown. For a proposed test, specify "
                            "the arms, what changes, what stays fixed, and what result changes the plan. "
                            "Satisfy the request's exact creative deliverable, including a usable copy "
                            "sentence when requested. Preserve the requested trigger and qualifying "
                            "result; do not substitute generic brand copy. For a requested "
                            "percentage-point gap about a volume leader, use the deterministic tool's "
                            "volume_leaders for the named region. It selects the largest confirmed "
                            "outcome count and supplies the signed gap; do not infer the leader from "
                            "the funded option or highest success rate. Cite only exact source IDs "
                            "from allowed_citation_ids in get_case_evidence; a campaign_id copied from the request is not "
                            "a source ID unless an evidence tool returned it. For a platform ad "
                            "demonstrating an example built with that platform, identify it as a demo "
                            "and judge its relevance to the campaign instead of calling the demo's "
                            "product the advertiser. Never transfer a peer-only "
                            "offer to the client: use an offer only when the client brief or own ad "
                            "supports it. An approval condition never makes a peer-only incentive "
                            "acceptable in a recommendation, proposed copy, or test arm. "
                            "You can borrow creative techniques while using only supported client offers. "
                            "When asked to analyze a peer ad, name one incentive exactly as "
                            "shown in that peer's ad, cite its ad ID, and explain why that peer's results "
                            "are not a fair performance benchmark using evidenced differences; do not "
                            "invent differences. Include that peer finding in the rationale even when "
                            "the proposed test uses a different, client-supported offer. Describing the incentive does not mean "
                            "recommending it for the client. Keep proposed client copy tied to the client's "
                            "own brief and ads. Do not invent switching thresholds absent from the request or evidence. "
                            "When there is an explicit test result deadline, include result_deadline "
                            "and test_start_on as ISO dates, and delivery_days and reporting_days "
                            "as nonnegative integers when supported by the request or signed brief. "
                            "Do not substitute the rollout decision deadline. When a request asks "
                            "what happens if one verified success fails while cohort size is held "
                            "fixed, use the deterministic tool's one_loss_scenarios and state the "
                            "revised rate and whether it meets the threshold. For requested copy "
                            "about starter tests, explicitly say to run them before submitting the "
                            "review and qualify the review only when the assigned change passes "
                            "those tests and the review is submitted."
                            + required + retry_context
                        ),
                    }
                ],
            )
            if narrative is None:
                raise ValueError("Case Analysis Agent returned no structured response.")
            self._trace(run_id, parent_run_id, request.case_id, sequence, "agent_analysis", "success")
            return narrative
        except Exception as exc:
            self._trace(run_id, parent_run_id, request.case_id, sequence, "agent_analysis", "failed",
                        f"{type(exc).__name__}: {exc}" if type(exc).__name__ == "StructuredOutputValidationError"
                        else type(exc).__name__)
            raise

    @staticmethod
    def _explicit_test_deadline(question: str, as_of: date) -> date | None:
        date_text = r"(\d{4}-\d{2}-\d{2}|[A-Za-z]+ \d{1,2}(?:, \d{4})?)\b"
        match = re.search(r"\bresults?\s+by\s+" + date_text, question, re.I)
        if match is None and re.search(r"\bresults?\s+by\s+(?:that|the) review\b", question, re.I):
            match = re.search(r"\breview\s+is\s+on\s+" + date_text, question, re.I)
        if match is None:
            return None
        value = match[1]
        for fmt in ("%Y-%m-%d", "%B %d, %Y", "%b %d, %Y"):
            try:
                return datetime.strptime(value, fmt).date()
            except ValueError:
                continue
        if "," not in value and " " in value:
            for fmt in ("%B %d, %Y", "%b %d, %Y"):
                try:
                    return datetime.strptime(f"{value}, {as_of.year}", fmt).date()
                except ValueError:
                    continue
        return None

    @staticmethod
    def _test_feasibility(request, plan, narrative):
        price = re.search(
            r"\$([\d,]+(?:\.\d+)?)(?:\s+of media)?(?:[ -]+per[ -]+arm|\s+for each arm)",
            request.question, re.I,
        )
        fee = re.search(r"one-time\s+\$([\d,]+(?:\.\d+)?)\s+setup fee", request.question, re.I)
        deadline = CaseAnalysisService._explicit_test_deadline(request.question, request.as_of)
        results = []
        for comparison, entry in zip(plan.comparisons, narrative.comparisons, strict=True):
            item = entry.model_dump()
            if comparison.status != "proposed":
                results.append(comparison)
                continue
            cost = None
            if price:
                cost = 2 * Decimal(price[1].replace(",", ""))
                if fee:
                    cost += Decimal(fee[1].replace(",", ""))
            arrival = None
            if deadline is not None:
                start = item.get("test_start_on")
                durations = (item.get("delivery_days"), item.get("reporting_days"))
                if start is not None and all(value is not None for value in durations):
                    start = date.fromisoformat(start)
                    if start < request.as_of or any(type(value) is not int or value < 0 for value in durations):
                        raise ValueError("Invalid proposed test timeline.")
                    arrival = start + timedelta(days=sum(durations))
            results.append(replace(
                comparison,
                estimated_cost_usd=cost,
                available_for_test_usd=plan.unallocated_budget_usd if cost is not None else None,
                fits_budget=cost <= plan.unallocated_budget_usd if cost is not None else None,
                fits_deadline=arrival <= deadline if arrival is not None else None,
            ))
        return results

    @staticmethod
    def _agent_plan_parts(
        narrative: AgentNarrative | None,
    ) -> tuple[list[CreativeRecommendation], list[ComparisonResult], list[EvidenceReference]]:
        if narrative is None:
            return [], [], []
        fields = narrative.model_dump()
        creative = [
            CreativeRecommendation(
                ad_variant_id=item.get("ad_variant_id"),
                element=str(item.get("element", "")),
                proposed_change=str(item.get("proposed_change", "")),
                reference=item.get("reference"),
                reason=item.get("reason"),
                evidence_refs=[
                    *(EvidenceReference(**reference) for reference in item["evidence_refs"]),
                    *([EvidenceReference(item["source_id"], item.get("reason") or item["element"])]
                      if item.get("source_id") and not any(
                          ref["source_id"] == item["source_id"] for ref in item["evidence_refs"]
                      ) else []),
                ],
            )
            for item in fields["creative_recommendations"]
            if item.get("element") and item.get("proposed_change")
        ]
        comparisons = [
            ComparisonResult(
                status=str(item.get("status", "proposed")),
                comparison_id=item.get("comparison_id"),
                arms=[str(value) for value in item.get("arms", [])],
                varied=[str(value) for value in item.get("varied", [])],
                held_fixed=[str(value) for value in item.get("held_fixed", [])],
                finding=item.get("finding"),
                decision_rule=item.get("decision_rule"),
            )
            for item in fields["comparisons"]
            if item.get("arms")
        ]
        references = [
            EvidenceReference(
                source_id=str(item["source_id"]), detail=str(item.get("detail", ""))
            )
            for item in fields["evidence_refs"]
            if item.get("source_id")
        ]
        references.extend(reference for item in creative for reference in item.evidence_refs)
        return creative, comparisons, references

    def _trace(
        self,
        run_id: str,
        parent_run_id: str | None,
        case_id: str,
        sequence: int,
        action: str,
        status: str,
        summary: str | None = None,
    ) -> None:
        if self.tracer is None:
            return
        self.tracer.emit(
            TraceEvent(
                run_id=run_id,
                parent_run_id=parent_run_id,
                case_id=case_id,
                sequence=sequence,
                level="CASE",
                component="CaseAnalysisService",
                action=action,
                status=status,
                summary=summary,
            )
        )

