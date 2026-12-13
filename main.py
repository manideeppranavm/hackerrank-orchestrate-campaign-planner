"""Command-line entry point for the campaign-planning application."""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from app.agents.case_analysis_agent import CaseAnalysisAgent
from app.batch_service import BatchRunService
from app.data_sources import DatasetPaths
from app.config import load_environment
from app.output import write_output
from app.tracer import AsyncTracer
from app.usage import write_usage_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate campaign allocation plans.")
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Repository root containing dataset/.",
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=None,
        help="Request CSV path; defaults to dataset/marketing_requests.csv.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output CSV path; defaults to repository-root output.csv.",
    )
    parser.add_argument(
        "--no-agent",
        action="store_true",
        help="Disable the default Gemini Case Analysis Agent.",
    )
    parser.add_argument(
        "--trace",
        type=Path,
        default=None,
        help="Optional JSONL trace path for the run.",
    )
    parser.add_argument(
        "--usage-report",
        type=Path,
        default=None,
        help="Markdown usage report; defaults to evaluation/usage_report.md.",
    )
    parser.add_argument("--evaluate", action="store_true",
                        help="Run deterministic and semantic evaluation for this batch.")
    parser.add_argument("--evaluation-report", type=Path,
                        help="Evaluation report path; defaults to code/evaluation/evaluation.md.")
    parser.add_argument("--successful-plans", type=Path,
                        help="Save validated Gemini plans separately, even when the batch fails.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    paths = DatasetPaths.from_repo_root(args.repo_root)
    load_environment(paths.repo_root)
    paths.validate()
    input_path = args.input or paths.requests_csv
    output_path = args.output or paths.repo_root / "output.csv"
    usage_report_path = args.usage_report or paths.repo_root / "evaluation" / "usage_report.md"
    evaluation_report_path = args.evaluation_report or paths.repo_root / "code" / "evaluation" / "evaluation.md"
    if args.successful_plans is not None:
        if args.no_agent:
            print("Run failed: --successful-plans requires Gemini mode")
            return 1
        reserved = [input_path, output_path, usage_report_path, args.trace,
                    evaluation_report_path]
        if any(path is not None and path.resolve() == args.successful_plans.resolve()
               for path in reserved):
            print("Run failed: --successful-plans must use a separate path")
            return 1
    planner = None if args.no_agent else CaseAnalysisAgent()
    if planner is not None and not os.getenv("GOOGLE_API_KEY"):
        print("Run failed: the default agent requires GOOGLE_API_KEY; use --no-agent to disable it")
        return 1
    tracer = AsyncTracer(args.trace) if args.trace is not None else None
    try:
        service = BatchRunService(paths, planner=planner, tracer=tracer)
        from app.data_sources import CsvDataSource
        batch = CsvDataSource.load_request_batch(input_path)
        result = service.run(batch, output_path)
        if args.successful_plans is not None:
            write_output(args.successful_plans, [
                case.plan for case in result.case_results
                if case.status == "success" and case.plan is not None
            ])
        for case in result.case_results:
            if case.validation is not None and case.validation.status == "invalid":
                for issue in case.validation.issues:
                    print(f"{case.case_id} {issue.severity} [{issue.code}]: {issue.message}")
        reviewer = None
        verdicts = []
        if args.evaluate:
            from evaluation.deterministic_checks import evaluate_batch
            from evaluation.semantic_checks import ClaimEvaluator
            from evaluation.main import write_evaluation_report
            requests = service.requests.validate(batch).requests
            verdicts = evaluate_batch(requests, result, service.case_service.evidence)
            if planner is not None:
                reviewer = ClaimEvaluator()
                verdicts = reviewer.review_batch(
                    requests, result, service.case_service, verdicts
                )
            write_evaluation_report(evaluation_report_path, verdicts)
    finally:
        if tracer is not None:
            tracer.close()
    write_usage_report(
        usage_report_path,
        ([planner.usage_summary()] if planner is not None else [])
        + ([reviewer.usage_summary()] if reviewer is not None else []),
        len(result.case_results),
    )
    if result.status != "success":
        print(f"Batch failed: {result.status} ({result.error_count} case errors)")
        return 1
    failed_verdicts = sum(verdict.status == "fail" for verdict in verdicts)
    if failed_verdicts:
        print(
            f"Evaluation failed: {failed_verdicts} case verdicts; "
            f"the batch still generated {len(result.case_results)} plans at {output_path}"
        )
        return 1
    print(f"Generated {len(result.case_results)} case plans at {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
