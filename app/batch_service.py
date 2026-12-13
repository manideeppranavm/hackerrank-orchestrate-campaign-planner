"""Sequential batch execution for validated marketing requests."""

from __future__ import annotations

from pathlib import Path
from time import sleep
from uuid import uuid4

from .case_service import CaseAnalysisService
from .agents.case_analysis_agent import CaseAnalysisAgent
from .data_sources import CsvDataSource, DatasetPaths
from .models import BatchRunResult, RequestBatch, TraceEvent
from .output import write_output
from .request_service import RequestService
from .tracer import AsyncTracer


class BatchRunService:
    """Run cases in input order and publish only a complete valid output."""

    def __init__(
        self,
        paths: DatasetPaths,
        requests: RequestService | None = None,
        case_service: CaseAnalysisService | None = None,
        planner: CaseAnalysisAgent | None = None,
        tracer: AsyncTracer | None = None,
    ):
        self.paths = paths
        self.requests = requests or RequestService()
        self.tracer = tracer
        self.case_service = case_service or CaseAnalysisService(
            paths, planner=planner, tracer=tracer
        )

    def run(
        self,
        request_batch: RequestBatch,
        output_path: Path | None = None,
    ) -> BatchRunResult:
        run_id = str(uuid4())
        self._trace(run_id, None, 0, "batch_start", "started")
        validation = self.requests.validate(request_batch)
        if validation.status == "invalid":
            self._trace(run_id, None, 1, "input_validation", "invalid")
            return BatchRunResult(
                run_id=run_id,
                status="invalid_input",
                error_count=len(validation.issues),
            )

        self._trace(run_id, None, 1, "input_validation", "valid")
        results = []
        backoff = False
        for index, request in enumerate(validation.requests):
            if backoff:
                sleep(80)
            result = self.case_service.process(request, input_index=index, parent_run_id=run_id)
            results.append(result)
            backoff = result.error_code == "GoogleRateLimitError"
        if self.case_service.planner is not None:
            # One retry pass per failed case; the Gemini SDK itself has retries disabled.
            for index, previous in enumerate(results):
                if previous.status == "success":
                    continue
                if backoff:
                    sleep(80)
                result = self.case_service.process(
                    validation.requests[index], input_index=index, parent_run_id=run_id,
                    previous_attempt=previous,
                )
                results[index] = result
                backoff = result.error_code == "GoogleRateLimitError"
        failures = [result for result in results if result.status != "success"]
        if failures:
            self._trace(run_id, None, 2, "batch_complete", "failed")
            return BatchRunResult(
                run_id=run_id,
                status="failed",
                case_results=results,
                error_count=len(failures),
            )

        if output_path is not None:
            write_output(output_path, [result.plan for result in results if result.plan is not None])
        self._trace(run_id, None, 2, "batch_complete", "success")
        return BatchRunResult(
            run_id=run_id,
            status="success",
            case_results=results,
            output_path=str(output_path) if output_path is not None else None,
        )

    def run_file(
        self,
        request_path: Path,
        output_path: Path | None = None,
    ) -> BatchRunResult:
        return self.run(CsvDataSource.load_request_batch(request_path), output_path)

    def _trace(
        self,
        run_id: str,
        case_id: str | None,
        sequence: int,
        action: str,
        status: str,
    ) -> None:
        if self.tracer is None:
            return
        self.tracer.emit(
            TraceEvent(
                run_id=run_id,
                parent_run_id=None,
                case_id=case_id,
                sequence=sequence,
                level="BATCH",
                component="BatchRunService",
                action=action,
                status=status,
            )
        )

