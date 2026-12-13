# Campaign review agent

This repository contains the agent, data-access layer, output writer, and
evaluator for the HackerRank Orchestrate campaign-allocation task.

## Setup as a Git repository

Clone the repository and place the separately supplied challenge `dataset/`
directory at the repository root. The application expects this layout:

```text
campaign-review-agent/
├── main.py
├── requirements.txt
├── app/
├── evaluation/
└── dataset/              # supplied challenge files
```

From the repository root, install the pinned dependencies into the Python
environment used for the run. A virtual environment is optional and is not
required by the repository.

```powershell
git clone <repository-url> campaign-review-agent
cd campaign-review-agent
python -m pip install -r requirements.txt
```

Use Python 3.14. Set `GOOGLE_API_KEY` before an agent run. `GEMINI_MODEL` is
optional and defaults to `gemini-2.5-flash`; override it when the selected
model is unavailable for the account. The entry points also read a repository
root `.env` file containing simple `KEY=value` lines, while process variables
take precedence.

```powershell
$env:GOOGLE_API_KEY = "<your-key>"
$env:GEMINI_MODEL = "<available-gemini-model>"  # optional
```

## Run the agent

Run from the repository root. The explicit `--repo-root .` keeps paths correct
when this code folder is uploaded and used as the root of a Git repository.

```powershell
python main.py --repo-root . --evaluate `
  --trace evaluation/scored_run.jsonl `
  --usage-report evaluation/usage_report.md `
  --evaluation-report evaluation/evaluation.md
```

This reads `dataset/marketing_requests.csv`, runs cases sequentially, and
writes `output.csv` at the repository root. `--evaluate` performs deterministic
checks and, in Gemini mode, semantic claim review for the exact batch that
produced the output. A failed case prevents a complete batch from being
published; check the process exit status before using `output.csv`.

For a deterministic offline smoke run, disable the model and use the sample
requests:

```powershell
python main.py --repo-root . --no-agent `
  --input dataset/sample_marketing_requests.csv `
  --output output.sample.csv
```

## Approach overview

The implementation follows an evidence-first, per-case planning pipeline:

1. Load and validate each request, campaign brief, scope, ad, delivery,
   outcome, secondary-metric, limit, and A/B-test record.
2. Apply the request's `as_of` cutoff before calculating performance, so later
   deliveries or reports cannot influence the decision.
3. Filter candidate ads and placements by the eligible market, audience,
   channel, timing, spend limits, and remaining budget. Rank viable options
   against the client's primary metric while checking the secondary metric
   limit.
4. Use completed A/B comparisons when their arms and evidence are available.
   When the evidence is insufficient, preserve that uncertainty and emit a
   bounded test recommendation rather than presenting it as a completed result.
5. Ask the case-analysis agent to produce creative recommendations,
   comparison findings or test proposals, evidence references, metrics, and a
   rationale. Validate the resulting JSON structure and allocation
   reconciliation before accepting the case.
6. Serialize one allocation record per scored case to the required
   `output.csv` schema. The evaluator then recomputes deterministic constraints
   and reviews evidence-backed creative and comparison claims.

The planner is sequential and deterministic apart from Gemini responses.
Record the trace and usage report for reproducibility and auditing.

## Run status

Status snapshot: 2026-12-13 06:59:03 CST. The scored run completed after the
available execution time was initially underestimated. `output.csv` now
contains 500 data rows plus its header and all 500 unique scored case IDs.
The combined evaluator report contains 500 verdicts: 317 passes and 183
failures. The updated usage report records an estimated total cost of
USD 5.497023. Review the evaluator failures before treating the run as a
fully passing submission.

## Run the evaluator separately

From the repository root:

```powershell
python evaluation/main.py --trace evaluation/evaluation_trace.jsonl
```

The standalone evaluator runs a fresh batch and writes
`evaluation/evaluation.md` and `evaluation/usage_report.md`. Use
`main.py --evaluate` when the report must correspond exactly to the run that
generated `output.csv`.

For offline sample regression, first generate a sample output, then compare it
with the supplied worked output:

```powershell
python main.py --repo-root . --no-agent `
  --input dataset/sample_marketing_requests.csv `
  --output output.sample.csv

python evaluation/sample_regression.py `
  output.sample.csv `
  dataset/sample_output.csv `
  evaluation/sample_comparison.md
```

The scored dataset has no answer file; scored evaluation uses the deterministic
and semantic checks, not sample-answer comparison.

## Reproducibility and secrets

Keep API keys and local `.env` files out of Git. Generated traces, reports,
`output.csv`, caches, and other run artifacts can be regenerated and should be
ignored unless they are explicitly required for the submission. Set
`GEMINI_INPUT_COST_PER_1M` and `GEMINI_OUTPUT_COST_PER_1M` when a usage-cost
estimate is needed.
