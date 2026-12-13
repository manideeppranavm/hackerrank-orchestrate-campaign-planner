"""Asynchronous structured tracing for planner and evaluator runs."""

from __future__ import annotations

import json
import queue
import threading
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from .models import TraceEvent


class AsyncTracer:
    """Write trace events off the main execution path."""

    _STOP = object()

    def __init__(self, path: Path, max_queue_size: int = 0):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._events: queue.Queue[object] = queue.Queue(maxsize=max_queue_size)
        self._write_lock = threading.Lock()
        self._thread = threading.Thread(target=self._writer, daemon=True)
        self._closed = False
        self._error: Exception | None = None
        self._thread.start()

    def emit(self, event: TraceEvent) -> None:
        if self._closed:
            raise RuntimeError("Cannot emit to a closed tracer.")
        self._events.put(event)

    def flush(self) -> None:
        self._events.join()
        if self._error is not None:
            raise RuntimeError("Trace writing failed.") from self._error

    def close(self) -> None:
        if self._closed:
            return
        self._events.join()
        self._events.put(self._STOP)
        self._thread.join()
        self._closed = True
        if self._error is not None:
            raise RuntimeError("Trace writing failed.") from self._error

    def __enter__(self) -> "AsyncTracer":
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.close()

    def _writer(self) -> None:
        while True:
            item = self._events.get()
            try:
                if item is self._STOP:
                    return
                self._write_event(item)  # type: ignore[arg-type]
            except Exception as exc:
                self._error = exc
            finally:
                self._events.task_done()

    def _write_event(self, event: TraceEvent) -> None:
        payload = asdict(event)
        payload["created_at"] = self._datetime_value(payload["created_at"])
        line = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        with self._write_lock:
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(line + "\n")

    @staticmethod
    def _datetime_value(value: object) -> str:
        if isinstance(value, datetime):
            return value.isoformat()
        return str(value)

