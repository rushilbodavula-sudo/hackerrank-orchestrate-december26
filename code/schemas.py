"""Pydantic models for every structured object in the pipeline (SPEC §5).

All models forbid unknown fields so that malformed LLM output or a typo in
pipeline code fails loudly instead of being silently dropped.
"""
from __future__ import annotations

from datetime import date, datetime
from typing import Literal, Optional, Union

from pydantic import BaseModel, ConfigDict, Field


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


Objective = Literal["cost_per_outcome", "max_confirmed_outcomes", "net_value"]
Operator = Literal["<=", ">="]
Status = Literal["confirmed", "pending", "unavailable", "partial_window", "projected"]


# --------------------------------------------------------------------------- inputs
class RequestRecord(Strict):
    case_id: str
    campaign_id: str
    question: str
    as_of: date
    decision_deadline: date
    budget_usd: float
    objective: Objective
    success_event: str
    outcome_value_usd: Optional[float] = None
    incentive_cost_usd: Optional[float] = None
    secondary_metric: str
    secondary_operator: Operator
    secondary_limit_pct: float


class Brief(Strict):
    campaign_id: str
    file: str
    title: str
    about: str = ""
    primary_metric: str = ""
    qualifying_outcome: str = ""
    total_budget_usd: Optional[float] = None
    testing_allowance_usd: Optional[float] = None
    decision_deadline_text: str = ""


class NotFound(Strict):
    kind: str
    id: str
    not_found: Literal[True] = True


# --------------------------------------------------------------------------- records
class Scope(Strict):
    scope_id: str
    case_id: Optional[str]
    country: str
    region: Optional[str]
    audience: str
    platform: str
    channel: str
    device: Optional[str]
    os: Optional[str]
    language: Optional[str]
    age_band: Optional[str]
    eligible: Optional[bool]
    max_spend_usd: Optional[float]


class MediaRef(Strict):
    path: str
    kind: Literal["image", "video"]


class Ad(Strict):
    ad_id: str
    campaign_id: str
    ad_copy: Optional[str]
    cta: Optional[str]
    media: list[MediaRef]
    ad_source: Literal["campaign", "peer"]
    brand: str


class Delivery(Strict):
    delivery_id: str
    scope_id: str
    delivery_date: date
    impressions: int
    clicks: int
    interactions: Optional[int]
    video_starts: Optional[int]
    spend_usd: float
    ad_id: str


class OutcomeReport(Strict):
    report_id: str
    delivery_id: str
    event: str
    stage: Literal["funnel", "outcome"]
    count: Optional[int]
    reported_on: date
    settles_on: Optional[date]
    measurement_definition: Optional[str]
    visible: bool = True
    superseded_by: Optional[str] = None


class SecondaryReport(Strict):
    report_id: str
    delivery_id: str
    metric: str
    numerator: Optional[int]
    denominator: Optional[int]
    window_days: int
    reported_on: date
    settles_on: Optional[date]
    visible: bool = True
    superseded_by: Optional[str] = None


class AdLimit(Strict):
    limit_id: str
    scope_id: str
    ad_id: str
    max_spend_usd: Optional[float]
    remaining_capacity: Optional[int]
    effective_on: date
    reported_on: date
    reason: str


class AdLimitResolution(Strict):
    scope_id: str
    ad_id: str
    in_force: Optional[AdLimit]
    cap_usd: Optional[float]  # dollar cap implied by in_force (0 if remaining_capacity == 0)
    superseded: list[AdLimit] = []
    future: list[AdLimit] = []  # not yet effective, or reported after the cutoff


class VideoSegment(Strict):
    segment_report_id: str
    delivery_id: str
    segment_start_ms: int
    segment_end_ms: int
    playbacks_at_start: int
    playbacks_at_end: int
    cta_clicks: Optional[int]
    reported_on: date
    retention_pct: Optional[float]
    cta_clicks_per_100_starts: Optional[float]


# --------------------------------------------------------------------------- metrics
class MetricValue(Strict):
    name: str
    value: Optional[float]
    unit: Literal["USD", "count", "percent"]
    status: Status
    expected_on: Optional[date] = None


class MetricRow(Strict):
    scope_id: str
    ad_id: str
    delivery_ids: list[str]
    spend_usd: float
    qualifying_outcomes: Optional[int]
    primary: MetricValue
    secondary: MetricValue
    sec_numerator: Optional[int]
    sec_denominator: Optional[int]
    sec_window_days: Optional[int]
    operator: Operator
    limit: float
    meets_limit: Optional[bool]
    outcome_report_ids: list[str]
    secondary_report_ids: list[str]
    pooled: bool


class Candidate(Strict):
    scope_id: str
    ad_id: str
    region: Optional[str]
    metric: MetricRow
    scope_cap: Optional[float]
    ad_cap: Optional[float]
    ad_limit_id: Optional[str]
    question_cap: Optional[float] = None
    pair_cap: Optional[float] = None  # first cap source present (D4 order)
    cap_source: Optional[Literal["ad_limit", "scope", "question", "budget"]] = None
    efficiency: Optional[float] = None
    block_price: Optional[float] = None          # indivisible / full-booking price from limit terms
    projected_outcomes: Optional[int] = None     # block candidates only, computed in code
    creative_requirements: list[str] = []        # quoted requirements that gate funding
    requirements_resolved: bool = False          # True once the list above includes the question's and is classified
    creative_verdict: Optional[Literal["meets", "fails", "unconfirmed"]] = None
    limit_problem: Optional[str] = None          # e.g. limit_terms_unparsed
    unit_value: Optional[float] = None           # net_value: per-outcome value used
    incentive_per_outcome: float = 0.0
    value_conflict: bool = False                 # column / question / limit values disagree
    fundable: bool = False
    block_reasons: list[str] = []


class ArmReadout(Strict):
    arm_id: str
    delivery_ids: list[str]
    ad_ids: list[str]
    scope_ids: list[str]
    spend_usd: float
    qualifying_outcomes: Optional[int]
    outcome_status: Status
    cost_per_outcome: Optional[float]
    sec_numerator: Optional[int]
    sec_denominator: Optional[int]
    secondary_pct: Optional[float]
    secondary_status: Status
    meets_limit: Optional[bool]
    source_ids: list[str]


class ComparisonReadout(Strict):
    comparison_id: str
    reported_on: date
    assignment_method: list[str]
    changed_element: list[str]
    held_fixed: list[str]
    arms: list[ArmReadout]


class RecordRef(Strict):
    kind: str
    id: str


class ExcludedRecord(Strict):
    kind: str
    id: str
    reason: Literal[
        "after_cutoff", "superseded", "wrong_metric", "wrong_event", "ineligible_scope",
        "not_yet_effective", "delivery_after_cutoff", "peer_ad",
    ]
    detail: str = ""


class RetrievalLog(Strict):
    retrieved: list[RecordRef] = []
    excluded: list[ExcludedRecord] = []


class CaseEvidence(Strict):
    request: RequestRecord
    brief: Optional[Brief]
    scopes: list[Scope]
    candidates: list[Candidate]          # client ad x eligible scope with deliveries
    ineligible_rows: list[MetricRow]     # for narrative only; never funded
    limits: list[AdLimitResolution]
    comparisons: list[ComparisonReadout]
    video_segments: dict[str, list[VideoSegment]]
    unresolved_refs: list[str] = []
    retrieval: RetrievalLog


# --------------------------------------------------------------------------- S2: RequestSpec
class Quoted(Strict):
    quote: str  # must appear verbatim (whitespace/case-normalised) in the question


class SignedTerm(Quoted):
    ad_id: str
    usd_per_outcome: float
    effective_on: Optional[date] = None


class SharedCap(Quoted):
    ad_ids: list[str] = []
    scope_ids: list[str] = []
    usd: float
    effective_on: Optional[date] = None


class QuestionCap(Quoted):
    scope_id: Optional[str] = None
    region: Optional[str] = None
    ad_id: Optional[str] = None
    usd: float


Want = Literal[
    "creative_recommendation", "new_creative_brief", "analyze_comparison", "propose_test",
    "peer_benchmark_ruling", "stress_test", "cushion", "per_100", "net_value_calc",
    "max_tolerable", "pending_what_if", "proxy_metric_rebuttal", "language_check",
]


class BlockComponent(Quoted):
    ad_id: Optional[str] = None
    region: Optional[str] = None
    usd: float
    outcomes: Optional[int] = None


class Block(Quoted):
    label: str
    ad_id: Optional[str] = None
    scope_id: Optional[str] = None
    usd: Optional[float] = None               # stated price; for a bundle leave null and give components
    components: list[BlockComponent] = []     # code sums these (never the model)

    @property
    def total_usd(self) -> Optional[float]:
        if self.components:
            return round(sum(c.usd for c in self.components), 2)
        return self.usd


class BlockExclusivity(Quoted):
    mode: Literal["one_overall", "each_once"]


class ProjectionMethod(Quoted):
    """How the request says to project a block's outcomes; code does the arithmetic."""
    basis: Literal["historical_outcomes_per_spend", "other"]
    rounding: Literal["down", "nearest", "none", "unstated"]


class IncentiveBasis(Quoted):
    basis: Literal["before_incentive", "already_reflected"]


class WantItem(Quoted):
    kind: Want


class TestPricing(Quoted):
    per_arm_usd: Optional[float] = None
    arms: int = 2
    one_time_fees_usd: float = 0
    delivery_days: Optional[int] = None
    reporting_days: Optional[int] = None
    result_needed_by: Optional[date] = None


class Minimum(Quoted):
    """Any stated floor. A percentage is never a count: `unit` is checked against the quote in code."""
    n: float
    unit: Literal["count", "percent", "usd"]    # only "count" is ever compared with outcomes
    metric: str                                   # what is being counted or rated, in the text's words
    applies_to: Literal["all", "unproven_only"] = "all"


class RegionList(Quoted):
    regions: list[str]


CoveringField = Literal[
    # enforced from the request's columns or by code for every request
    "budget_usd", "objective", "success_event", "secondary_limit", "evidence_cutoff", "spend_caps", "eligibility",
    "leftover_unallocated", "require_positive_net",
    # enforced through a RequestSpec field (which must then be filled)
    "closed_regions", "restrict_to_regions", "minimums", "signed_terms", "shared_caps", "question_caps", "blocks",
    "blocks_no_partial", "block_exclusivity", "full_budget_alternatives", "projection_method",
    "test_from_remaining_balance", "incentive_basis", "required_creative_element", "creative_edit_constraints",
]


class UnhandledConstraint(Quoted):
    text: str
    kind: Literal["restriction", "calc_method", "explanation_request", "restates_existing_rule"]
    covering_field: Optional[CoveringField] = None   # required for restates_existing_rule


class ClosedRegions(RegionList):
    closure: Literal["whole_market", "single_option"]   # one dealer / ad closed is not a closed market


class RequestSpec(Strict):
    closed_regions: Optional[ClosedRegions] = None
    restrict_to_regions: Optional[RegionList] = None
    minimums: list[Minimum] = []
    signed_terms: list[SignedTerm] = []
    shared_caps: list[SharedCap] = []
    question_caps: list[QuestionCap] = []
    blocks: list[Block] = []
    blocks_no_partial: Optional[Quoted] = None          # present = true; always quoted
    block_exclusivity: Optional[BlockExclusivity] = None
    full_budget_alternatives: Optional[Quoted] = None
    projection_method: Optional[ProjectionMethod] = None
    require_positive_net: Optional[Quoted] = None
    test_from_remaining_balance: Optional[Quoted] = None
    incentive_basis: Optional[IncentiveBasis] = None
    creative_edit_constraints: list[Quoted] = []
    required_creative_element: Optional[Quoted] = None
    referenced_ids: list[str] = []
    conditional_notes: list[str] = []
    test_pricing: Optional[TestPricing] = None
    wants: list[WantItem] = []
    unhandled_constraints: list[UnhandledConstraint] = []
    parse_failed: bool = False
    skipped: bool = False  # True in --no-llm mode


# --------------------------------------------------------------------------- S2b: per-limit-row terms
class Money(Quoted):
    usd: float


class Contribution(Money):
    incentive_basis: Literal["before_incentive", "already_reflected", "unstated"] = "unstated"


class BlockTerm(Money):
    indivisible: bool       # the quote must say so (checked in code)
    full_booking: bool      # "full $N booking" / one complete reservation


class TestSlotTerm(Quoted):
    field: Literal[
        "per_arm_media_usd", "setup_fee_usd", "total_price_usd", "recipients_per_arm", "available_per_arm",
        "per_day_per_arm", "delivery_days", "review_days", "start_date", "exclusive",
    ]
    value: Optional[float] = None
    date_text: Optional[str] = None      # the date exactly as written; code resolves it
    option: Optional[str] = None   # e.g. "standard" / "accelerated"


class LimitTerms(Strict):
    ceiling: Optional[Money] = None
    no_capacity: Optional[Quoted] = None
    contribution: Optional[Contribution] = None
    block: Optional[BlockTerm] = None
    test_slot: list[TestSlotTerm] = []
    creative_requirement: list[Quoted] = []
    not_transferable: Optional[Quoted] = None
    unrecognised: list[Quoted] = []
    parse_failed: bool = False


# --------------------------------------------------------------------------- S4: creative gate (SPEC §15)
class Cited(Strict):
    kind: Literal["timestamp", "image", "copy_line", "cta", "media_shape"]
    media_file: Optional[str] = None      # file name; required for timestamp and image
    start_s: Optional[float] = None
    end_s: Optional[float] = None
    image_index: Optional[int] = None     # 1-based among this ad's images
    text: Optional[str] = None            # copy_line / cta: verbatim
    observation: str


class RequirementResult(Strict):
    requirement_no: int
    verdict: Literal["meets", "fails", "cannot_determine"]
    cited: list[Cited] = []


class RequirementKind(Strict):
    kind: Literal["content_property", "process_or_approval", "unchanged", "request_to_produce", "other"] = "other"
    parse_failed: bool = False


class CreativeAnswer(Strict):
    results: list[RequirementResult] = []
    parse_failed: bool = False


# --------------------------------------------------------------------------- S4: AgentDraft
class EvidenceRef(Strict):
    source_id: str
    detail: str


class CreativeRecommendation(Strict):
    ad_variant_id: Optional[str]
    element: str
    proposed_change: str
    reference: Optional[str] = None
    reason: Optional[str] = None
    source_id: Optional[str] = None


# --------------------------------------------------------------------------- S4b: drafting (SPEC §15.7-15.10)
AskKind = Literal["creative_recommendation", "new_creative_brief", "analyze_comparison", "propose_test",
                  "peer_benchmark_ruling", "proxy_metric_note", "other"]


class Ask(Strict):
    quote: str
    kind: AskKind
    satisfied_by: Literal["creative_recommendations", "analyses", "proposals", "rationale", "none"]


class Analysis(Strict):
    comparison_id: str
    finding: str


# the only elements a single-element test may vary
Element = Literal["headline", "body copy", "call-to-action label", "image", "video opening", "video ending",
                  "on-screen text", "audio or voiceover", "offer"]


class Proposal(Strict):
    """A test to run. Code builds the arm names from these fields (SPEC §22)."""
    kind: Literal["element_test", "full_ad_comparison"]
    control_ad_id: str                          # an existing client ad
    other_ad_id: Optional[str] = None           # full_ad_comparison only
    varied_elements: list[Element] = []         # element_test: exactly one element of the control ad
    change: str = ""                            # element_test: what the new version does instead
    evidence_source_id: Optional[str] = None    # element_test: the control ad or one of its video segments
    evidence_reference: Optional[str] = None    # timestamp, image detail or exact copy line
    held_fixed: list[str] = []
    decision_rule: str = ""


class DraftAnswer(Strict):
    asks: list[Ask] = []
    creative_recommendations: list[CreativeRecommendation] = []
    analyses: list[Analysis] = []
    proposals: list[Proposal] = []
    rationale: str = ""
    evidence: list[EvidenceRef] = []
    parse_failed: bool = False


class AnalyzedComparison(Strict):
    status: Literal["analyzed"]
    comparison_id: str
    arms: list[str]
    varied: list[str]
    held_fixed: list[str]
    finding: str
    element_isolated: bool = False


class ProposedComparison(Strict):
    status: Literal["proposed"]
    comparison_id: None = None
    arms: list[str]
    varied: list[str]
    held_fixed: list[str]
    decision_rule: str


class CandidateExclusion(Strict):
    scope_id: str
    ad_id: str
    reason_code: Literal[
        "creative_fails_required_element", "creative_names_other_market",
        "language_mismatch", "question_closed_scope", "other_evidence",
    ]
    evidence: list[EvidenceRef] = Field(min_length=1)


class AgentDraft(Strict):
    exclusions: list[CandidateExclusion] = []
    creative_recommendations: list[CreativeRecommendation] = []
    comparisons: list[Union[AnalyzedComparison, ProposedComparison]] = []
    peer_benchmark: Literal["comparable", "not_comparable", "not_applicable"] = "not_applicable"
    evidence_refs: list[EvidenceRef] = []
    rationale: str = Field(default="", max_length=600)
    unresolved: list[str] = []
    failed: bool = False
    skipped: bool = False  # True in --no-llm mode


# --------------------------------------------------------------------------- outputs
class ScopeRef(Strict):
    scope_id: str


class Allocation(Strict):
    ad_variant_id: str
    scope: ScopeRef
    allocation_usd: int = Field(gt=0)


class SecondaryOut(Strict):
    name: str
    value: Optional[float]
    unit: Literal["percent"]
    status: Status
    operator: Operator
    limit: float
    meets_limit: Optional[bool]


class PrimaryOut(Strict):
    name: str
    value: Optional[float]
    unit: Literal["USD", "count"]
    status: Status


class DecisionMetric(Strict):
    ad_variant_id: str
    scope: ScopeRef
    spend_usd: float
    qualifying_outcomes: Optional[int]
    primary: PrimaryOut
    secondary: SecondaryOut


class OutputRow(Strict):
    case_id: str
    allocations: list[Allocation]
    unallocated_budget_usd: float
    decision_metrics: list[DecisionMetric]
    creative_recommendations: list[dict]
    comparisons: list[dict]
    evidence_refs: list[EvidenceRef]
    rationale: str


CaseStatus = Literal["ok", "flagged", "insufficient_evidence", "input_error", "validation_failed", "agent_failed"]


class CaseResult(Strict):
    case_id: str
    status: CaseStatus
    flags: list[str] = []
    row: OutputRow
    cache_key: str
    mode: Literal["no_llm", "s2", "llm"]


# --------------------------------------------------------------------------- calculators
class RateResult(Strict):
    numerator: int
    denominator: int
    pct: Optional[float]
    status: Status


class WhatIfResult(Strict):
    base_pct: Optional[float]
    new_numerator: int
    new_denominator: int
    new_pct: Optional[float]
    operator: Operator
    limit: float
    base_meets: Optional[bool]
    new_meets: Optional[bool]


class NetValueResult(Strict):
    outcomes: int
    unit_value: float
    spend: float
    incentive_cost: float
    net_value: float
    net_per_dollar: Optional[float]


class Feasibility(Strict):
    estimated_cost_usd: Optional[float]
    available_for_test_usd: float
    fits_budget: Optional[bool]
    settles_on: Optional[date]
    fits_deadline: Optional[bool]


# --------------------------------------------------------------------------- observability / eval
class ModelCallLog(Strict):
    requests_today: Optional[int] = None   # nth request to this model on this Pacific day
    quota: Optional[str] = None            # "daily" | "billing" when the run had to stop
    ts: datetime
    run_id: str
    case_id: str
    stage: str
    turn: int
    provider: str
    model: str
    input_tokens: int
    output_tokens: int
    cached_input_tokens: int = 0
    latency_ms: int
    retries: int
    est_cost_usd: float
    ok: bool
    error: Optional[str] = None


class JudgeAnswer(Strict):
    claims_supported: bool = True
    asks_answered: bool = True
    issues: list[str] = []
    parse_failed: bool = False


class CaseVerdict(Strict):
    case_id: str
    verdict: Literal["PASS", "PASS_WITH_ISSUES", "FAIL"]
    evidence: Literal["pass", "issue", "fail"]
    reasoning: Literal["pass", "issue", "fail"]
    decision: Literal["pass", "issue", "fail"]
    reasons: list[str]
    steps: list[str]
