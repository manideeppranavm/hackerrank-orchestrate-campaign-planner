"""Complete a scored run from its validated CSV checkpoint."""

import argparse
import csv
import json
import re
from dataclasses import replace
from pathlib import Path

from app.agents.case_analysis_agent import CaseAnalysisAgent
from app.batch_service import BatchRunService
from app.config import load_environment
from app.data_sources import CsvDataSource, DatasetPaths
from app.output import OUTPUT_HEADERS, plan_to_row, write_output_rows
from app.tracer import AsyncTracer
from app.usage import write_usage_report
from evaluation.deterministic_checks import evaluate_batch
from evaluation.main import write_evaluation_report
from evaluation.semantic_checks import ClaimEvaluator


def read_checkpoint(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != OUTPUT_HEADERS:
            raise ValueError("Checkpoint CSV header differs from the output contract.")
        rows = {}
        for row in reader:
            case_id = row["case_id"]
            if not case_id or case_id in rows or None in row or None in row.values():
                raise ValueError(f"Invalid or duplicate checkpoint row: {case_id}")
            for field in OUTPUT_HEADERS:
                if field.endswith("_json"):
                    value = json.loads(row[field])
                    if not isinstance(value, list) or not all(isinstance(item, dict) for item in value):
                        raise ValueError(f"Invalid {field} in {case_id}")
            rows[case_id] = row
        return rows


def read_verdicts(path):
    text = path.read_text(encoding="utf-8")
    entries = re.findall(r"^## (case_\d+): (?:pass|fail)\n.*?(?=^## |\Z)", text, re.M | re.S)
    blocks = re.split(r"(?=^## case_\d+: )", text, flags=re.M)[1:]
    if len(entries) != len(set(entries)) or len(entries) != len(blocks):
        raise ValueError(f"Invalid verdicts in {path}")
    return dict(zip(entries, (block.rstrip() for block in blocks), strict=True))


def read_usage(path):
    pattern = (r"^- (\S+) / (\S+): (\d+) calls, (\d+) input tokens, "
               r"(\d+) output tokens, (\d+) total tokens$")
    text = path.read_text(encoding="utf-8")
    summaries = [
        dict(provider=provider, model=model, model_calls=int(calls), input_tokens=int(inputs),
             output_tokens=int(outputs), total_tokens=int(total))
        for provider, model, calls, inputs, outputs, total in re.findall(pattern, text, re.M)
    ]
    if not summaries or sum(row["model_calls"] for row in summaries) != int(
        re.search(r"^- Model calls: (\d+)$", text, re.M)[1]
    ):
        raise ValueError(f"Invalid prior usage in {path}")
    return summaries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--recovery-dir", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    load_environment(root)
    paths = DatasetPaths.from_repo_root(root)
    paths.validate()
    batch = CsvDataSource.load_request_batch(paths.requests_csv)
    ordered_ids = [row.values["case_id"] for row in batch.rows]
    checkpoint = read_checkpoint(args.checkpoint)
    report = root / "code/evaluation/evaluation.md"
    usage = root / "code/evaluation/usage_report.md"
    prior_verdicts = read_verdicts(report)
    prior_usage = read_usage(usage)
    if (root / "output.csv").exists():
        raise ValueError("The final output already exists.")
    if (len(ordered_ids) != len(set(ordered_ids))
            or not checkpoint or not checkpoint.keys() < set(ordered_ids)
            or set(prior_verdicts) != set(ordered_ids)):
        raise ValueError("Checkpoint, scored requests and evaluator report do not agree.")
    pending = replace(batch, rows=[row for row in batch.rows if row.values["case_id"] not in checkpoint])
    print(f"Reusing {len(checkpoint)} validated plans. Sending {len(pending.rows)} requests to Gemini.", flush=True)
    recovery = args.recovery_dir
    recovery.mkdir(parents=True, exist_ok=False)
    (recovery / "prior_evaluation.md").write_bytes(report.read_bytes())
    (recovery / "prior_usage.md").write_bytes(usage.read_bytes())
    planner = CaseAnalysisAgent()
    reviewer = ClaimEvaluator()
    with AsyncTracer(root / "code/evaluation/scored_run.jsonl") as tracer:
        service = BatchRunService(paths, planner=planner, tracer=tracer)
        run = service.run(pending)
    new_rows = {case.case_id: plan_to_row(case.plan) for case in run.case_results
                if case.status == "success" and case.plan is not None}
    write_output_rows(recovery / "successful_plans.csv", new_rows.values())
    requests = service.requests.validate(pending).requests
    verdicts = evaluate_batch(requests, run, service.case_service.evidence)
    verdicts = reviewer.review_batch(requests, run, service.case_service, verdicts)
    recovered_report = recovery / "evaluation.md"
    write_evaluation_report(recovered_report, verdicts)
    new_usage = [planner.usage_summary(), reviewer.usage_summary()]
    write_usage_report(recovery / "usage.md", new_usage, len(requests))
    combined = checkpoint | new_rows
    if set(combined) != set(ordered_ids) or run.status != "success":
        print(f"Recovered {len(new_rows)} of {len(pending.rows)} cases. Final CSV was not written.")
        return 1
    new_verdicts = read_verdicts(recovered_report)
    if set(new_verdicts) != {request.case_id for request in requests}:
        raise ValueError("Recovery verdict coverage does not match the recovered requests.")
    full_verdicts = prior_verdicts | new_verdicts
    write_usage_report(usage, [*prior_usage, *new_usage], len(ordered_ids))
    report.write_text("# Evaluation\n\n" + "\n\n".join(full_verdicts[case] for case in ordered_ids) + "\n",
                      encoding="utf-8")
    write_output_rows(root / "output.csv", (combined[case] for case in ordered_ids))
    print(f"Wrote {len(combined)} scored plans and evaluator verdicts.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
