"""Read-only access to the supplied challenge data.

This module deliberately stops at loading records.  Metric, eligibility,
allocation, and recommendation logic belongs in higher-level services.
"""

from __future__ import annotations

import csv
import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Optional

from .models import CampaignBrief, RawRequest, RequestBatch


_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


@dataclass(frozen=True)
class DatasetPaths:
    """Canonical paths to the challenge inputs."""

    repo_root: Path

    def __post_init__(self) -> None:
        object.__setattr__(self, "repo_root", self.repo_root.expanduser().resolve())

    def validate(self) -> None:
        """Fail early when the configured repository does not contain a dataset."""

        if not self.dataset_dir.is_dir():
            raise FileNotFoundError(f"Dataset directory not found: {self.dataset_dir}")

    @classmethod
    def from_repo_root(cls, repo_root: str | Path) -> "DatasetPaths":
        return cls(Path(repo_root))

    @property
    def dataset_dir(self) -> Path:
        return self.repo_root / "dataset"

    @property
    def requests_csv(self) -> Path:
        return self.dataset_dir / "marketing_requests.csv"

    @property
    def sample_requests_csv(self) -> Path:
        return self.dataset_dir / "sample_marketing_requests.csv"

    @property
    def sample_output_csv(self) -> Path:
        return self.dataset_dir / "sample_output.csv"

    @property
    def briefs_dir(self) -> Path:
        return self.dataset_dir / "campaign_briefs"

    @property
    def media_dir(self) -> Path:
        return self.dataset_dir / "media"

    def sqlite_path(self, filename: str) -> Path:
        return self.dataset_dir / filename


class CsvDataSource:
    """Read CSV rows without applying request validation or business rules."""

    @staticmethod
    def load_request_batch(path: Path) -> RequestBatch:
        rows: list[RawRequest] = []
        source_path = path.expanduser().resolve()
        with source_path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            headers = reader.fieldnames or []
            for row_number, row in enumerate(reader, start=2):
                values = {header: row.get(header) for header in headers}
                rows.append(RawRequest(values=values, row_number=row_number))
        return RequestBatch(
            headers=headers,
            rows=rows,
            source_path=str(source_path),
        )


class BriefDataSource:
    """Resolve campaign IDs to the supplied Markdown brief files."""

    def __init__(self, briefs_dir: Path):
        self.briefs_dir = briefs_dir.expanduser().resolve()
        self._campaign_to_path: Optional[dict[str, Path]] = None

    def _build_index(self) -> dict[str, Path]:
        if self._campaign_to_path is not None:
            return self._campaign_to_path

        index: dict[str, Path] = {}
        for path in sorted(self.briefs_dir.glob("*.md")):
            text = path.read_text(encoding="utf-8")
            for line in text.splitlines():
                if "Campaign ID" not in line:
                    continue
                match = re.search(r"`([^`]+)`", line)
                if match:
                    index[match.group(1)] = path
                    break
        self._campaign_to_path = index
        return index

    def get_path(self, campaign_id: str) -> Path:
        try:
            return self._build_index()[campaign_id]
        except KeyError as exc:
            raise FileNotFoundError(
                f"No campaign brief found for campaign_id={campaign_id!r}"
            ) from exc

    def load(self, campaign_id: str) -> CampaignBrief:
        path = self.get_path(campaign_id)
        return CampaignBrief(
            campaign_id=campaign_id,
            path=str(path),
            content=path.read_text(encoding="utf-8"),
        )


class SQLiteDataSource:
    """Small read-only SQLite adapter returning dictionaries."""

    @staticmethod
    def _check_identifier(value: str) -> str:
        if not _IDENTIFIER.fullmatch(value):
            raise ValueError(f"Unsafe SQLite identifier: {value!r}")
        return value

    def fetch_all(
        self,
        database_path: Path,
        table: str,
        where_sql: Optional[str] = None,
        parameters: Iterable[Any] = (),
    ) -> list[dict[str, Any]]:
        table_name = self._check_identifier(table)
        query = f'SELECT * FROM "{table_name}"'
        if where_sql:
            query += f" WHERE {where_sql}"

        with sqlite3.connect(database_path) as connection:
            connection.row_factory = sqlite3.Row
            rows = connection.execute(query, tuple(parameters)).fetchall()
            return [dict(row) for row in rows]

    def fetch_by_ids(
        self,
        database_path: Path,
        table: str,
        id_column: str,
        identifiers: Iterable[str],
    ) -> list[dict[str, Any]]:
        values = list(identifiers)
        if not values:
            return []
        column = self._check_identifier(id_column)
        placeholders = ",".join("?" for _ in values)
        return self.fetch_all(
            database_path,
            table,
            where_sql=f'"{column}" IN ({placeholders})',
            parameters=values,
        )


class MediaDataSource:
    """Resolve catalog media paths without opening or interpreting media."""

    def __init__(self, dataset_dir: Path):
        self.dataset_dir = dataset_dir.expanduser().resolve()
        self.media_dir = self.dataset_dir / "media"

    def resolve(self, media_path: Optional[str]) -> Optional[Path]:
        if not media_path:
            return None

        path = Path(media_path)
        if path.is_absolute():
            resolved = path.resolve()
        elif path.parts and path.parts[0].lower() == "media":
            resolved = (self.dataset_dir / path).resolve()
        else:
            resolved = (self.media_dir / path).resolve()

        try:
            resolved.relative_to(self.media_dir.resolve())
        except ValueError:
            return None
        return resolved if resolved.is_file() else None

