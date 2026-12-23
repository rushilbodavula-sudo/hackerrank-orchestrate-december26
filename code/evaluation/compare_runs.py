"""Which cases changed allocation between two output CSVs, and why; flag and DF4 counts.

    code/.venv/Scripts/python code/evaluation/compare_runs.py old.csv new.csv [--trace-dir code/traces/s2]

Causes are read from the NEW run's traces. A case can have several causes; it is
grouped by the full set so the groups add up to the number of changed cases.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]


def allocations(path: str) -> dict[str, list]:
    with open(path, encoding="utf-8", newline="") as f:
        return {r["case_id"]: sorted((a["ad_variant_id"], a["scope"]["scope_id"], a["allocation_usd"])
                                     for a in json.loads(r["allocations_json"])) for r in csv.DictReader(f)}


def trace(directory: Path, cid: str) -> dict:
    with open(directory / f"{cid}.jsonl", encoding="utf-8") as f:
        return {s["step"]: s for s in map(json.loads, f)}


def causes(t: dict, old: list, new: list) -> list[str]:
    spec = t["S2_parse"]["spec"]
    pol = {(c["scope_id"], c["ad_id"]): c for c in t["S5_policy"]["candidates"]}
    rows = {(r["scope_id"], r["ad_id"]): r for r in t.get("S2b_limits", {}).get("rows", [])}
    reasons = {x for c in pol.values() for x in c["block_reasons"]}
    funded_old = {(s, a) for a, s, _ in old}
    lost = {x for k in funded_old if k in pol for x in pol[k]["block_reasons"]}
    out = []
    if "rate_minimum_unmatched" in lost:
        out.append("unmatched percentage minimum")
    if "creative_unverified" in lost:
        out.append("creative requirement unverified (DF2)")
    if any(r.get("block_price") is not None for r in rows.values()):
        out.append("whole-block booking (DF1)")
    if "no_projection_method" in reasons:
        out.append("no projection method parsed")
    if any(r.get("contribution") is not None for r in rows.values()):
        out.append("contribution from limit note")
    elif spec["signed_terms"] and any(a for a, _, _ in new + old):
        out.append("per-unit value from question (S2)")
    if "closed_by_question" in lost:
        out.append("market closed or restricted by question (S2)")
    if "below_min_outcomes" in lost:
        out.append("minimum outcomes (S2)")
    if "not_selected_single_block" in reasons and "whole-block booking (DF1)" not in out:
        out.append("one booking only (S2)")
    if spec["blocks"] and "whole-block booking (DF1)" not in out:
        out.append("question-priced blocks (S2)")
    if spec["shared_caps"]:
        out.append("shared cap (S2)")
    if spec["question_caps"]:
        out.append("question cap (S2)")
    if lost & {"limit_terms_unparsed"}:
        out.append("limit note unparsed")
    if any("limit_amount_mismatch" in r.get("flags", []) for r in rows.values()):
        out.append("limit note amount differs from column")
    return out or ["unattributed"]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--trace-dir", default=str(CODE / "dev_traces" / "s2"))
    a = ap.parse_args(argv)
    old, new, td = allocations(a.old), allocations(a.new), Path(a.trace_dir)

    groups: dict[str, list] = collections.defaultdict(list)
    status, flags, flag_cases = collections.Counter(), collections.Counter(), collections.defaultdict(list)
    for cid in new:
        t = trace(td, cid)
        status[t["final"]["status"]] += 1
        for f in {x.split(":")[0] for x in t["final"]["flags"]}:
            flags[f] += 1
            flag_cases[f].append(cid)
        if cid in old and old[cid] != new[cid]:
            kind = "now unfunded" if not new[cid] else ("newly funded" if not old[cid] else "reallocated")
            groups[f"{kind}: " + " + ".join(causes(t, old[cid], new[cid]))].append(cid)

    print(f"cases compared {len(new)}; allocations changed {sum(map(len, groups.values()))}")
    for g, ids in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        print(f"  {len(ids):4d}  {g}  e.g. {', '.join(ids[:4])}")
    print("statuses:", dict(status))
    print("flags (cases):")
    for f, n in flags.most_common():
        print(f"  {n:4d}  {f}  e.g. {', '.join(flag_cases[f][:4])}")
    print(f"DF4 (unrecognised_limit_term): {flags['unrecognised_limit_term']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
