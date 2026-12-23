"""DF-S1: run the creative gate on two models over the T24 checks plus 20 others and list disagreements.

    code/.venv/Scripts/python code/evaluation/creative_compare.py --trace-dir code/traces/s2

Agreement between models is not ground truth: every differing item is written with
both cited details and the media paths, for a person to open and judge.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import random
import re
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE))

from creative import CreativeJudge, pre_checks  # noqa: E402
from llm_log import LLMClient, QuotaStop, read_log  # noqa: E402
from store import DATASET_DIR, EvidenceStore, read_requests  # noqa: E402

MODELS = ["gemini-3.6-flash", "gemini-3.5-flash-lite"]
SEED, OTHERS = 20261212, 20
# the "prose sign-off" limit notes (audit template T24): every other family is matched by these prefixes
NOT_T24 = re.compile(r"^(Signed|Next|Preliminary|Placement approval|Current|Provisional|Updated|Approved|Earlier|Revised|Cross-check this unit against the same placement sign-off\. (?=Signed))"
                     r"|per arm|each arm|readout setup|supports only \$|cleared up to \$|can support \$|no remaining eligible"
                     r"|names the other market|only cleared render")


def media_kind(ad) -> str:
    v, i = sum(m.kind == "video" for m in ad.media), sum(m.kind == "image" for m in ad.media)
    return "video" if v else "carousel" if i > 1 else "image" if i == 1 else "text only"


def checks(store: EvidenceStore, trace_dir: Path):
    """(t24 checks, pool of other otherwise-fundable checks), each keyed by (ad_id, requirements)."""
    t24, pool = {}, {}
    for raw in read_requests(DATASET_DIR / "marketing_requests.csv"):
        cid = raw["case_id"]
        t = {s["step"]: s for s in map(json.loads, (trace_dir / f"{cid}.jsonl").read_text(encoding="utf-8").splitlines())}
        q = t["S2_parse"]["spec"]["required_creative_element"]
        rows = {(x["scope_id"], x["ad_id"]): x for x in t["S2b_limits"]["rows"]}
        for p in t["S5_policy"]["candidates"]:
            row = rows.get((p["scope_id"], p["ad_id"]))
            reqs = [r["quote"] for r in row["terms"]["creative_requirement"]] if row and row["terms"] else []
            reason = store.limits[row["limit_id"]].reason if row else ""
            if q:
                reqs.append(q["quote"])
            if not reqs:
                continue
            key = (p["ad_id"], tuple(reqs))
            if reason and not NOT_T24.search(reason):
                t24.setdefault(key, cid)
            elif p["block_reasons"] == ["creative_unverified"]:
                pool.setdefault(key, cid)
    for k in t24:
        pool.pop(k, None)
    return t24, pool


def pick_others(store, pool) -> dict:
    """OTHERS checks, stratified by media kind: at least 2 of each kind present, the rest in proportion."""
    rng = random.Random(SEED)
    groups = collections.defaultdict(list)
    for k in sorted(pool):
        groups[media_kind(store.ads[k[0]])].append(k)
    take = {g: min(2, len(v)) for g, v in groups.items()}
    while sum(take.values()) < min(OTHERS, len(pool)):
        g = max(groups, key=lambda g: (len(groups[g]) - take[g]) / len(groups[g]) if take[g] < len(groups[g]) else -1)
        take[g] += 1
    return {k: pool[k] for g, v in sorted(groups.items()) for k in rng.sample(v, take[g])}


def cited_text(r: dict) -> str:
    bits = []
    for c in r["cited"]:
        where = (f"{c.get('media_file')} {c.get('start_s')}-{c.get('end_s')}s" if c["kind"] == "timestamp" else
                 f"image {c.get('image_index')} {c.get('media_file') or ''}" if c["kind"] == "image" else
                 f"{c['kind']} {c.get('text') or ''}")
        bits.append(f"{where}: {c['observation']}")
    note = f" [{r['note']}]" if r["note"] else ""
    return ("; ".join(bits) or "no citation") + note


def block(store, n, key, cid, group, res) -> list[str]:
    ad_id, reqs = key
    ad = store.ads[ad_id]
    paths = [f"dataset/{m.path}" if not m.path.startswith("dataset/") else m.path for m in ad.media]
    out = [f"## {n}. {ad_id} ({media_kind(ad)}, {group}, e.g. {cid})", "",
           "Files: " + (", ".join(f"[{p}](../../{p})" for p in paths) if paths else "none (text-only ad)"),
           f"Copy: {ad.ad_copy}", f"Button: {ad.cta}", "",
           f"Overall: **3.6 = {res[MODELS[0]]['overall']}**, **3.5 = {res[MODELS[1]]['overall']}**", ""]
    for i, req in enumerate(reqs):
        a, b = res[MODELS[0]]["results"][i], res[MODELS[1]]["results"][i]
        mark = "DIFFER" if a["verdict"] != b["verdict"] else "same"
        out += [f"- Requirement {i + 1} ({mark}): {req}",
                f"  - 3.6 `{a['verdict']}` — {cited_text(a)}", f"  - 3.5 `{b['verdict']}` — {cited_text(b)}"]
    return out + [""]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--trace-dir", default=str(CODE / "dev_traces" / "s2"))
    ap.add_argument("--run-id", default="creative-compare")
    ap.add_argument("--max-cost", type=float, default=2.0)
    ap.add_argument("--out", default=str(CODE / "evaluation" / "creative_disagreements.md"))
    a = ap.parse_args(argv)
    store = EvidenceStore()
    t24, pool = checks(store, Path(a.trace_dir))
    others = pick_others(store, pool)
    todo = [(k, c, "T24") for k, c in sorted(t24.items())] + [(k, c, "other") for k, c in sorted(others.items())]
    print(f"T24 checks {len(t24)}, others {len(others)} of a pool of {len(pool)}")
    client = LLMClient(run_id=a.run_id, max_cost=a.max_cost)
    judges = {m: CreativeJudge(client, model=m) for m in MODELS}
    results = []
    try:
        for i, (key, cid, group) in enumerate(todo, 1):
            res = {m: j.judge(cid, store.ads[key[0]], list(key[1])) for m, j in judges.items()}
            results.append((key, cid, group, res))
            print(f"{i}/{len(todo)} {key[0]} {[res[m]['overall'] for m in MODELS]}", flush=True)
    except QuotaStop as stop:
        print(f"STOPPED ({stop.kind}) after {len(results)} checks: {stop.message}", file=sys.stderr)
        return 3

    differ = [r for r in results if r[3][MODELS[0]]["overall"] != r[3][MODELS[1]]["overall"]]
    partial = [r for r in results if r not in differ and
               any(x["verdict"] != y["verdict"] for x, y in zip(r[3][MODELS[0]]["results"], r[3][MODELS[1]]["results"]))]
    agree = [r for r in results if r not in differ and r not in partial]
    sample = random.Random(SEED).sample(agree, min(6, len(agree)))
    tally = collections.Counter((r[3][MODELS[0]]["overall"], r[3][MODELS[1]]["overall"]) for r in results)
    out = ["# Creative gate: gemini-3.6-flash vs gemini-3.5-flash-lite", "",
           f"{len(results)} checks ({len(t24)} T24, {len(others)} others). Overall verdict differs on **{len(differ)}**; "
           f"same overall but a requirement differs on {len(partial)}; fully agree on {len(agree)}.",
           "Agreement is not ground truth: a sample of agreements is listed at the end.",
           "A citation that fails its existence check, or a pre-check, is shown in [brackets].", "",
           "| 3.6 | 3.5 | checks |", "|---|---|---|"] + [f"| {x} | {y} | {n} |" for (x, y), n in tally.most_common()]
    n = 0
    for title, items in (("Overall verdict differs (these move money)", differ),
                         ("Overall same, a requirement differs", partial), ("Sample of agreements", sample)):
        out += ["", f"# {title}", ""]
        for key, cid, group, res in items:
            n += 1
            out += block(store, n, key, cid, group, res)
    Path(a.out).write_text("\n".join(out) + "\n", encoding="utf-8")
    log = read_log(a.run_id)
    for m in MODELS:
        ms = [c for c in log if c.model == m and c.ok]
        print(f"{m}: calls {len(ms)}, output tokens/call {sum(c.output_tokens for c in ms) // max(len(ms), 1)}, "
              f"input {sum(c.input_tokens for c in ms) // max(len(ms), 1)}, cost ${sum(c.est_cost_usd for c in ms):.3f}")
    print("failed calls", sum(not c.ok for c in log), "| parse failed",
          sum(r[3][m]["parse_failed"] for r in results for m in MODELS))
    print(f"differ {len(differ)}, partial {len(partial)}, agree {len(agree)}", dict(tally))
    forced = sum(bool(pre_checks(store.ads[k[0]], list(k[1]))) for k, _, _ in todo)
    print("checks with a pre-check forcing fails:", forced, "| written to", a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
