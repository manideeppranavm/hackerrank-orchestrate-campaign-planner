"""Deterministic validation and normalization for marketing requests."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Optional

from .models import RequestBatch, ValidatedRequest, ValidationIssue


EXPECTED_HEADERS = (
    "case_id",
    "campaign_id",
    "question",
    "as_of",
    "decision_deadline",
    "budget_usd",
    "objective",
    "success_event",
    "outcome_value_usd",
    "incentive_cost_usd",
    "secondary_metric",
    "secondary_operator",
    "secondary_limit_pct",
)

SUPPORTED_OBJECTIVES = {"cost_per_outcome", "max_confirmed_outcomes", "net_value"}
SUPPORTED_OPERATORS = {"<=", ">="}


@dataclass(frozen=True)
class RequestValidationOutcome:
    status: str
    requests: list[ValidatedRequest] = field(default_factory=list)
    issues: list[ValidationIssue] = field(default_factory=list)


class RequestService:
    """Validate a complete request file before any model or data analysis."""

    def validate(self, batch: RequestBatch) -> RequestValidationOutcome:
        issues = self._validate_headers(batch.headers)
        if issues:
            return RequestValidationOutcome(status="invalid", issues=issues)

        requests: list[ValidatedRequest] = []
        seen_case_ids: set[str] = set()
        row_was_normalized = list(batch.headers) != list(EXPECTED_HEADERS)

        for raw_row in batch.rows:
            request, row_issues, normalized = self._parse_row(raw_row.values, raw_row.row_number)
            row_was_normalized = row_was_normalized or normalized
            if request is not None:
                if request.case_id in seen_case_ids:
                    row_issues.append(
                        ValidationIssue(
                            code="duplicate_case_id",
                            field="case_id",
                            case_id=request.case_id,
                            message=f"case_id {request.case_id!r} appears more than once.",
                        )
                    )
                else:
                    seen_case_ids.add(request.case_id)
                    requests.append(request)
            issues.extend(row_issues)

        if issues:
            return RequestValidationOutcome(status="invalid", issues=issues)

        status = "canonicalized" if row_was_normalized else "valid"
        return RequestValidationOutcome(status=status, requests=requests)

    @staticmethod
    def _validate_headers(headers: list[str]) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []
        duplicates = sorted({header for header in headers if headers.count(header) > 1})
        for header in duplicates:
            issues.append(
                ValidationIssue(
                    code="duplicate_column",
                    field=header,
                    message=f"Column {header!r} appears more than once.",
                )
            )

        actual = set(headers)
        expected = set(EXPECTED_HEADERS)
        for field_name in sorted(expected - actual):
            issues.append(
                ValidationIssue(
                    code="missing_required_column",
                    field=field_name,
                    message=f"Required column {field_name!r} is missing.",
                )
            )
        for field_name in sorted(actual - expected):
            issues.append(
                ValidationIssue(
                    code="unexpected_column",
                    field=field_name,
                    message=f"Unexpected column {field_name!r} was supplied.",
                )
            )
        return issues

    def _parse_row(
        self,
        values: dict[str, Optional[str]],
        row_number: int,
    ) -> tuple[Optional[ValidatedRequest], list[ValidationIssue], bool]:
        issues: list[ValidationIssue] = []
        normalized_values: dict[str, Optional[str]] = {}
        was_normalized = False

        for field_name in EXPECTED_HEADERS:
            raw_value = values.get(field_name)
            if raw_value is None:
                normalized_values[field_name] = None
                continue
            value = raw_value.strip()
            normalized_values[field_name] = value
            was_normalized = was_normalized or value != raw_value

        def required_text(field_name: str) -> Optional[str]:
            value = normalized_values[field_name]
            if not value:
                issues.append(
                    ValidationIssue(
                        code="missing_value",
                        field=field_name,
                        message=f"Row {row_number} requires a non-empty {field_name!r}.",
                    )
                )
                return None
            return value

        def parse_date(field_name: str) -> Optional[date]:
            value = required_text(field_name)
            if value is None:
                return None
            try:
                return date.fromisoformat(value)
            except ValueError:
                issues.append(
                    ValidationIssue(
                        code="invalid_date",
                        field=field_name,
                        message=f"Row {row_number} must use YYYY-MM-DD for {field_name!r}.",
                    )
                )
                return None

        def parse_decimal(field_name: str, required: bool = True) -> Optional[Decimal]:
            value = normalized_values[field_name]
            if not value:
                if required:
                    issues.append(
                        ValidationIssue(
                            code="missing_value",
                            field=field_name,
                            message=f"Row {row_number} requires {field_name!r}.",
                        )
                    )
                return None
            try:
                return Decimal(value)
            except InvalidOperation:
                issues.append(
                    ValidationIssue(
                        code="invalid_decimal",
                        field=field_name,
                        message=f"Row {row_number} has an invalid decimal in {field_name!r}.",
                    )
                )
                return None

        case_id = required_text("case_id")
        campaign_id = required_text("campaign_id")
        question = required_text("question")
        as_of = parse_date("as_of")
        decision_deadline = parse_date("decision_deadline")
        budget_usd = parse_decimal("budget_usd")
        objective = required_text("objective")
        success_event = required_text("success_event")
        outcome_value_usd = parse_decimal("outcome_value_usd", required=False)
        incentive_cost_usd = parse_decimal("incentive_cost_usd", required=False)
        secondary_metric = required_text("secondary_metric")
        secondary_operator = required_text("secondary_operator")
        secondary_limit_pct = parse_decimal("secondary_limit_pct")

        if objective and objective not in SUPPORTED_OBJECTIVES:
            issues.append(
                ValidationIssue(
                    code="unsupported_objective",
                    field="objective",
                    message=f"Unsupported objective {objective!r}.",
                )
            )
        if secondary_operator and secondary_operator not in SUPPORTED_OPERATORS:
            issues.append(
                ValidationIssue(
                    code="unsupported_operator",
                    field="secondary_operator",
                    message=f"Unsupported operator {secondary_operator!r}.",
                )
            )

        for field_name, value in (
            ("budget_usd", budget_usd),
            ("outcome_value_usd", outcome_value_usd),
            ("incentive_cost_usd", incentive_cost_usd),
            ("secondary_limit_pct", secondary_limit_pct),
        ):
            if value is not None and value < 0:
                issues.append(
                    ValidationIssue(
                        code="negative_value",
                        field=field_name,
                        message=f"Row {row_number} cannot use a negative {field_name!r}.",
                    )
                )

        if as_of and decision_deadline and as_of > decision_deadline:
            issues.append(
                ValidationIssue(
                    code="invalid_date_order",
                    field="decision_deadline",
                    message="as_of cannot be later than decision_deadline.",
                )
            )

        if issues or None in (case_id, campaign_id, question, as_of, decision_deadline,
                              budget_usd, objective, success_event, secondary_metric,
                              secondary_operator, secondary_limit_pct):
            return None, issues, was_normalized

        return (
            ValidatedRequest(
                case_id=case_id,
                campaign_id=campaign_id,
                question=question,
                as_of=as_of,
                decision_deadline=decision_deadline,
                budget_usd=budget_usd,
                objective=objective,
                success_event=success_event,
                outcome_value_usd=outcome_value_usd,
                incentive_cost_usd=incentive_cost_usd,
                secondary_metric=secondary_metric,
                secondary_operator=secondary_operator,
                secondary_limit_pct=secondary_limit_pct,
            ),
            issues,
            was_normalized,
        )

