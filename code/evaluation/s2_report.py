"""Report on an S2 run from its traces and the model-call log.

    code/.venv/Scripts/python code/evaluation/s2_report.py --run-id <id> [--ids-file code/evaluation/s2_sample_ids.txt]

Prints: unhandled_constraints entries (case, text, quote), grounding drops
(case, field, quote, why), parse failures, how many net_value cases without
outcome_value_usd now have a grounded per-unit value for every candidate ad,
per-call tokens/cost for the run, and a projected S2 cost for all 500 scored cases.
"""
from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE))

from llm_log import read_log  # noqa: E402

REPO = CODE.parent


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--ids-file")
    ap.add_argument("--trace-dir", default=str(CODE / "dev_traces" / "s2"))
    a = ap.parse_args(argv)

    reqs = {r["case_id"]: r for r in csv.DictReader(open(REPO / "dataset" / "marketing_requests.csv", encoding="utf-8"))}
    ids = None
    if a.ids_file:
        ids = [l.strip() for l in Path(a.ids_file).read_text(encoding="utf-8").splitlines() if l.strip()]
    traces = {}
    for f in Path(a.trace_dir).glob("case_*.jsonl"):
        cid = f.stem
        if ids is not None and cid not in ids:
            continue
        traces[cid] = {s["step"]: s for s in map(json.loads, f.read_text(encoding="utf-8").splitlines())}
    order = ids or sorted(traces, key=lambda c: int(c.split("_")[1]))

    print(f"## S2 report — run {a.run_id}, {len(traces)} cases\n")
    print("### unhandled_constraints")
    n = 0
    for cid in order:
        s2 = traces.get(cid, {}).get("S2_parse", {})
        for u in (s2.get("spec") or {}).get("unhandled_constraints", []):
            n += 1
            print(f"- {cid}: {u['text']} | quote: \"{u['quote']}\"")
    print(f"(total {n})\n")

    print("### grounding drops")
    n = 0
    for cid in order:
        for d in traces.get(cid, {}).get("S2_parse", {}).get("ungrounded_dropped", []):
            n += 1
            print(f"- {cid}: {d['field']} — \"{d['quote']}\" ({d['why']})")
    print(f"(total {n})\n")

    fails = [cid for cid in order if (traces.get(cid, {}).get("S2_parse", {}).get("spec") or {}).get("parse_failed")]
    reasks = [cid for cid in order if traces.get(cid, {}).get("S2_parse", {}).get("attempts", 0) > 1]
    modes = {traces[c]["S2_parse"].get("schema_mode") for c in traces if "S2_parse" in traces[c]}
    print(f"### parse health\n- parse_failed: {len(fails)} {fails}\n- re-asked: {len(reasks)} {reasks}\n- schema modes: {sorted(m for m in modes if m)}\n")

    print("### net_value cases without outcome_value_usd")
    nv = [c for c in order if reqs.get(c, {}).get("objective") == "net_value" and not reqs[c]["outcome_value_usd"]]
    ok = 0
    for cid in nv:
        t = traces.get(cid, {})
        terms = {x["ad_id"]: x["usd_per_outcome"] for x in (t.get("S2_parse", {}).get("spec") or {}).get("signed_terms", [])}
        ads = sorted({c["ad_id"] for c in t.get("S3_retrieval", {}).get("candidates", [])})
        covered = [x for x in ads if x in terms]
        full = bool(ads) and len(covered) == len(ads)
        ok += full
        print(f"- {cid}: grounded terms {terms or '{}'}; candidate ads {ads}; {'all covered' if full else f'{len(covered)}/{len(ads)} covered'}")
    print(f"(grounded per-unit value for every candidate ad: {ok}/{len(nv)})\n")

    calls = read_log(a.run_id)
    print("### model calls")
    if not calls:
        print("- none logged for this run (all cache hits?)")
        return 0
    by_model: dict[str, list] = {}
    for c in calls:
        by_model.setdefault(c.model, []).append(c)
    for m, cs in by_model.items():
        ok_c = [c for c in cs if c.ok]
        tin = sum(c.input_tokens for c in ok_c); tout = sum(c.output_tokens for c in ok_c); cost = sum(c.est_cost_usd for c in ok_c)
        print(f"- {m}: calls {len(cs)} (failed {len(cs) - len(ok_c)}, retries {sum(c.retries for c in cs)}), "
              f"input {tin:,}, output {tout:,}, cost ${cost:.4f}")
        if ok_c:
            print(f"  per call: input mean {statistics.mean(c.input_tokens for c in ok_c):,.0f}, "
                  f"output mean {statistics.mean(c.output_tokens for c in ok_c):,.0f}, "
                  f"cost mean ${statistics.mean(c.est_cost_usd for c in ok_c):.5f}, "
                  f"latency p50 {statistics.median(c.latency_ms for c in ok_c):,.0f} ms")
    ok_c = [c for c in calls if c.ok and c.stage == "parse"]
    if ok_c:
        per_q = sum(c.est_cost_usd for c in ok_c) / len({c.case_id for c in ok_c})
        uniq = len({r["question"] for r in reqs.values()})
        print(f"\n### projection (S2 only)\n- cost per parsed question (incl. re-asks): ${per_q:.5f}\n"
              f"- 500 scored cases: {uniq} unique question texts (identical texts share a cached parse)\n"
              f"- projected: ${per_q * uniq:.3f} (unique) / ${per_q * 500:.3f} (no cache sharing)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
