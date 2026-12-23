"""End-to-end entry point: S1-S8 per case, cache/resume, traces, and the S8 file gate.

Usage (from the repository root):
    code/.venv/Scripts/python code/main.py --no-llm --output output.baseline.csv
    code/.venv/Scripts/python code/main.py --no-llm --input dataset/sample_marketing_requests.csv --output output.samples.csv
    code/.venv/Scripts/python code/main.py --no-llm --limit 10
    code/.venv/Scripts/python code/main.py --s2 --input dataset/sample_marketing_requests.csv --output output.samples.s2.csv
--s2 enables the S2 question parser (Gemini; key from code/.env or the environment). S4 is not built yet.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))

from creative import gates  # noqa: E402
from draft import Drafter  # noqa: E402
from limits import LimitReader, apply_limit, usable_rows  # noqa: E402
from merge import merge_specs  # noqa: E402
from llm_log import QuotaStop  # noqa: E402
import textrules
from policy import REASON_TEXT, PolicyResult, block_primary, decide  # noqa: E402
from schemas import (  # noqa: E402
    AgentDraft, CaseEvidence, CaseResult, DecisionMetric, EvidenceRef, OutputRow, PrimaryOut,
    RequestRecord, RequestSpec, ScopeRef, SecondaryOut,
)
from store import CODE_DIR, DATASET_DIR, REPO_DIR, EvidenceStore, read_requests  # noqa: E402
from tools import Tools  # noqa: E402
from validate import (  # noqa: E402
    check_row, file_gate, ground_spec, ref_visible, to_csv_text, validate_input, write_text_atomic,
)

SOURCE_FILES = ["schemas.py", "store.py", "tools.py", "policy.py", "validate.py", "main.py", "agent.py", "llm_log.py", "config.py", "limits.py", "creative.py", "merge.py", "draft.py", "textrules.py", "booking.py"]


def _fmt_day(d: date) -> str:
    return f"{d:%b} {d.day}"


def _money(x: float) -> str:
    return f"${int(x)}" if float(x).is_integer() else f"${x:,.2f}"


def _human(metric: str) -> str:
    return metric.replace("_", " ")


def code_version() -> str:
    h = hashlib.sha256()
    for f in SOURCE_FILES:
        h.update((CODE_DIR / f).read_bytes())
    prompts = CODE_DIR / "prompts"
    if prompts.exists():
        for p in sorted(prompts.glob("*")):
            h.update(p.read_bytes())
    return h.hexdigest()[:16]


# ============================================================================ S6 row assembly
def decision_metrics(pr: PolicyResult, objective: str) -> list[DecisionMetric]:
    out = []
    for c in sorted(pr.candidates, key=lambda c: (c.scope_id, c.ad_id)):
        m = c.metric
        pv, unit, status = m.primary.value, m.primary.unit, m.primary.status
        forecast = block_primary(c, objective)
        if forecast is not None and status == "confirmed":
            (pv, unit), status = forecast, "projected"
        if pv is not None and unit == "count":
            pv = int(pv)
        out.append(DecisionMetric(
            ad_variant_id=c.ad_id, scope=ScopeRef(scope_id=c.scope_id),
            spend_usd=m.spend_usd, qualifying_outcomes=m.qualifying_outcomes,
            primary=PrimaryOut(name=m.primary.name, value=pv, unit=unit, status=status),
            secondary=SecondaryOut(name=m.secondary.name, value=m.secondary.value, unit="percent",
                                   status=m.secondary.status, operator=m.operator, limit=m.limit,
                                   meets_limit=m.meets_limit)))
    return out


def evidence_refs(ev: CaseEvidence, pr: PolicyResult, store: EvidenceStore) -> list[EvidenceRef]:
    req = ev.request
    goal = {"cost_per_outcome": "Lower cost per", "max_confirmed_outcomes": "Maximize confirmed results for",
            "net_value": "Maximize net value from"}[req.objective]
    refs = [EvidenceRef(source_id=req.case_id,
                        detail=f"{goal} {_human(req.success_event)}. The budget is {_money(req.budget_usd)} and the "
                               f"evidence cutoff is {_fmt_day(req.as_of)}. Secondary limit {req.secondary_operator} "
                               f"{req.secondary_limit_pct:g}%.")]
    funded = {(a.scope.scope_id, a.ad_variant_id) for a in pr.allocations}
    by_scope: dict[str, list] = {}
    for c in pr.candidates:
        by_scope.setdefault(c.scope_id, []).append(c)
    for sid in sorted(by_scope):
        sc = store.scopes[sid]
        cap = f"Spend cap {_money(sc.max_spend_usd)}." if sc.max_spend_usd is not None else "No scope spend cap recorded."
        refs.append(EvidenceRef(source_id=sid, detail=f"Eligible placement in {sc.region}. {cap}"))
        for c in sorted(by_scope[sid], key=lambda c: c.ad_id):
            m = c.metric
            for rid in m.outcome_report_ids:
                o = store.outcomes[rid]
                detail = (f"{sc.region} qualifying outcome report for {c.ad_id}: {o.count} {_human(o.event)}."
                          if o.count is not None else
                          f"{sc.region} qualifying outcome report for {c.ad_id} is pending."
                          + (f" Expected {_fmt_day(o.settles_on)}." if o.settles_on else ""))
                refs.append(EvidenceRef(source_id=rid, detail=detail))
            for rid in m.secondary_report_ids:
                s = store.secondaries[rid]
                name = _human(s.metric).capitalize()
                if s.numerator is None:
                    detail = f"{name} for {c.ad_id} is pending." + (f" Expected {_fmt_day(s.settles_on)}." if s.settles_on else "")
                else:
                    detail = f"{name} for {c.ad_id} was {s.numerator} of {s.denominator} over {s.window_days} days."
                refs.append(EvidenceRef(source_id=rid, detail=detail))
            if c.ad_limit_id:
                lim = store.limits[c.ad_limit_id]
                what = (f"has a ${c.block_price:g} whole-block price" if c.block_price is not None
                        else f"is capped at {_money(c.ad_cap or 0)}")
                extra = (f" Requires: {c.creative_requirements[0][:140]}" if c.creative_requirements else "")
                refs.append(EvidenceRef(source_id=c.ad_limit_id,
                                        detail=f"{c.ad_id} in {sc.region} {what} "
                                               f"(effective {_fmt_day(lim.effective_on)}).{extra}"))
            if (sid, c.ad_id) in funded:
                for did in m.delivery_ids:
                    d = store.deliveries[did]
                    refs.append(EvidenceRef(source_id=did,
                                            detail=f"{c.ad_id} ran in {sc.region} on {_fmt_day(d.delivery_date)}. "
                                                   f"{_money(d.spend_usd)} spent, {d.impressions:,} impressions, {d.clicks:,} clicks."))
    for c in pr.candidates:
        if (c.scope_id, c.ad_id) in funded and c.creative_verdict == "meets":
            refs.insert(1, EvidenceRef(source_id=c.ad_id,
                                       detail=f"Creative check passed for: {'; '.join(c.creative_requirements)[:200]}"))
    for rid in dict.fromkeys(re.findall(r"\b(?:delivery|ab-test|scope|ad)_\d+\b", req.question)):
        if named_record(rid, req, store):
            refs.append(EvidenceRef(source_id=rid, detail=named_record(rid, req, store)))
    seen, out = set(), []
    for r in refs:
        if r.source_id not in seen:
            seen.add(r.source_id)
            out.append(r)
    return out


def named_record(rid: str, req: RequestRecord, store: EvidenceStore) -> Optional[str]:
    """What a record named in the request is, if it was known at the cutoff and belongs to this campaign."""
    if not ref_visible(store, rid, req.as_of, req.case_id)[0]:
        return None
    if rid in store.deliveries:
        d = store.deliveries[rid]
        ad, sc = store.ads[d.ad_id], store.scopes[d.scope_id]
        if ad.campaign_id != req.campaign_id or sc.case_id not in (req.case_id, None):
            return None  # another campaign, or another case's placement
        what = "another brand's ad, not the client's" if ad.ad_source == "peer" else \
            "a placement not eligible for this request" if not (sc.case_id == req.case_id and sc.eligible) else "a client delivery"
        return (f"Named in the request: {d.ad_id} on {_fmt_day(d.delivery_date)}, {what}; {_money(d.spend_usd)} spent, "
                f"{d.impressions:,} impressions, {d.clicks:,} clicks.")
    if rid in store.ads and store.ads[rid].campaign_id == req.campaign_id:
        return "Named in the request."
    if rid in store.scopes and store.scopes[rid].case_id == req.case_id:
        return "Named in the request."
    if rid in store.ab_by_comparison:
        return "Comparison named in the request."
    return None


def _primary_phrase(c, objective: str) -> str:
    m = c.metric
    if objective == "cost_per_outcome":
        return f"{_money(m.primary.value)} per qualifying outcome"
    if objective == "max_confirmed_outcomes":
        return f"{m.qualifying_outcomes} confirmed outcomes on {_money(m.spend_usd)}"
    return f"{_money(m.primary.value)} net contribution on {_money(m.spend_usd)}"


def allocation_sentence(ev: CaseEvidence, pr: PolicyResult) -> str:
    """Who got how much, written by code so the text can never disagree with allocations_json."""
    cands = {(c.scope_id, c.ad_id): c for c in pr.candidates}
    if not pr.allocations:
        return f"Nothing is booked; {_money(ev.request.budget_usd)} stays unallocated."
    parts = [f"{a.ad_variant_id} in {cands[(a.scope.scope_id, a.ad_variant_id)].region} {_money(a.allocation_usd)}"
             for a in pr.allocations]
    left = f"; {_money(pr.unallocated)} stays unallocated" if pr.unallocated > 0 else ""
    return f"Booked: {', '.join(parts)}{left}."


def _expected(c) -> str:
    m = c.metric
    when = next((v.expected_on for v in (m.secondary, m.primary) if v.status == "pending" and v.expected_on), None)
    return f", expected {_fmt_day(when)}" if when else ""


def unchecked_requests(spec: RequestSpec) -> list[str]:
    """Restrictions whose wording no filled field quotes. One that a field does quote is applied by code."""
    data = spec.model_dump(exclude={"unhandled_constraints", "wants", "conditional_notes", "referenced_ids"})
    quotes: list[str] = []

    def walk(node):
        if isinstance(node, dict):
            if node.get("quote"):
                quotes.append(_plain(node["quote"]))
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(data)
    out = []
    for u in spec.unhandled_constraints:
        q = _plain(u.quote)
        if u.kind == "restriction" and not any(q in other or other in q for other in quotes):
            out.append(u.text)
    return out


def _plain(s: str) -> str:
    return " ".join("".join(ch if ch.isalnum() else " " for ch in s.lower()).split())


def template_rationale(ev: CaseEvidence, pr: PolicyResult, store: EvidenceStore, spec: RequestSpec) -> str:
    req = ev.request
    cands = {(c.scope_id, c.ad_id): c for c in pr.candidates}
    parts = []
    for a in pr.allocations:
        c = cands[(a.scope.scope_id, a.ad_variant_id)]
        verb = f"Fund {a.ad_variant_id} in {c.region} with {_money(a.allocation_usd)}"
        phrase = _primary_phrase(c, req.objective)
        if c.block_price is not None:
            verb = f"Book {a.ad_variant_id}'s whole {_money(a.allocation_usd)} block in {c.region}"
            forecast = block_primary(c, req.objective)
            phrase = f"projected {c.projected_outcomes} outcomes"
            if forecast is not None and req.objective == "cost_per_outcome":
                phrase += f", {_money(forecast[0])} each"
            elif forecast is not None and req.objective == "net_value":
                phrase += f", {_money(forecast[0])} projected net after the block price"
        parts.append(f"{verb} "
                     f"({phrase}; {_human(req.secondary_metric)} "
                     f"{c.metric.secondary.value:g}% vs {req.secondary_operator} {req.secondary_limit_pct:g}%).")
    creative = {"creative_unverified", "creative_not_met", "creative_unconfirmed"}
    if not pr.allocations and any(len(c.block_reasons) == 1 and c.block_reasons[0] in creative for c in pr.candidates):
        parts.append(f"Hold the {_money(req.budget_usd)}: no otherwise eligible ad is confirmed to meet its required "
                     f"creative element.")
    elif not pr.allocations:
        parts.append(f"Hold the {_money(req.budget_usd)}: no eligible ad has a confirmed qualifying result, a confirmed "
                     f"pass on {_human(req.secondary_metric)} and spend room at the {_fmt_day(req.as_of)} cutoff.")
    funded = {(a.scope.scope_id, a.ad_variant_id) for a in pr.allocations}
    uncapped = sorted({c.region for c in pr.candidates if c.cap_source == "budget" and (c.scope_id, c.ad_id) in funded})
    if uncapped:
        parts.append(f"No spend cap was recorded for {', '.join(uncapped)}, so that placement is bounded only by the budget.")
    others = [c for c in pr.candidates if not c.fundable]
    if others:
        bits = [f"{c.ad_id} in {c.region} ({REASON_TEXT.get(c.block_reasons[0], c.block_reasons[0])}{_expected(c)})"
                for c in sorted(others, key=lambda c: (c.scope_id, c.ad_id))]
        parts.append("Not funded: " + "; ".join(bits[:4]) + (f"; {len(bits) - 4} more" if len(bits) > 4 else "") + ".")
    if pr.allocations and pr.unallocated > 0 and any(c.block_price is not None for c in pr.candidates):
        parts.append(f"{_money(pr.unallocated)} stays unallocated: blocks are booked whole and no other one may be added.")
    elif pr.allocations and pr.unallocated > 0:
        parts.append(f"{_money(pr.unallocated)} stays unallocated because the funded placements reach their caps "
                     f"and no other option qualifies.")
    if ev.unresolved_refs:
        parts.insert(1, f"Could not resolve {', '.join(ev.unresolved_refs[:3])}.")
    for u in unchecked_requests(spec):
        parts.append(f"Also requested, not separately checked: {u.rstrip('.')}.")
    text = " ".join(parts)
    while len(text) > 600 and len(parts) > 1:
        parts.pop(-2 if len(parts) > 2 else -1)
        text = " ".join(parts)
    return text[:600]


def build_row(ev: CaseEvidence, pr: PolicyResult, draft: AgentDraft, spec: RequestSpec, store: EvidenceStore) -> OutputRow:
    refs = evidence_refs(ev, pr, store)
    known = {r.source_id for r in refs}
    refs += [r for r in draft.evidence_refs if r.source_id not in known]
    comps = []
    cond = textrules.condition(ev)
    readouts = {c.comparison_id: c for c in ev.comparisons}
    for c in draft.comparisons:
        d = c.model_dump(exclude={"element_isolated"}) if c.status == "analyzed" else c.model_dump()
        if c.status == "analyzed":
            d["finding"] = textrules.finding(textrules.clean(d["finding"], store), ev, pr)
            if c.comparison_id in readouts:
                varied, d["finding"] = textrules.fix_finding(d["finding"], readouts[c.comparison_id], store)
                d["varied"] = varied or d["varied"]
        elif cond and not cond[1] and d["arms"][0].startswith(cond[0]):
            continue  # the request allows this test only if a condition holds, and it does not
        if c.status == "proposed" and pr.feasibility is not None:
            f = pr.feasibility
            d.update(estimated_cost_usd=f.estimated_cost_usd, available_for_test_usd=f.available_for_test_usd,
                     fits_budget=f.fits_budget)
            if spec.test_pricing and spec.test_pricing.result_needed_by is not None:
                d["fits_deadline"] = f.fits_deadline
        comps.append(d)
    if draft.rationale and not draft.failed and not draft.skipped:
        rationale = textrules.rationale(allocation_sentence(ev, pr), draft.rationale, ev, pr, spec, store)
    else:
        rationale = textrules.clean(template_rationale(ev, pr, store, spec), store)
    funded = {(a.scope.scope_id, a.ad_variant_id) for a in pr.allocations}
    uncapped = sorted({c.region for c in pr.candidates if c.cap_source == "budget" and (c.scope_id, c.ad_id) in funded})
    if uncapped and "cap" not in rationale.lower():  # D8, whoever wrote the text
        note = f" No spend cap was recorded for {', '.join(uncapped)}."
        rationale = rationale[: 600 - len(note)].rstrip() + note
    return OutputRow(
        case_id=ev.request.case_id, allocations=pr.allocations, unallocated_budget_usd=pr.unallocated,
        decision_metrics=decision_metrics(pr, ev.request.objective),
        creative_recommendations=textrules.recommendations(
            [c.model_dump(exclude_none=True) for c in draft.creative_recommendations], ev, pr, store),
        comparisons=comps, evidence_refs=refs, rationale=rationale)


def fail_closed_row(case_id: str, budget: Optional[float], why: str, metrics=None, refs=None) -> OutputRow:
    b = budget if budget is not None else 0.0
    return OutputRow(
        case_id=case_id, allocations=[], unallocated_budget_usd=round(b, 2), decision_metrics=metrics or [],
        creative_recommendations=[], comparisons=[],
        evidence_refs=refs or [EvidenceRef(source_id=case_id, detail=f"Request could not be processed: {why[:200]}")],
        rationale=f"No spend committed: {why[:400]}. The full budget stays unallocated until this is resolved.")


# ============================================================================ per-case pipeline
class Pipeline:
    def __init__(self, store: EvidenceStore, use_llm: bool, trace_dir: Path, cache_dir: Path, fresh: bool,
                 parser=None, limit_reader=None, second_parser=None, judges=None, classifiers=None, drafter=None):
        self.store, self.tools, self.use_llm = store, Tools(store), use_llm
        self.trace_dir, self.cache_dir, self.fresh = trace_dir, cache_dir, fresh
        self.parser = parser  # agent.RequestParser when S2 is enabled
        self.limit_reader = limit_reader  # limits.LimitReader when S2b is enabled
        self.second_parser = second_parser  # D26: a second reading of the question
        self.judges, self.classifiers = judges or [], classifiers or []  # D24 creative gate, D25
        self.drafter = drafter  # S4b text outputs; never changes money
        self.mode = "llm" if (use_llm or drafter) else ("s2" if parser else "no_llm")
        self.version = code_version()
        trace_dir.mkdir(parents=True, exist_ok=True)
        cache_dir.mkdir(parents=True, exist_ok=True)

    def cache_key(self, raw: dict) -> str:
        brief = self.store.briefs.get(raw.get("campaign_id", ""))
        blob = json.dumps({"row": raw, "brief": brief.model_dump() if brief else None,
                           "v": self.version, "mode": self.mode,
                           "s2": [self.parser.model, self.parser.phash] if self.parser else None,
                           "s2b": [self.limit_reader.parser.model, self.limit_reader.parser.phash]
                           if self.limit_reader else None,
                           "p2": [self.second_parser.model, self.second_parser.phash] if self.second_parser else None,
                           "gate": [[j.model, j.phash] for j in self.judges],
                           "cls": [[c.model, c.phash] for c in self.classifiers],
                           "draft": [self.drafter.model, self.drafter.phash] if self.drafter else None},
                          sort_keys=True, default=str)
        return hashlib.sha256(blob.encode()).hexdigest()[:24]

    def run_safely(self, raw: dict) -> CaseResult:
        """One case's unexpected error fails that case closed; it never ends the run. A quota stop
        is not an Exception and still propagates."""
        try:
            return self.run(raw)
        except Exception as exc:  # noqa: BLE001 - recorded in the trace and flagged
            case_id = (raw.get("case_id") or "").strip() or "unknown"
            try:
                budget = float(raw.get("budget_usd", ""))
            except ValueError:
                budget = None
            row = fail_closed_row(case_id, budget, "an internal error stopped this case")
            (self.trace_dir / f"{case_id}.jsonl").write_text(
                json.dumps({"step": "final", "status": "agent_failed", "flags": ["pipeline_error"],
                            "error": f"{type(exc).__name__}: {str(exc)[:500]}", "row": row.model_dump(mode="json")},
                           default=str) + "\n", encoding="utf-8")
            print(f"ERROR in {case_id}: {type(exc).__name__}", file=sys.stderr)
            return CaseResult(case_id=case_id, status="agent_failed", flags=["pipeline_error"], row=row,
                              cache_key="", mode=self.mode)

    def run(self, raw: dict) -> CaseResult:
        key = self.cache_key(raw)
        cache_file = self.cache_dir / f"{raw.get('case_id', 'unknown')}.json"
        if not self.fresh and cache_file.exists():
            try:
                cached = CaseResult.model_validate_json(cache_file.read_text(encoding="utf-8"))
                if cached.cache_key == key:
                    return cached
            except Exception:
                pass
        trace: list[dict] = []
        result = self._run(raw, key, trace)
        trace.append({"step": "final", "status": result.status, "flags": result.flags,
                      "row": result.row.model_dump(mode="json")})
        tpath = self.trace_dir / f"{result.case_id}.jsonl"
        tpath.write_text("".join(json.dumps(t, default=str, ensure_ascii=False) + "\n" for t in trace), encoding="utf-8")
        if {"parse_failed", "creative_call_failed", "draft_failed"} & set(result.flags):
            return result  # not cached, so a resumed run retries the parse
        tmp = cache_file.with_suffix(".tmp")
        tmp.write_text(result.model_dump_json(), encoding="utf-8")
        tmp.replace(cache_file)
        return result

    def _gate(self, case_id, req, spec: RequestSpec, ev, extra: list, hold, trace: list[dict]) -> list[str]:
        """Settle which requirements gate each candidate, then judge the candidates nothing else blocks."""
        asked = ([spec.required_creative_element.quote] if spec.required_creative_element else []) \
            + [q.quote for q in extra]
        flags, not_gating = [], []
        for c in ev.candidates:
            reqs = list(dict.fromkeys(c.creative_requirements + asked))
            if self.classifiers:
                keep = [r for r in reqs if gates(self.classifiers, case_id, r)]
                not_gating += [r for r in reqs if r not in keep]
                reqs = keep
            c.creative_requirements, c.requirements_resolved = reqs, True
        if not_gating:
            flags.append("requirement_not_gating")
            trace.append({"step": "S4_not_gating", "requirements": sorted(set(not_gating))})
        if not self.judges:
            return flags
        first = decide(ev, spec, AgentDraft(skipped=True), self.store, hold)
        waiting = {(c.scope_id, c.ad_id) for c in first.candidates if c.block_reasons == ["creative_unverified"]}
        results = []
        for c in ev.candidates:
            if (c.scope_id, c.ad_id) not in waiting:
                continue
            ad = self.store.ads[c.ad_id]
            script, rest = textrules.by_script(c.creative_requirements, c.ad_id,
                                               sorted({x.ad_id for x in ev.candidates}), self.store)
            verdicts = {j.model: j.judge(case_id, ad, rest) for j in self.judges} if rest and script != "fails" else {}
            if script is not None:
                verdicts["code_script_rule"] = {"overall": script}
            overall = [v["overall"] for v in verdicts.values()]
            c.creative_verdict = ("fails" if script == "fails" else "meets" if set(overall) == {"meets"} else
                                  "fails" if set(overall) == {"fails"} else "unconfirmed")
            if c.creative_verdict == "unconfirmed":
                flags.append("creative_held")
            if any(v.get("parse_failed") for v in verdicts.values()):
                flags.append("creative_call_failed")
            results.append({"scope_id": c.scope_id, "ad_id": c.ad_id, "verdict": c.creative_verdict,
                            "requirements": c.creative_requirements, "models": verdicts})
        trace.append({"step": "S4_creative_gate", "checks": results})
        return sorted(set(flags))

    def _complete_method(self, case_id, req, spec: RequestSpec, applied: dict, trace: list[dict]) -> RequestSpec:
        """Priced blocks but no parsed method: re-ask once. Never a fallback formula (DF1)."""
        if self.parser is None or spec.projection_method is not None \
                or not any(ap.block_price is not None for ap in applied.values()):
            return spec
        again, _ = ground_spec(self.parser.reask_method(case_id, req.question).spec, req.question)
        trace.append({"step": "S2_method_completeness",
                      "found": again.projection_method.model_dump(mode="json") if again.projection_method else None})
        return spec.model_copy(update={"projection_method": again.projection_method})

    def _complete_terms(self, case_id, req, spec: RequestSpec, applied: dict, trace: list[dict]):
        """DF5: for net_value without a column value, every candidate ad needs a grounded per-unit value
        (question or limit row). Otherwise re-ask once naming the ads, then flag."""
        if self.parser is None or req.objective != "net_value" or req.outcome_value_usd is not None:
            return spec, []
        ads = sorted({c.ad_id for c in self.tools.assemble_evidence(req, spec).candidates})

        def missing(s: RequestSpec) -> list[str]:
            have = {t.ad_id for t in s.signed_terms}  # any date: whether it is in force is decided later
            have |= {a for (_, a), ap in applied.items() if ap.contribution is not None}
            return [a for a in ads if a not in have]

        first = missing(spec)
        if not first:
            return spec, []
        again, _ = ground_spec(self.parser.reask_terms(case_id, req.question, first).spec, req.question)
        extra = [t for t in again.signed_terms if t.ad_id in first]
        spec = spec.model_copy(update={
            "signed_terms": spec.signed_terms + extra,
            "incentive_basis": spec.incentive_basis or again.incentive_basis})
        still = missing(spec)
        trace.append({"step": "S2_completeness", "missing_before": first, "added": [t.model_dump(mode="json") for t in extra],
                      "missing_after": still})
        return spec, still

    def _run(self, raw: dict, key: str, trace: list[dict]) -> CaseResult:
        case_id = (raw.get("case_id") or "").strip() or "unknown"
        ts = datetime.now(timezone.utc).isoformat()
        # ---- S1
        req, errors = validate_input(raw, self.store)
        trace.append({"step": "S1_input", "ts": ts, "mode": self.mode, "code_version": self.version,
                      "ok": req is not None, "errors": errors})
        if req is None:
            try:
                budget = float(raw.get("budget_usd", ""))
            except ValueError:
                budget = None
            row = fail_closed_row(case_id, budget, "input row failed validation (" + "; ".join(errors) + ")")
            return CaseResult(case_id=case_id, status="input_error", flags=["input_error"], row=row, cache_key=key, mode=self.mode)

        # ---- S2 (LLM question parser; skipped in --no-llm)
        s2_flags: list[str] = []
        if self.parser is not None:
            po = self.parser.parse(case_id, req.question)
            raw_spec = po.spec
            spec, dropped = ground_spec(raw_spec, req.question)
            if spec.parse_failed:
                s2_flags.append("parse_failed")
            trace.append({"step": "S2_parse", "skipped": False, "model": self.parser.model,
                          "prompt_hash": self.parser.phash, "cache_key": po.cache_key, "cache_hit": po.cache_hit,
                          "attempts": po.attempts, "validation_errors": po.errors, "schema_mode": po.schema_mode,
                          "raw_spec": raw_spec.model_dump(mode="json"), "spec": spec.model_dump(mode="json"),
                          "ungrounded_dropped": dropped})
            unexcluded = [d for d in dropped if d["why"] == "no exclusion of other markets stated"]
            if unexcluded:  # D16: keep what the heuristic did not apply visible
                trace.append({"step": "S2_restriction_not_applied", "reason": "no exclusive wording in the quote",
                              "entries": unexcluded})
        else:
            spec = RequestSpec(skipped=True)
            dropped = []
            trace.append({"step": "S2_parse", "skipped": True, "spec": spec.model_dump(mode="json"),
                          "ungrounded_dropped": dropped})

        # ---- S2 second reading (D26): a constraint either parser quotes applies; conflicting values hold the case
        hold, extra_requirements = None, []
        if self.second_parser is not None:
            po2 = self.second_parser.parse(case_id, req.question)
            spec2, dropped2 = ground_spec(po2.spec, req.question)
            both_failed = spec.parse_failed and spec2.parse_failed
            spec, conflicts, differs, extra_requirements = merge_specs(spec, spec2)
            trace.append({"step": "S2_second_parser", "model": self.second_parser.model, "cache_hit": po2.cache_hit,
                          "spec": spec2.model_dump(mode="json"), "ungrounded_dropped": dropped2,
                          "differing_fields": differs, "conflicting_fields": conflicts,
                          "merged_spec": spec.model_dump(mode="json")})
            if differs:
                s2_flags.append("parser_disagreement")
            if conflicts:
                hold = "parser_conflict"
                s2_flags.append("parser_conflict")
            if both_failed:
                hold = "parse_unavailable"
                s2_flags.append("parse_failed")

        if self.second_parser is None and self.parser is not None and spec.parse_failed:
            hold = "parse_unavailable"

        # ---- S2b: terms in the governing limit row of every candidate (code picks the row)
        applied: dict = {}
        limit_flags: list[str] = []
        if self.limit_reader is not None:
            for c in self.tools.assemble_evidence(req, spec).candidates:
                ap = apply_limit(case_id, self.store.limits_by_pair.get((c.scope_id, c.ad_id), []), req.as_of,
                                 self.limit_reader)
                if ap is not None:
                    applied[(c.scope_id, c.ad_id)] = ap
                    limit_flags += ap.flags
            trace.append({"step": "S2b_limits", "model": self.limit_reader.parser.model,
                          "prompt_hash": self.limit_reader.parser.phash,
                          "rows": [{"scope_id": s, "ad_id": a, "limit_id": ap.limit_id, "cap_usd": ap.cap_usd,
                                    "block_price": ap.block_price, "contribution": ap.contribution,
                                    "incentive_reflected": ap.incentive_reflected, "problem": ap.problem,
                                    "flags": ap.flags, "dropped": ap.dropped,
                                    "terms": ap.terms.model_dump(mode="json") if ap.terms else None}
                                   for (s, a), ap in applied.items()]})
            spec = self._complete_method(case_id, req, spec, applied, trace)
            spec, missed = self._complete_terms(case_id, req, spec, applied, trace)
            if missed:
                s2_flags.append("missed_terms")

        # ---- S3
        ev = self.tools.assemble_evidence(req, spec, applied)
        trace.append({"step": "S3_retrieval",
                      "retrieved": [r.model_dump() for r in ev.retrieval.retrieved],
                      "excluded": [e.model_dump() for e in ev.retrieval.excluded],
                      "unresolved_refs": ev.unresolved_refs,
                      "candidates": [{"scope_id": c.scope_id, "ad_id": c.ad_id, "deliveries": c.metric.delivery_ids,
                                      "primary": c.metric.primary.model_dump(mode="json"),
                                      "secondary": c.metric.secondary.model_dump(mode="json"),
                                      "meets_limit": c.metric.meets_limit, "scope_cap": c.scope_cap,
                                      "ad_cap": c.ad_cap, "ad_limit_id": c.ad_limit_id} for c in ev.candidates],
                      "comparisons": [c.comparison_id for c in ev.comparisons],
                      "video_deliveries": sorted(ev.video_segments)})

        # ---- S4a: creative gate (D24, D25). The model can only hold money, never add it.
        s2_flags += self._gate(case_id, req, spec, ev, extra_requirements, hold, trace)
        draft = AgentDraft(skipped=True)

        # ---- S5
        pr = decide(ev, spec, draft, self.store, hold)
        trace.append({"step": "S5_policy",
                      "candidates": [{"scope_id": c.scope_id, "ad_id": c.ad_id, "fundable": c.fundable,
                                      "efficiency": c.efficiency, "pair_cap": c.pair_cap, "cap_source": c.cap_source,
                                      "block_reasons": c.block_reasons} for c in pr.candidates],
                      "allocations": [a.model_dump() for a in pr.allocations], "unallocated": pr.unallocated,
                      "feasibility": pr.feasibility.model_dump(mode="json") if pr.feasibility else None,
                      "dropped_exclusions": pr.dropped_exclusions, "flags": pr.flags})

        # ---- S4b: drafting. Text only; the allocation above is final.
        if self.drafter is not None:
            draft, record = self.drafter.draft(case_id, ev, pr, spec, self.store)
            trace.append({"step": "S4_draft", "model": self.drafter.model, **record,
                          "draft": draft.model_dump(mode="json")})
            if record["parse_failed"]:
                s2_flags.append("draft_failed")
            if record["problems"]:
                s2_flags.append("draft_check_failed")
            if record["missed"]:
                s2_flags.append("ask_possibly_missed")

        # ---- S6 + S7
        flags = list(dict.fromkeys(list(pr.flags) + s2_flags + sorted(set(limit_flags)) + [f"ungrounded:{d['field']}" for d in dropped]))
        if ev.unresolved_refs:
            flags.append("unresolved_refs")
        row = build_row(ev, pr, draft, spec, self.store)
        hard, soft = check_row(row, ev, pr.candidates, self.store)
        trace.append({"step": "S7_row_checks", "hard": hard, "soft": soft})
        flags += soft
        if hard:
            row = fail_closed_row(case_id, req.budget_usd, "row failed validation (" + "; ".join(hard[:3]) + ")",
                                  metrics=row.decision_metrics)
            return CaseResult(case_id=case_id, status="validation_failed", flags=flags + ["validation_failed"],
                              row=row, cache_key=key, mode=self.mode)
        if not row.allocations and req.budget_usd > 0:
            status = "insufficient_evidence"
        elif flags:
            status = "flagged"
        else:
            status = "ok"
        return CaseResult(case_id=case_id, status=status, flags=flags, row=row, cache_key=key, mode=self.mode)


def prewarm_limits(store: EvidenceStore, raws: list[dict], reader) -> None:
    """Extract the governing limit reasons of these cases in batches, cached per reason."""
    tools, items = Tools(store), {}
    for raw in raws:
        req, _ = validate_input(raw, store)
        if req is None:
            continue
        for c in tools.assemble_evidence(req, RequestSpec(skipped=True)).candidates:
            rows = usable_rows(store.limits_by_pair.get((c.scope_id, c.ad_id), []), req.as_of)
            if rows:
                items.setdefault(rows[0].reason, req.case_id)
    stats = reader.parser.parse_batch([(cid, reason) for reason, cid in items.items()])
    print(f"S2b prewarm: {stats}")


def report_stop(stop, pipe: "Pipeline", subset: list[dict], args, argv: list[str]) -> int:
    """A quota stop: record what is left and how to resume. Nothing already done is lost."""
    pending = []
    for raw in subset:
        f = pipe.cache_dir / f"{raw.get('case_id')}.json"
        done = False
        if f.exists():
            try:
                done = CaseResult.model_validate_json(f.read_text(encoding="utf-8")).cache_key == pipe.cache_key(raw)
            except Exception:  # noqa: BLE001
                done = False
        if not done:
            pending.append(raw.get("case_id"))
    keep = [a for a in argv if a != "--rerun-flagged"]  # --fresh stays: it reuses this run_id's calls only
    if "--run-id" not in keep:
        keep += ["--run-id", args.run_id]
    resume = "code/.venv/Scripts/python code/main.py " + " ".join(f'"{a}"' if " " in a else a for a in keep)
    out = CODE_DIR / "logs" / f"pending_{args.run_id}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({"reason": stop.kind, "message": stop.message, "pending": pending, "resume": resume},
                              indent=1), encoding="utf-8")
    hint = {"daily": "Daily request quotas reset at midnight Pacific time.",
            "billing": "Add prepaid credits before resuming.",
            "max_requests": "Raise --max-requests to continue.",
            "max_cost": "Raise --max-cost to continue."}[stop.kind]
    print(f"STOPPED ({stop.kind}): {len(subset) - len(pending)} of {len(subset)} cases done, {len(pending)} pending "
          f"(listed in {out}). {hint}\nResume with:\n  {resume}", file=sys.stderr)
    return 3


def write_usage_report(run_id: str, output: Path) -> None:
    """evaluation/usage_report.md for the run that wrote output.csv, from that run_id's calls only."""
    spec = importlib.util.spec_from_file_location("usage_report", CODE_DIR / "evaluation" / "usage_report.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.main(["--run-id", run_id, "--judge-run-id", f"{run_id}-judge", "--output", str(output)])


# ============================================================================ CLI
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", default=str(DATASET_DIR / "marketing_requests.csv"))
    ap.add_argument("--output", default=str(REPO_DIR / "output.csv"))
    ap.add_argument("--dataset", default=str(DATASET_DIR))
    ap.add_argument("--limit", type=int)
    ap.add_argument("--ids", help="comma-separated case ids")
    ap.add_argument("--no-llm", action="store_true", help="deterministic path only (S2/S4 skipped)")
    ap.add_argument("--s2", action="store_true", help="enable the S2 question parser (S4 still skipped)")
    ap.add_argument("--no-s2-cache", action="store_true", help="ignore cached S2 parses")
    ap.add_argument("--fresh", action="store_true",
                    help="ignore cached results and every model cache from other run_ids")
    ap.add_argument("--rerun-flagged", action="store_true", help="recompute only cached cases whose status is not ok")
    ap.add_argument("--concurrency", type=int, default=4)
    ap.add_argument("--trace-dir", help="default: code/traces for output.csv, else code/dev_traces/<mode>")
    ap.add_argument("--max-requests", type=int, help="stop cleanly after this many model requests")
    ap.add_argument("--gate", action="store_true", help="run the S4 creative gate (two models)")
    ap.add_argument("--draft", action="store_true", help="run the S4 drafting call")
    ap.add_argument("--draft-model", help="drafting model (default MODEL_DRAFT)")
    ap.add_argument("--no-escalate", action="store_true", help="do not send failing drafts to the stronger model")
    ap.add_argument("--no-second-parser", action="store_true", help="skip the second question reading (D26)")
    ap.add_argument("--max-cost", type=float, help="stop cleanly once this run_id has spent this many dollars")
    ap.add_argument("--run-id", default=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
    args = ap.parse_args(argv)

    if not args.no_llm and not args.s2:  # the default is the whole pipeline
        args.s2 = args.gate = args.draft = True
    parser = limit_reader = second = None
    judges, classifiers, drafter = [], [], None
    if args.s2:
        import config  # loads code/.env; the key value is never printed
        try:
            config.require_api_key()
        except config.MissingKeyError as e:
            print(f"ERROR: {e}", file=sys.stderr)
            return 2
        from agent import LimitParser, RequestParser
        from llm_log import LLMClient
        client = LLMClient(run_id=args.run_id, max_requests=args.max_requests, max_cost=args.max_cost)
        use_cache = not (args.no_s2_cache or args.fresh)  # D13: --fresh makes every call under this run_id
        parser = RequestParser(client, use_cache=use_cache)
        limit_reader = LimitReader(LimitParser(client, use_cache=use_cache))
        if not args.no_second_parser:
            second = RequestParser(client, model=config.MODEL_PARSE_SECOND, use_cache=use_cache)
        from creative import CLASSIFIER_MODELS, CreativeJudge, RequirementClassifier
        classifiers = [RequirementClassifier(client, model=m, use_cache=use_cache) for m in CLASSIFIER_MODELS]
        if args.gate:
            judges = [CreativeJudge(client, model=m, use_cache=use_cache) for m in config.GATE_MODELS]
        if args.draft:
            drafter = Drafter(client, model=args.draft_model or config.MODEL_DRAFT, use_cache=use_cache)
            if not args.no_escalate:
                drafter.escalate = Drafter(client, model=config.MODEL_DRAFT_ESCALATE, use_cache=use_cache)

    store = EvidenceStore(Path(args.dataset))
    raws = read_requests(Path(args.input))
    subset = raws
    if args.ids:
        want = {x.strip() for x in args.ids.split(",") if x.strip()}
        subset = [r for r in raws if r.get("case_id") in want]
    if args.limit is not None:
        subset = subset[: args.limit]
    partial = len(subset) != len(raws)
    out_path = Path(args.output)
    if partial and out_path.name == "output.csv":
        out_path = out_path.with_name("output.partial.csv")

    mode = "llm" if drafter else "s2" if parser else "no_llm"
    trace_dir = Path(args.trace_dir) if args.trace_dir else \
        CODE_DIR / "traces" if out_path.name == "output.csv" else CODE_DIR / "dev_traces" / mode
    pipe = Pipeline(store, use_llm=False, trace_dir=trace_dir,
                    cache_dir=CODE_DIR / ".cache" / "results" / mode, fresh=args.fresh, parser=parser,
                    limit_reader=limit_reader, second_parser=second, judges=judges, classifiers=classifiers,
                    drafter=drafter)
    if args.rerun_flagged:
        for r in subset:
            f = pipe.cache_dir / f"{r.get('case_id')}.json"
            if f.exists():
                try:
                    if CaseResult.model_validate_json(f.read_text(encoding="utf-8")).status != "ok":
                        f.unlink()
                except Exception:
                    f.unlink()

    try:
        if limit_reader is not None:
            prewarm_limits(store, subset, limit_reader)
        with ThreadPoolExecutor(max_workers=max(1, args.concurrency)) as ex:
            results = list(ex.map(pipe.run_safely, subset))
    except QuotaStop as stop:
        return report_stop(stop, pipe, subset, args, sys.argv[1:] if argv is None else argv)

    rows = [r.row for r in results]
    text = to_csv_text(rows)
    requests = {}
    for raw in subset:
        req, _ = validate_input(raw, store)
        if req:
            requests[req.case_id] = req
    errs = file_gate(text, [r.case_id for r in results], requests, store)
    counts: dict[str, int] = {}
    for r in results:
        counts[r.status] = counts.get(r.status, 0) + 1
    print(f"cases={len(results)} statuses={dict(sorted(counts.items()))} mode={mode} code_version={pipe.version} run_id={args.run_id}")
    if errs:
        print(f"S8 gate FAILED ({len(errs)} problems); {out_path} not written:", file=sys.stderr)
        for e in errs[:30]:
            print("  -", e, file=sys.stderr)
        return 1
    write_text_atomic(out_path, text)
    print(f"S8 gate passed; wrote {out_path} ({len(rows)} rows)")
    if args.s2 and out_path.name == "output.csv":
        write_usage_report(args.run_id, out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
