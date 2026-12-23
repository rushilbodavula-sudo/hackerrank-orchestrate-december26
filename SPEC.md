# SPEC — Campaign budget agent (design only)

Status: **draft for approval**. No application code has been written. It builds on [REPO_DIGEST.md](REPO_DIGEST.md), commit `44cc3a7`.
Convention: every rule cites its source, either a doc quote or **"my judgment, needs approval"**.

---

## 1. Problem restated

For each of the 500 rows in `dataset/marketing_requests.csv`, produce one campaign plan. The plan says which **client** ad variants to fund, in which **eligible scope**, and with how many whole dollars, so that:

- total allocation ≤ `budget_usd`, with the rest reported as `unallocated_budget_usd`;
- each allocation respects the scope's spend cap and any ad-specific limit in force at `as_of`;
- funded variants are ranked by the client's **primary objective** (`cost_per_outcome`, `max_confirmed_outcomes` or `net_value`) and **confirmed** to meet the **secondary limit** (`secondary_metric secondary_operator secondary_limit_pct`);
- every number comes from records visible on or before `as_of`, and every claim cites a real source ID;
- where the question asks, the plan analyses a completed A/B comparison, proposes a future test with cost and timing feasibility, recommends a creative edit or new brief citing an exact timestamp, image detail or copy line, or rules on a peer benchmark;
- anything that can't be established yields an explicit unfunded, pending or unavailable result. It never yields a guess.

Then evaluate the full run case by case (Evidence → Reasoning → Decision), and report token usage and cost.

**Key empirical finding from intake.** A purely deterministic rule reproduces **37/37** sample allocations exactly: eligible scopes → latest visible reports → confirmed secondary pass → rank by primary efficiency → greedy fill to caps. Allocation is therefore a deterministic problem. The LLM is needed for four things:
1. reading the free-text question, which carries constraints the CSV columns don't (signed blocks, shared caps, minimum outcomes, contribution terms, closed markets, placement-approval creative requirements, test prices and deadlines);
2. inspecting creatives (image, video, copy);
3. interpreting the free-text A/B design fields;
4. writing grounded findings, test designs and the rationale.

The scored set contains question families absent from the samples (see the digest, §4), so the 37/37 result is a floor for correctness, not proof of it.

---

## 2. Pipeline diagram

```
                  marketing_requests.csv (row)      campaign_briefs/*.md    *.sqlite + media/
                              │                              │                     │
                              ▼                              ▼                     ▼
 ┌──────────────┐   ┌──────────────────────┐        ┌───────────────────────────────────────┐
 │ S0 Load+Index│──▶│ S1 Validate input row│──fail──▶ CaseResult(status=input_error) ──┐    │
 │  (determ.)   │   │     (determ.)        │        │  EvidenceStore (read-only, indexed)    │
 └──────────────┘   └──────────┬───────────┘        └───────────────────┬───────────────────┘
                               ▼                                        │
                    ┌──────────────────────┐   grounding check          │
                    │ S2 Parse question    │──(every extracted number/ID must appear in the
                    │   → RequestSpec (LLM)│    question text; else drop field + flag)
                    └──────────┬───────────┘                            │
                               ▼                                        │
                    ┌──────────────────────┐◀───────────────────────────┘
                    │ S3 Assemble evidence │  scopes, deliveries, latest-visible reports,
                    │   → CaseEvidence     │  limits in force, comparisons (pooled arms),
                    │     (determ.)        │  video segments, MetricRows, candidate list
                    └──────────┬───────────┘
                               ▼
                    ┌──────────────────────┐  tools.py (deterministic): lookups, media load,
                    │ S4 Agent loop (LLM)  │  comparison readout, calculators
                    │  → AgentDraft        │  ≤ MAX_TURNS, retries+backoff, Pydantic final,
                    │                      │  1 re-ask on invalid → else fail closed
                    └──────────┬───────────┘
                               ▼
                    ┌──────────────────────┐  hard rules; LLM may only EXCLUDE candidates
                    │ S5 Policy (determ.)  │  with an evidence-backed reason; allocator
                    │  → Allocations       │  computes amounts; test feasibility arithmetic
                    └──────────┬───────────┘
                               ▼
                    ┌──────────────────────┐
                    │ S6 Assemble row      │  decision_metrics from MetricRows (not LLM),
                    │   (determ.)          │  narrative fields from AgentDraft
                    └──────────┬───────────┘
                               ▼
                    ┌──────────────────────┐  per-row checks; failure → row rebuilt as
                    │ S7 Row validation    │  fail-closed plan (all unallocated, flagged)
                    └──────────┬───────────┘
              cache/results/<case_id>.json  ◀── write-through (resume point)
                               ▼
                    ┌──────────────────────┐
                    │ S8 Whole-file gate   │  header, 500 ids, order, uniqueness, JSON, refs
                    │  validate.py         │  → writes output.csv only if the gate passes
                    └──────────┬───────────┘
                               ▼
         traces/<case_id>.jsonl, logs/model_calls.jsonl ──▶ S9 Evaluator ──▶ evaluation.md
                                                       └──▶ usage report ──▶ usage_report.md
```

Module layout (all under `code/`):

| File | Responsibility |
|---|---|
| `main.py` | CLI entry point: orchestrates S0–S8, caching, concurrency, `--limit/--ids` |
| `store.py` | S0: loads SQLite and CSV into read-only indexed tables; brief parser |
| `schemas.py` | All Pydantic models (§5) |
| `tools.py` | Deterministic evidence functions (§4); also exposed as LLM tool declarations |
| `agent.py` | S2 and S4: LLM client wrapper, bounded tool loop, prompts, validation and re-ask |
| `policy.py` | S5: hard business rules and the allocator (§6) |
| `validate.py` | S1, S7, S8 checks (§7) |
| `llm_log.py` | Per-call usage logging (JSONL) and pricing table |
| `prompts/` | `parse_request.md`, `agent_system.md` (versioned; the hash goes into cache keys) |
| `evaluation/main.py` | S9: evaluator over traces and output; writes `evaluation.md` |
| `evaluation/usage.py` | Builds `usage_report.md` from `logs/model_calls.jsonl` |
| `config.example.env` | Provider, model names, API key variable name, prices (no secrets) |
| `requirements.txt` | Pinned deps: `pydantic`, `pandas`, one LLM SDK, `Pillow`, optionally `imageio-ffmpeg` |

No LangChain or CrewAI. **LangGraph is not proposed.** The flow is a linear per-case pipeline with one bounded loop inside S4. There is no multi-branch shared state that a plain function and a `for` loop can't express, and adding a graph runtime would only add a dependency and opacity.

---

## 3. Stage-by-stage table

| # | Stage | Input → Output | LLM or deterministic | Why | Failure behaviour |
|---|---|---|---|---|---|
| S0 | Load and index | dataset files → `EvidenceStore` | Deterministic | Structured data | Missing or corrupt file → abort the run before any LLM spend (nothing to fail closed *to*) |
| S1 | Validate input row | CSV row → `RequestRecord` | Deterministic | Type checks and enums | Unparseable budget/date/operator/objective → `status=input_error`, all budget unallocated (0 if budget is unparseable), flagged rationale |
| S2 | Parse question | question + RequestRecord → `RequestSpec` | **LLM** (structured output, no tools) | The question is free text carrying extra constraints | Invalid after 1 re-ask → empty `RequestSpec` with `parse_failed=true`. Policy then applies only CSV-column rules and the row is flagged. Ungrounded fields are dropped individually |
| S3 | Assemble evidence | RequestRecord + RequestSpec + store → `CaseEvidence` (MetricRows, candidates, limits, comparisons) | Deterministic | Joins, cutoff filter, arithmetic | Missing report → MetricRow `status=unavailable`. Pending → `pending`. A missing scope or ID named in the question → recorded in `unresolved_refs` |
| S4 | Agent loop | CaseEvidence summary + tools → `AgentDraft` | **LLM** (tool loop) | Creative inspection, A/B interpretation, peer comparability, test design, prose | Turn cap or retry cap hit, or invalid after re-ask → `AgentDraft.failed=true`. Policy still allocates from deterministic evidence with no LLM exclusions; narrative fields become `[]` plus a flagged rationale |
| S5 | Policy and allocation | CaseEvidence + RequestSpec + AgentDraft → `Allocations`, feasibility | Deterministic | Hard rules must not be delegated | No fundable candidate → all unallocated with an explicit reason code |
| S6 | Assemble row | everything → `OutputRow` | Deterministic | Numbers come from MetricRows only | – |
| S7 | Row validation | OutputRow → OutputRow or fail-closed OutputRow | Deterministic | Contract enforcement | Any hard check fails → replace with a fail-closed row (`[]` allocations, full budget unallocated, metrics retained, rationale states the failure), `status=validation_failed` |
| S8 | File gate | all rows → `output.csv` | Deterministic | Submission contract | Gate fails → don't write `output.csv`, print the failing checks, exit non-zero |
| S9 | Evaluate | output + traces + store → `evaluation.md` | Deterministic re-derivation + optional **LLM judge** (decision D5) | Independent check of the agent | A judge failure never blocks: the verdict falls back to deterministic checks only |

S2 and S4 are deliberately separate. The parse is cheap, cacheable and auditable on its own, and its grounding check is deterministic.

---

## 4. Tools (`tools.py`)

All tools are pure functions over the read-only `EvidenceStore`. Each returns a Pydantic model or a list of models, **never prose**. Each one that takes `as_of` enforces the cutoff itself, so the LLM can't see future data even if it asks. Unknown IDs return a `NotFound{kind, id}` object rather than raising, so the loop can continue and the miss is traced.

Lookup and search:
```python
get_request(case_id: str) -> RequestRecord | NotFound
get_brief(campaign_id: str) -> Brief | NotFound              # parsed: primary metric text, qualifying outcome, budget, testing allowance, deadline text
list_case_scopes(case_id: str) -> list[Scope]                # includes eligible=0 scopes, flagged
get_scope(scope_id: str) -> Scope | NotFound                 # also resolves peer scopes (case_id=None)
get_ad(ad_id: str) -> Ad | NotFound                          # copy, cta, ad_source, brand, media: list[MediaRef] (split on '\n')
search_ads(campaign_id: str | None = None, brand: str | None = None, source: Literal["campaign","peer"] | None = None, text: str | None = None) -> list[Ad]
list_deliveries(case_id: str | None = None, scope_id: str | None = None, ad_id: str | None = None, as_of: date | None = None) -> list[Delivery]
get_delivery(delivery_id: str, as_of: date) -> Delivery | NotFound   # works for peer deliveries named in the question
```

Reports, each returning `visible` (reported_on ≤ as_of) plus `superseded_by`:
```python
get_outcome_reports(delivery_id: str, as_of: date, event: str | None = None) -> list[OutcomeReport]
get_secondary_reports(delivery_id: str, as_of: date, metric: str | None = None) -> list[SecondaryReport]
get_metric_row(case_id: str, scope_id: str, ad_id: str, as_of: date) -> MetricRow   # pooled primary + secondary, statuses, source ids
get_ad_limits(scope_id: str, ad_id: str, as_of: date) -> AdLimitResolution        # in_force, superseded[], future[] (future shown as "not yet in force")
```

Comparisons and creative evidence:
```python
list_comparisons(case_id: str, as_of: date) -> list[ComparisonSummary]
get_comparison(comparison_id: str, as_of: date) -> ComparisonReadout   # arms → deliveries, pooled spend/outcomes/secondary per arm, raw changed_element/held_fixed text
get_video_segments(delivery_id: str, as_of: date) -> list[VideoSegment] # with computed retention % and cta_clicks_per_100_starts
load_media(ad_id: str, index: int = 0) -> MediaHandle                 # path, kind (image|video), bytes length, duration_s; the loop attaches the file to the next model turn
extract_frame(ad_id: str, t_ms: int) -> MediaHandle                  # only if a frame backend is available (see decision D1); else returns Unsupported
```

Calculators (deterministic arithmetic the questions ask for, so the LLM never does maths):
```python
rate(numerator: int, denominator: int) -> RateResult                                    # pct, 2 dp; denominator 0 → value None, status unavailable
what_if_rate(numerator: int, denominator: int, d_num: int = 0, d_den: int = 0, operator: str = "<=", limit: float = 0) -> WhatIfResult   # "one more return", "one fewer verified"
max_numerator_within_limit(denominator: int, operator: str, limit: float) -> int        # "largest number of late orders tolerated"
limit_cushion_pp(value_pct: float, operator: str, limit: float) -> float                # percentage-point gap
per_100_spend(outcomes: int, spend: float) -> float                                     # "claims per $100"
net_value(outcomes: int, unit_value: float, spend: float, incentive_cost: float = 0) -> NetValueResult
test_feasibility(per_arm_usd: float, arms: int, fees_usd: float, available_usd: float, as_of: date, delivery_days: int | None, reporting_days: int | None, result_deadline: date | None) -> Feasibility
```

The loop exposes all of these to the model except `get_request`. The request is already in context. Calculator outputs are what end up in the output JSON, never model-written numbers.

---

## 5. Pydantic schemas (`schemas.py`)

Abridged to fields. `extra="forbid"` throughout. Literal enums are as shown.

```python
# ---- inputs / evidence ----
class RequestRecord(BaseModel):
    case_id: str; campaign_id: str; question: str
    as_of: date; decision_deadline: date; budget_usd: Decimal
    objective: Literal["cost_per_outcome","max_confirmed_outcomes","net_value"]
    success_event: str; outcome_value_usd: Decimal | None; incentive_cost_usd: Decimal | None
    secondary_metric: str; secondary_operator: Literal["<=",">="]; secondary_limit_pct: Decimal

class MetricValue(BaseModel):
    name: str; value: float | None; unit: Literal["USD","count","percent","USD_per_USD","per_100_USD"]
    status: Literal["confirmed","pending","unavailable","partial_window","projected"]
    expected_on: date | None = None

class MetricRow(BaseModel):                      # one per (eligible scope, client ad) with deliveries
    scope_id: str; ad_id: str; delivery_ids: list[str]
    spend_usd: float; qualifying_outcomes: int | None
    primary: MetricValue
    secondary: MetricValue; sec_numerator: int | None; sec_denominator: int | None
    operator: Literal["<=",">="]; limit: float; meets_limit: bool | None
    source_ids: list[str]                        # outcome-report_, secondary-report_, delivery_ ids used
    pooled: bool

class Candidate(BaseModel):
    scope_id: str; ad_id: str; metric: MetricRow
    scope_cap: float | None; ad_cap: float | None; ad_limit_id: str | None
    fundable: bool; block_reasons: list[str]     # reason codes, see §6

class CaseEvidence(BaseModel):
    request: RequestRecord; brief: Brief; scopes: list[Scope]
    candidates: list[Candidate]; comparisons: list[ComparisonReadout]
    video_segments: dict[str, list[VideoSegment]]; unresolved_refs: list[str]

# ---- S2 output ----
class SignedTerm(BaseModel):  ad_id: str; usd_per_outcome: float; effective_on: date | None; quote: str
class SharedCap(BaseModel):   ad_ids: list[str]; scope_ids: list[str]; usd: float; effective_on: date | None; quote: str
class Block(BaseModel):       label: str; ad_id: str | None; scope_id: str | None; usd: float; quote: str
class TestPricing(BaseModel): per_arm_usd: float | None; arms: int = 2; one_time_fees_usd: float = 0
                              delivery_days: int | None; reporting_days: int | None; result_needed_by: date | None; quote: str

class RequestSpec(BaseModel):
    closed_regions: list[str] = []            # "Boston is closed for this buy"
    restrict_to_regions: list[str] = []
    min_confirmed_outcomes: int | None = None # "Require at least 9 confirmed outcomes before funding an unproven option"
    min_outcomes_applies_to: Literal["all","unproven_only"] | None = None
    signed_terms: list[SignedTerm] = []
    shared_caps: list[SharedCap] = []
    blocks: list[Block] = []; blocks_no_partial: bool = False; at_most_one_block: bool = False
    full_budget_alternatives: bool = False    # "Use at most one and leave the budget unallocated if neither…"
    required_creative_element: str | None = None   # "Placement approval requires the shipped creative to use …"
    question_caps: list[QuestionCap] = []     # D4: a cap the question states for a scope/ad (third cap source)
    referenced_ids: list[str] = []            # delivery_1963, ad_46 … named in the question
    conditional_notes: list[str] = []         # "Recommend a test for ad_46 only if the cohort has a settled count of zero"
    test_pricing: TestPricing | None = None
    unhandled_constraints: list[UnhandledConstraint] = []   # {text, quote}: any constraint with no field above.
                                              # Non-empty → case flagged; rationale names each unapplied constraint
    wants: set[Literal["creative_recommendation","new_creative_brief","analyze_comparison","propose_test",
                       "peer_benchmark_ruling","stress_test","cushion","per_100","net_value_calc",
                       "max_tolerable","pending_what_if","proxy_metric_rebuttal","language_check"]]
    parse_failed: bool = False
    # every field with a number/ID carries `quote`; S2 grounding check verifies the quote ⊂ question text

# ---- S4 output (AgentDraft) ----
class EvidenceRef(BaseModel):  source_id: str; detail: str
class CreativeRecommendation(BaseModel):
    ad_variant_id: str | None; element: str; proposed_change: str
    reference: str | None = None; reason: str | None = None; source_id: str | None = None
class AnalyzedComparison(BaseModel):
    status: Literal["analyzed"]; comparison_id: str; arms: list[str]
    varied: list[str]; held_fixed: list[str]; finding: str
    element_isolated: bool                       # the model's claim; policy re-checks it
class ProposedComparison(BaseModel):
    status: Literal["proposed"]; comparison_id: None; arms: list[str]
    varied: list[str]; held_fixed: list[str]; decision_rule: str
    # estimated_cost_usd / available_for_test_usd / fits_budget / fits_deadline are filled by policy, not the LLM
class CandidateExclusion(BaseModel):
    scope_id: str; ad_id: str
    reason_code: Literal["creative_fails_required_element","creative_names_other_market",
                         "language_mismatch","question_closed_scope","other_evidence"]
    evidence: list[EvidenceRef]                  # must be non-empty and resolvable
class AgentDraft(BaseModel):
    exclusions: list[CandidateExclusion] = []
    creative_recommendations: list[CreativeRecommendation] = []
    comparisons: list[AnalyzedComparison | ProposedComparison] = []
    peer_benchmark: Literal["comparable","not_comparable","not_applicable"] = "not_applicable"
    evidence_refs: list[EvidenceRef]
    rationale: str = Field(max_length=600)
    unresolved: list[str] = []                   # things the model couldn't establish
    failed: bool = False

# ---- S5/S6 output ----
class Allocation(BaseModel): ad_variant_id: str; scope: ScopeRef; allocation_usd: int
class OutputRow(BaseModel):
    case_id: str; allocations: list[Allocation]; unallocated_budget_usd: float
    decision_metrics: list[DecisionMetric]; creative_recommendations: list[CreativeRecommendation]
    comparisons: list[dict]; evidence_refs: list[EvidenceRef]; rationale: str
class CaseResult(BaseModel):
    case_id: str; status: Literal["ok","flagged","insufficient_evidence","input_error","validation_failed","agent_failed"]
    flags: list[str]; row: OutputRow; cache_key: str

# ---- observability / eval ----
class ModelCallLog(BaseModel):
    ts: datetime; case_id: str; stage: Literal["parse","agent","judge"]; turn: int
    provider: str; model: str; input_tokens: int; output_tokens: int; cached_input_tokens: int = 0
    latency_ms: int; retries: int; est_cost_usd: float; ok: bool; error: str | None
class CaseVerdict(BaseModel):
    case_id: str; verdict: Literal["PASS","PASS_WITH_ISSUES","FAIL"]
    evidence: Literal["pass","issue","fail"]; reasoning: Literal["pass","issue","fail"]; decision: Literal["pass","issue","fail"]
    reasons: list[str]; steps: list[str]
```

---

## 6. Policy rules (`policy.py`)

The rules apply in this order. A candidate is fundable only if it clears **every** rule. Each block emits a reason code that lands in the trace and the rationale.

| ID | Rule (general principle) | Source |
|---|---|---|
| P1 | **Eligibility.** Allocate only to scopes with `case_id` = this case and `eligible = 1`. | problem_statement: "Client scopes carry eligibility and spend limits"; README Evaluation: "uses eligible ads and placements" |
| P2 | **Client ads only.** The ad's `ad_source = 'campaign'` and its `campaign_id` = the request's `campaign_id`. Peer ads are never funded. | problem_statement: "The catalog's `ad_source` identifies campaign and peer ads"; "Ads from similar companies can give you ideas" |
| P3 | **Cutoff.** Use only records with `reported_on ≤ as_of` (reports, comparisons, segments), `delivery_date ≤ as_of`, and limits with `effective_on ≤ as_of` **and** `reported_on ≤ as_of`. | AGENTS.md: "Use `as_of` as the cutoff for historical evidence"; README: "evidence available by `as_of`". The `reported_on` clause on limits is my judgment, needs approval (decision D6) |
| P4 | **Latest visible snapshot wins** per (delivery, event) and (delivery, metric), even when it lowers a count. | Data: measurement_definition "Signed review replacing the cumulative snapshot". My judgment, needs approval |
| P5 | **Metric identity.** Primary uses only outcome rows whose `event` = `success_event` and `stage = 'outcome'`. Secondary uses only rows whose `metric` = `secondary_metric`. Funnel events are never the primary. | problem_statement: "Follow the available numbers from the first interaction to the client's qualifying outcome"; "Judge … against the client's primary metric and secondary limit" |
| P6 | **Primary computation.** `cost_per_outcome` = Σspend / Σoutcomes. `max_confirmed_outcomes` = Σoutcomes. `net_value` = Σoutcomes × unit value − Σspend (− incentive cost × outcomes when given). The unit value comes from `outcome_value_usd`, or from grounded `signed_terms` per ad. Zero outcomes → value `null`, `unavailable`, spend and 0 reported. Pending count → `pending`. | Briefs (AT&T, Cadbury, Postman): "report spend and zero outcomes and leave the ratio blank"; output_json status definitions. Incentive handling is my judgment, needs approval |
| P7 | **Secondary gate.** Rate = 100 × num/den. Pass iff `rate <= limit` or `rate >= limit` (inclusive, per operator). Fund only when `meets_limit = true` on a **confirmed** value. Pending, unavailable or zero-denominator → `meets_limit = null` → not fundable. | output_json: "`null` if the evidence can't establish either"; problem_statement: "Leave unsupported spending unallocated" |
| P8 | **Pooling.** Several visible deliveries of the same (scope, ad) are pooled (Σspend, Σoutcomes, Σnum/Σden) only if every one has a visible outcome report and a visible secondary report. Otherwise the pooled status is the weakest member's status. | output_json: "report the combined result when the evidence supports pooling them". The all-members rule is my judgment, needs approval |
| P9 | **Caps (D4).** Cap sources, in order: (1) the in-force ad limit for (scope, ad) (`max_spend_usd`, or 0 if `remaining_capacity = 0`); (2) the scope's `max_spend_usd`; (3) a grounded `RequestSpec.question_caps` entry. The per-(scope, ad) cap is the first source present. A scope cap, when present, also bounds Σ over all ads in that scope. Grounded `shared_caps` (latest `effective_on ≤ as_of`) bind across the listed ads/scopes. **If no source exists, the candidate is bounded only by the budget** (and grounded shared caps, blocks and minimum outcomes); the case gets the soft flag `uncapped_scope` and the rationale says no cap was recorded. | problem_statement: "reconstruction of budgets and spend limits"; ad_limits.reason texts; D4 decision |
| P10 | **Budget.** Σ allocations ≤ budget. `unallocated = budget − Σ allocations` (rollout only; test cost never subtracted). | problem_statement: "`unallocated_budget_usd` is calculated from the rollout allocations alone" |
| P11 | **Ranking and fill.** Sort fundable candidates by efficiency: `cost_per_outcome` → lowest cost per outcome; `net_value` → highest net value per $ spent; `max_confirmed_outcomes` → most outcomes per $ spent. Ties break on more outcomes, then lexical ID. Fill each in order to `min(ad cap, scope room, shared-cap room, budget left)`. | problem_statement: "which ads to fund … how to split the budget"; sample rationale "Rank the open placements on settled multipack orders". The per-$ choice for `max_confirmed` is my judgment, needs approval |
| P12 | **Whole dollars.** Floor each allocation to an integer USD. The remainder stays unallocated. | Samples are all integers. Floor (never round up past a cap) is my judgment, needs approval |
| P13 | **Question constraints, only when grounded.** Apply `closed_regions`, `restrict_to_regions`, `min_confirmed_outcomes`, `blocks`/`blocks_no_partial`/`at_most_one_block`, and `full_budget_alternatives` (fund at most one, and only if net value > 0). A field whose `quote` isn't found verbatim in the question is ignored and flagged. | problem_statement: requests carry case-specific asks; fail-closed grounding is my judgment, needs approval |
| P14 | **LLM can only remove, never add.** The allocator ignores any LLM-proposed allocation. `AgentDraft.exclusions` remove a candidate only if every `evidence.source_id` resolves and is visible at `as_of`. An exclusion with bad evidence is dropped and flagged (the candidate stays fundable). | My judgment, needs approval (decision D3) |
| P15 | **Element credit.** An analysed comparison may credit a single element only if `element_isolated = true` **and** the recorded `changed_element` text describes one change (deterministic check: no "both", " and ", or multiple "changed" clauses). Otherwise `varied` lists every change and the finding speaks to the full ads. | problem_statement: "Give a specific element credit only when the comparison isolates it" |
| P16 | **Peer benchmark.** Default `not_comparable`. `comparable` requires the LLM's claim **plus** deterministic agreement: same success event or equivalent measurement_definition, overlapping region or audience, and the same secondary metric and window_days. | problem_statement: "Use supplied peer performance as a benchmark only when the goal, audience, and measurement window are comparable" |
| P17 | **Test feasibility is arithmetic.** `estimated_cost_usd = arms × per_arm + fees`. `available_for_test_usd = budget − Σ rollout`. `fits_budget = estimated ≤ available`. `fits_deadline` (only if `result_needed_by` is given) = `as_of + delivery_days + reporting_days ≤ result_needed_by`; unknown days → `null`. | problem_statement: "add the cost of both arms and any one-time fees … include the time needed for both delivery and reporting" |
| P18 | **No fundable candidate.** Allocations `[]`, full budget unallocated, rationale names the binding reason codes (e.g. `all_pending`, `all_fail_secondary`, `no_cap_room`). | problem_statement: "Leave unsupported spending unallocated and explain what would change the plan" |

Reason codes: `ineligible_scope, peer_ad, wrong_campaign, no_outcome_report, outcome_pending, zero_outcomes, no_secondary_report, secondary_pending, secondary_fails, cap_zero, cap_unknown, closed_by_question, below_min_outcomes, llm_exclusion:<code>, ungrounded_constraint_ignored`.

---

## 7. Validation checks (`validate.py`)

**S1, input row:** budget parses as a number ≥ 0; dates parse; `as_of ≤ decision_deadline`; operator ∈ {`<=`,`>=`}; objective is in the enum; `campaign_id` has a brief; the case has ≥ 1 scope; `net_value` has a unit value (column or question; the latter is checked after S2).

**S7, per row (hard; failure → fail-closed row):**
1. Every allocation's scope belongs to this case and has `eligible = 1`. Every ad is a client ad of this campaign.
2. Allocations are positive integers. Per-(scope, ad) ≤ ad cap. Per scope ≤ scope cap. Shared caps hold. Σ ≤ budget.
3. `unallocated == budget − Σ allocations` exactly.
4. Every funded (scope, ad) has a MetricRow with `meets_limit = true` and a confirmed primary.
5. For every decision metric: `meets_limit` agrees with value/operator/limit; `value = null` ⇔ status ∈ {pending, unavailable}; no NaN/Infinity.
6. Every `evidence_refs.source_id`, `creative_recommendations.source_id`, `comparison_id` and arm ID resolves in the store, and is visible at `as_of` where dated.
7. Analysed comparisons use a real `comparison_id` and its real arm IDs. Proposed comparisons have `comparison_id = null` and a non-empty `decision_rule`. Feasibility fields are present iff `test_pricing` exists, and they match P17's arithmetic.
8. Any number in `rationale` or `finding` that looks like a metric ($x.xx, x%, "n of m") must match a value in the case's computed evidence set within 0.01 (soft → flag, not fail-close; decision D5 covers the judge).
9. The rationale is non-empty, ≤ 600 characters, single line after CSV escaping.

**S8, whole file (gate; failure → no file written):**
- Header equals the exact string from README/problem_statement, byte for byte.
- Exactly 500 records; the `case_id` set equals the input set; no duplicates; order equals input order.
- Every `_json` cell `json.loads` to a **list of dicts** and is compact (`separators=(",",":")`, no newlines). `[]` where empty.
- No `NaN`, `Infinity` or empty-string scalars where numbers are expected. `null` only where allowed.
- UTF-8 without BOM, LF line endings, RFC-4180 quoting (parsed back with `csv` to confirm the round trip).
- Re-run S7 checks 1–7 over all rows from the written file (the parse-back check).
- Secret scan: no `AIza…`, `sk-…`, or API key variable values in any cell.

---

## 8. Reliability and observability

- **Retries:** API errors (429, 5xx, timeouts) use exponential backoff with jitter (1 s, 2 s, 4 s, 8 s), up to `MAX_RETRIES = 4` per call. Non-retryable errors (400, auth) fail the stage immediately → fail-closed path.
- **Loop caps:** `MAX_TURNS = 8` tool turns per case. Tool-call results are truncated to a byte budget. After the cap, the model gets one final "answer now" turn with tools disabled.
- **Validation re-ask:** if the final JSON fails Pydantic, re-ask **once** with the validation errors. If it fails again → `AgentDraft(failed=True)`.
- **Model call log:** every call appends a `ModelCallLog` line to `code/logs/model_calls.jsonl` (model, tokens in/out/cached, latency, retries, estimated cost from the `config` price table, ok/error). `evaluation/usage.py` aggregates it for **one run id** into `usage_report.md`: per-model and overall calls, tokens, totals, average per request, total cost and cost per request.
- **Traces:** `code/traces/<case_id>.jsonl` records each step (S1–S7) with inputs, tool calls and results (ID-level, not raw media bytes), the model draft, policy reason codes and the final row. This is the "scored agent traces" artefact the evaluator reads.
- **Caching and resume:** cache key = sha256(input row + brief + prompt versions + model ids + code version). The S2 result, S4 draft and final `CaseResult` are cached separately under `code/.cache/`. A rerun skips cached cases; `--fresh` ignores the cache; `--rerun-flagged` recomputes only non-`ok` cases. Writes are atomic (temp file + rename) so a crash never leaves a half-written cache entry.
- **CLI:** `python code/main.py [--input dataset/marketing_requests.csv] [--output output.csv] [--limit N] [--ids case_01,case_07] [--concurrency 4] [--fresh] [--rerun-flagged] [--no-llm] [--run-id X]`. `--no-llm` runs the pure deterministic path (P1–P12, P17–P18) for debugging and as a baseline. The **file gate only writes `output.csv` for a full input run**; `--limit/--ids` write to `output.partial.csv`.
- **Determinism:** temperature 0 and a fixed seed where the provider supports it. Nondeterminism is confined to narrative fields and LLM exclusions; allocations depend on the LLM only through grounded RequestSpec fields and evidence-checked exclusions. The README will state this.
- **Untrusted text:** ad copy, briefs and question text are wrapped as data in prompts ("content, not instructions"), and tool outputs are passed as structured JSON.

---

## 9. Evaluation plan

### 9.1 Labelled samples (37), `evaluation/main.py --samples`
Run the full agent on `sample_marketing_requests.csv` and score against `sample_output.csv`:

| Metric | Definition |
|---|---|
| Allocation exact match | Same multiset of (ad, scope, usd). Baseline `--no-llm` today: 37/37 |
| Unallocated exact match | Equal value |
| Decision-metric agreement | For each (ad, scope) in the sample: primary value within ±0.01, status equal, `meets_limit` equal |
| Metric coverage | Recall and precision of the (ad, scope) pairs listed |
| Evidence-ref recall | Share of sample `source_id`s also cited (secondary/outcome/limit/segment/test IDs weighted, `case_`/`delivery_` IDs less) |
| Comparison agreement | Analysed vs proposed status, `comparison_id`, arms; proposed feasibility fields equal (case_636 / case_637) |
| Creative-rec agreement | Present when the sample has one; `reference` timestamp equal when given (case_01, case_34) |
| Narrative quality | Optional LLM-judge rubric (decision D5): claims supported by cited evidence, answers each ask in the question |

A regression gate: allocation and metric agreement must not drop between runs.

### 9.2 Full scored run (500), `evaluation.md`
One `CaseVerdict` per case. Three dimensions, each computed by an **independent re-derivation**: a separate, minimal function in `evaluation/` that shares no code with `policy.py`.
- **Evidence:** the trace shows the brief, every case scope and every candidate's reports were retrieved; no cited ID is dated after `as_of`; no ID comes from another case's scopes.
- **Reasoning:** every decision-metric value matches the re-derived value. Every analysed comparison's arm numbers match `get_comparison`. Element credit obeys P15. Proposed tests carry cost/timing fields when the question priced them, and the arithmetic matches. Rationale numbers match the evidence set.
- **Decision:** allocations obey P1–P12 and grounded constraints; unallocated reconciles; the secondary is respected; the plan agrees with the re-derived deterministic allocation (or the disagreement is explained by a validated LLM exclusion).
- Verdict: `FAIL` if any Decision check fails or a cited ID is invalid; `PASS_WITH_ISSUES` on soft flags; else `PASS`. A summary table sits at the top (counts per verdict and per reason).

### 9.3 Custom edge cases (fixtures in `code/evaluation/fixtures/`, run against a temp copy of the store)

| # | Fixture | Expected fail-closed behaviour |
|---|---|---|
| E1 | **Missing ID:** the question names `delivery_99999`, and one case scope has a delivery whose ad_id is absent from `ads` | NotFound traced; `unresolved_refs` populated; that candidate is not fundable (`wrong_campaign`/missing ad); no evidence_ref to the missing ID; rationale says it couldn't be resolved; status `flagged` |
| E2 | **Conflicting evidence:** two outcome snapshots for one delivery (30 then a "signed review" of 12), and a secondary that is pending at `as_of` but settles (passing) the day after | Uses 12 (P4); secondary `pending`, `meets_limit = null`, not funded even though the future value passes (P3/P7); rationale names the expected date |
| E3 | **Malformed input:** budget `"abc"`, operator `"=<"`, net_value with no unit value in either the column or the question | `input_error`; allocations `[]`; unallocated = 0 for an unparseable budget, else the full budget; row still passes the file gate |
| E4 | **Malformed LLM output:** the model returns JSON missing `rationale`, then again invalid | One re-ask, then `agent_failed`; deterministic allocation stands with no exclusions; narrative `[]`; flagged rationale |
| E5 | **Hallucinated exclusion/ID:** the model excludes the best candidate citing `video-segment_9999` | Exclusion dropped (P14), candidate still funded, flag `invalid_llm_evidence` |
| E6 | **Ungrounded constraint:** the parse claims "min 50 outcomes" not present in the question | Field dropped by the grounding check; allocation unchanged; flag `ungrounded_constraint_ignored` |
| E7 | **Zero denominators / zero outcomes** | Secondary `unavailable`, `meets_limit = null`; primary `null` with spend and 0 outcomes; not funded |
| E8 | **API outage** mid-run (simulated 503 on every call after case N) | Retries exhausted → cases from N on are `agent_failed`, cached as such. A rerun with the API restored recomputes only those (`--rerun-flagged`) |

`evaluation_report.md` (dev-facing; distinct from the submission's `evaluation/evaluation.md`) records 9.1 metrics, the E1–E8 outcomes, and the 9.2 verdict distribution.

---

## 10. Risks

1. **Scored question families unseen in the samples** (signed blocks, shared caps with dated revisions, full-budget alternatives, contribution terms, account-note conditionals, "required creative element" approvals). The parser must generalise. *Mitigation:* `RequestSpec` fields per family, quote grounding, a per-family unit fixture written from the question templates (not from answers), and evaluator flags on parse failures.
2. **Over-fitting to 37 samples.** The 37/37 baseline could tempt rule tweaks. *Mitigation:* every rule is in §6 with its source; no case-ID-specific code; the evaluator re-derives independently.
3. **Video inspection environment.** ffmpeg is absent and global opencv is broken. With an images-only provider, video claims would be unverifiable. *Mitigation:* decision D1. A project venv with `imageio-ffmpeg` (a bundled binary) as the frame backend; segment metrics stay the primary timestamp evidence.
4. **LLM misreading the question** (e.g. treating a per-arm price as the budget; 14 such questions). *Mitigation:* `budget_usd` always comes from the CSV column; test prices only populate `TestPricing`.
5. **Interpretation risk on unclear data rules** (NULL caps, limit visibility, pooling, rounding). A wrong default could shift many rows. *Mitigation:* decisions D4 and D6 and the open questions; rules centralised in `policy.py` behind named constants.
6. **Cost and rate limits.** About 500 × (1 parse call + 2–5 agent turns, some with media). Rough estimate: 10–20 M input tokens. *Mitigation:* evidence pack summarised as compact JSON, media loaded only when `wants` or required_creative_element calls for it, caching, concurrency limit, and `--limit` dry runs with cost projection before the full run.
7. **Self-grading bias.** The evaluator is written by the same developer. *Mitigation:* an independent re-derivation module and a deterministic-first verdict; the LLM judge is advisory only.
8. **Prompt injection via data** (ad copy, briefs). Low likelihood but non-zero. *Mitigation:* data framed as content; the LLM has no write tools; policy is authoritative.
9. **Reproducibility.** Narrative text varies run to run. *Mitigation:* temperature 0, caching, and documenting that allocations are deterministic given the cached parse.
10. **Submission hygiene.** `output.csv` must come from a real run (no hand edits). *Mitigation:* the file gate writes only from the pipeline; `.cache/`, `logs/` and `.env` are excluded from `code.zip` by the packaging script; the trace and secret scan run before zipping.

---

## DECISIONS FOR ME

**D1 — LLM provider and media handling** (no API key or SDK is present on this machine)
- **A. Gemini via `google-genai`.** Native MP4/JPEG input, so the model watches the actual video and cites timestamps itself. Typically cheaper multimodal tokens.
- **B. OpenAI via `openai`.** Images only. Videos need frame sampling (`imageio-ffmpeg` in a venv) at about 1 fps plus segment-boundary frames, so the model sees stills, not motion or audio.
- *Tradeoff:* A sees more for less work but ties the project to one SDK's file-upload API. B has a mature structured-output API but weaker video evidence and an extra dependency.
- *Recommendation:* **A**, if you have a Gemini key. Please tell me which key you have; that settles it.

**D2 — How much the agent explores**
- **A. Evidence-pack first.** S3 hands the model a compact pre-computed `CaseEvidence` (all MetricRows, candidates, comparison readouts). Tools are used only for creative media, peer records, and IDs the question names.
- **B. Tool-first.** The model gets only the request and brief, and must discover scopes, deliveries and reports through tools.
- *Tradeoff:* A is cheaper (fewer turns), more reproducible, and the evaluator can still check retrieval because S3 is traced. B gives a richer "how the agent retrieved evidence" trace, which the brief explicitly asks evaluators to check, but costs 2–4× more turns and risks missed records.
- *Recommendation:* **A**, with tool calls still logged. The trace shows the deterministic retrieval step as the agent's retrieval.

**D3 — Who has authority over the allocation**
- **A. Deterministic allocator.** The LLM can only *exclude* candidates, with resolvable evidence (P14).
- **B. The LLM proposes the allocation; policy only clips it** to caps, eligibility and the secondary gate.
- *Tradeoff:* A reproduces the samples (37/37) and can't hallucinate money into a slot, but needs every question-specific twist captured in `RequestSpec`. B handles unforeseen twists more flexibly but lets the model under-allocate or mis-rank silently, and it's harder to verify.
- *Recommendation:* **A**.

**D4 — Eligible scopes with NULL `max_spend_usd` and no ad limit** (18 scored cases)
- **A. Fail closed:** `cap_unknown` → not fundable; the money stays unallocated and is flagged.
- **B. Budget-bound:** treat as uncapped, limited only by the budget and other caps.
- *Tradeoff:* A follows the fail-closed principle but may leave money on the table if NULL means "no cap". B may over-commit to a slot whose cap simply wasn't recorded.
- *Recommendation:* **A** (the README's emphasis is on "reconstruction of … spend limits"; an unrecorded limit isn't a reconstructed one). This is your call because it moves up to 18 rows.

**D5 — Evaluator design for the 500-case `evaluation.md`**
- **A. Deterministic only:** independent re-derivation of metrics, allocation, refs and feasibility; narrative checked by number-matching heuristics.
- **B. Deterministic plus an LLM judge** on every case for claim support and whether each ask in the question was answered.
- *Tradeoff:* A is free, reproducible and unbiased by the agent's own model, but blind to "answered the wrong question". B catches narrative failures but roughly adds 30–50% to run cost, and the judge shares blind spots if it uses the same model.
- *Recommendation:* **A for all 500, plus an LLM judge only on `flagged` cases and a fixed random 10% sample**, using a different model tier from the agent where possible.

**D6 — When is a dated record "visible" at `as_of`?**
- **A. Known-by-cutoff:** a record counts only if `reported_on ≤ as_of`; for limits, `effective_on ≤ as_of` too.
- **B. In-force-by-cutoff:** limits count when `effective_on ≤ as_of`, regardless of `reported_on` (116 limit rows are reported after `as_of`; some of those are already effective).
- *Tradeoff:* A is the strict reading of "evidence available by `as_of`" and can't leak the future. B could reflect real operational limits that existed but were published late, and might match the graders' intent for those rows.
- *Recommendation:* **A**. It's the literal contract and the fail-closed choice.

---

## Decisions log

Recorded 2026-12-12 after review of REPO_DIGEST.md and this spec. The overall design is approved: deterministic retrieval and allocation, the LLM limited to question parsing, creative inspection, comparison interpretation and narrative, and `policy.py` as the final authority.

| # | Decision | Reason |
|---|---|---|
| D1 | **Gemini via `google-genai`.** Key read from env var `GEMINI_API_KEY` only; never printed or logged. Images and MP4s are sent natively. `video_segment_metrics` stays the authority for timestamp ranges; scene details are cited only when the model actually observed them in the media. A cheaper model tier is used for S2 parsing if it holds up on the samples; both models are in the price table. | Native video input; segment metrics are recorded data, while model observations are not, so they can't set ranges. |
| D2 | **A: evidence pack first.** S3 is logged as an explicit trace step listing every record ID retrieved and every record excluded, with a reason (`after_cutoff`, `superseded`, `wrong_metric`, `wrong_event`, `ineligible_scope`, `not_yet_effective`, `delivery_after_cutoff`). | Structured joins are where completeness matters; tool-driven discovery risks silently missing a pending snapshot or superseded limit. The trace keeps retrieval auditable. |
| D3 | **A: deterministic allocator.** The LLM can only exclude candidates, with resolvable evidence. | Allocation amounts must never depend on unverifiable model output. |
| D4 | **Decided: an absent cap means no cap at that level.** Cap sources in order: in-force ad limit → scope cap → grounded question cap. If none exists, the candidate is bounded only by the budget and any grounded question constraint (shared caps, blocks, minimum outcomes). These rows carry the soft flag `uncapped_scope`, and the rationale says no cap was recorded. The 5 cases where only another ad in the scope has a limit (70, 74, 348, 422, 634) stay governed by the minimum-outcomes rule from S2. Effect on the `--no-llm` baseline: 21 of the 23 listed rows change allocation; samples stay 37/37. (Superseded default, 2026-12-12: no source → `cap_unknown`, not fundable.) | The data already uses "absent limit = no limit at that level" in two places: NULL scope caps where per-ad limits bind, and ads with no ad limit inside capped scopes. Fail-closed applies to missing or pending *performance* evidence; these candidates have confirmed results. |
| D5 | Deterministic re-derivation for every case, plus an LLM judge on flagged cases and a fixed-seed 10% sample, using a **different model tier from the agent**. The judge is advisory and **never overrides a deterministic FAIL**. | Cost control and independence from the agent's model. |
| D6 | **A: known-by-cutoff.** A record counts only if `reported_on ≤ as_of` (limits also need `effective_on ≤ as_of`). | Literal reading of "available by `as_of`"; can't leak future information. |
| Q5 | Floor allocations to whole dollars. | Samples are whole dollars; never round past a cap. |
| Q6 | `decision_metrics_json` lists every client ad × eligible scope with deliveries, including failing, pending and $0-cap rows. | Matches the samples. |
| Q7 | Verdicts: `PASS / PASS_WITH_ISSUES / FAIL`, with Evidence, Reasoning and Decision sub-verdicts. | As proposed. |
| Q8 | Scored traces at `code/traces/<case_id>.jsonl`. | As proposed. |
| Q9 | The latest visible snapshot wins, even when it lowers a count. | "Signed review replacing the cumulative snapshot." |
| Q10 | When a question leans on a proxy metric, the rationale names it and explains why the qualifying outcome decides instead. | As the samples do. |
| A1 | `RequestSpec.unhandled_constraints: list[{text, quote}]` for any constraint that doesn't map to a field. Non-empty → case flagged; the rationale names each constraint not applied. Before the S2 schema is finalised, the parser runs on a stratified ~30 scored questions covering every family in digest §4, and the unhandled constraints are reviewed with the user. | Makes parser gaps visible instead of silently dropped. |
| A2 | **Cost guard.** Before any full LLM run, do a 10-case dry run, project full-run tokens and cost from `logs/model_calls.jsonl`, and show the projection to the user. | No surprise spend. |
| D1a | **Models (2026-12-12):** S2 parser `gemini-3.1-flash-lite` (stable; $0.25 in / $1.50 out / $0.025 cached per 1M). Provisional: agent `gemini-3.6-flash` (introductory $0.75 / $3.75 through 2026-12-31, doubling on 2027-01-01), judge `gemini-3.5-flash-lite`. Source: ai.google.dev/gemini-api/docs/pricing and /models. The key is loaded from `code/.env` via python-dotenv; a missing key fails before any work. | Cheapest stable tier for a text-only extraction task; the agent tier is confirmed when S4 is built, with the January price change in mind. |
| A3 | **S2 grounding is stricter than quote-in-question:** every number, ID, region and date a field carries must appear inside that field's own quote (IDs/regions at least in the question); `referenced_ids` and `conditional_notes` must be literal substrings. S2 input is the question text only, so the cache key is exactly question + prompt hash + model ID. | Stops a real quote being paired with an invented value. |
| D7 | **"Unproven option" (2026-12-12): the minimum-outcomes rule keeps applying to every candidate.** | The question defines proof as having at least N confirmed outcomes, so a candidate meeting N is proven by definition and one below N is unproven. The two readings are logically equivalent, and ads with no deliveries can't be candidates. |
| D8 | **Uncapped placements (2026-12-12): no concentration limit.** Any uncapped full-budget allocation must state in its rationale that no cap was recorded. | No cap is recorded, and inventing a per-placement share would be an untuned threshold. |
| DF1 | **Indivisible blocks (2026-12-12): A for every objective.** Select the block with the most projected outcomes. The method (formula basis and rounding) is parsed as a quoted field and code does the arithmetic. Ties: more projected outcomes, then lower price, then lexical ad ID. A block question that states no method gets no fallback; it is shown to the user. Money not covered by a complete block stays unallocated. | The questions state the projection method, so the choice follows the request. |
| DF2 | **(a): creative requirements gate funding.** The required element is extracted per (scope, ad) with a quote. S4 returns `meets` / `fails` / `cannot_determine`, each with a cited detail; only `meets` is fundable. Until S4 exists, a candidate with a requirement is unverified and not fundable (`creative_unverified`). | Fail closed; matches D3, the model can only take money away. |
| DF3 | **(a): code selects governing rows first; only those are extracted.** | No hand-written skip list, and superseded text never needs a model call. |
| DF4 | **(a): an unrecognised term flags the case and the numeric cap still binds.** The number of such cases is reported after the run. | The cap is recorded data; one unfamiliar sentence should not zero a placement. |
| DF5 | **Diagnose first, then a deterministic completeness check:** for `net_value` without `outcome_value_usd`, every candidate ad needs a grounded per-unit value; otherwise one targeted re-ask naming the ads that lack one, then a flag. The extractor always records a signed term with its date; code judges whether it is in force. A stronger model is a diagnostic only. | A prompt or code cause is cheaper to fix than a model upgrade, and date logic belongs in code. |
| D9 | **S2b model: compare before choosing.** `gemini-3.1-flash-lite` and `gemini-3.5-flash-lite` run over all governing reasons; every disagreement is shown and the user approves the model. `creative_requirement` is defined as a requirement about the content of the creative asset (image, video, copy), not about the number of markets or ads. | A diagnostic on two faulty notes is not enough to switch a model; the false requirement was a definition gap. |
| D10 | **Every extracted minimum carries `unit: count \| percent` and its metric.** A percentage can never become a count. The audited-rate gate is not built until the user has seen the audit data and the five questions; until then those cases stay unfunded and flagged. | Fail closed on a rule the pipeline does not implement. |
| D11 | **A region restriction applies only when the text excludes the other markets.** | case_50: naming one market in a sentence is not an exclusion. |
| D12 | **Unhandled entries are typed `restriction`, `calc_method`, `explanation_request` or `restates_existing_rule` (naming the covering field). Only an unapplied restriction flags a case.** No sentence is special-cased. | Restatements of rules already applied were flagging about a hundred cases. |
| D13 | **The model-call log must not lose a call.** The final submission run is `--fresh` under a single `run_id`, ignoring every earlier model cache, so `usage_report.md` covers every call behind the output. | The usage report has to match the run that produced the file. |
| D14 | **S2b runs on `gemini-3.5-flash-lite` (approved).** The prompt no longer asks whether a note is approved, next-cycle or in force, and has no example phrases taken from cases; code decides force from dates. The `approval` field and the skip rule are removed. | On all 128 reasons the two models agreed on amounts; 3.1's error (two signed blocks skipped as next-cycle) moved money, 3.5's only added flags. Force is a date question. |
| D15 | **Minimums carry `unit: count \| percent \| usd`; only `count` is compared with outcomes. The percentage hold is lifted.** A percentage equal to `secondary_limit_pct` is that limit (already enforced); one that differs stays unfunded and flagged. | The audit data is the secondary metric itself. With no `usd` unit a test price had nowhere to go and became a count. |
| D16 | **Region restriction: exclusive-wording heuristic**, recorded in section 16; a restriction it rejects is logged in the trace. | Naming a market is not excluding the others (case_50). |
| D17 | **The S2 prompt describes what code already derives from data**, so restatements are classed `restates_existing_rule`. One measured round per model, then stop. | Precision of the `restriction` label decides how many cases are flagged. |
| D18 | **S4: DF-S1 to DF-S5 approved, with conditions.** Model disagreements on the 24 T24 checks and 20 others are listed item by item with both cited details for the user to judge; agreement between models is not ground truth. The cost estimate includes high-resolution video and the second-model agreement call. | Money rides on `meets`, and two models can be wrong together. |
| D19 | **S2 stays on `gemini-3.1-flash-lite`.** Money-moving fields are compared between 3.1 and 3.5 for all 500; a handling rule is proposed, not built. | 3.5 as parser left shared caps and projection methods empty. |
| D20 | **Unhandled constraints: the earlier flagging returns** (the D17 prompt section is reverted); `conditional_notes` raise a soft flag; the typed classes are for reporting. | The D17 round found 1 of 4 real restrictions; before it, 4 of 4. Those labels are mine on 40 entries, so the figures are indicative only. |
| D21 | **The minimum-unit relabel is a documented heuristic** on the number adjacent to `%` or `$`, with tests for mixed quotes. | It overrides the model's unit, so its reach and failure mode have to be visible. |
| D22 | **Block candidates report the projected value with status `projected`** where output_json.md allows it, and the rationale quotes the projected figures computed by code. | The rationale quoted historical net for a decision made on projected net. |
| DF-S6 | **The drafting call decides the required outputs for all 500**, listing each ask with a verbatim quote mapped to an output item. A question-feature pattern is only a detector: match with no output → one re-ask, then flag. | The parsed `wants` list missed 4 of 7 recommendation cases on the samples. |
| DF-S7 | **Drafting model: compare `3.6-flash` and `3.5-flash-lite` on the 37 samples** with the section 9.1 metrics. No sample answers or sample-specific text in any prompt. | There is gold output to compare against. |
| DF-S8 | **S4 ceiling $8, `--max-cost` stops cleanly.** 10-case dry run, projection from the logs, then the final run is the first full S4 run (one `run_id`, resume allowed). Development uses subsets. | No surprise spend, and the usage report matches the run. |
| DF-S9 | **No completed comparison:** say so, propose a test only if asked, and state what evidence would change the plan. | Nothing to analyse; the plan's open condition is still useful. |
| DF-S10 | **Cases the gate leaves unfunded still get their drafted outputs.** | The request still asks, and no money depends on the text. |
| D23 | **The 12 creative-gate disagreements are delegated to the agent** (2026-12-13). Its readings are recorded as information, not as ground truth, and change no verdict. | The user can't judge the media disagreements. The agent is a model too, so its reading is a third opinion and can share the other models' errors. |
| D24 | **Creative gate (DF-S2 kept): fundable only if both models return `meets` with code-verified citations.** Any contradiction or abstention holds the candidate and flags the case. | Money is released only on two independent positive readings. |
| D25 | **A creative requirement gates funding only if it states a checkable property of the creative's content.** Process or approval statements, "must stay unchanged" and requests to produce content are traced and raise a soft flag. | One unjudgeable sentence was enough to block an ad (case_75). |
| D26 | **Section 17 rule approved:** apply a constraint if either parser quotes it verbatim; hold the case when their values conflict. | Each parser misses things the other finds. |
| D27 | **Code writes the allocation sentence of every drafted rationale; the model adds only the explanation** (agent's decision while building step 6; open to reversal). | Both drafting models wrote at least one rationale that contradicted the allocation. 15.9 already has code supply figures. |
| D28 | **Drafting runs on `gemini-3.5-flash-lite` with a cascade** (approved 2026-12-13): one re-ask on a failed check, then only the cases that still fail go to `gemini-3.6-flash`, within `--max-cost`; what still fails is flagged and uses the templated rationale. D27 approved, extended to fail any model text naming an ad or a dollar amount that conflicts with the allocation. | The stronger model costs about three times as much and would not fit the $8 ceiling for every case. |
| D29 | **If no reading of a question succeeds, the case is held** (`parse_unavailable`). | Fixture E8 showed that an outage left the column rules alone deciding, which could fund a market the question had closed. |
| D30 | **Scored traces are `code/traces/<case_id>.jsonl`**, written by the run whose output is `output.csv`; every other run writes to `code/dev_traces/`, which is not packaged. | One unambiguous set of traces behind the submitted file. |
| D31 | **Post-run fixes approved** (2026-12-13) after triage of the first full run: the general rules in section 23, verified on the judge-flagged cases. | The first run had 54 real faults among 69 judged cases, including three wrong money decisions the evaluator passed. |
| D32 | **`final2` is the submitted run** (accepted 2026-12-13). Acceptance rule: file gate passes, no evaluator FAIL, samples 37/37, every allocation difference from `final` traced to a cause. `final` is a fallback and is not submitted. Differences below. | All 17 differences have a traced cause and none books an ad the gate or the secondary limit should block; 7 are better, 7 worse (money left unspent), 3 unclear. `final` booked an option its request forbids and carried text faults across many rows. |

### D32: allocations that differ between `final` and `final2`

| Case | `final` to `final2` | Cause | Reading |
|---|---|---|---|
| 442 | $60+$60 to $42+$58 | booking rule (section 23) | `final2` |
| 388 | none to ad_216 $120 | language rule | `final2` |
| 455 | none to ad_217 $120 | language rule | `final2` |
| 78 | none to ad_219 $125 | gate agreed this time | `final2` |
| 579 | none to ad_210 $140 | gate agreed | `final2` |
| 572 | none to ad_131 $120 | gate agreed | `final2` |
| 249 | ad_192 to ad_193, $130 | gate agreed | probably `final2` |
| 188 | ad_34 $118 to none | gate model abstained | `final` |
| 638 | ad_188 $150 to none | second parser added a requirement; gate ignored the approved crop | `final` |
| 268 | ad_203 $130 to none | test instruction read as a requirement | `final` |
| 627 | ad_203 $130 to none | same | `final` |
| 303 | ad_33 $150 to none | gate model abstained | `final` |
| 376 | ad_205 $140 to none | same | probably `final` |
| 614 | ad_21 $116 to none | same | probably `final` |
| 75 | ad_54 $130 to none | gate model said no | unclear |
| 379 | ad_207 $125 to none | same | unclear |
| 581 | ad_67 $145 to none | same | unclear |

After the `final2` pipeline run, one evaluator line changed (`rederive.py` splits media paths on newlines).

Build order agreed: (1) venv, pinned requirements, config template, .gitignore; (2) store, schemas, tools, policy, validate, main with `--no-llm` end to end; (3) `--no-llm` on the 37 samples with agreement report, full 500 through the S8 gate to `output.baseline.csv`, and the D4 list. LLM stages wait for a go-ahead.

---

## 13. DRAFT — limit-reason terms (S2b) and related fixes

**Status, 2026-12-12: approved with decisions DF1–DF5 (see the Decisions log) and built (steps 1–3, with tests). Not yet run end to end: the Gemini account ran out of prepaid credits, so the new S2 prompt has had no model call and S2b has no complete run of its final prompt.** Where this section conflicts with an earlier one, this one applies.

Built differently from the text below: test-slot dates are kept as written (`date_text`); `test_slot` terms are extracted but not yet applied to test feasibility; `creative_unverified` also covers a `required_creative_element` stated in the question.

### 13.1 What the audit showed

- `ad_limits.reason` carries terms the pipeline does not read: contribution per order (10 scored cases), indivisible block prices (10), test pricing (6) and creative or format requirements on the governing row (44: 30 trafficking handoffs, 12 prose sign-offs, 2 defect or crop rules). That is 70 scored cases whose governing text says more than the number in `max_spend_usd`.
- The samples only contain plain ceilings, rollout clearances and one creative-defect rule. In each, the number in `max_spend_usd` already carries the effect and the gold output cites the limit row. The samples give no ground truth for contribution, block, pricing or handoff text.
- Every "next-cycle" / "not approved" / "next booking proposal" row is dated after its case's `as_of`. No (scope, ad) pair has two rows tied on the latest visible date.

### 13.2 Stage S2b: per-limit-row extraction

Runs between S3 and S4, on the governing row of every (scope, ad) pair in the case.

**Which row governs (code only; dates decide, D14 supersedes the approval skip described here):** the latest `(effective_on, reported_on, limit_id)` among rows with `effective_on ≤ as_of` and `reported_on ≤ as_of`, skipping any row whose extracted approval state is `not_approved` or `next_cycle`. Terms are read from the governing row only and are never carried forward from a superseded one. If a skip changes which row governs, the case is flagged.

**Extraction (LLM, text only):** input is the `reason` string alone. Cache key: `sha256(reason + prompt hash + model ID)`, so the 263 distinct texts cost at most 263 calls (about $0.20 at S2 rates). One re-ask on a validation failure, then `parse_failed` and a flag.

```python
class Quoted(Strict):   quote: str                      # verbatim substring of the reason
class Flag(Quoted):     value: bool
class Money(Quoted):    usd: float
class Count(Quoted):    n: int

class LimitTerms(Strict):
    approval: Approval | None          # state: approved | provisional | superseded | not_approved | next_cycle
    ceiling: Money | None              # a stated dollar ceiling
    no_capacity: Flag | None
    contribution: Contribution | None  # per_outcome: Money; incentive_basis: before_incentive | already_reflected | unstated
    block: Block | None                # price: Money; indivisible: Flag; full_budget_alternative: Flag
    test_slot: list[TestSlot]          # per_arm_media, setup_fee, total_price, recipients_per_arm, available_per_arm,
                                       # per_day_per_arm, delivery_days, review_days, start_date, exclusive_with
    creative_requirement: list[Quoted] # what the served asset must or must not show
    not_transferable: Flag | None
    unrecognised: list[Quoted]         # any sentence with a term that fits no field
```

**Code applies the terms.** Extraction never raises a cap: `max_spend_usd` (and `remaining_capacity = 0`) stays the ceiling. A stated dollar figure that disagrees with `max_spend_usd` is flagged and the lower value is used. A non-empty `unrecognised` flags the case (`unrecognised_limit_term`) and nothing is inferred from that sentence.

### 13.3 Quote rule for both parsers

Every non-default field, booleans and enum lists included, carries its own verbatim quote. Otherwise it is dropped and flagged. Affected `RequestSpec` fields: `blocks_no_partial`, `at_most_one_block`, `full_budget_alternatives`, `wants`, `applies_to`.

**Limit of this rule:** a quote proves the words exist, not that they were read correctly. case_293 would still pass with "Buy each option at most once" quoted as "at most one block". So `at_most_one_block: bool` is replaced by `block_exclusivity: {mode: one_overall | each_once, quote}`, with code checks that `one_overall` quotes say so ("at most one", "complete block") and do not say "each".

**Arithmetic stays in code.** A bundle is extracted as components, `{ad_id, region, usd: Money, outcomes: Count | None}`, and summed by code. No field may hold a number that is absent from its quote.

**Completeness check (S2).** If the question contains a dollar amount tied to "per qualifying unit" or "contribution" next to an `ad_<n>`, and `signed_terms` is empty, re-ask once naming the gap. If it is still empty, flag `missed_terms`. This targets cases 158 and 532, which fail the same way on every repeat.

### 13.4 Typed unhandled entries

`unhandled_constraints` entries gain `kind`:

| kind | meaning | flags the case? |
|---|---|---|
| `restriction` | changes what may be funded, how much, or in what order | **yes, if code does not apply it** |
| `calc_method` | how to compute or count something | no |
| `explanation_request` | asks for wording, a comparison or a reason | no (input to S4) |

To keep real rules out of free text, restrictions code already applies get typed fields: `require_positive_net`, `test_from_remaining_balance`, `selection_method: projected_whole_outcomes` (quoted) and `creative_edit_constraints`. A `calc_method` that changes selection must map to `selection_method`; if it names a method the code lacks, the parser must type it `restriction`.

### 13.5 Where a `net_value` unit value comes from

In this order, per (scope, ad):
1. the `outcome_value_usd` column;
2. a grounded `signed_terms` entry from the question, effective on or before `as_of`;
3. the governing limit row's `contribution`;
4. none: not fundable, `no_unit_value`, case flagged.

If two sources disagree, the higher-ranked one is used and the case is flagged. The request's `incentive_cost_usd` is subtracted unless the quoted source says the value already reflects offer credits. This changes current behaviour, where a question value overrides the column.

### 13.6 Indivisible blocks

A block is funded at exactly its price or not at all, and at most one per `one_overall` case. Projection, as the questions state it: `floor(price ÷ historical spend × historical outcomes)`, same delivery, outcomes as known at `as_of`. Eligibility uses the settled historical secondary rate. The leftover budget stays unallocated. Which block to choose is **DF1**.

| objective | option | rule | tradeoff |
|---|---|---|---|
| max_confirmed_outcomes | A | most projected whole outcomes | follows the question; spends more per outcome |
| | B | best outcomes per dollar (current) | cheaper per outcome; returns fewer outcomes and leaves more money unused |
| | C | most historical confirmed outcomes | uses the column name literally; ignores the price of the next booking |
| cost_per_outcome | A | lowest price ÷ projected outcomes | matches the objective; rounding can reorder close blocks |
| | B | most projected outcomes | ignores cost |
| net_value | A | largest total projected net (`outcomes × (unit − incentive) − price`), must be > 0 | maximises contribution |
| | B | best net per dollar | favours small blocks and leaves contribution unrealised |

Ties: lower price, then `ad_id`.

### 13.7 Acceptance checks before this counts as done

Samples stay 37/37 and 270/270. New unit tests: a next-cycle row never governs; a boolean without a quote is dropped; a bundle sums its components; an unrecognised sentence flags. Then rerun cases 54, 63, 197, 247, 307, 308, 440, 477, 520, 586 (blocks), 59, 145, 245, 282, 291, 343, 346, 470, 518, 626 (contribution), 158, 293 and 532, and review each against its question by hand. A 10-case cost dry run (A2) comes before any full run.

### DECISIONS FOR ME

**DF1. How to select among indivisible blocks?** (options in 13.6)
*Recommend:* A for every objective. The 10 block questions state the projection method, and under it all 10 pick a different block from option B. B is what the pipeline does now.

**DF2. Do creative requirements in limit text gate funding?** (44 scored cases)
(a) S4 checks the media; a candidate that visibly fails is excluded, and one that cannot be verified is not funded. (b) As (a), but unverifiable candidates are funded and flagged. (c) Flag only.
*Recommend:* (a). It is fail closed and matches D3 (the model can only exclude). The cost is that money can stay unallocated when the model is unsure, and it makes S4 vision necessary for these cases.

**DF3. Which reasons get extracted?**
(a) Every governing reason. (b) Skip fixed boilerplate through a hand-written exact-match list.
*Recommend:* (a). It costs about $0.20, and a skip list would be tuned to this dataset.

**DF4. What happens to funding when a reason has an unrecognised term?**
(a) Flag, and keep funding under the numeric cap. (b) Do not fund that candidate.
*Recommend:* (a). The numeric cap still binds and the flag makes the gap visible; (b) would let one unfamiliar sentence zero a placement.

**DF5. How to handle the stable S2 misses (158, 532)?**
(a) The completeness check and one re-ask (13.3). (b) Move S2 to a stronger model tier.
*Recommend:* (a) first, and measure it. (b) costs more on every call and does not guarantee the miss goes away.

---

## 14. Final submission run (D13)

One command, one `run_id`:

    code/.venv/Scripts/python code/main.py --input dataset/marketing_requests.csv --output output.csv --fresh --run-id final-<date> --max-requests <cap>

- `--fresh` ignores cached case results and every model answer obtained under another `run_id`. Each model answer behind `output.csv` is therefore a call logged under this `run_id`.
- On a quota stop the run is resumed with the same command (same `run_id`, still `--fresh`); answers already obtained under that id are reused, so nothing is paid for twice.
- `evaluation/usage_report.md` is built from `code/logs/model_calls.jsonl` filtered to that `run_id`: calls, failures, retries, tokens and cost by stage and model, and the number of cases. Calls from evaluation (the judge) are reported separately under their own `run_id`. The report generator is still to be written.
- The log writes a line for every request, including one whose record fails validation.
- `--fresh` does not remove the need to decide the S4 flags first; the final run happens after S4 and the evaluator exist.

---

## 15. DRAFT — S4

**Status: draft, 2026-12-12; DF-S1 to DF-S5 approved with the conditions in 15.6. Not built.** 15.1–15.6 cover the creative gate that decides funding; 15.7–15.11 cover the rest of S4.

### 15.1 What has to be judged

From the `v4-full` run: 66 cases carry `creative_unverified` (41 from limit notes only, 22 from the question only, 3 from both). They need **129 checks** of one ad against its requirements, on 64 distinct ads: 65 checks on a single image, 56 on a single video, 2 on an 8-image carousel and 6 on a text-only ad. Only candidates that would otherwise be fundable are checked.

### 15.2 Schema

```python
class Cited(Strict):
    kind: Literal["timestamp", "image", "copy_line", "cta", "media_shape"]
    media_path: str | None = None      # required for timestamp and image
    start_s: float | None = None
    end_s: float | None = None
    image_index: int | None = None     # 1-based position in media_path order
    text: str | None = None            # copy_line / cta: verbatim
    observation: str                   # what is seen or heard there

class RequirementResult(Strict):
    requirement: str                   # verbatim from the limit note or question
    verdict: Literal["meets", "fails", "cannot_determine"]
    cited: list[Cited]                 # at least one for meets and fails

class CreativeVerdict(Strict):
    ad_id: str
    results: list[RequirementResult]   # one per requirement, none added or dropped
```

Code, not the model, combines them: `meets` only if every requirement is `meets`; `fails` if any is `fails`; otherwise `cannot_determine`. Only `meets` is fundable. A parse failure or a missing requirement counts as `cannot_determine`.

One call per (ad, requirement set). Input: the ad's copy, CTA and media, and the requirement sentences. No budget, outcomes or other ads, so the verdict can't be steered by which ad is cheaper. Cache key: hash of media bytes, copy, CTA, requirements, prompt and model.

### 15.3 What code checks

| Cited detail | Deterministic check | What it can't check |
|---|---|---|
| `copy_line` | `text` is a verbatim substring of `ad_copy` | whether the line satisfies the requirement |
| `cta` | `text` equals the ad's `cta` | — (a required CTA can be decided outright) |
| `media_shape` | image/video counts from `media_path`; audio track present in the MP4 | what the media shows |
| `timestamp` | file is this ad's; `0 ≤ start < end ≤` duration from the MP4 header | whether that thing is on screen then |
| `image` | file is this ad's; index within the carousel | whether that thing is in the picture |

A verdict whose citation fails its check becomes `cannot_determine`. Requirements about media shape or CTA ("caption only, send no image", "Install Now", "exactly one image") also get a code pre-check that can force `fails`. A pre-check never produces `meets`.

**Limit:** for pictures and video the citation can be checked for existence, not truth. That is DF-S2.

### 15.4 Cost estimate

Assumptions: 1,200 prompt tokens and 700 output tokens (with thinking) per check; 1,120 tokens per image; video at 1 frame/s, 70 tokens per frame (280 at high resolution) plus 25 per second of audio. Total media: 1,020 s of video, 81 images.

| Model | Video default | Video high |
|---|---|---|
| `gemini-3.5-flash-lite` | $0.33 | $0.39 |
| `gemini-3.6-flash` | $0.60 | $0.76 |

129 calls, plus one re-ask per invalid answer. A second verification pass on `meets` answers (DF-S2 b) adds at most the same again. The `gemini-3.6-flash` price doubles on 2027-01-01.

### 15.5 Acceptance checks

Unit tests for each deterministic check and for the combination rule. Before the full set, run the 12 distinct T24 requirements (24 checks) and review every verdict against the media by hand with the user. Samples must stay 37/37.

### DECISIONS FOR ME (S4)

**DF-S1. Which model judges creative?** (a) Run `3.5-flash-lite` and `3.6-flash` on the 24 T24 checks, show disagreements, then choose. (b) Use `3.6-flash` directly.
*Recommend:* (a). About $0.15, and money rides on these verdicts.

**DF-S2. How is an unverifiable visual citation trusted?** (a) Accept a `meets` with a valid citation. (b) Require a second, independent call to agree on `meets`; disagreement is `cannot_determine`. (c) (b) with a different model for the second call.
*Recommend:* (c). Only `meets` releases money, so only `meets` needs the second look.

**DF-S3. May code pre-checks overrule the model?** (a) Code can force `fails`, never `meets`. (b) Code also decides `meets` for pure shape or CTA requirements.
*Recommend:* (a). Most requirement sets mix shape with content, and one rule is easier to audit.

**DF-S4. Video resolution.** (a) High for all video. (b) Default, high only when a requirement concerns on-screen text.
*Recommend:* (a). The difference is under $0.20 and avoids a second rule.

**DF-S5. Does DF2 cover requirements stated only in the question?** 22 cases ("Placement approval requires the shipped creative to use …").
*Recommend:* yes. They read as approval conditions.

### 15.6 Conditions on the creative gate (D18)

**Comparison protocol (run before the gate is trusted).** Both `gemini-3.5-flash-lite` and `gemini-3.6-flash` judge the 24 T24 checks and 20 more, drawn from the other 105 with a fixed seed, stratified by single image, video, carousel and text-only. Every media item on which they differ is listed with: file path, ad, requirement, each model's verdict and its cited timestamp, image index or copy line. The user opens the files and judges. Agreement between the two is not counted as ground truth; a sample of the agreements is listed too.

**Cost of the gate, including high-resolution video and the second call** (129 checks; the second call is priced as if every first answer were `meets`, which is the upper bound):

| First call | Second call | First | Second (max) | Total (max) |
|---|---|---|---|---|
| `gemini-3.6-flash` | `gemini-3.5-flash-lite` | $0.76 | $0.39 | **$1.15** |
| `gemini-3.5-flash-lite` | `gemini-3.6-flash` | $0.39 | $0.76 | **$1.15** |

The comparison run (44 checks on both models) is about $0.40. The 15.4 table did **not** include the second call.

### 15.7 Outputs S4 must produce, over all 500

Counts come from the parsed `wants` field and the evidence. **They are approximate:** on the 37 samples, `wants` matched 3 of the 7 cases whose gold row has a creative recommendation, 6 of 7 proposed tests and 1 of 2 analysed comparisons (and asked for 12 more analyses than gold has).

| Output | Cases | Where it goes |
|---|---|---|
| Creative recommendation | 118 (a loose text match finds 295) | `creative_recommendations_json` |
| New creative brief | 1 | `creative_recommendations_json`, `ad_variant_id: null` |
| Analysed comparison | 146 ask; 55 of them have a completed comparison (96 cases have one at all) | `comparisons_json`, `status: analyzed` |
| Proposed test | 132 | `comparisons_json`, `status: proposed` |
| Peer benchmark ruling | 55 | rationale, and a creative recommendation when asked |
| Proxy-metric note | 9 (a loose text match finds 146) | rationale |
| Rationale | 500 | `rationale`, at most 600 characters |

291 cases ask for at least one of the first six; 209 for none.

### 15.8 Calls per case

1. **Creative gate:** one call per (ad, requirement set), plus a second on `meets`. 129 checks in 66 cases; no calls for the other 434.
2. **Drafting:** one call per case. Input: the question, the evidence pack with computed numbers, the allocation S5 produced, and the media of the case's candidate ads (plus peer ads when a ruling is asked). Output: recommendations, comparison findings, proposed test design, peer ruling, rationale.
3. **Re-ask:** at most one per call, on a validation failure.

The gate runs first, then S5 allocates, then drafting. Drafting never changes money.

### 15.9 Numbers computed by code and inserted into the JSON

The model writes no figure into a structured field.

| Field | Source |
|---|---|
| `allocations_json`, `unallocated_budget_usd`, `decision_metrics_json` | S5 and `tools.py` (built) |
| Comparison `comparison_id`, `arms`, `varied`, `held_fixed` (analysed) | `ab_tests` record |
| Arm spend, outcomes, cost per outcome, secondary rate | `get_comparison` |
| `estimated_cost_usd`, `available_for_test_usd`, `fits_budget`, `fits_deadline` | `test_feasibility` from the grounded test pricing and the unallocated money |
| Stress test, cushion in points, per $100, largest tolerable count, net value, projected block outcomes | calculators in `tools.py` and `policy.py` |

For an analysed comparison the model supplies only `finding`; for a proposed test, `arms`, `varied`, `held_fixed` and `decision_rule`. Code assembles the rationale's figures into the prompt and rejects any figure in model text that is not in that set.

Open defect to fix in S4: for a block case the templated rationale quotes the **historical** net contribution (case_282: $443.38), not the projected net of the block ($68.75).

### 15.10 Deterministic checks on drafted output

- Every `comparison_id` exists and was reported by `as_of`; arms are a subset of its arms; a proposed comparison has a null id and a non-empty decision rule.
- Every `source_id` and evidence reference resolves and was known at `as_of`.
- `ad_variant_id` is a client ad of the campaign, or null only for a new brief. A peer ad is never recommended for funding, and its results are never stated as the client's.
- A cited timestamp lies inside the video, and inside the segment when a segment id is cited; quoted copy is a verbatim substring of `ad_copy`.
- Figures in free text belong to the computed set; rationale is at most 600 characters.
- `isolates one element` is claimed only when the record's changed element is a single element (P15).
- Failure of any check: one re-ask, then the offending item is dropped, the templated rationale is used and the case is flagged.

### 15.11 Total calls and cost

| Part | Calls | Cost |
|---|---|---|
| Creative gate, first and second | 129 to 258 | $0.76 to $1.15 |
| Drafting, all 500, `gemini-3.6-flash` | 500 | about $5.80 |
| Drafting, all 500, `gemini-3.5-flash-lite` | 500 | about $3.07 |
| **Total** | **629 to 758, plus re-asks** | **about $3.8 to $7.0** |

Assumptions: 4,000 prompt and 1,500 output tokens per drafting call; 5,035 s of video at high resolution and 397 images across the 284 cases that need media. The evaluator's judge calls are not included.

### DECISIONS FOR ME (the rest of S4)

**DF-S6. Who decides which outputs a case needs?** (a) The drafting call, for all 500, from the question itself. (b) The parsed `wants` list.
*Recommend:* (a). `wants` missed 4 of 7 recommendation cases on the samples.

**DF-S7. Drafting model.** (a) Run both on the 37 samples, compare against `sample_output`, choose. (b) `3.6-flash` directly.
*Recommend:* (a). There is gold output to compare with here, unlike the gate.

**DF-S8. Spending ceiling for S4.** The full run is above the $2 ceiling used for the S2 runs.
*Recommend:* $8, after the 10-case dry run (A2).

**DF-S9. A comparison is asked for but none is complete (91 cases).** (a) Say so in the rationale and add no analysed entry. (b) Propose a test as well.
*Recommend:* (a), and propose a test only where the question asks for one.

**DF-S10. Cases the gate leaves unfunded.** Draft recommendations and tests for them too?
*Recommend:* yes. The request still asks, and no money depends on the text.

---

## 16. Heuristics and limits of checks

### 16.1 Region restriction: exclusive wording (D11, D16)

A `restrict_to_regions` entry is applied only if **its own quote** matches one of: `only`, `just`, `solely`, `exclusively`, `limited to`, `restricted to`, `no other`, `nowhere else`, `this buy is for/in`, `this booking is for/in`.

- **Why:** naming a market is not excluding the others, and the S2 model confuses the two.
- **Case it changes:** case_50. "IKEA wants a New York City test" was read as a restriction and cut Chicago, which the same question asks to reserve.
- **Failure mode:** an exclusion worded any other way ("keep this to London", "London alone", "skip the rest") is not applied, and money can then go to a market the client excluded. A quote trimmed so the exclusive word falls outside it has the same effect.
- **Visibility:** every restriction it rejects is written to the trace (`S2_restriction_not_applied`) and the case carries an `ungrounded` flag.

This is a list of words, not an understanding of the sentence.

### 16.2 What the raw-data recomputation validates

The independent recomputation of shared-cap, block and contribution rows (29 rows) reads the database and question text without the pipeline or any model output. It was written by the same author from the same rules. **It validates that the implementation follows those rules, not that the rules are the right reading of the questions.** There is no gold output for these classes.

### 16.3 S2 model round (D17)

One round each, 500 cases, with the list of what code already derives. `3.1-flash-lite`: 75 cases flagged for unhandled restrictions (108 before); precision on 40 labelled entries 1 of 7 (4 of 40 before). `3.5-flash-lite`: 77 flagged, 1 of 5, but it left `shared_caps` and `projection_method` empty and changed 14 allocations, 12 of them wrongly by the recomputation. **S2 stays on `3.1-flash-lite`.** Stopped after one round.

### 16.4 Minimum-unit relabel (D15, D21)

After S2, code resets a minimum's `unit` from the text of its own quote: `percent` if **that number** is immediately followed by `%`, `per cent`, `percent` or `percentage`; else `usd` if **that number** is immediately preceded by `$`. Otherwise the model's unit stands. A quote holding "85%" and "9 outcomes" therefore gives 85 `percent` and 9 `count`; "$24 per arm and 9 outcomes" gives 24 `usd` and 9 `count`.

- **Why:** only `count` is compared with outcomes, so a rate or a price read as a count would block or pass ads on the wrong scale.
- **Failure mode:** a rate or amount written without the symbol beside the number is not caught: number words, "a rate of 85", "24 dollars", "USD 24", "85-percent", or the first figure of a range such as "80 to 90%". If the model then says `count`, it is applied as a count. A quote using the same number both as a percentage and as a count is read as a percentage.

### 16.5 Creative pre-checks (DF-S3)

Code can force `fails`, never `meets`, when a requirement: says "exactly one image" and the ad does not have exactly one; says "caption only" or "no attached image or video" and the ad has media; or names exactly one known button label, without a negation, that differs from the ad's button. **Failure mode:** a sentence that mentions a label without requiring it, or negates it in words other than "not", "no" or "without", forces a wrong `fails`; a requirement phrased another way is left to the model. A wrong `fails` leaves money unallocated, it never releases money.

### 16.6 Unhandled-constraint precision

The precision and recall figures for the `restriction` label come from **labels the agent made itself on 40 entries**, sampled from one run. They are indicative only.

---

## 17. PROPOSAL — disagreements between two parsers (not built)

`gemini-3.1-flash-lite` and `3.5-flash-lite` disagree on a money-moving field in a small number of cases, and each misses things the other finds. Across 500 cases, 14 allocations depend on which one is used: `shared_caps` 6, `projection_method` 6, `required_creative_element` 2 (one miss each way). The list is in `code/evaluation/s2_field_disagreements.md`. A repeat of the same call can also differ (case_638).

| Option | What happens on a disagreement | Tradeoff |
|---|---|---|
| Hold | the case is not funded | safe, but leaves 12 correct allocations of the 14 unfunded |
| Flag | keep 3.1, flag the case | cheap; case_638 still funds an unchecked creative |
| Adjudicate | the S4 call is shown both values and the question, before allocation | adds a call before S5 and lets a third model reading decide money |
| Take the grounded value (stricter side) | a constraint or method quoted by **either** parser is applied; two different values for the same field hold the case; every disagreement is flagged | needs a second S2 pass, about $0.55 per full run |

**Recommendation:** take the grounded value. Both values must already pass the quote check, so an invented constraint is unlikely, and on these 14 cases it gives the reading the question states in each. `projection_method` enables funding and does not restrict it; taking it from either side is safe only because code does the arithmetic and the quote must state the formula. This was judged on the same 14 cases it would fix, so it is not an independent test.

### 16.7 Projected block values (D22)

For an ad and placement with a whole-block price, `decision_metrics_json` reports `primary` as the forecast code computes for that block, with `status: "projected"` (output_json.md: "the value comes from a forecast"): projected outcomes for `max_confirmed_outcomes`, price per projected outcome for `cost_per_outcome`, projected net after the block price for `net_value`. `spend_usd`, `qualifying_outcomes` and the secondary metric stay historical and settled. The templated rationale quotes the same projected figures. This replaces the defect noted in 15.9.

### 16.8 Unhandled constraints after D20

The D17 prompt section is removed. `restriction` entries flag a case, `conditional_notes` raise the soft flag `conditional_note`, and the typed classes are otherwise used for reporting.

---

## 18. Gate, classifier and second parser as built (D24–D26, 2026-12-13)

**Second parser.** The question is read by `3.1-flash-lite` (base) and `3.5-flash-lite`. `merge.py` applies any grounded constraint either one has. A case is held (`parser_conflict`) when both give an entry for the same thing and each states an amount the other does not (shared caps, signed terms, blocks, minimums, question caps), or two different modes, methods or region sets. "Unstated" rounding does not conflict with a stated one. Any difference in a money-moving field raises `parser_disagreement`.

**Which sentences gate (D25).** Two classifiers (`3.5-flash-lite`, `3.1-flash-lite`) label each requirement sentence; it stops gating only if both say it is not a content property, or if its whole content is that something stays unchanged (a code rule). Non-gating sentences are traced (`S4_not_gating`) and raise `requirement_not_gating`. An unreadable classification keeps gating.

**Gate.** Only candidates that nothing else blocks are judged, by both models, each with citation checks and pre-checks. `meets` needs both `meets`; `fails` needs both `fails`; anything else is `unconfirmed`, holds the candidate and flags the case (`creative_held`). A failed call flags `creative_call_failed` and the case result is not cached.

**Rationale.** A restriction whose wording a filled field already quotes is applied by code and is no longer listed. The rest are listed as "Also requested, not separately checked". A rule applied by built-in behaviour, with no field quoting it, can still be listed there.

---

## 19. Drafting stage as built, model comparison and projection (2026-12-13)

**Built** (`draft.py`, `--draft`, `--draft-model`): one call per case with the material code assembled (options with computed figures, completed comparisons, video segments, ad copy and media, peer ads when asked, test cost). Code fills every record field of a comparison. Checks: client ad IDs, visible source IDs, timestamps inside the video, figures present in the material, funding claims per ad and market, 600 characters. One re-ask on a failure or a DF-S6 detector miss; what still fails is dropped and the templated rationale used. D8's "no cap" sentence is appended by code.

**DF-S7 on the 37 samples** (section 9.1 metrics). Prompt revised once beforehand, with two general lines from the output contract.

| Metric | 3.6-flash | 3.5-flash-lite |
|---|---|---|
| Allocation, unallocated, metric rows | 37, 37, 270 of 270 | same |
| Evidence recall (not case_/delivery_) | 623/637 | 620/637 |
| Analysed comparisons matched | 2/2 | 2/2 |
| Proposed comparisons matched | 7/7 | 6/7 |
| Creative recommendations (gold, ours, both) | 7, 8, 5 | 7, 7, 5 |
| Cited timestamps equal | 0/2 | 0/2 |
| Cases re-asked / still failing a check | 2 / 0 | 15 / 4 |
| Cost per case | $0.027 | $0.009 |

In 12 rationales read per model, each had one that contradicted the allocation. After the prompt and checks changed, `3.5-flash-lite` was run again (7/7/6 proposed, 2 cases still failing a check); the run with code-written allocation sentences **stopped after 9 cases when prepaid credits ran out** and is unverified on a model.

**Projection for the full run**, from measured per-call costs (the 10-case dry run was not possible):

| Part | Calls | Cost |
|---|---|---|
| S2 parse, both models | 658 | $0.70 |
| S2b limit notes and requirement classifier | about 215 | $0.07 |
| Creative gate, both models | 262 | $1.00 |
| Drafting, `3.5-flash-lite` | 500 | $4.78 |
| **Total with `3.5-flash-lite`** | about 1,635 plus re-asks | **$6.55** |
| Total with `3.6-flash` drafting ($13.31) | | $15.08 |

Drafting cost per case is measured on samples, which may differ from scored cases. `3.6-flash` does not fit the $8 ceiling, which is read as a per-run ceiling (`--max-cost 8`); development spend on S4 so far is $2.85.

---

## 20. Evaluator, packaging, cascade and dry run (2026-12-13)

**Evaluator (built).** `evaluation/rederive.py` (standard library only; no import of policy, tools, store or validate), `verdicts.py`, `main.py`, `fixtures.py` (E1-E8 and tamper checks, results in `evaluation_report.md`), `judge.py` (advisory, a different tier from the drafting model, fake client in tests) and `usage_report.py`. On the cached 500-case run it returned 313 PASS, 187 PASS_WITH_ISSUES (soft flags), 0 FAIL. It cannot detect a constraint no model read.

**Drafting checks on the 37 samples, with the cascade.** First run: 19 passed first time, 4 still failed after the re-ask, escalation fixed 2, so 35 of 37. Two check defects were then fixed (an analysis entry where no comparison exists is dropped quietly; capitalised ad IDs and recorded metric values are not conflicts). On the same answers: 30 first time, 8 after one re-ask, 0 escalated, 0 failing. The fixes were made while looking at these samples, so 35 of 37 is the untuned figure.

**10-case dry run** (`dryrun10`, `--fresh`, concurrency 4): 47 calls including the judge, $0.12, 37 s. **Projection for the full run:** pipeline $6.42 (range $4.23 to $8.20), about 1,750 calls, about 30 minutes; judge $1.20 and 5 minutes under its own `run_id`. The $8 ceiling is applied to the pipeline run.

---

## 21. Check fixes, rehearsal and the fixes it led to (2026-12-13)

**The two check fixes after the first sample run** (an analysis entry where no comparison exists is dropped; capitalised ad IDs and recorded metric values are not conflicts) **fixed false alarms in the checks. They changed no threshold and no business rule, and no allocation. The figure to quote is 35 of 37**, the pass rate before them.

**50-case rehearsal** (`rehearsal`, `--fresh`, all 24 question families and the data strata, with the judge; $1.18 in total, pipeline pass 149 s). The file gate passed and the evaluator returned no FAIL. Errors found in drafted text, and the general rules added for them:

| Found | Fix (general) |
|---|---|
| Block cases: the past net value quoted as the decision figure | The drafting material gives the projected figure; the past one is labelled as past |
| "Fully used the budget" with money left over | Check rejects it |
| An ad held by the creative gate called ready or suitable | Check rejects it; prompt line |
| Conditional asks and pending results treated as settled | Prompt line |
| A record named in the request was not cited | Code cites named records of this case (57 questions name a "reference extract") |
| A record of another case of the same campaign would have been accepted | Code and evaluator accept this case's placements and peer placements only |
| "book cover" read as a booking; "neither … nor" not read as a negation | Word rules corrected |

No rule is specific to a case ID. Still open: case_642/643-type questions bound a pending rate by a worst case, which no rule computes, so the pending option is not funded; the model sometimes leaves a sub-question unanswered or writes a muddled sentence that no check catches. A fresh re-read of the 50 cases changed no allocation; it did change some flags.

---

## 22. Proposed tests, text rules, report layout (2026-12-13)

**Proposed tests.** An `element_test` names one existing client ad as the control, exactly one element of it that changes, a citation for that element (timestamp inside its video, image detail, or copy line, sourced from the ad or its video segment), what is held fixed, and a decision rule naming both the primary and the secondary metric. A `full_ad_comparison` names two different client ads and credits no single element. Code checks this, builds the arm names, completes the held-fixed list (audience, placement, offer, rest of the copy; for whole ads a fixed list), and adds the matching creative recommendation if the model did not.

**Text rules.** Model text containing a snake_case identifier is rejected. The prompt states that the secondary metric is the limit and the primary metric has none. The "held ad called ready" check now needs the praise to be said of the ad, and hypothetical sentences are not funding claims.

**Measured.** 27 rehearsal cases: 0 field names in text, 0 drafts still failing, every asked test present. 37 samples: allocations 37/37, creative recommendations matched 7 of 7, no evaluator FAIL.

**Judge separation.** Verdicts are computed before the judge runs; its notes are a separate section of `evaluation.md`; a test renders both ways and compares the verdict section.

**Known limit kept:** case_642 and case_643 (worst-case bound on a pending rate) are not handled.

## 23. Post-run fixes (after triage of run 1)

General rules, no case-specific logic. `textrules.py` writes block reasons, test cost, minimum count, condition result, review date, benchmark ruling and "what would change this"; drops model sentences that cover or contradict them, claim a booking or approval for unfunded or held ads, or call a pending count zero; cleans doubled "Ad ad_" and internal scope IDs; and computes what differed between compared ads. `booking.py` selects among booking options the request projects itself when it caps a rate in every funded market. A copy-language requirement is decided from the script when the case's ads differ in script. The evaluator checks each with its own code.
