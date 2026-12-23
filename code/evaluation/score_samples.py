"""SPEC §9.1 metrics on the 37 labelled samples.

    code/.venv/Scripts/python code/evaluation/score_samples.py output.samples.draft.csv [more.csv ...]

The sample answers are read only here, to score; no prompt contains them.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare_samples import compare  # noqa: E402

REPO = Path(__file__).resolve().parents[2]


def load(path) -> dict[str, dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return {r["case_id"]: r for r in csv.DictReader(f)}


def stamp(text) -> tuple | None:
    m = re.search(r"(\d\d):(\d\d)\D+?(\d\d):(\d\d)", text or "")
    return (int(m[1]) * 60 + int(m[2]), int(m[3]) * 60 + int(m[4])) if m else None


def score(path: str) -> dict:
    gold, got = load(REPO / "dataset" / "sample_output.csv"), load(path)
    base = compare(Path(path))
    refs_gold = refs_hit = weighted_gold = weighted_hit = 0
    cmp_cases = {"analyzed": [0, 0, 0], "proposed": [0, 0, 0]}  # gold has it, we have it, both
    arms_ok = ids_ok = feas_total = feas_ok = 0
    rec = [0, 0, 0]  # gold has, we have, both
    stamps = [0, 0]
    rationale_over = 0
    for cid, g in gold.items():
        o = got[cid]
        ge = {e["source_id"] for e in json.loads(g["evidence_refs_json"])}
        oe = {e["source_id"] for e in json.loads(o["evidence_refs_json"])}
        refs_gold += len(ge)
        refs_hit += len(ge & oe)
        strong = {s for s in ge if not s.startswith(("case_", "delivery_"))}
        weighted_gold += len(strong)
        weighted_hit += len(strong & oe)
        gc, oc = json.loads(g["comparisons_json"]), json.loads(o["comparisons_json"])
        for status in cmp_cases:
            a = [c for c in gc if c["status"] == status]
            b = [c for c in oc if c["status"] == status]
            cmp_cases[status][0] += bool(a)
            cmp_cases[status][1] += bool(b)
            cmp_cases[status][2] += bool(a and b)
            if a and b and status == "analyzed":
                ids_ok += {c["comparison_id"] for c in a} <= {c["comparison_id"] for c in b}
                arms_ok += sorted(a[0]["arms"]) == sorted(b[0]["arms"])
            if a and b and status == "proposed":
                for k in ("estimated_cost_usd", "available_for_test_usd", "fits_budget", "fits_deadline"):
                    if k in a[0]:
                        feas_total += 1
                        feas_ok += b[0].get(k) == a[0][k]
        gr, orr = json.loads(g["creative_recommendations_json"]), json.loads(o["creative_recommendations_json"])
        rec[0] += bool(gr)
        rec[1] += bool(orr)
        rec[2] += bool(gr and orr)
        for r in gr:
            if stamp(r.get("reference")):
                stamps[0] += 1
                stamps[1] += any(stamp(x.get("reference")) == stamp(r["reference"]) for x in orr)
        rationale_over += len(o["rationale"]) > 600
    return {"allocation": f"{base['alloc_match']}/{base['cases']}", "unallocated": f"{base['unalloc_match']}/{base['cases']}",
            "metric values, status, meets_limit": f"{base['primary_value']}/{base['metric_pairs_gold']}",
            "evidence recall (all)": f"{refs_hit}/{refs_gold}", "evidence recall (not case_/delivery_)": f"{weighted_hit}/{weighted_gold}",
            **{f"{k} comparisons: gold/ours/both": "/".join(map(str, v)) for k, v in cmp_cases.items()},
            "analysed: comparison_id right": f"{ids_ok}/{cmp_cases['analyzed'][2]}",
            "analysed: arms right": f"{arms_ok}/{cmp_cases['analyzed'][2]}",
            "feasibility fields equal": f"{feas_ok}/{feas_total}",
            "creative recs: gold/ours/both": "/".join(map(str, rec)), "cited timestamps equal": f"{stamps[1]}/{stamps[0]}",
            "rationales over 600": str(rationale_over)}


def main(argv) -> int:
    results = [(p, score(p)) for p in argv]
    print("metric | " + " | ".join(Path(p).stem for p, _ in results))
    for k in results[0][1]:
        print(f"{k} | " + " | ".join(r[k] for _, r in results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
