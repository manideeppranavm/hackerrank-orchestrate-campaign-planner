"""Run deterministic evaluation for a planner batch."""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from app.agents.case_analysis_agent import CaseAnalysisAgent
from app.batch_service import BatchRunService
from app.data_sources import CsvDataSource, DatasetPaths
from app.config import load_environment
from app.models import ValidationIssue
from app.request_service import RequestService
from app.tracer import AsyncTracer
from app.usage import write_usage_report
from evaluation.semantic_checks import ClaimEvaluator
from evaluation.deterministic_checks import CaseVerdict, compare_expected_output, evaluate_batch


def write_evaluation_report(path: Path, verdicts) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# Evaluation", ""]
    for verdict in verdicts:
        lines.append(f"## {verdict.case_id}: {verdict.status}")
        if verdict.issues:
            for issue in verdict.issues:
                lines.append(f"- `{issue.code}`: {issue.message}")
        else:
            lines.append("- No deterministic validation issues.")
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate campaign-planning results.")
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--input", type=Path, default=None)
    parser.add_argument("--report", type=Path, default=None)
    parser.add_argument("--trace", type=Path, default=None)
    parser.add_argument("--usage-report", type=Path, default=None)
    parser.add_argument("--expected-output", type=Path, default=None)
    parser.add_argument("--no-agent", action="store_true")
    args = parser.parse_args(argv)

    paths = DatasetPaths.from_repo_root(args.repo_root)
    load_environment(paths.repo_root)
    paths.validate()
    input_path = args.input or paths.requests_csv
    report_path = args.report or Path(__file__).resolve().parent / "evaluation.md"
    usage_report_path = args.usage_report or Path(__file__).resolve().parent / "usage_report.md"
    batch = CsvDataSource.load_request_batch(input_path)
    request_validation = RequestService().validate(batch)
    if request_validation.status == "invalid":
        print(f"Invalid input: {len(request_validation.issues)} issues")
        return 1
    planner = None if args.no_agent else CaseAnalysisAgent()
    if planner is not None and not os.getenv("GOOGLE_API_KEY"):
        print("Evaluation failed: the default agent requires GOOGLE_API_KEY; use --no-agent to disable it")
        return 1
    tracer = AsyncTracer(args.trace) if args.trace is not None else None
    try:
        service = BatchRunService(paths, planner=planner, tracer=tracer)
        run = service.run(batch)
    finally:
        if tracer is not None:
            tracer.close()
    verdicts = evaluate_batch(request_validation.requests, run, service.case_service.evidence)
    reviewer = ClaimEvaluator() if planner is not None else None
    if reviewer is not None:
        verdicts = reviewer.review_batch(
            request_validation.requests, run, service.case_service, verdicts
        )
    if args.expected_output is not None:
        differences = compare_expected_output(run, args.expected_output)
        verdicts = [
            CaseVerdict(
                case_id=verdict.case_id,
                status="fail" if verdict.case_id in differences else verdict.status,
                issues=verdict.issues
                + ([
                    ValidationIssue(
                        code="worked_output_mismatch",
                        case_id=verdict.case_id,
                        message=", ".join(differences[verdict.case_id]),
                    )
                ] if verdict.case_id in differences else []),
            )
            for verdict in verdicts
        ]
    write_evaluation_report(report_path, verdicts)
    write_usage_report(
        usage_report_path,
        [planner.usage_summary(), reviewer.usage_summary()] if planner is not None else [],
        len(run.case_results),
    )
    failures = sum(verdict.status == "fail" for verdict in verdicts)
    print(f"Evaluated {len(verdicts)} cases; failures={failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
