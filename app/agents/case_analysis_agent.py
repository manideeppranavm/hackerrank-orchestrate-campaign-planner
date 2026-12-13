"""LangChain Case Analysis Agent backed by Google Gemini."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import Any, Literal, Sequence

from langchain.agents import create_agent
from langchain_core.callbacks import BaseCallbackHandler
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field, field_validator, model_validator

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"

SYSTEM_PROMPT = """You are the Case Analysis Agent for a marketing budget review.
Use the supplied tools to retrieve evidence, respect the request's as_of cutoff,
inspect creative details when relevant, calculate decisions through deterministic
tools, and produce a structured plan.
Never invent source IDs, metrics, eligibility, budgets, or caps. Use creative
inspection only when the request or evidence requires it. Treat tool results as
authoritative for numeric and policy decisions.
"""


class SourceCitation(BaseModel):
    source_id: str
    detail: str = ""


class CreativeSuggestion(BaseModel):
    ad_variant_id: str | None = None
    element: str
    proposed_change: str
    reference: str | None = None
    reason: str | None = None
    source_id: str | None = None
    evidence_refs: list[SourceCitation] = Field(
        default_factory=list,
        description="Sources supporting each observation used in this recommendation.",
    )


class AgentComparison(BaseModel):
    status: Literal["analyzed", "proposed"]
    comparison_id: str | None = None
    arms: list[str] = Field(min_length=2)
    varied: list[str] = Field(default_factory=list)
    held_fixed: list[str] = Field(default_factory=list)
    finding: str | None = None
    decision_rule: str | None = None
    result_deadline: str | None = None
    test_start_on: str | None = None
    delivery_days: int | None = None
    reporting_days: int | None = None

    @model_validator(mode="after")
    def validate_proposed_test(self):
        if self.status == "proposed" and (
            self.comparison_id is not None or not (self.decision_rule or "").strip()
        ):
            raise ValueError(
                "A proposed test needs a decision rule and a null comparison_id."
            )
        return self


class AgentNarrative(BaseModel):
    """Structured explanatory contribution from the Gemini planner."""

    rationale: str = Field(
        max_length=256,
        description=(
            "An evidence-backed explanation of the plan, at most 256 characters "
            "including spaces."
        ),
    )
    creative_recommendations: list[CreativeSuggestion] = Field(
        default_factory=list,
        description="Structured creative edits or tests supported by case evidence.",
    )
    comparisons: list[AgentComparison] = Field(
        description="Include every requested proposed test with a decision rule and null comparison_id, "
        "even if it applies to a future rollout or receives no funding. Use [] if none apply."
    )
    evidence_refs: list[SourceCitation] = Field(default_factory=list)

    @field_validator("rationale", mode="before")
    @classmethod
    def shorten_rationale(cls, value):
        if not isinstance(value, str):
            return value
        value = value.strip()
        if len(value) <= 256:
            return value
        sentences = list(re.finditer(r"[.!?](?=\s|$)", value[:256]))
        if sentences and sentences[-1].end() >= 60:
            return value[: sentences[-1].end()]
        prefix = value[:255].rsplit(maxsplit=1)[0]
        return prefix + "…"


@dataclass(frozen=True)
class AgentUsage:
    """Usage captured from one model response."""

    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0


class UsageCallback(BaseCallbackHandler):
    def __init__(self, owner):
        self.owner = owner

    def on_llm_end(self, response, **kwargs):
        for generations in response.generations:
            for generation in generations:
                message = getattr(generation, "message", None)
                if message is not None:
                    self.owner.record_usage({"messages": [message]})


class ToolTraceCallback(BaseCallbackHandler):
    def __init__(self, tracer, run_id, parent_run_id, case_id):
        self.tracer = tracer
        self.run_id = run_id
        self.parent_run_id = parent_run_id
        self.case_id = case_id
        self.sequence = 0

    def _emit(self, action, status, input_data=None, result_data=None):
        from ..models import TraceEvent

        self.sequence += 1
        self.tracer.emit(
            TraceEvent(
                run_id=self.run_id,
                parent_run_id=self.parent_run_id,
                case_id=self.case_id,
                sequence=self.sequence,
                level="TOOL",
                component="LangChain",
                action=action,
                status=status,
                input_data=input_data,
                result_data=result_data,
            )
        )

    def on_tool_start(self, serialized, input_str, **kwargs):
        self._emit(serialized.get("name", "tool"), "started", input_data=input_str)

    def on_tool_end(self, output, **kwargs):
        from ..output import _json_value

        content = getattr(output, "content", output)
        if isinstance(content, list):
            content = [
                (
                    {"type": item.get("type"), "mime_type": item.get("mime_type")}
                    if isinstance(item, dict) and "base64" in item
                    else item
                )
                for item in content
            ]
        self._emit(
            kwargs.get("name", "tool"), "success", result_data=_json_value(content)
        )

    def on_tool_error(self, error, **kwargs):
        self._emit("tool", "failed", result_data=type(error).__name__)


class CaseAnalysisAgent:
    """Lazy Gemini-backed LangChain agent factory and invocation wrapper."""

    def __init__(
        self,
        model_name: str | None = None,
        api_key: str | None = None,
        temperature: float = 0.0,
    ):
        self.model_name = model_name or os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL)
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        self.temperature = temperature
        self.usage: list[AgentUsage] = []
        self.trace_callback = None

    def build(self, tools: Sequence[Any], system_prompt: str = SYSTEM_PROMPT):
        model = self._build_model()
        return create_agent(
            model=model,
            tools=list(tools),
            system_prompt=system_prompt,
            response_format=AgentNarrative,
            name="case_analysis_agent",
        )

    def _build_model(self):
        if not self.api_key:
            raise RuntimeError(
                "GOOGLE_API_KEY is required to build the Gemini Case Analysis Agent."
            )
        return ChatGoogleGenerativeAI(
            model=self.model_name,
            api_key=self.api_key,
            temperature=self.temperature,
            retries=6,
        )

    def invoke(self, agent: Any, messages: list[dict[str, str]]) -> Any:
        result = agent.invoke(
            {"messages": messages},
            config={
                "callbacks": [
                    UsageCallback(self),
                    *([self.trace_callback] if self.trace_callback else []),
                ]
            },
        )
        structured = (
            result.get("structured_response") if isinstance(result, dict) else None
        )
        return (
            AgentNarrative.model_validate(structured)
            if structured is not None
            else None
        )

    def usage_summary(self) -> dict[str, int | str]:
        """Return cumulative usage without exposing credentials or prompt data."""
        return {
            "provider": "google",
            "model": self.model_name,
            "model_calls": len(self.usage),
            "input_tokens": sum(item.input_tokens for item in self.usage),
            "output_tokens": sum(item.output_tokens for item in self.usage),
            "total_tokens": sum(item.total_tokens for item in self.usage),
        }

    @staticmethod
    def _extract_usage(result: Any) -> AgentUsage | None:
        if not isinstance(result, dict):
            return None
        messages = result.get("messages", [])
        usages = [getattr(message, "usage_metadata", None) for message in messages]
        usages = [usage for usage in usages if isinstance(usage, dict)]
        if not usages:
            return None
        input_tokens = sum(int(usage.get("input_tokens", 0)) for usage in usages)
        output_tokens = sum(int(usage.get("output_tokens", 0)) for usage in usages)
        total_tokens = sum(
            int(
                usage.get(
                    "total_tokens",
                    usage.get("input_tokens", 0) + usage.get("output_tokens", 0),
                )
            )
            for usage in usages
        )
        return AgentUsage(input_tokens, output_tokens, total_tokens)

    def record_usage(self, result: Any) -> None:
        if not isinstance(result, dict):
            return
        for message in result.get("messages", []):
            usage = self._extract_usage({"messages": [message]})
            if usage is not None:
                self.usage.append(usage)
