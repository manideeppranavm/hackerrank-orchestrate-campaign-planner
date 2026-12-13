"""Shared runtime entities for the campaign-planning application.

These dataclasses are deliberately lightweight.  They define the shapes passed
between data access, decision rules, LangChain tools, services, and the
evaluator without embedding orchestration logic in the entities themselves.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional


JsonObject = dict[str, Any]


@dataclass(frozen=True)
class RawRequest:
    """A request row before type conversion and validation."""

    values: dict[str, Optional[str]]
    row_number: int


@dataclass(frozen=True)
class RequestBatch:
    """CSV headers and raw request rows loaded from one input file."""

    headers: list[str]
    rows: list[RawRequest]
    source_path: str


@dataclass(frozen=True)
class ValidatedRequest:
    """A structurally valid, normalized marketing request."""

    case_id: str
    campaign_id: str
    question: str
    as_of: date
    decision_deadline: date
    budget_usd: Decimal
    objective: str
    success_event: str
    outcome_value_usd: Optional[Decimal]
    incentive_cost_usd: Optional[Decimal]
    secondary_metric: str
    secondary_operator: str
    secondary_limit_pct: Decimal


@dataclass(frozen=True)
class Client:
    client_id: str
    name: str


@dataclass(frozen=True)
class Campaign:
    campaign_id: str
    client: Client
    name: str
    brief_path: str


@dataclass(frozen=True)
class CampaignBrief:
    """Markdown brief loaded from the campaign_briefs data source."""

    campaign_id: str
    path: str
    content: str


@dataclass(frozen=True)
class CaseContext:
    """Raw campaign and delivery records retrieved for one validated case."""

    request: ValidatedRequest
    campaign: Campaign
    brief: CampaignBrief
    scopes: list[CaseScope] = field(default_factory=list)
    ads: list[AdVariant] = field(default_factory=list)
    peer_ads: list[AdVariant] = field(default_factory=list)
    deliveries: list[Delivery] = field(default_factory=list)
    outcome_reports: list[OutcomeReport] = field(default_factory=list)
    secondary_reports: list[SecondaryReport] = field(default_factory=list)
    comparisons: list["ComparisonEvidence"] = field(default_factory=list)
    video_segments: list["VideoSegmentMetric"] = field(default_factory=list)
    ad_limits: list[AdLimit] = field(default_factory=list)


@dataclass(frozen=True)
class CaseScope:
    scope_id: str
    case_id: str
    country: Optional[str]
    region: Optional[str]
    audience: Optional[str]
    platform: Optional[str]
    channel: Optional[str]
    device: Optional[str]
    os: Optional[str]
    language: Optional[str]
    age_band: Optional[str]
    eligible: bool
    max_spend_usd: Optional[Decimal]


@dataclass(frozen=True)
class AdVariant:
    ad_id: str
    campaign_id: str
    ad_copy: Optional[str]
    cta: Optional[str]
    media_path: Optional[str]
    ad_source: Optional[str]
    brand: Optional[str]


@dataclass(frozen=True)
class Delivery:
    delivery_id: str
    scope_id: str
    delivery_date: date
    impressions: Optional[int]
    clicks: Optional[int]
    interactions: Optional[int]
    video_starts: Optional[int]
    spend_usd: Decimal
    ad_id: str


@dataclass(frozen=True)
class OutcomeReport:
    report_id: str
    delivery_id: str
    event: str
    stage: Optional[str]
    count: Optional[int]
    reported_on: date
    settles_on: Optional[date]
    measurement_definition: Optional[str]


@dataclass(frozen=True)
class SecondaryReport:
    report_id: str
    delivery_id: str
    metric: str
    numerator: Optional[int]
    denominator: Optional[int]
    window_days: Optional[int]
    reported_on: date
    settles_on: Optional[date]


@dataclass(frozen=True)
class ComparisonEvidence:
    comparison_id: str
    arm_id: str
    delivery_id: str
    assignment_method: Optional[str]
    changed_element: Optional[str]
    held_fixed: Optional[str]
    reported_on: date


@dataclass(frozen=True)
class VideoSegmentMetric:
    segment_report_id: str
    delivery_id: str
    segment_start_ms: int
    segment_end_ms: int
    playbacks_at_start: int
    playbacks_at_end: int
    cta_clicks: Optional[int]
    reported_on: date


@dataclass(frozen=True)
class AdLimit:
    limit_id: str
    scope_id: str
    ad_id: str
    max_spend_usd: Optional[Decimal]
    remaining_capacity: Optional[int]
    effective_on: date
    reported_on: date
    reason: Optional[str]


@dataclass(frozen=True)
class EvidenceReference:
    source_id: str
    detail: str


@dataclass(frozen=True)
class EvidenceSnapshot:
    """Evidence available for a delivery/candidate at a request cutoff."""

    delivery: Delivery
    outcome_reports: list[OutcomeReport] = field(default_factory=list)
    secondary_reports: list[SecondaryReport] = field(default_factory=list)
    status: str = "unavailable"
    pending_source_ids: list[str] = field(default_factory=list)
    pending_outcome_source_ids: list[str] = field(default_factory=list)
    pending_secondary_source_ids: list[str] = field(default_factory=list)
    references: list[EvidenceReference] = field(default_factory=list)


@dataclass(frozen=True)
class FundingOption:
    """A possible ad variant + scope combination before filtering."""

    ad: AdVariant
    scope: CaseScope
    deliveries: list[Delivery] = field(default_factory=list)
    limits: list[AdLimit] = field(default_factory=list)
    evidence: list[EvidenceSnapshot] = field(default_factory=list)


@dataclass(frozen=True)
class EligibleFundingOption:
    """A funding option that passed eligibility and evidence rules."""

    option: FundingOption
    rejection_reasons: list[str] = field(default_factory=list)
    available_spend_usd: Decimal = Decimal("0")
    primary_metric: Optional["MetricResult"] = None
    secondary_metric: Optional["MetricResult"] = None


@dataclass(frozen=True)
class MetricResult:
    name: str
    value: Optional[Decimal]
    unit: str
    status: str
    role: str = ""
    ad_variant_id: Optional[str] = None
    scope_id: Optional[str] = None
    numerator: Optional[Decimal] = None
    denominator: Optional[Decimal] = None
    operator: Optional[str] = None
    limit: Optional[Decimal] = None
    meets_limit: Optional[bool] = None
    references: list[EvidenceReference] = field(default_factory=list)


@dataclass(frozen=True)
class AdverseEventScenario:
    """A counterfactual check for additional adverse events."""

    event_name: str
    additional_events: int
    numerator_after: Optional[Decimal]
    denominator_after: Optional[Decimal]
    rate_after_pct: Optional[Decimal]
    operator: str
    limit: Decimal
    meets_limit: Optional[bool]


@dataclass(frozen=True)
class Allocation:
    ad_variant_id: str
    scope_id: str
    allocation_usd: Decimal


@dataclass(frozen=True)
class CreativeRecommendation:
    ad_variant_id: Optional[str]
    element: str
    proposed_change: str
    reference: Optional[str] = None
    reason: Optional[str] = None
    evidence_refs: list[EvidenceReference] = field(default_factory=list)


@dataclass(frozen=True)
class ComparisonResult:
    status: str
    comparison_id: Optional[str]
    arms: list[str]
    varied: list[str]
    held_fixed: list[str]
    finding: Optional[str] = None
    decision_rule: Optional[str] = None
    estimated_cost_usd: Optional[Decimal] = None
    available_for_test_usd: Optional[Decimal] = None
    fits_budget: Optional[bool] = None
    fits_deadline: Optional[bool] = None
    evidence_refs: list[EvidenceReference] = field(default_factory=list)


@dataclass(frozen=True)
class CasePlan:
    case_id: str
    allocations: list[Allocation]
    unallocated_budget_usd: Decimal
    decision_metrics: list[MetricResult] = field(default_factory=list)
    creative_recommendations: list[CreativeRecommendation] = field(default_factory=list)
    comparisons: list[ComparisonResult] = field(default_factory=list)
    evidence_refs: list[EvidenceReference] = field(default_factory=list)
    rationale: str = ""


@dataclass(frozen=True)
class ValidationIssue:
    code: str
    message: str
    severity: str = "error"
    field: Optional[str] = None
    case_id: Optional[str] = None


@dataclass(frozen=True)
class ValidationResult:
    status: str
    issues: list[ValidationIssue] = field(default_factory=list)


@dataclass(frozen=True)
class TraceEvent:
    run_id: str
    parent_run_id: Optional[str]
    case_id: Optional[str]
    sequence: int
    level: str
    component: str
    action: str
    status: str
    branch: Optional[str] = None
    evidence_refs: list[str] = field(default_factory=list)
    summary: Optional[str] = None
    error_code: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    input_data: Any = None
    result_data: Any = None


@dataclass(frozen=True)
class CaseResult:
    input_index: int
    case_id: str
    status: str
    plan: Optional[CasePlan] = None
    validation: Optional[ValidationResult] = None
    error_code: Optional[str] = None
    trace_reference: Optional[str] = None
    error_detail: Optional[str] = None


@dataclass(frozen=True)
class BatchRunResult:
    run_id: str
    status: str
    case_results: list[CaseResult] = field(default_factory=list)
    output_path: Optional[str] = None
    error_count: int = 0
