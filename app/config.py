"""Load local application configuration without overriding exported values."""

import os
from pathlib import Path


def load_environment(repo_root: Path) -> None:
    path = repo_root / ".env"
    if not path.is_file():
        return
    allowed = {
        "GOOGLE_API_KEY", "GEMINI_MODEL",
        "GEMINI_INPUT_COST_PER_1M", "GEMINI_OUTPUT_COST_PER_1M",
    }
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        key, separator, value = line.strip().partition("=")
        if separator and key.strip() in allowed:
            os.environ.setdefault(key.strip(), value.strip().strip("\"'"))
