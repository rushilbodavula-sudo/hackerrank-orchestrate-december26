"""Independent re-derivation of one case (SPEC §9.2).

Shares no code with the pipeline: standard library only, its own SQL, its own
metric, cap and allocation arithmetic. The one thing it takes from the trace is
what the models *read* (constraints, limit-note terms, gate verdicts); every
quote is re-checked here against the source text, and all money is recomputed.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import sqlite3
from fractions import Fraction
from itertools import combinations
from pathlib import Path

TABLES = ["ads", "case_scopes", "delivery_report", "outcome_reports", "secondary_reports", "ad_limits",
          "ab_tests", "video_segment_metrics"]


class Data:
    def __init__(self, directory: Path):
        self.directory = Path(directory)
        self.t: dict[str, list[dict]] = {}
        for name in TABLES:
            con = sqlite3.connect(f"file:{(Path(directory) / f'{name}.sqlite').as_posix()}?mode=ro", uri=True)
            con.row_factory = sqlite3.Row
            self.t[name] = [dict(r) for r in con.execute(f'SELECT * FROM "{name}"')]
            con.close()
        self.ads = {r["ad_id"]: r for r in self.t["ads"]}
        self.scopes = {r["scope_id"]: r for r in self.t["case_scopes"]}
        self.deliveries = {r["delivery_id"]: r for r in self.t["delivery_report"]}
        self.outcomes = {r["report_id"]: r for r in self.t["outcome_reports"]}
        self.secondaries = {r["report_id"]: r for r in self.t["secondary_reports"]}
        self.limits = {r["limit_id"]: r for r in self.t["ad_limits"]}
        self.segments = {r["segment_report_id"]: r for r in self.t["video_segment_metrics"]}
        self.by = {}
        for table, key in (("outcome_reports", "delivery_id"), ("secondary_reports", "delivery_id")):
            d: dict[str, list] = {}
            for r in self.t[table]:
                d.setdefault(r[key], []).append(r)
            self.by[table] = d


def arm_differences(data: "Data", rows: list[dict], claimed: list[str]) -> set[str]:
    """The entries of `claimed` that the two arms' own ad records bear out."""
    arms: dict[str, set] = {}
    for r in rows:
        delivery = data.deliveries.get(r["delivery_id"])
        if delivery:
            arms.setdefault(r["arm_id"], set()).add((delivery["ad_id"], r["delivery_id"]))
    if len(arms) != 2:
        return set()
    sides = []
    for members in arms.values():
        ad = data.ads[sorted(members)[0][0]]
        files = [p for p in re.split(r"[;|,\n]", ad["media_path"] or "") if p.strip()]
        sides.append({
            "copy": " ".join((ad["ad_copy"] or "").split()).lower(), "cta": " ".join((ad["cta"] or "").split()).lower(),
            "media": sorted(hashlib.sha256((data.directory / f.strip()).read_bytes()).hexdigest() for f in files),
            "kinds": {"video" if f.strip().lower().endswith((".mp4", ".mov")) else "image" for f in files},
            "windows": {(s["segment_start_ms"], s["segment_end_ms"]) for s in data.segments.values()
                        if s["delivery_id"] in {d for _, d in members}}})
    one, two = sides
    media = one["media"] != two["media"]
    kinds = one["kinds"] | two["kinds"]
    proven = {
        "body copy": one["copy"] != two["copy"],
        "call-to-action label": one["cta"] != two["cta"],
        "image": media and kinds == {"image"},
        "video playback window": not media and bool(one["windows"]) and bool(two["windows"]) and one["windows"] != two["windows"],
        "video": media and kinds == {"video"},
        "media format": media and len(kinds) > 1,
        "advertised edition and destination": any(re.search(r"destination|edition", r["changed_element"], re.I) for r in rows),
    }
    return {c for c in claimed if any(c == k or c.startswith(k + " (") for k, v in proven.items() if v)}


def norm(s: str) -> str:
    s = (s or "").lower().translate(str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-"}))
    return " ".join(s.split())


def latest(rows: list[dict], as_of: str, **match):
    ok = [r for r in rows if r["reported_on"] <= as_of and all(r[k] == v for k, v in match.items())]
    return max(ok, key=lambda r: (r["reported_on"], r["report_id"])) if ok else None


def candidates(data: Data, req: dict) -> dict[tuple, dict]:
    """Every client ad in every eligible scope of the case with a delivery by the cutoff."""
    out = {}
    cid, as_of = req["case_id"], req["as_of"]
    for scope in data.t["case_scopes"]:
        if scope["case_id"] != cid or not scope["eligible"]:
            continue
        by_ad: dict[str, list] = {}
        for d in data.t["delivery_report"]:
            ad = data.ads.get(d["ad_id"])
            if (d["scope_id"] == scope["scope_id"] and d["delivery_date"] <= as_of and ad
                    and ad["ad_source"] == "campaign" and ad["campaign_id"] == req["campaign_id"]):
                by_ad.setdefault(d["ad_id"], []).append(d)
        for ad_id, dels in by_ad.items():
            spend, outs, num, den = 0.0, [], [], []
            o_ids, s_ids, state_o, state_s = [], [], "confirmed", "confirmed"
            for d in dels:
                spend += d["spend_usd"]
                o = latest(data.by["outcome_reports"].get(d["delivery_id"], []), as_of,
                           event=req["success_event"], stage="outcome")
                s = latest(data.by["secondary_reports"].get(d["delivery_id"], []), as_of, metric=req["secondary_metric"])
                if o is None:
                    state_o = "unavailable"
                else:
                    o_ids.append(o["report_id"])
                    if o["count"] is None:
                        state_o = "pending" if state_o != "unavailable" else state_o
                    else:
                        outs.append(o["count"])
                if s is None:
                    state_s = "unavailable"
                else:
                    s_ids.append(s["report_id"])
                    if s["numerator"] is None:
                        state_s = "pending" if state_s != "unavailable" else state_s
                    elif not s["denominator"]:
                        state_s = "unavailable"
                    else:
                        num.append(s["numerator"])
                        den.append(s["denominator"])
            n = sum(outs) if state_o == "confirmed" else None
            rate = Fraction(100 * sum(num), sum(den)) if state_s == "confirmed" else None
            meets = None
            if rate is not None:
                lim = Fraction(str(req["secondary_limit_pct"]))
                meets = rate <= lim if req["secondary_operator"] == "<=" else rate >= lim
            out[(scope["scope_id"], ad_id)] = {
                "spend": round(spend, 2), "n": n, "o_state": state_o, "rate": rate, "s_state": state_s,
                "meets": meets, "o_ids": o_ids, "s_ids": s_ids, "delivery_ids": [d["delivery_id"] for d in dels],
                "region": scope["region"], "scope_cap": scope["max_spend_usd"]}
    return out


def governing_limit(data: Data, scope_id: str, ad_id: str, as_of: str):
    rows = [r for r in data.t["ad_limits"] if r["scope_id"] == scope_id and r["ad_id"] == ad_id
            and r["effective_on"] <= as_of and r["reported_on"] <= as_of]
    return max(rows, key=lambda r: (r["effective_on"], r["reported_on"], r["limit_id"])) if rows else None


def final_spec(trace: dict) -> dict:
    """The constraints the pipeline acted on, assembled from its trace."""
    spec = dict(trace.get("S2_second_parser", {}).get("merged_spec") or trace.get("S2_parse", {}).get("spec") or {})
    if trace.get("S2_method_completeness", {}).get("found"):
        spec["projection_method"] = trace["S2_method_completeness"]["found"]
    spec["signed_terms"] = (spec.get("signed_terms") or []) + trace.get("S2_completeness", {}).get("added", [])
    return spec


def unquoted(spec: dict, question: str) -> list[str]:
    """Quotes in the acted-on constraints that are not in the question."""
    bad, q = [], norm(question)

    def walk(node, key=""):
        if isinstance(node, dict):
            if "quote" in node and norm(node["quote"]) not in q:
                bad.append(f"{key}: {node['quote'][:60]}")
            for k, v in node.items():
                walk(v, k)
        elif isinstance(node, list):
            for v in node:
                walk(v, key)

    walk(spec)
    return bad


def _in_regions(region, names) -> bool:
    r = (region or "").strip().lower()
    return any(n.strip().lower() in r or r in n.strip().lower() for n in names if r and n.strip())


def _fixed_options(spec: dict, req: dict, info: dict) -> dict | None:
    """The request's own booking options under a cap in every funded market, or None if it states none."""
    q, blocks = req["question"], spec.get("blocks") or []
    cap = re.search(r"(\d+(?:\.\d+)?)%[\w -]{0,40}?cap in every funded market", q, re.I)
    if not cap or not blocks:
        return None
    places = {(c["region"], key[1]): key for key, c in info.items()}
    options = []
    for block in blocks:
        parts = []
        for part in block.get("components") or []:
            ad, region, usd, outcomes = (part.get(k) for k in ("ad_id", "region", "usd", "outcomes"))
            if not ad or not region or outcomes is None:
                return None
            hit = re.search(rf"\${usd:g} on {ad} in {re.escape(region)} for {outcomes} [\w ]+? from (\d+) \w+ "
                            r"with (\d+) expected", q, re.I)
            counts = (int(hit[2]), int(hit[1])) if hit else None
            if counts is None:
                tail = re.search(r"bundle projects[^.]*", q, re.I)
                hit = tail and re.search(rf"(\d+)(?: \w+)? from (\d+) {re.escape(region)}\b", tail[0], re.I)
                counts = (int(hit[1]), int(hit[2])) if hit else None
            if counts is None:
                return None
            parts.append((places.get((region, ad)), float(usd), int(outcomes), counts))
        if not parts:
            return None
        options.append(parts)
    best, rank = {}, None
    for size in range(1, len(options) + 1):
        for combo in combinations(options, size):
            parts = [p for option in combo for p in option]
            keys = [p[0] for p in parts]
            if None in keys or len(keys) != len(set(keys)):
                continue
            if any(not info[k]["fundable"] or usd > info[k]["pair_cap"] + 1e-9 for k, usd, _, _ in parts):
                continue
            if any(100 * e / b > float(cap[1]) + 1e-9 for _, _, _, (e, b) in parts):
                continue
            total = sum(p[1] for p in parts)
            if total > float(req["budget_usd"]) + 1e-9 or 100 * sum(p[3][0] for p in parts) / \
                    sum(p[3][1] for p in parts) > float(req["secondary_limit_pct"]) + 1e-9:
                continue
            key = (-sum(p[2] for p in parts), total)
            if rank is None or key < rank:
                rank, best = key, {p[0]: int(p[1]) for p in parts}
    return best


def reallocate(data: Data, req: dict, trace: dict) -> dict:
    """Recompute the allocation from the records plus what the models read."""
    spec, as_of, budget = final_spec(trace), req["as_of"], Fraction(str(req["budget_usd"]))
    cands = candidates(data, req)
    notes = {(r["scope_id"], r["ad_id"]): r for r in trace.get("S2b_limits", {}).get("rows", [])}
    gate = {(c["scope_id"], c["ad_id"]): c["verdict"] for c in trace.get("S4_creative_gate", {}).get("checks", [])}
    not_gating = set(trace.get("S4_not_gating", {}).get("requirements", []))
    second = trace.get("S2_second_parser", {})
    first = trace.get("S2_parse", {}).get("spec") or {}
    hold = bool(second.get("conflicting_fields"))
    if first.get("parse_failed") and (not second or (second.get("spec") or {}).get("parse_failed")):
        hold = True  # no reading of the question succeeded
    asked = [spec["required_creative_element"]["quote"]] if spec.get("required_creative_element") else []
    other = (second.get("spec") or {}).get("required_creative_element")
    if other and first.get("required_creative_element") and asked:
        q1, q2 = first["required_creative_element"]["quote"], other["quote"]
        if q1 not in q2 and q2 not in q1:
            asked.append(q2)

    info, problems = {}, []
    for key, c in cands.items():
        row = governing_limit(data, *key, as_of)
        note = notes.get(key)
        terms = (note or {}).get("terms") or {}
        if row and note and note["limit_id"] != row["limit_id"]:
            problems.append(f"{key}: the trace read {note['limit_id']}, the governing row is {row['limit_id']}")
        if row:
            for name, item in terms.items():
                for t in item if isinstance(item, list) else [item]:
                    if isinstance(t, dict) and "quote" in t and norm(t["quote"]) not in norm(row["reason"]):
                        problems.append(f"{key}: limit term {name} quotes text not in {row['limit_id']}")
        cap = None
        if row:
            cap = 0 if row["remaining_capacity"] == 0 else row["max_spend_usd"]
        if terms.get("no_capacity"):
            cap = 0
        for t in (terms.get("ceiling"), terms.get("block")):
            if t and cap not in (None, 0):
                cap = min(cap, t["usd"])
        block = terms.get("block")
        price = block["usd"] if block and (block.get("indivisible") or block.get("full_booking")) else None
        unit, reflected = None, False
        if req.get("outcome_value_usd") not in (None, ""):
            unit = float(req["outcome_value_usd"])
        else:
            qv = [t for t in spec.get("signed_terms") or []
                  if t["ad_id"] == key[1] and (not t.get("effective_on") or t["effective_on"] <= as_of)]
            if qv:
                unit = qv[-1]["usd_per_outcome"]
                reflected = (spec.get("incentive_basis") or {}).get("basis") == "already_reflected"
            elif terms.get("contribution"):
                unit = terms["contribution"]["usd"]
                reflected = terms["contribution"].get("incentive_basis") == "already_reflected"
        inc = 0.0 if reflected else float(req.get("incentive_cost_usd") or 0)
        reqs = [r["quote"] for r in terms.get("creative_requirement") or []] + asked
        reqs = [r for r in dict.fromkeys(reqs) if r not in not_gating]
        info[key] = {**c, "cap": cap, "price": price, "unit": unit, "inc": inc, "reqs": reqs,
                     "unreadable": bool(terms.get("parse_failed"))}

    one = bool(spec.get("full_budget_alternatives")) or (spec.get("block_exclusivity") or {}).get("mode") == "one_overall"
    pm = spec.get("projection_method")
    minimums = spec.get("minimums") or []
    closed = (spec.get("closed_regions") or {}).get("regions", [])
    only = (spec.get("restrict_to_regions") or {}).get("regions", [])
    fundable = []
    for key, c in info.items():
        ok = c["meets"] is True and c["o_state"] == "confirmed" and bool(c["n"]) and not hold and not c["unreadable"]
        if req["objective"] == "net_value":
            ok = ok and c["unit"] is not None
            net = None if not ok else c["n"] * (c["unit"] - c["inc"]) - c["spend"]
            if ok and c["price"] is None and net <= 0:
                ok = False
        if closed and _in_regions(c["region"], closed):
            ok = False
        if only and not _in_regions(c["region"], only):
            ok = False
        for m in minimums:
            if m["unit"] == "count" and (c["n"] or 0) < m["n"]:
                ok = False
            if m["unit"] == "percent" and m["n"] != float(req["secondary_limit_pct"]):
                ok = False
        if c["reqs"] and gate.get(key) != "meets":
            ok = False
        qcap = next((q["usd"] for q in spec.get("question_caps") or []
                     if q.get("scope_id") in (None, key[0]) and q.get("ad_id") in (None, key[1])
                     and (q.get("scope_id") or q.get("ad_id") or _in_regions(c["region"], [q.get("region") or ""]))), None)
        c["pair_cap"] = next(v for v in (c["cap"], c["scope_cap"], qcap, float(budget)) if v is not None)
        if c["pair_cap"] <= 0:
            ok = False
        c["projected"] = None
        if c["price"] is not None and ok:
            if not pm or pm.get("basis") != "historical_outcomes_per_spend" or pm.get("rounding") == "unstated":
                ok = False
            else:
                exact = Fraction(str(c["price"])) * c["n"] / Fraction(str(c["spend"]))
                c["projected"] = math.floor(exact + Fraction(1, 2)) if pm["rounding"] == "nearest" else math.floor(exact)
                if c["projected"] == 0 or c["price"] > min(c["pair_cap"], float(budget)) + 1e-9:
                    ok = False
                elif req["objective"] == "net_value" and c["projected"] * (c["unit"] - c["inc"]) - c["price"] <= 0:
                    ok = False
        c["fundable"] = ok
        if ok:
            fundable.append(key)

    shared: dict[tuple, dict] = {}
    for s in spec.get("shared_caps") or []:
        if s.get("effective_on") and s["effective_on"] > as_of:
            continue
        g = (tuple(sorted(s.get("ad_ids") or [])), tuple(sorted(s.get("scope_ids") or [])))
        if g not in shared or (s.get("effective_on") or as_of) >= (shared[g].get("effective_on") or as_of):
            shared[g] = s

    def covers(s, key):
        return (not s.get("ad_ids") or key[1] in s["ad_ids"]) and (not s.get("scope_ids") or key[0] in s["scope_ids"])

    used_scope: dict[str, float] = {}
    used_shared = {g: 0.0 for g in shared}
    plan, left = {}, float(budget)

    def book(key, amount):
        nonlocal left
        plan[key] = amount
        left -= amount
        used_scope[key[0]] = used_scope.get(key[0], 0) + amount
        for g, s in shared.items():
            if covers(s, key):
                used_shared[g] += amount

    blocks = sorted((k for k in fundable if info[k]["price"] is not None), key=lambda k: (k[1], k[0]))
    best = None
    for size in range(1, (1 if one else len(blocks)) + 1):
        for combo in combinations(blocks, size):
            total = sum(info[k]["price"] for k in combo)
            if total > float(budget) + 1e-9:
                continue
            if any(info[k]["scope_cap"] is not None and sum(info[x]["price"] for x in combo if x[0] == k[0])
                   > info[k]["scope_cap"] + 1e-9 for k in combo):
                continue
            if any(sum(info[k]["price"] for k in combo if covers(s, k)) > s["usd"] + 1e-9 for s in shared.values()):
                continue
            outs = sum(info[k]["projected"] for k in combo)
            if req["objective"] == "net_value":
                value = sum(info[k]["projected"] * (info[k]["unit"] - info[k]["inc"]) - info[k]["price"] for k in combo)
            elif req["objective"] == "cost_per_outcome":
                value = -total / outs
            else:
                value = outs
            rank = (-round(value, 9), -outs, total, tuple((k[1], k[0]) for k in combo))
            if best is None or rank < best[0]:
                best = (rank, combo)
    for k in (best[1] if best else []):
        book(k, int(info[k]["price"]))

    def efficiency(k):
        c = info[k]
        if req["objective"] == "net_value":
            return (c["n"] * (c["unit"] - c["inc"]) - c["spend"]) / c["spend"]
        return c["n"] / c["spend"]

    priced = {(b.get("scope_id"), b.get("ad_id")): (sum(x["usd"] for x in b["components"]) if b.get("components")
                                                      else b.get("usd")) for b in spec.get("blocks") or []}
    for k in sorted((k for k in fundable if info[k]["price"] is None),
                    key=lambda k: (-efficiency(k), -info[k]["n"], k[0], k[1])):
        if one and plan:
            break
        c = info[k]
        room = min(c["pair_cap"], left)
        if c["scope_cap"] is not None:
            room = min(room, c["scope_cap"] - used_scope.get(k[0], 0))
        for g, s in shared.items():
            if covers(s, k):
                room = min(room, s["usd"] - used_shared[g])
        fixed = priced.get(k) or priced.get((None, k[1])) or priced.get((k[0], None))
        if spec.get("blocks_no_partial") and fixed is not None:
            if fixed > room + 1e-9:
                continue
            room = fixed
        if math.floor(room + 1e-9) > 0:
            book(k, math.floor(room + 1e-9))
    fixed = _fixed_options(spec, req, info)
    if fixed is not None:
        plan = fixed
    return {"plan": plan, "info": info, "shared": shared, "problems": problems, "spec": spec}


def read_csv(path: Path) -> dict[str, dict]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        return {r["case_id"]: r for r in csv.DictReader(f)}


def read_trace(path: Path) -> dict:
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            step = json.loads(line)
            out[step["step"]] = step
    return out
