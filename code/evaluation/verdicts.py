"""One verdict per case: Evidence, Reasoning, Decision (SPEC §9.2). Uses only rederive.py."""
from __future__ import annotations

import json
import re
from pathlib import Path

from rederive import Data, arm_differences, candidates, governing_limit, norm, reallocate, unquoted

_SCRIPT_RANGES = {"english": (0x0041, 0x024F), "telugu": (0x0C00, 0x0C7F), "hindi": (0x0900, 0x097F),
                  "marathi": (0x0900, 0x097F)}


def _copy_in_language(copy: str, requirement: str) -> bool:
    """True if the requirement asks for one language and most letters of the copy are in its script."""
    named = [w for w in _SCRIPT_RANGES if re.search(rf"\b{w}\b", requirement, re.I)]
    if len(named) != 1 or not re.search(r"\b(copy|caption|text|wording)\b", requirement, re.I):
        return False
    low, high = _SCRIPT_RANGES[named[0]]
    letters = [ch for ch in copy or "" if ch.isalpha()]
    return bool(letters) and sum(low <= ord(ch) <= high for ch in letters) > len(letters) / 2


SOFT_STEPS = ("S2_parse", "S2_second_parser", "S2b_limits", "S4_creative_gate", "S4_draft", "S5_policy", "S7_row_checks")


def source_problem(data: Data, req: dict, sid: str):
    """None if the cited record exists, was known at the cutoff and belongs to this case."""
    cid, as_of = req["case_id"], req["as_of"]

    def mine(delivery_id):
        d = data.deliveries.get(delivery_id)
        if not d:
            return False
        scope = data.scopes.get(d["scope_id"])
        ad = data.ads.get(d["ad_id"])
        if not scope:
            return False
        # this case's placements, or a peer placement (which belongs to no case) of the same campaign
        return scope["case_id"] == cid or (scope["case_id"] is None and (ad or {}).get("campaign_id") == req["campaign_id"])

    if sid in (cid, req["campaign_id"]):
        return None
    if sid in data.ads:
        return None if data.ads[sid]["campaign_id"] == req["campaign_id"] else "ad of another campaign"
    if sid in data.scopes:
        return None if data.scopes[sid]["case_id"] in (cid, None) else "scope of another case"
    if sid in data.deliveries:
        if data.deliveries[sid]["delivery_date"] > as_of:
            return "delivered after the cutoff"
        return None if mine(sid) else "delivery of another case"
    for table in (data.outcomes, data.secondaries, data.segments):
        if sid in table:
            if table[sid]["reported_on"] > as_of:
                return "reported after the cutoff"
            return None if mine(table[sid]["delivery_id"]) else "record of another case"
    if sid in data.limits:
        lim = data.limits[sid]
        if lim["reported_on"] > as_of or lim["effective_on"] > as_of:
            return "limit not in force at the cutoff"
        scope = data.scopes.get(lim["scope_id"])
        return None if scope and scope["case_id"] == cid else "limit of another case"
    rows = [r for r in data.t["ab_tests"] if r["comparison_id"] == sid]
    if rows:
        if all(r["reported_on"] > as_of for r in rows):
            return "comparison reported after the cutoff"
        return None if any(mine(r["delivery_id"]) for r in rows) else "comparison of another case"
    return "unknown id"


def _numbers(text) -> set:
    return {float(m.replace(",", "")) for m in re.findall(r"\d[\d,]*(?:\.\d+)?", str(text or ""))}


def judge_case(data: Data, req: dict, row: dict, trace: dict) -> dict:
    fail: dict[str, list] = {"evidence": [], "reasoning": [], "decision": []}
    issue: dict[str, list] = {"evidence": [], "reasoning": [], "decision": []}
    cid, as_of, budget = req["case_id"], req["as_of"], float(req["budget_usd"])
    allocs = json.loads(row["allocations_json"])
    metrics = json.loads(row["decision_metrics_json"])
    refs = json.loads(row["evidence_refs_json"])
    recs = json.loads(row["creative_recommendations_json"])
    comps = json.loads(row["comparisons_json"])
    plan = {(a["scope"]["scope_id"], a["ad_variant_id"]): a["allocation_usd"] for a in allocs}

    # ---------------- Evidence
    retrieved = {r["id"] for r in trace.get("S3_retrieval", {}).get("retrieved", [])}
    cands = candidates(data, req)
    if "S3_retrieval" not in trace:
        fail["evidence"].append("no retrieval step in the trace")
    else:
        for scope in data.t["case_scopes"]:
            if scope["case_id"] == cid and scope["scope_id"] not in retrieved:
                issue["evidence"].append(f"{scope['scope_id']} was not retrieved")
        missing = sorted({i for c in cands.values() for i in c["o_ids"] + c["s_ids"] if i not in retrieved})
        if missing:
            issue["evidence"].append(f"reports not retrieved: {missing[:4]}")
    cited = [e["source_id"] for e in refs] + [r["source_id"] for r in recs if r.get("source_id")]
    for sid in cited:
        why = source_problem(data, req, sid)
        if why:
            fail["evidence"].append(f"cites {sid}: {why}")
    ref_ids = set(cited)
    for key in plan:
        c = cands.get(key)
        if c and not set(c["o_ids"] + c["s_ids"]) <= ref_ids:
            issue["evidence"].append(f"funded {key[1]} in {key[0]} without citing its reports")

    # ---------------- Reasoning
    redo = reallocate(data, req, trace)
    info = redo["info"]
    seen = {(m["scope"]["scope_id"], m["ad_variant_id"]) for m in metrics}
    if seen != set(cands):
        fail["reasoning"].append(f"metric rows differ from the case's candidates (missing {len(set(cands) - seen)}, "
                                 f"extra {len(seen - set(cands))})")
    for m in metrics:
        key = (m["scope"]["scope_id"], m["ad_variant_id"])
        c = info.get(key)
        if not c:
            continue
        where = f"{key[1]} in {key[0]}"
        if abs(m["spend_usd"] - c["spend"]) > 0.011 or m["qualifying_outcomes"] != c["n"]:
            fail["reasoning"].append(f"{where}: spend or outcomes differ from the records")
        sec = m["secondary"]
        want = None if c["rate"] is None else float(c["rate"])
        if (want is None) != (sec["value"] is None) or (want is not None and abs(sec["value"] - want) > 0.011) \
                or sec["meets_limit"] != c["meets"]:
            fail["reasoning"].append(f"{where}: secondary value or meets_limit differs")
        prim = m["primary"]
        if prim["status"] == "confirmed" and c["n"] is not None:
            if req["objective"] == "cost_per_outcome":
                expect = round(c["spend"] / c["n"], 2) if c["n"] else None
            elif req["objective"] == "max_confirmed_outcomes":
                expect = c["n"]
            else:
                expect = None if c["unit"] is None else round(c["n"] * (c["unit"] - c["inc"]) - c["spend"], 2)
            if expect is not None and (prim["value"] is None or abs(prim["value"] - expect) > 0.011):
                fail["reasoning"].append(f"{where}: primary value {prim['value']} != {expect}")
        if prim["status"] == "projected" and c["price"] is None:
            fail["reasoning"].append(f"{where}: projected value without a block price")
    ab = {}
    for r in data.t["ab_tests"]:
        ab.setdefault(r["comparison_id"], []).append(r)
    for comp in comps:
        if comp.get("status") == "analyzed":
            rows = [r for r in ab.get(comp.get("comparison_id"), []) if r["reported_on"] <= as_of]
            if not rows:
                fail["reasoning"].append(f"comparison {comp.get('comparison_id')} is not completed at the cutoff")
                continue
            if sorted(comp.get("arms", [])) != sorted({r["arm_id"] for r in rows}):
                fail["reasoning"].append(f"{comp['comparison_id']}: arms differ from the record")
            if set(comp.get("varied", [])) - {r["changed_element"] for r in rows} - arm_differences(data, rows,
                                                                                                    comp.get("varied", [])):
                fail["reasoning"].append(f"{comp['comparison_id']}: 'varied' is not the recorded change")
        else:
            if comp.get("comparison_id") is not None or not comp.get("decision_rule"):
                fail["reasoning"].append("proposed test needs a null comparison_id and a decision rule")
            if "available_for_test_usd" in comp:
                if abs(comp["available_for_test_usd"] - (budget - sum(plan.values()))) > 0.011:
                    fail["reasoning"].append("test money available does not equal the unallocated budget")
                cost = comp.get("estimated_cost_usd")
                if cost is not None and comp.get("fits_budget") != (cost <= comp["available_for_test_usd"] + 1e-9):
                    fail["reasoning"].append("fits_budget does not follow from cost and available money")
    bad = unquoted(redo["spec"], req["question"])
    if bad:
        fail["reasoning"].append(f"constraints quoting text not in the request: {bad[:2]}")
    fail["reasoning"] += redo["problems"]
    known = _numbers(req["question"]) | _numbers(json.dumps(metrics)) | _numbers(json.dumps(allocs))
    known |= _numbers(json.dumps(refs)) | _numbers(json.dumps(comps)) | _numbers(json.dumps(recs))
    known |= {budget, float(row["unallocated_budget_usd"]), float(req["secondary_limit_pct"])}
    for key, c in info.items():
        known |= {x for x in (c["n"], c["spend"], c["pair_cap"], c["price"], c["unit"], c["projected"]) if x is not None}
        lim = governing_limit(data, *key, as_of)
        known |= _numbers(lim["reason"]) if lim else set()
    for c in info.values():  # outcomes per 100 USD, computed from the delivery records
        if c.get("n") is not None and c.get("spend"):
            known.add(round(100 * c["n"] / c["spend"], 2))
            known.add(100.0)
    text = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", " ", row["rationale"])  # dates are not figures
    stray = sorted(x for x in _numbers(text) - known if x > 31)
    if stray:
        issue["reasoning"].append(f"rationale figures not found in the evidence: {stray[:4]}")
    for ad, amount in re.findall(r"(ad_\d+) in [^,;$]+ \$(\d+)", row["rationale"].split(".")[0]):
        if not any(k[1] == ad and v == int(amount) for k, v in plan.items()):
            fail["reasoning"].append(f"rationale says {ad} got ${amount}; the allocations do not")

    # ---------------- Decision
    total = 0
    scope_used: dict[str, float] = {}
    for key, amount in plan.items():
        total += amount
        scope_used[key[0]] = scope_used.get(key[0], 0) + amount
        c = info.get(key)
        where = f"{key[1]} in {key[0]}"
        if c is None:
            fail["decision"].append(f"{where}: not an eligible client candidate of this case")
            continue
        if amount != int(amount) or amount <= 0:
            fail["decision"].append(f"{where}: amount is not a positive whole dollar")
        if c["o_state"] != "confirmed" or c["meets"] is not True:
            fail["decision"].append(f"{where}: funded without a confirmed result and a confirmed pass")
        if amount > c["pair_cap"] + 1e-9:
            fail["decision"].append(f"{where}: ${amount} exceeds its cap {c['pair_cap']}")
        if c["price"] is not None and amount != c["price"]:
            fail["decision"].append(f"{where}: a block of ${c['price']:g} was not booked whole")
        verdicts = {(g["scope_id"], g["ad_id"]): g for g in trace.get("S4_creative_gate", {}).get("checks", [])}
        if c["reqs"]:
            g = verdicts.get(key)
            models = dict(g["models"]) if g else {}
            needed = 2
            if models.pop("code_script_rule", None):  # a language requirement decided from the ad copy's script
                others = [r for r in c["reqs"] if not _copy_in_language(data.ads[key[1]]["ad_copy"], r)]
                needed = 2 if others else 0
            if not g or g["verdict"] != "meets" or len(models) < needed \
                    or any(m["overall"] != "meets" for m in models.values()):
                fail["decision"].append(f"{where}: creative requirement not confirmed by two checks")
    for sid, used in scope_used.items():
        cap = data.scopes.get(sid, {}).get("max_spend_usd")
        if cap is not None and used > cap + 1e-9:
            fail["decision"].append(f"{sid}: ${used} exceeds the scope cap {cap}")
    for s in redo["shared"].values():
        used = sum(v for k, v in plan.items() if (not s.get("ad_ids") or k[1] in s["ad_ids"])
                   and (not s.get("scope_ids") or k[0] in s["scope_ids"]))
        if used > s["usd"] + 1e-9:
            fail["decision"].append(f"shared cap ${s['usd']:g} exceeded (${used})")
    if total > budget + 1e-9:
        fail["decision"].append(f"allocations ${total} exceed the budget ${budget:g}")
    if abs(float(row["unallocated_budget_usd"]) - (budget - total)) > 0.011:
        fail["decision"].append("unallocated does not equal budget minus allocations")
    if plan != redo["plan"]:
        fail["decision"].append(f"allocation {_fmt(plan)} differs from the re-derived {_fmt(redo['plan'])}")

    flags = trace.get("final", {}).get("flags", [])
    levels = {d: "fail" if fail[d] else "issue" if issue[d] else "pass" for d in fail}
    if fail["decision"] or any("cites " in x for x in fail["evidence"]):
        verdict = "FAIL"
    elif any(v != "pass" for v in levels.values()) or flags:
        verdict = "PASS_WITH_ISSUES"
    else:
        verdict = "PASS"
    reasons = [f"{d}: {x}" for d in fail for x in fail[d]] + [f"{d} (issue): {x}" for d in issue for x in issue[d]]
    reasons += [f"flag: {f}" for f in flags]
    if not reasons:
        reasons = [f"re-derived plan {_fmt(redo['plan'])} matches; all {len(set(cited))} cited records are valid"]
    steps = [s for s in SOFT_STEPS if s in trace]
    return {"case_id": cid, "verdict": verdict, **levels, "reasons": reasons, "steps": steps}


def _fmt(plan: dict) -> str:
    return "{" + ", ".join(f"{a}@{s} ${v}" for (s, a), v in sorted(plan.items())) + "}"
