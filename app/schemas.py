"""Structured boundaries for agent tools and application services.

These schemas describe what a tool accepts and returns.  Persistent domain
objects and case results live in :mod:`models`; this module avoids redefining
those entities while keeping tool payloads explicit and reviewable.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Any, Optional

from .models import (
    Allocation,
    CasePlan,
    CreativeRecommendation,
    ComparisonResult,
    EvidenceReference,
    EligibleFundingOption,
    FundingOption,
    MetricResult,
    ValidatedRequest,
    ValidationResult,
)


@dataclass(frozen=True)
class RequestValidationInput:
    headers: list[str]
    rows: list[dict[str, Optional[str]]]


@dataclass(frozen=True)
class RequestInterpretationInput:
    request: ValidatedRequest


@dataclass(frozen=True)
class EvidenceQuery:
    case_id: str
    campaign_id: str
    as_of: date
    scope_ids: list[str] = field(default_factory=list)
    delivery_ids: list[str] = field(default_factory=list)
    ad_ids: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class MetricQuery:
    request: ValidatedRequest
    funding_option: FundingOption
    primary_metric_name: str
    secondary_metric_name: str
    secondary_operator: str
    secondary_limit_pct: Decimal


@dataclass(frozen=True)
class FundingFilterInput:
    request: ValidatedRequest
    options: list[FundingOption]
    metrics: list[MetricResult] = field(default_factory=list)


@dataclass(frozen=True)
class AllocationInput:
    request: ValidatedRequest
    options: list[EligibleFundingOption]


@dataclass(frozen=True)
class CreativeAnalysisInput:
    request: ValidatedRequest
    ad_ids: list[str] = field(default_factory=list)
    delivery_ids: list[str] = field(default_factory=list)
    question: Optional[str] = None


@dataclass(frozen=True)
class PlanResolutionInput:
    request: ValidatedRequest
    allocations: list[Allocation]
    decision_metrics: list[MetricResult] = field(default_factory=list)
    creative_recommendations: list[CreativeRecommendation] = field(default_factory=list)
    comparisons: list[ComparisonResult] = field(default_factory=list)
    evidence_refs: list[EvidenceReference] = field(default_factory=list)


@dataclass(frozen=True)
class PlanValidationInput:
    request: ValidatedRequest
    plan: CasePlan


@dataclass(frozen=True)
class ToolResult:
    status: str
    message: str = ""
    payload: Any = None
    validation: Optional[ValidationResult] = None

