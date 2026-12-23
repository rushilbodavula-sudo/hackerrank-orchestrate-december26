"""Compare a generated plan CSV against dataset/sample_output.csv (SPEC §9.1).

Reports allocation exact match, unallocated match, and decision-metric
agreement per (ad, scope): primary value within 0.01, status, and meets_limit.

    code/.venv/Scripts/python code/evaluation/compare_samples.py output.samples.baseline.csv
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def load(path: Path) -> dict[str, dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return {r["case_id"]: r for r in csv.DictReader(f)}


def allocs(row: dict) -> list[tuple]:
    return sorted((a["ad_variant_id"], a["scope"]["scope_id"], round(float(a["allocation_usd"]), 2))
                  for a in json.loads(row["allocations_json"]))


def metrics(row: dict) -> dict[tuple, dict]:
    return {(m["ad_variant_id"], m["scope"]["scope_id"]): m for m in json.loads(row["decision_metrics_json"])}


def close(a, b) -> bool:
    if a is None or b is None:
        return a is None and b is None
    return abs(float(a) - float(b)) <= 0.011


def compare(gen_path: Path, gold_path: Path = REPO / "dataset" / "sample_output.csv") -> dict:
    gen, gold = load(gen_path), load(gold_path)
    res = {"cases": len(gold), "alloc_match": 0, "unalloc_match": 0, "metric_pairs_gold": 0, "metric_pairs_found": 0,
           "metric_extra": 0, "primary_value": 0, "primary_status": 0, "secondary_value": 0, "secondary_status": 0,
           "meets_limit": 0, "mismatches": []}
    for cid, g in gold.items():
        o = gen.get(cid)
        if o is None:
            res["mismatches"].append((cid, "missing from generated file"))
            continue
        if allocs(o) == allocs(g):
            res["alloc_match"] += 1
        else:
            res["mismatches"].append((cid, f"allocations: got {allocs(o)} want {allocs(g)}"))
        if close(o["unallocated_budget_usd"], g["unallocated_budget_usd"]):
            res["unalloc_match"] += 1
        else:
            res["mismatches"].append((cid, f"unallocated: got {o['unallocated_budget_usd']} want {g['unallocated_budget_usd']}"))
        gm, om = metrics(g), metrics(o)
        res["metric_pairs_gold"] += len(gm)
        res["metric_extra"] += len(set(om) - set(gm))
        for k in sorted(set(om) - set(gm)):
            res["mismatches"].append((cid, f"extra metric row {k}"))
        for k, gv in gm.items():
            ov = om.get(k)
            if ov is None:
                res["mismatches"].append((cid, f"missing metric row {k}"))
                continue
            res["metric_pairs_found"] += 1
            checks = {
                "primary_value": close(ov["primary"]["value"], gv["primary"]["value"]),
                "primary_status": ov["primary"]["status"] == gv["primary"]["status"],
                "secondary_value": close(ov["secondary"]["value"], gv["secondary"]["value"]),
                "secondary_status": ov["secondary"]["status"] == gv["secondary"]["status"],
                "meets_limit": ov["secondary"]["meets_limit"] == gv["secondary"]["meets_limit"],
            }
            for name, ok in checks.items():
                if ok:
                    res[name] += 1
                else:
                    side = "primary" if name.startswith("primary") else "secondary"
                    field = "meets_limit" if name == "meets_limit" else name.split("_")[1]
                    res["mismatches"].append((cid, f"{k} {name}: got {ov[side][field]} want {gv[side][field]}"))
    return res


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    r = compare(Path(argv[0]))
    n, p = r["cases"], r["metric_pairs_gold"]
    print(f"allocation exact match   {r['alloc_match']}/{n}")
    print(f"unallocated match        {r['unalloc_match']}/{n}")
    print(f"metric rows present      {r['metric_pairs_found']}/{p}  (extra rows not in sample: {r['metric_extra']})")
    for k in ("primary_value", "primary_status", "secondary_value", "secondary_status", "meets_limit"):
        print(f"  {k:22s} {r[k]}/{r['metric_pairs_found']}")
    print(f"mismatches: {len(r['mismatches'])}")
    for cid, msg in r["mismatches"]:
        print(f"  {cid}: {msg}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
