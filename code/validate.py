"""S1 input validation, quote grounding, S7 row checks and the S8 whole-file gate (SPEC §7)."""
from __future__ import annotations

import csv
import io
import json
import math
import re
import unicodedata
from datetime import date
from pathlib import Path
from typing import Optional

from pydantic import ValidationError

from schemas import CaseEvidence, OutputRow, RequestRecord, RequestSpec
from store import EvidenceStore

HEADER = ("case_id,allocations_json,unallocated_budget_usd,decision_metrics_json,"
          "creative_recommendations_json,comparisons_json,evidence_refs_json,rationale")
COLUMNS = HEADER.split(",")
JSON_COLUMNS = [c for c in COLUMNS if c.endswith("_json")]
SECRET_PATTERNS = [re.compile(p) for p in (r"AIza[0-9A-Za-z_\-]{20,}", r"\bsk-[A-Za-z0-9]{20,}")]


# ============================================================================ S1
def validate_input(raw: dict, store: EvidenceStore) -> tuple[Optional[RequestRecord], list[str]]:
    errors: list[str] = []

    def num(key, required=True):
        v = (raw.get(key) or "").strip()
        if not v:
            if required:
                errors.append(f"{key}: missing")
            return None
        try:
            f = float(v)
        except ValueError:
            errors.append(f"{key}: not a number ({v!r})")
            return None
        if math.isnan(f) or math.isinf(f) or f < 0:
            errors.append(f"{key}: invalid value ({v!r})")
            return None
        return f

    data = {k: (raw.get(k) or "").strip() for k in
            ("case_id", "campaign_id", "question", "success_event", "secondary_metric", "objective", "secondary_operator")}
    for k in ("as_of", "decision_deadline"):
        try:
            data[k] = date.fromisoformat((raw.get(k) or "").strip())
        except ValueError:
            errors.append(f"{k}: not an ISO date ({raw.get(k)!r})")
    data["budget_usd"] = num("budget_usd")
    data["secondary_limit_pct"] = num("secondary_limit_pct")
    data["outcome_value_usd"] = num("outcome_value_usd", required=False)
    data["incentive_cost_usd"] = num("incentive_cost_usd", required=False)
    if data["objective"] not in ("cost_per_outcome", "max_confirmed_outcomes", "net_value"):
        errors.append(f"objective: unknown ({data['objective']!r})")
    if data["secondary_operator"] not in ("<=", ">="):
        errors.append(f"secondary_operator: unknown ({data['secondary_operator']!r})")
    if not data["case_id"]:
        errors.append("case_id: missing")
    if data["campaign_id"] and data["campaign_id"] not in store.briefs:
        errors.append(f"campaign_id: no brief for {data['campaign_id']}")
    if data["case_id"] and not store.scopes_by_case.get(data["case_id"]):
        errors.append(f"case_id: no scopes for {data['case_id']}")
    if not errors and data["as_of"] > data["decision_deadline"]:
        errors.append("as_of is after decision_deadline")
    if errors:
        return None, errors
    try:
        return RequestRecord(**data), []
    except ValidationError as e:
        return None, [f"schema: {err['loc']}: {err['msg']}" for err in e.errors()]


# ============================================================================ grounding
def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s or "").lower()
    s = s.translate(str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-"}))
    return re.sub(r"\s+", " ", s).strip()


def is_grounded(quote: str, question: str) -> bool:
    q = _norm(quote)
    return bool(q) and q in _norm(question)


def _num_in(value, text: str) -> bool:
    """True if a number appears in text, accepting 22 / 22.0 / 22.00 / $22 / 1,200 spellings."""
    if value is None:
        return True
    nums = {float(m.replace(",", "")) for m in re.findall(r"\d[\d,]*(?:\.\d+)?", text or "")}
    return float(value) in nums


def _ids_in(ids, text: str) -> bool:
    t = _norm(text)
    return all(_norm(i) in t for i in ids or [])


def _regions_in(regions, quote: str) -> bool:
    q = _norm(quote)
    return all(_norm(r) in q for r in regions or [])


# A region restriction binds only when its own quote excludes other markets (D11)
_EXCLUSIVE = re.compile(r"\b(only|just|solely|exclusively|limited to|restricted to|no other|nowhere else)\b"
                        r"|\bthis (buy|booking) is (for|in)\b", re.I)


def _is_money(value: float, quote: str) -> bool:
    return any(float(m.group(1).replace(",", "")) == float(value)
               for m in re.finditer(r"\$\s?(\d[\d,]*(?:\.\d+)?)", quote or ""))


def _is_percent(value: float, quote: str) -> bool:
    """True if this number is written as a percentage in the quote."""
    return any(float(m.group(1).replace(",", "")) == float(value)
               for m in re.finditer(r"(\d[\d,]*(?:\.\d+)?)\s*(?:%|per\s?cent\b|percentage\b)", quote or "", re.I))


def ground_spec(spec: RequestSpec, question: str) -> tuple[RequestSpec, list[dict]]:
    """Deterministic grounding (P13). A field survives only if its quote is a verbatim substring of the
    question AND every number / ID / region it carries appears inside that quote.
    Returns (clean spec, dropped items as {field, quote, why})."""
    dropped: list[dict] = []
    data = spec.model_dump()

    def check(field: str, item) -> Optional[str]:
        if not is_grounded(item.quote, question):
            return "quote not found in question"
        q = item.quote
        if field in ("closed_regions", "restrict_to_regions") and not _regions_in(item.regions, q):
            return "region not inside quote"
        if field == "minimums" and not _num_in(item.n, q):
            return "number not inside quote"
        if field == "restrict_to_regions" and not _EXCLUSIVE.search(q):
            return "no exclusion of other markets stated"
        if field == "signed_terms" and not (_num_in(item.usd_per_outcome, q) and _ids_in([item.ad_id], q)):
            return "value or ad_id not inside quote"
        if field in ("shared_caps", "question_caps") and not _num_in(item.usd, q):
            return "amount not inside quote"
        if field == "blocks":
            if item.components:
                if item.usd is not None and abs(item.usd - item.total_usd) > 0.005:
                    return "stated total differs from its components"
                for comp in item.components:
                    if not is_grounded(comp.quote, question) or not _num_in(comp.usd, comp.quote) \
                            or not _num_in(comp.outcomes, comp.quote):
                        return "component amount not inside its quote"
            elif item.usd is None or not _num_in(item.usd, q):
                return "amount not inside quote"
        if field == "block_exclusivity":
            if item.mode == "one_overall" and (re.search(r"\beach\b", q, re.I)
                                               or not re.search(r"\bone\b|\bsingle\b", q, re.I)):
                return "one_overall not supported by quote"
            if item.mode == "each_once" and not re.search(r"\beach\b.*\bonce\b", q, re.I):
                return "each_once not supported by quote"
        if field == "projection_method" and item.basis == "historical_outcomes_per_spend":
            if not (re.search(r"spend|dollar", q, re.I) and re.search(r"outcome", q, re.I)):
                return "formula basis not inside quote"
            if item.rounding == "down" and not re.search(r"down|floor", q, re.I):
                return "rounding not inside quote"
        if field == "shared_caps" and not _ids_in(item.ad_ids + item.scope_ids, question):
            return "ids not in question"
        if field in ("question_caps", "blocks") and not _ids_in([x for x in (item.ad_id, item.scope_id) if x], question):
            return "ids not in question"
        if field == "question_caps" and item.region and not _regions_in([item.region], question):
            return "region not in question"
        if field == "test_pricing":
            for v in (item.per_arm_usd, item.one_time_fees_usd or None, item.delivery_days, item.reporting_days):
                if not _num_in(v, q):
                    return "price or duration not inside quote"
        if hasattr(item, "effective_on") and item.effective_on and item.effective_on.isoformat() not in question:
            return "effective date not in question"
        return None

    for key in ("closed_regions", "restrict_to_regions", "required_creative_element", "test_pricing",
                "blocks_no_partial", "block_exclusivity", "full_budget_alternatives", "projection_method",
                "require_positive_net", "test_from_remaining_balance", "incentive_basis"):
        v = getattr(spec, key)
        if v is not None:
            why = check(key, v)
            if why:
                data[key] = None
                dropped.append({"field": key, "quote": v.quote, "why": why})
    for key in ("signed_terms", "shared_caps", "question_caps", "blocks", "minimums", "unhandled_constraints", "wants",
                "creative_edit_constraints"):
        keep = []
        for item in getattr(spec, key):
            why = check(key, item)
            if why:
                dropped.append({"field": key, "quote": item.quote, "why": why})
            else:
                keep.append(item.model_dump())
        data[key] = keep
    closed = data.get("closed_regions")
    if closed and closed["closure"] == "single_option":  # not a market closure: surface it, do not block the market
        data["closed_regions"] = None
        data["unhandled_constraints"].append({
            "text": "one option in " + ", ".join(closed["regions"]) + " is unavailable", "kind": "restriction",
            "covering_field": None, "quote": closed["quote"]})
    for mc in data["minimums"]:
        if _is_percent(mc["n"], mc["quote"]):  # the text decides the unit, whatever the model said
            mc["unit"] = "percent"
        elif _is_money(mc["n"], mc["quote"]):
            mc["unit"] = "usd"
        if mc["applies_to"] == "unproven_only" and not re.search(r"unproven|untested|\bnew\b", mc["quote"], re.I):
            mc["applies_to"] = "all"  # drop only the unsupported value; the minimum itself stands
            dropped.append({"field": "minimums.applies_to", "quote": mc["quote"], "why": "not inside quote"})
    for u in data["unhandled_constraints"]:
        # "already covered" holds only if it names a cover and, for a parsed field, that field was filled
        f_ = u["covering_field"]
        if u["kind"] == "restates_existing_rule" and (
                f_ is None or (f_ in RequestSpec.model_fields and f_ != "require_positive_net" and not data[f_])):
            u["kind"] = "restriction"
    for key in ("referenced_ids", "conditional_notes"):
        keep = []
        for s in getattr(spec, key):
            if is_grounded(s, question):
                keep.append(s)
            else:
                dropped.append({"field": key, "quote": s, "why": "not found in question"})
        data[key] = keep
    return RequestSpec(**data), dropped


# ============================================================================ references
def ref_visible(store: EvidenceStore, sid: str, as_of: date, case_id: Optional[str] = None) -> tuple[bool, str]:
    """True if the id resolves and was known by as_of (D6)."""
    if case_id and sid == case_id:
        return True, ""
    kind = store.id_kind(sid)
    if kind is None:
        return False, "unknown id"
    iso = as_of.isoformat()
    if kind == "outcome-report" and store.outcomes[sid].reported_on > as_of:
        return False, "reported after as_of"
    if kind == "secondary-report" and store.secondaries[sid].reported_on > as_of:
        return False, "reported after as_of"
    if kind == "ad-limit":
        lim = store.limits[sid]
        if lim.reported_on > as_of or lim.effective_on > as_of:
            return False, "limit not known/in force at as_of"
    if kind == "delivery" and store.deliveries[sid].delivery_date > as_of:
        return False, "delivered after as_of"
    if kind == "ab-test" and all(r["reported_on"] > iso for r in store.ab_by_comparison[sid]):
        return False, "reported after as_of"
    if kind == "video-segment" and store.segments[sid]["reported_on"] > iso:
        return False, "reported after as_of"
    return True, ""


# ============================================================================ S7
def check_row(row: OutputRow, ev: CaseEvidence, candidates: list, store: EvidenceStore) -> tuple[list[str], list[str]]:
    """Return (hard_errors, soft_flags). `candidates` are the policy-resolved candidates (caps filled in)."""
    hard, soft = [], []
    req = ev.request
    cands = {(c.scope_id, c.ad_id): c for c in candidates}
    scope_used: dict[str, float] = {}
    total = 0
    for a in row.allocations:
        sid, aid = a.scope.scope_id, a.ad_variant_id
        sc = store.scopes.get(sid)
        ad = store.ads.get(aid)
        if sc is None or sc.case_id != req.case_id or not sc.eligible:
            hard.append(f"allocation to non-eligible scope {sid}")
        if ad is None or ad.ad_source != "campaign" or ad.campaign_id != req.campaign_id:
            hard.append(f"allocation to non-client ad {aid}")
        c = cands.get((sid, aid))
        if c is None:
            hard.append(f"allocation {aid}/{sid} has no candidate evidence")
            continue
        if not (c.metric.meets_limit is True and c.metric.primary.status == "confirmed"):
            hard.append(f"allocation {aid}/{sid} lacks confirmed primary + passing secondary")
        if c.pair_cap is None or a.allocation_usd > c.pair_cap + 1e-9:
            hard.append(f"allocation {aid}/{sid} exceeds its cap ({c.pair_cap})")
        if c.block_price is not None and abs(a.allocation_usd - c.block_price) > 1e-9:
            hard.append(f"allocation {aid}/{sid} is not the whole block price ({c.block_price})")
        if c.creative_requirements and c.creative_verdict != "meets":
            hard.append(f"allocation {aid}/{sid} has an unconfirmed creative requirement")
        scope_used[sid] = scope_used.get(sid, 0) + a.allocation_usd
        total += a.allocation_usd
    for sid, used in scope_used.items():
        cap = store.scopes[sid].max_spend_usd
        if cap is not None and used > cap + 1e-9:
            hard.append(f"scope {sid} total {used} exceeds scope cap {cap}")
    if total > req.budget_usd + 1e-9:
        hard.append(f"allocations {total} exceed budget {req.budget_usd}")
    if abs(row.unallocated_budget_usd - round(req.budget_usd - total, 2)) > 1e-9:
        hard.append("unallocated does not reconcile with budget - allocations")

    for m in row.decision_metrics:
        s = m.secondary
        if (s.value is None) != (s.status in ("pending", "unavailable")):
            hard.append(f"secondary value/status mismatch for {m.ad_variant_id}/{m.scope.scope_id}")
        if (m.primary.value is None) != (m.primary.status in ("pending", "unavailable")):
            hard.append(f"primary value/status mismatch for {m.ad_variant_id}/{m.scope.scope_id}")
        if s.value is None and s.meets_limit is not None:
            hard.append(f"meets_limit set without a value for {m.ad_variant_id}/{m.scope.scope_id}")

    ids = [e.source_id for e in row.evidence_refs]
    ids += [c.get("source_id") for c in row.creative_recommendations if c.get("source_id")]
    for sid in ids:
        ok, why = ref_visible(store, sid, req.as_of, req.case_id)
        if not ok:
            hard.append(f"evidence ref {sid}: {why}")
    for c in row.comparisons:
        if c.get("status") == "analyzed":
            cid = c.get("comparison_id")
            if cid not in store.ab_by_comparison:
                hard.append(f"analyzed comparison {cid} does not exist")
            else:
                arms = {r["arm_id"] for r in store.ab_by_comparison[cid]}
                if not set(c.get("arms", [])) <= arms:
                    hard.append(f"comparison {cid} arms {c.get('arms')} not in {sorted(arms)}")
        elif c.get("status") == "proposed":
            if c.get("comparison_id") is not None or not c.get("decision_rule"):
                hard.append("proposed comparison needs null comparison_id and a decision_rule")
        else:
            hard.append(f"comparison has unknown status {c.get('status')!r}")
    if not row.rationale.strip():
        hard.append("empty rationale")
    if len(row.rationale) > 600:
        soft.append("rationale over 600 chars")
    return hard, soft


# ============================================================================ serialisation
def _num(x: float):
    return int(x) if float(x).is_integer() else round(float(x), 2)


def dumps(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def serialize_row(row: OutputRow) -> list[str]:
    return [
        row.case_id,
        dumps([a.model_dump() for a in row.allocations]),
        str(_num(row.unallocated_budget_usd)),
        dumps([m.model_dump() for m in row.decision_metrics]),
        dumps(row.creative_recommendations),
        dumps(row.comparisons),
        dumps([e.model_dump() for e in row.evidence_refs]),
        " ".join(row.rationale.split()),
    ]


def to_csv_text(rows: list[OutputRow]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
    w.writerow(COLUMNS)
    for r in rows:
        w.writerow(serialize_row(r))
    return buf.getvalue()


def write_text_atomic(path: Path, text: str) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_bytes(text.encode("utf-8"))
    tmp.replace(path)


# ============================================================================ S8
def file_gate(csv_text: str, expected_ids: list[str], requests: dict[str, RequestRecord],
              store: EvidenceStore) -> list[str]:
    """Whole-file checks over the serialised CSV text. Returns a list of failures (empty = pass)."""
    errs: list[str] = []
    if csv_text.startswith("﻿"):
        errs.append("file starts with a BOM")
    if "\r" in csv_text:
        errs.append("CR characters found (must be LF only)")
    lines = csv_text.split("\n", 1)
    if lines[0] != HEADER:
        errs.append("header does not match the contract exactly")
    rows = list(csv.reader(io.StringIO(csv_text)))
    body = rows[1:]
    if len(body) != len(expected_ids):
        errs.append(f"record count {len(body)} != expected {len(expected_ids)}")
    ids = [r[0] if r else "" for r in body]
    if ids != expected_ids:
        missing = set(expected_ids) - set(ids)
        extra = set(ids) - set(expected_ids)
        errs.append(f"case_id order/coverage mismatch (missing {len(missing)}, extra {len(extra)}, dupes {len(ids) - len(set(ids))})")
    for r in body:
        if len(r) != len(COLUMNS):
            errs.append(f"{r[:1]}: {len(r)} fields")
            continue
        cid = r[0]
        cells = dict(zip(COLUMNS, r))
        parsed = {}
        for col in JSON_COLUMNS:
            raw = cells[col]
            try:
                v = json.loads(raw, parse_constant=lambda c: (_ for _ in ()).throw(ValueError(c)))
            except ValueError as e:
                errs.append(f"{cid}.{col}: invalid JSON ({e})")
                continue
            if not isinstance(v, list) or not all(isinstance(x, dict) for x in v):
                errs.append(f"{cid}.{col}: not an array of objects")
            if "\n" in raw or raw != dumps(v):
                errs.append(f"{cid}.{col}: not compact single-line JSON")
            parsed[col] = v
        try:
            unalloc = float(cells["unallocated_budget_usd"])
            if math.isnan(unalloc) or math.isinf(unalloc):
                raise ValueError
        except ValueError:
            errs.append(f"{cid}: unallocated_budget_usd not a finite number")
            continue
        if not cells["rationale"].strip():
            errs.append(f"{cid}: empty rationale")
        for pat in SECRET_PATTERNS:
            if any(pat.search(c) for c in r):
                errs.append(f"{cid}: possible secret in output")
        req = requests.get(cid)
        if req is None or "allocations_json" not in parsed:
            continue
        total = 0.0
        for a in parsed["allocations_json"]:
            sid = (a.get("scope") or {}).get("scope_id")
            aid = a.get("ad_variant_id")
            amt = a.get("allocation_usd")
            sc, ad = store.scopes.get(sid), store.ads.get(aid)
            if not isinstance(amt, int) or amt <= 0:
                errs.append(f"{cid}: allocation amount {amt!r} is not a positive integer")
                continue
            if sc is None or sc.case_id != cid or not sc.eligible:
                errs.append(f"{cid}: allocation to non-eligible scope {sid}")
            if ad is None or ad.ad_source != "campaign" or ad.campaign_id != req.campaign_id:
                errs.append(f"{cid}: allocation to non-client ad {aid}")
            total += amt
        if total > req.budget_usd + 1e-9:
            errs.append(f"{cid}: allocations exceed budget")
        if abs(unalloc - round(req.budget_usd - total, 2)) > 1e-9:
            errs.append(f"{cid}: unallocated does not reconcile")
        for e in parsed.get("evidence_refs_json", []):
            ok, why = ref_visible(store, e.get("source_id", ""), req.as_of, cid)
            if not ok:
                errs.append(f"{cid}: evidence ref {e.get('source_id')}: {why}")
    return errs
