"""Independent structural checks for planner batch results."""

from __future__ import annotations

import json
import csv
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from app.evidence_service import EvidenceService
from app.decision_rules import DecisionRules
from app.models import BatchRunResult, CasePlan, CaseResult, ValidatedRequest, ValidationIssue
from app.output import plan_to_row


@dataclass(frozen=True)
class CaseVerdict:
    case_id: str
    status: str
    issues: list[ValidationIssue] = field(default_factory=list)


def json_equivalent(left: Any, right: Any, unordered_lists: bool = False) -> bool:
    """Compare JSON values independent of object-key order."""
    try:
        left_value = json.loads(left) if isinstance(left, str) else left
        right_value = json.loads(right) if isinstance(right, str) else right
    except (TypeError, json.JSONDecodeError):
        return False
    return _canonical_json(left_value, unordered_lists) == _canonical_json(right_value, unordered_lists)


def _canonical_json(value: Any, unordered_lists: bool) -> Any:
    if isinstance(value, dict):
        return tuple(
            sorted(
                (str(key), _canonical_json(item, unordered_lists))
                for key, item in value.items()
            )
        )
    if isinstance(value, list):
        items = tuple(_canonical_json(item, unordered_lists) for item in value)
        return tuple(sorted(items, key=repr)) if unordered_lists else items
    return value


def compare_expected_output(run: BatchRunResult, expected_path: Path) -> dict[str, list[str]]:
    """Compare generated plan fields with worked output, ignoring JSON ordering."""
    with expected_path.open(encoding="utf-8", newline="") as handle:
        expected = {row["case_id"]: row for row in csv.DictReader(handle)}
    actual = {
        result.case_id: plan_to_row(result.plan)
        for result in run.case_results
        if result.plan is not None
    }
    fields = (
        "allocations_json",
        "decision_metrics_json",
        "creative_recommendations_json",
        "comparisons_json",
        "evidence_refs_json",
    )
    differences: dict[str, list[str]] = {}
    for case_id in sorted(set(expected) | set(actual)):
        if case_id not in actual:
            differences[case_id] = ["missing_generated_case"]
            continue
        if case_id not in expected:
            differences[case_id] = ["unexpected_generated_case"]
            continue
        issues = []
        for field_name in fields:
            if not json_equivalent(actual[case_id][field_name], expected[case_id].get(field_name, ""), True):
                issues.append(f"{field_name}_mismatch")
        try:
            if Decimal(str(actual[case_id]["unallocated_budget_usd"])) != Decimal(
                str(expected[case_id]["unallocated_budget_usd"])
            ):
                issues.append("unallocated_budget_mismatch")
        except (InvalidOperation, KeyError):
            issues.append("unallocated_budget_invalid")
        if issues:
            differences[case_id] = issues
    return differences


def evaluate_case(request: ValidatedRequest, result: CaseResult) -> CaseVerdict:
    issues: list[ValidationIssue] = []
    if result.case_id != request.case_id:
        issues.append(
            ValidationIssue(
                code="case_id_mismatch",
                case_id=request.case_id,
                message="Result case_id does not match the request.",
            )
        )
    if result.status != "success":
        issues.append(
            ValidationIssue(
                code="case_execution_failed",
                case_id=request.case_id,
                message=f"Case execution status was {result.status!r}.",
            )
        )
    if result.validation is None:
        issues.append(
            ValidationIssue(
                code="missing_validation",
                case_id=request.case_id,
                message="Case result has no validation result.",
            )
        )
    elif result.validation.status == "invalid":
        issues.extend(result.validation.issues)

    return CaseVerdict(
        case_id=request.case_id,
        status="pass" if not issues else "fail",
        issues=issues,
    )


def _check_allocation_evidence(
    request: ValidatedRequest, plan: CasePlan, evidence: EvidenceService,
) -> list[ValidationIssue]:
    context = evidence.load_case_context(request)
    snapshots = evidence.normalize_evidence(context)
    rules = DecisionRules()
    options = rules.build_funding_options(context, snapshots)
    eligible = {
        (item.option.ad.ad_id, item.option.scope.scope_id): item
        for item in rules.filter_eligible_options(request, options)
    }
    issues = []
    expected_metrics = {
        (metric.ad_variant_id, metric.scope_id, metric.role): metric
        for option in options
        for metric in rules.calculate_metrics(request, option)
    }
    for metric in plan.decision_metrics:
        key = (metric.ad_variant_id, metric.scope_id, metric.role)
        expected = expected_metrics.get(key)
        if expected is None or any(
            getattr(metric, attr) != getattr(expected, attr)
            for attr in ("name", "value", "unit", "status", "limit", "operator", "meets_limit")
        ):
            issues.append(ValidationIssue(
                code="unsupported_decision_metric", case_id=request.case_id,
                message=f"Reported metric {key!r} differs from the available evidence.",
            ))
    total = Decimal(0)
    spent_by_scope: dict[str, Decimal] = {}
    caps = {scope.scope_id: scope.max_spend_usd for scope in context.scopes}
    for allocation in plan.allocations:
        key = (allocation.ad_variant_id, allocation.scope_id)
        amount = allocation.allocation_usd
        total += amount
        spent_by_scope[key[1]] = spent_by_scope.get(key[1], Decimal(0)) + amount
        support = eligible.get(key)
        if support is None or not 0 < amount <= support.available_spend_usd:
            issues.append(ValidationIssue(
                code="unsupported_allocation", case_id=request.case_id,
                message=f"Allocation {key!r} is unsupported by the metrics, eligibility, or spend cap.",
            ))
    for scope_id, amount in spent_by_scope.items():
        cap = caps.get(scope_id)
        if cap is not None and amount > cap:
            issues.append(ValidationIssue(
                code="scope_cap_exceeded", case_id=request.case_id,
                message=f"Combined allocations exceed the cap for {scope_id}.",
            ))
    if total > request.budget_usd or total + plan.unallocated_budget_usd != request.budget_usd:
        issues.append(ValidationIssue(
            code="budget_not_reconciled", case_id=request.case_id,
            message="Allocations do not reconcile with the request budget.",
        ))
    return issues


def evaluate_batch(
    requests: list[ValidatedRequest],
    run: BatchRunResult,
    evidence: EvidenceService | None = None,
) -> list[CaseVerdict]:
    results_by_case: dict[str, CaseResult] = {}
    duplicate_ids: set[str] = set()
    for result in run.case_results:
        if result.case_id in results_by_case:
            duplicate_ids.add(result.case_id)
        results_by_case[result.case_id] = result

    verdicts: list[CaseVerdict] = []
    for request in requests:
        result = results_by_case.get(request.case_id)
        if result is None:
            verdicts.append(
                CaseVerdict(
                    case_id=request.case_id,
                    status="fail",
                    issues=[
                        ValidationIssue(
                            code="missing_case_result",
                            case_id=request.case_id,
                            message="No result was produced for the request.",
                        )
                    ],
                )
            )
            continue
        verdict = evaluate_case(request, result)
        if evidence is not None and result.plan is not None:
            issues = _check_allocation_evidence(request, result.plan, evidence)
            if issues:
                verdict = CaseVerdict(request.case_id, "fail", [*verdict.issues, *issues])
            analyzed = [item for item in result.plan.comparisons if item.status == "analyzed"]
            if analyzed:
                arms_by_id: dict[str, set[str]] = {}
                for arm in evidence.load_case_context(request).comparisons:
                    arms_by_id.setdefault(arm.comparison_id, set()).add(arm.arm_id)
                for item in analyzed:
                    if set(item.arms) != arms_by_id.get(item.comparison_id):
                        verdict = CaseVerdict(request.case_id, "fail", [
                            *verdict.issues,
                            ValidationIssue(
                                code="unsupported_comparison_arms",
                                case_id=request.case_id,
                                message=f"Comparison {item.comparison_id!r} does not cite all available arms.",
                            ),
                        ])
        if request.case_id in duplicate_ids:
            verdict.issues.append(
                ValidationIssue(
                    code="duplicate_case_result",
                    case_id=request.case_id,
                    message="More than one result was produced for the case.",
                )
            )
            verdict = CaseVerdict(verdict.case_id, "fail", verdict.issues)
        verdicts.append(verdict)
    return verdicts

