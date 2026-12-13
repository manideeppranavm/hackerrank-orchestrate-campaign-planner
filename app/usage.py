"""Usage and cost reporting for completed agent runs."""

from __future__ import annotations

import os
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Mapping, Sequence


def write_usage_report(
    path: Path,
    summaries: Sequence[Mapping[str, object]],
    request_count: int,
) -> None:
    """Write one aggregate usage report without exposing request data."""
    input_rate = _rate("GEMINI_INPUT_COST_PER_1M")
    output_rate = _rate("GEMINI_OUTPUT_COST_PER_1M")
    total_calls = sum(int(item.get("model_calls", 0)) for item in summaries)
    input_tokens = sum(int(item.get("input_tokens", 0)) for item in summaries)
    output_tokens = sum(int(item.get("output_tokens", 0)) for item in summaries)
    total_tokens = sum(int(item.get("total_tokens", 0)) for item in summaries)
    cost = Decimal(0) if total_calls == 0 else None
    if input_rate is not None and output_rate is not None:
        cost = (Decimal(input_tokens) / 1_000_000 * input_rate) + (
            Decimal(output_tokens) / 1_000_000 * output_rate
        )
    average = total_tokens / request_count if request_count else 0
    lines = [
        "# Token Usage and Cost",
        "",
        f"- Requests: {request_count}",
        f"- Model calls: {total_calls}",
        f"- Input tokens: {input_tokens}",
        f"- Output tokens: {output_tokens}",
        f"- Total tokens: {total_tokens}",
        f"- Average tokens per request: {average:.2f}",
        f"- Input price per 1M tokens (USD): {_money(input_rate)}",
        f"- Output price per 1M tokens (USD): {_money(output_rate)}",
        f"- Estimated total cost (USD): {_money(cost)}",
        f"- Estimated cost per request (USD): {_money(cost / request_count if cost is not None and request_count else None)}",
        "",
        "## Models",
        "",
    ]
    if summaries:
        for item in summaries:
            lines.append(
                f"- {item.get('provider', 'unknown')} / {item.get('model', 'unknown')}: "
                f"{item.get('model_calls', 0)} calls, "
                f"{item.get('input_tokens', 0)} input tokens, "
                f"{item.get('output_tokens', 0)} output tokens, "
                f"{item.get('total_tokens', 0)} total tokens"
            )
    else:
        lines.append("- No model calls recorded.")
    if input_rate is None or output_rate is None:
        lines.extend(
            [
                "",
                "Cost is unavailable because GEMINI_INPUT_COST_PER_1M and "
                "GEMINI_OUTPUT_COST_PER_1M were not both configured.",
            ]
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _rate(name: str) -> Decimal | None:
    value = os.getenv(name)
    if not value:
        return None
    try:
        rate = Decimal(value)
        return rate if rate.is_finite() and rate >= 0 else None
    except InvalidOperation:
        return None


def _money(value: Decimal | None) -> str:
    return "unavailable" if value is None else f"{value:.6f}"
