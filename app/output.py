"""Serialization helpers for validated case plans and output.csv."""

from __future__ import annotations

import csv
import json
from dataclasses import asdict, is_dataclass
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, Iterable

from .models import CasePlan, MetricResult


OUTPUT_HEADERS = (
    "case_id",
    "allocations_json",
    "unallocated_budget_usd",
    "decision_metrics_json",
    "creative_recommendations_json",
    "comparisons_json",
    "evidence_refs_json",
    "rationale",
)


def _json_value(value: Any) -> Any:
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else float(value)
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if is_dataclass(value):
        return _json_value(asdict(value))
    if isinstance(value, dict):
        return {key: _json_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_value(item) for item in value]
    return value


def _metric_payload(metric: MetricResult) -> dict[str, Any]:
    payload = {
        "name": metric.name,
        "value": metric.value,
        "unit": metric.unit,
        "status": metric.status,
    }
    if metric.numerator is not None:
        payload["numerator"] = metric.numerator
    if metric.denominator is not None:
        payload["denominator"] = metric.denominator
    if metric.operator is not None:
        payload["operator"] = metric.operator
    if metric.limit is not None:
        payload["limit"] = metric.limit
    if metric.role == "secondary":
        payload["meets_limit"] = metric.meets_limit
    return _json_value(payload)


def _decision_metrics_payload(metrics: Iterable[MetricResult]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str | None, str | None], dict[str, Any]] = {}
    for metric in metrics:
        key = (metric.ad_variant_id, metric.scope_id)
        item = grouped.setdefault(
            key,
            {
                "ad_variant_id": metric.ad_variant_id,
                "scope": {"scope_id": metric.scope_id},
            },
        )
        if metric.role == "secondary":
            item["secondary"] = _metric_payload(metric)
        else:
            item["primary"] = _metric_payload(metric)
    return [_json_value(item) for item in grouped.values()]


def plan_to_row(plan: CasePlan) -> dict[str, Any]:
    """Convert one CasePlan into the exact output.csv column structure."""

    return {
        "case_id": plan.case_id,
        "allocations_json": json.dumps(
            _json_value([
                {
                    "ad_variant_id": allocation.ad_variant_id,
                    "scope": {"scope_id": allocation.scope_id},
                    "allocation_usd": allocation.allocation_usd,
                }
                for allocation in plan.allocations
            ]),
            ensure_ascii=False,
            separators=(",", ":"),
        ),
        "unallocated_budget_usd": _json_value(plan.unallocated_budget_usd),
        "decision_metrics_json": json.dumps(
            _decision_metrics_payload(plan.decision_metrics),
            ensure_ascii=False,
            separators=(",", ":"),
        ),
        "creative_recommendations_json": json.dumps(
            _json_value(plan.creative_recommendations),
            ensure_ascii=False,
            separators=(",", ":"),
        ),
        "comparisons_json": json.dumps(
            [
                {key: value for key, value in _json_value(comparison).items()
                 if value is not None or key != "fits_deadline"}
                for comparison in plan.comparisons
            ],
            ensure_ascii=False,
            separators=(",", ":"),
        ),
        "evidence_refs_json": json.dumps(
            _json_value(plan.evidence_refs),
            ensure_ascii=False,
            separators=(",", ":"),
        ),
        "rationale": plan.rationale,
    }


def write_output(path: Path, plans: Iterable[CasePlan]) -> None:
    """Write a complete ordered output file in one operation."""
    write_output_rows(path, map(plan_to_row, plans))


def write_output_rows(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    """Write new plans or previously validated rows using the same CSV contract."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    with temporary_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_HEADERS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    temporary_path.replace(path)

