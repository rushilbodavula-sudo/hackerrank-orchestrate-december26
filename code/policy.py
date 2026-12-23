"""S5: hard business rules and the allocator (SPEC §6). Final authority on money.

The LLM never sets an amount. It can only remove a candidate through a
validated CandidateExclusion (P14). Everything else is plain Python.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import combinations
from typing import Optional

import booking
from schemas import (
    AgentDraft, Allocation, Candidate, CaseEvidence, Feasibility, RequestSpec, ScopeRef,
)
from store import EvidenceStore
from tools import Tools
from validate import ref_visible

# Reason codes (also used verbatim in traces and rationales)
REASON_TEXT = {
    "no_outcome_report": "no qualifying-outcome report by the cutoff",
    "outcome_pending": "qualifying outcomes still pending",
    "zero_outcomes": "zero qualifying outcomes",
    "no_unit_value": "no unit value to compute net contribution",
    "non_positive_net_value": "net contribution is not positive",
    "no_secondary_report": "no secondary-metric report by the cutoff",
    "secondary_pending": "secondary metric still pending",
    "secondary_unavailable": "secondary metric has no reviewed denominator",
    "secondary_fails": "fails the secondary limit",
    "cap_zero": "spend cap is $0",
    "closed_by_question": "market closed for this buy per the request",
    "below_min_outcomes": "below the request's minimum confirmed outcomes",
    "block_does_not_fit": "signed block does not fit the remaining room",
    "not_selected_single_block": "only one block may be booked",
    "block_not_selected": "another complete block projects better",
    "creative_unverified": "required creative element not yet verified",
    "creative_not_met": "does not meet the stated creative requirement",
    "creative_unconfirmed": "creative requirement not confirmed by both checks",
    "parser_conflict": "the two readings of the request disagree",
    "parse_unavailable": "the request could not be read, so its constraints are unknown",
    "rate_minimum_unmatched": "a stated percentage minimum differs from the secondary limit",
    "limit_terms_unparsed": "the limit note could not be read",
    "no_projection_method": "the request states no way to project this block",
    "zero_projected_outcomes": "block price projects to zero whole outcomes",
}


@dataclass
class PolicyResult:
    candidates: list[Candidate]
    allocations: list[Allocation]
    unallocated: float
    feasibility: Optional[Feasibility] = None
    flags: list[str] = field(default_factory=list)
    dropped_exclusions: list[str] = field(default_factory=list)
    note: Optional[str] = None  # why a fixed booking option was chosen


def _region_match(region: Optional[str], names: list[str]) -> bool:
    r = (region or "").strip().lower()
    return any(n.strip().lower() and (n.strip().lower() in r or r in n.strip().lower()) for n in names if r)


def efficiency(c: Candidate, objective: str) -> Optional[float]:
    """Higher is better. cost_per_outcome / max_confirmed: outcomes per $; net_value: net per $ (P11)."""
    m = c.metric
    if not m.spend_usd or m.qualifying_outcomes is None:
        return None
    if objective == "net_value":
        return None if m.primary.value is None else m.primary.value / m.spend_usd
    return m.qualifying_outcomes / m.spend_usd


def decide(ev: CaseEvidence, spec: RequestSpec, draft: AgentDraft, store: EvidenceStore,
           hold: Optional[str] = None) -> PolicyResult:
    req = ev.request
    flags: list[str] = []
    dropped: list[str] = []

    # ---- P14: validate LLM exclusions (evidence must resolve and be visible at as_of)
    exclusions: dict[tuple[str, str], str] = {}
    for x in draft.exclusions:
        bad = [e.source_id for e in x.evidence if not ref_visible(store, e.source_id, req.as_of, req.case_id)[0]]
        if bad:
            dropped.append(f"{x.ad_id}/{x.scope_id}:{x.reason_code} (bad evidence {bad})")
        else:
            exclusions[(x.scope_id, x.ad_id)] = x.reason_code
    if dropped:
        flags.append("invalid_llm_evidence")

    q_caps = spec.question_caps
    out: list[Candidate] = []
    for c in ev.candidates:
        m, reasons = c.metric, []
        # P6 primary
        p = m.primary
        if p.status == "pending":
            reasons.append("outcome_pending")
        elif not m.outcome_report_ids:
            reasons.append("no_outcome_report")
        elif p.status == "unavailable":
            if m.qualifying_outcomes == 0 and req.objective != "max_confirmed_outcomes":
                reasons.append("zero_outcomes")
            elif req.objective == "net_value":
                reasons.append("no_unit_value")
            else:
                reasons.append("no_outcome_report")
        elif req.objective == "net_value" and (p.value is None or (p.value <= 0 and c.block_price is None)):
            reasons.append("non_positive_net_value")  # blocks are judged on projected net below
        elif m.qualifying_outcomes == 0:
            reasons.append("zero_outcomes")
        # P7 secondary
        s = m.secondary
        if s.status == "pending":
            reasons.append("secondary_pending")
        elif not m.secondary_report_ids:
            reasons.append("no_secondary_report")
        elif s.status == "unavailable":
            reasons.append("secondary_unavailable")
        elif m.meets_limit is False:
            reasons.append("secondary_fails")
        # P13 grounded question constraints
        if spec.closed_regions and _region_match(c.region, spec.closed_regions.regions):
            reasons.append("closed_by_question")
        if spec.restrict_to_regions and not _region_match(c.region, spec.restrict_to_regions.regions):
            reasons.append("closed_by_question")
        for mn in spec.minimums:
            if mn.unit == "count" and (m.qualifying_outcomes or 0) < mn.n:
                reasons.append("below_min_outcomes")
            elif mn.unit == "percent" and mn.n != req.secondary_limit_pct:
                reasons.append("rate_minimum_unmatched")  # equal to the column: already enforced by P7 (D15)
        # DF2 / D24: with a creative requirement, only "meets" from both checks can fund
        required = bool(c.creative_requirements) or (not c.requirements_resolved
                                                      and spec.required_creative_element is not None)
        if required and c.creative_verdict != "meets":
            reasons.append({None: "creative_unverified", "fails": "creative_not_met"}.get(c.creative_verdict,
                                                                                         "creative_unconfirmed"))
        if hold:
            reasons.append(hold)
        if c.limit_problem:
            reasons.append(c.limit_problem)
        if (c.scope_id, c.ad_id) in exclusions:
            reasons.append(f"llm_exclusion:{exclusions[(c.scope_id, c.ad_id)]}")
        # P9 caps, D4 order: ad limit -> scope cap -> grounded question cap
        qcap = next((q.usd for q in q_caps if (q.scope_id in (None, c.scope_id)) and (q.ad_id in (None, c.ad_id))
                     and (q.scope_id or q.ad_id or _region_match(c.region, [q.region or ""]))), None)
        if c.ad_cap is not None:
            pair_cap, src = c.ad_cap, "ad_limit"
        elif c.scope_cap is not None:
            pair_cap, src = c.scope_cap, "scope"
        elif qcap is not None:
            pair_cap, src = qcap, "question"
        else:
            # D4 (decided): no scope cap, no ad limit, no question cap -> bounded only by the budget
            # (and grounded shared caps). Soft-flagged as uncapped_scope.
            pair_cap, src = float(req.budget_usd), "budget"
        if pair_cap <= 0:
            reasons.append("cap_zero")
        projected = None
        if c.block_price is not None:
            projected = project_outcomes(c, spec)
            if projected is None:
                if m.qualifying_outcomes is not None:
                    reasons.append("no_projection_method")
            elif projected == 0:
                reasons.append("zero_projected_outcomes")
            elif req.objective == "net_value" and c.unit_value is not None and projected_net(c, projected) <= 0:
                reasons.append("non_positive_net_value")
            if pair_cap > 0 and c.block_price > min(pair_cap, req.budget_usd) + 1e-9:
                reasons.append("block_does_not_fit")
        out.append(c.model_copy(update={
            "projected_outcomes": projected,
            "question_cap": qcap, "pair_cap": pair_cap, "cap_source": src,
            "efficiency": efficiency(c, req.objective), "fundable": not reasons,
            "block_reasons": reasons}))

    # ---- P11 rank + fill, P12 floor, P9 scope/shared caps, P10 budget
    fundable = sorted((c for c in out if c.fundable),
                      key=lambda c: (-(c.efficiency or 0), -(c.metric.qualifying_outcomes or 0), c.scope_id, c.ad_id))
    shared = _active_shared_caps(spec, req.as_of)
    shared_used = [0.0] * len(shared)
    scope_used: dict[str, float] = {}
    left = float(req.budget_usd)
    allocations: list[Allocation] = []
    one_overall = spec.full_budget_alternatives is not None or (
        spec.block_exclusivity is not None and spec.block_exclusivity.mode == "one_overall")
    max_allocs = 1 if one_overall else None
    blocks = {(b.scope_id, b.ad_id): b.total_usd for b in spec.blocks}

    # ---- indivisible blocks from limit terms (DF1): pick whole blocks first
    chosen = select_blocks([c for c in fundable if c.block_price is not None], req, store, shared, one_overall)
    for c in [c for c in fundable if c.block_price is not None]:
        if c in chosen:
            amount = int(c.block_price)
            allocations.append(Allocation(ad_variant_id=c.ad_id, scope=ScopeRef(scope_id=c.scope_id),
                                          allocation_usd=amount))
            scope_used[c.scope_id] = scope_used.get(c.scope_id, 0) + amount
            for i, sc in enumerate(shared):
                if _covers(sc, c):
                    shared_used[i] += amount
            left -= amount
        else:
            c.block_reasons.append("block_not_selected")
    for c in [c for c in fundable if c.block_price is None]:
        if max_allocs is not None and len(allocations) >= max_allocs:
            c.block_reasons.append("not_selected_single_block")
            continue
        room = min(c.pair_cap, left)
        scap = store.scopes[c.scope_id].max_spend_usd
        if scap is not None:
            room = min(room, scap - scope_used.get(c.scope_id, 0))
        for i, sc in enumerate(shared):
            if _covers(sc, c):
                room = min(room, sc.usd - shared_used[i])
        block = blocks.get((c.scope_id, c.ad_id)) or blocks.get((None, c.ad_id)) or blocks.get((c.scope_id, None))
        if spec.blocks_no_partial and block is not None:
            if block > room + 1e-9:
                c.block_reasons.append("block_does_not_fit")
                continue
            room = block
        amount = math.floor(room + 1e-9)
        if amount <= 0:
            continue
        allocations.append(Allocation(ad_variant_id=c.ad_id, scope=ScopeRef(scope_id=c.scope_id), allocation_usd=amount))
        scope_used[c.scope_id] = scope_used.get(c.scope_id, 0) + amount
        for i, sc in enumerate(shared):
            if _covers(sc, c):
                shared_used[i] += amount
        left -= amount
    note = None
    fixed = booking.choose(req, spec, out)
    if fixed is not None:  # the request's own booking options replace the per-ad fill
        plan, note = fixed
        allocations = [Allocation(ad_variant_id=ad, scope=ScopeRef(scope_id=scope), allocation_usd=usd)
                       for (scope, ad), usd in sorted(plan.items())]
        for c in out:
            c.block_reasons = [r for r in c.block_reasons if r not in ("not_selected_single_block", "block_does_not_fit")]
            if c.fundable and (c.scope_id, c.ad_id) not in plan:
                c.block_reasons.append("block_not_selected")
    spent = sum(a.allocation_usd for a in allocations)
    unallocated = round(req.budget_usd - spent, 2)

    # ---- P17 test feasibility (arithmetic only)
    feas = None
    tp = spec.test_pricing
    if tp is not None:
        feas = Tools.test_feasibility(tp.per_arm_usd, tp.arms, tp.one_time_fees_usd, unallocated, req.as_of,
                                      tp.delivery_days, tp.reporting_days, tp.result_needed_by)
    if any(u.kind == "restriction" for u in spec.unhandled_constraints):
        flags.append("unhandled_constraints")
    if spec.conditional_notes:  # D20: a condition that depends on the evidence; soft flag
        flags.append("conditional_note")
    if any("creative_unverified" in c.block_reasons for c in out):
        flags.append("creative_unverified")
    if any("no_projection_method" in c.block_reasons for c in out):
        flags.append("no_projection_method")
    if any(m.unit == "percent" and m.n != req.secondary_limit_pct for m in spec.minimums):
        flags.append("rate_minimum_unmatched")
    if any(m.unit == "usd" for m in spec.minimums):
        flags.append("usd_minimum_not_applied")
    if any(c.value_conflict for c in out):
        flags.append("unit_value_conflict")
    if any(c.cap_source == "budget" and c.fundable for c in out):
        flags.append("uncapped_scope")
    return PolicyResult(candidates=out, allocations=allocations, unallocated=unallocated,
                        feasibility=feas, flags=flags, dropped_exclusions=dropped, note=note)


def _covers(shared_cap, c: Candidate) -> bool:
    return (not shared_cap.ad_ids or c.ad_id in shared_cap.ad_ids) and \
        (not shared_cap.scope_ids or c.scope_id in shared_cap.scope_ids)


def project_outcomes(c: Candidate, spec: RequestSpec) -> Optional[int]:
    """floor(price / historical spend x historical outcomes), only as the request states it (DF1)."""
    pm, m = spec.projection_method, c.metric
    if pm is None or pm.basis != "historical_outcomes_per_spend" or pm.rounding == "unstated":
        return None
    if m.qualifying_outcomes is None or not m.spend_usd:
        return None
    exact = Fraction(str(c.block_price)) * m.qualifying_outcomes / Fraction(str(m.spend_usd))
    if pm.rounding == "nearest":
        return math.floor(exact + Fraction(1, 2))
    return math.floor(exact)  # "down"; "none" also keeps whole outcomes


def projected_net(c: Candidate, projected: int) -> float:
    return round(projected * ((c.unit_value or 0) - c.incentive_per_outcome) - c.block_price, 2)


def block_primary(c, objective: str) -> Optional[tuple[float, str]]:
    """(value, unit) of the objective for a whole-block booking: a forecast computed in code (D22)."""
    n = c.projected_outcomes
    if c.block_price is None or n is None:
        return None
    if objective == "max_confirmed_outcomes":
        return n, "count"
    if objective == "cost_per_outcome":
        return (round(c.block_price / n, 2), "USD") if n else None
    return (projected_net(c, n), "USD") if c.unit_value is not None else None


def select_blocks(cands: list[Candidate], req, store: EvidenceStore, shared: list, one_overall: bool) -> list[Candidate]:
    """Best set of whole blocks that fits budget, scope and shared caps (DF1 option A per objective).
    Ties: more projected outcomes, then lower price, then lexical ad / scope id."""
    best_key, best = None, []
    cands = sorted(cands, key=lambda c: (c.ad_id, c.scope_id))
    for size in range(1, (1 if one_overall else len(cands)) + 1):
        for combo in combinations(cands, size):
            price = sum(c.block_price for c in combo)
            if price > req.budget_usd + 1e-9:
                continue
            fits = True
            for sid in {c.scope_id for c in combo}:
                cap = store.scopes[sid].max_spend_usd
                if cap is not None and sum(c.block_price for c in combo if c.scope_id == sid) > cap + 1e-9:
                    fits = False
            for sc in shared:
                if sum(c.block_price for c in combo if _covers(sc, c)) > sc.usd + 1e-9:
                    fits = False
            if not fits:
                continue
            outcomes = sum(c.projected_outcomes for c in combo)
            if req.objective == "net_value":
                primary = sum(projected_net(c, c.projected_outcomes) for c in combo)
            elif req.objective == "cost_per_outcome":
                primary = -(price / outcomes)
            else:
                primary = outcomes
            key = (-round(primary, 9), -outcomes, price, tuple((c.ad_id, c.scope_id) for c in combo))
            if best_key is None or key < best_key:
                best_key, best = key, list(combo)
    return best


def _active_shared_caps(spec: RequestSpec, as_of):
    """Latest shared cap per (ads, scopes) group that is effective by as_of."""
    groups: dict[tuple, object] = {}
    for sc in spec.shared_caps:
        if sc.effective_on is not None and sc.effective_on > as_of:
            continue
        key = (tuple(sorted(sc.ad_ids)), tuple(sorted(sc.scope_ids)))
        prev = groups.get(key)
        if prev is None or (sc.effective_on or as_of) >= (prev.effective_on or as_of):
            groups[key] = sc
    return list(groups.values())
