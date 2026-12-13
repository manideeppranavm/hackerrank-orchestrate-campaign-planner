"""Compare a generated CSV with a worked sample without scoring prose verbatim."""

import argparse
import csv
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = {}
        for row in reader:
            case_id = row["case_id"]
            if case_id in rows:
                raise ValueError(f"Duplicate case ID {case_id} in {path}")
            rows[case_id] = row
        return reader.fieldnames, rows


def placements(items):
    return {(item["ad_variant_id"], item["scope"]["scope_id"]): item for item in items}


def compare_case(actual, expected):
    differences = set()
    for field in ("allocations_json", "decision_metrics_json", "evidence_refs_json",
                  "creative_recommendations_json", "comparisons_json"):
        left, right = (json.loads(row[field], parse_float=Decimal) for row in (actual, expected))
        if field == "allocations_json":
            if placements(left) != placements(right) or len(left) != len(right):
                differences.add("Allocation decision")
        elif field == "decision_metrics_json":
            left, right = placements(left), placements(right)
            if left.keys() != right.keys():
                differences.add("Metric placement coverage")
            for key in left.keys() & right.keys():
                for role in ("primary", "secondary"):
                    a, b = left[key].get(role, {}), right[key].get(role, {})
                    for name in ("name", "unit", "value", "status", "operator", "limit", "meets_limit"):
                        x, y = a.get(name), b.get(name)
                        if name == "value" and isinstance(x, (Decimal, int)) and isinstance(y, (Decimal, int)):
                            if abs(x - y) <= Decimal("0.005"):
                                continue
                        if x != y:
                            differences.add("Metric value or status")
                    if a.keys() != b.keys() or left[key].keys() != right[key].keys():
                        differences.add("Metric JSON fields")
        elif field == "evidence_refs_json":
            if {item["source_id"] for item in left} != {item["source_id"] for item in right}:
                differences.add("Evidence source coverage")
            if sorted((item["source_id"], item.get("detail") or "") for item in left) != sorted(
                (item["source_id"], item.get("detail") or "") for item in right
            ):
                differences.add("Evidence reference content")
        elif left != right:
            differences.add("Creative output" if field.startswith("creative") else "Comparison output")
    if Decimal(actual["unallocated_budget_usd"]) != Decimal(expected["unallocated_budget_usd"]):
        differences.add("Unallocated budget decision")
    if actual["rationale"] != expected["rationale"]:
        differences.add("Rationale text")
    return differences


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("actual", type=Path)
    parser.add_argument("expected", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    actual_header, actual = read_rows(args.actual)
    expected_header, expected = read_rows(args.expected)
    common = actual.keys() & expected.keys()
    results = {case: compare_case(actual[case], expected[case]) for case in sorted(common)}
    counts = Counter(label for labels in results.values() for label in labels)
    decision_labels = {"Allocation decision", "Unallocated budget decision"}
    failed = sum(bool(labels & decision_labels) for labels in results.values())
    missing = sorted(expected.keys() - actual.keys())
    extra = sorted(actual.keys() - expected.keys())
    lines = [
        "# Sample output comparison", "",
        f"Compared {len(common)} cases. Header match: {actual_header == expected_header}.",
        f"Missing IDs: {missing}. Extra IDs: {extra}.",
        f"Funding decision mismatches: **{failed}/{len(common)}**.", "",
        "Metric values are compared on shared placements with a tolerance of 0.005. "
        "Field coverage and reference content are reported separately. Prose and creative "
        "differences require review for semantic equivalence.", "",
        *[f"- {label}: {count}" for label, count in sorted(counts.items())], "",
        "## Differences by case", "",
        *[f"- {case}: {', '.join(sorted(labels)) or 'None'}" for case, labels in results.items()],
    ]
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(lines[4])
    return int(bool(failed or missing or extra or actual_header != expected_header))


if __name__ == "__main__":
    raise SystemExit(main())
