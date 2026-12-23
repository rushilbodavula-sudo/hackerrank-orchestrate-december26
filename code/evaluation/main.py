"""The evaluator (SPEC §9).

    code/.venv/Scripts/python code/evaluation/main.py                      # verdicts for output.csv
    code/.venv/Scripts/python code/evaluation/main.py --samples FILE.csv   # section 9.1 metrics
    ... --judge --run-id final-judge --max-cost 2                          # add the advisory model judge
"""
from __future__ import annotations

import argparse
import collections
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parent
REPO = CODE.parent
sys.path.insert(0, str(HERE))

from rederive import Data, read_csv, read_trace  # noqa: E402
from verdicts import judge_case  # noqa: E402


def evaluate(output: Path, traces: Path, requests: Path, dataset: Path) -> list[dict]:
    data, reqs, rows = Data(dataset), read_csv(requests), read_csv(output)
    results = []
    for cid, req in reqs.items():
        path = traces / f"{cid}.jsonl"
        if cid not in rows or not path.exists():
            results.append({"case_id": cid, "verdict": "FAIL", "evidence": "fail", "reasoning": "fail", "decision": "fail",
                            "reasons": ["no output row" if cid not in rows else "no trace"], "steps": []})
            continue
        results.append(judge_case(data, req, rows[cid], read_trace(path)))
    return results


def render(results: list[dict], output: Path, judged: dict | None = None) -> str:
    n = len(results)
    counts = collections.Counter(r["verdict"] for r in results)
    out = ["# Evaluation: one verdict per scored case", "",
           f"Evaluated `{output.name}`: {n} cases. Deterministic re-derivation (`evaluation/rederive.py`), "
           "which shares no code with the allocator.", "", "## Summary", "", "| Verdict | Cases |", "|---|---|"]
    out += [f"| {v} | {counts.get(v, 0)} |" for v in ("PASS", "PASS_WITH_ISSUES", "FAIL")]
    out += ["", "| Dimension | pass | issue | fail |", "|---|---|---|---|"]
    for d in ("evidence", "reasoning", "decision"):
        c = collections.Counter(r[d] for r in results)
        out.append(f"| {d.title()} | {c.get('pass', 0)} | {c.get('issue', 0)} | {c.get('fail', 0)} |")
    why = collections.Counter()
    for r in results:
        for x in {re.sub(r"[\d$.,]+|ad_\S+|scope_\S+|\{.*?\}|\[.*?\]", "", x).strip() for x in r["reasons"]}:
            why[x] += 1
    out += ["", "## Most frequent reasons", "", "| Reason | Cases |", "|---|---|"]
    out += [f"| {k} | {v} |" for k, v in why.most_common(15)]
    if judged is not None:
        bad = [c for c, j in judged.items() if not (j["claims_supported"] and j["asks_answered"])]
        out += ["", "## Model judge (advisory: it never changes a verdict)", "",
                f"Judged {len(judged)} cases (every flagged case and a fixed-seed 10% sample). "
                f"It questioned {len(bad)}."]
    out += ["", "## Cases", "",
            "Every verdict and reason in this section is deterministic. The model judge's notes are in their own "
            "section at the end and are not used to reach any verdict.", ""]
    for r in results:
        out.append(f"### {r['case_id']}: {r['verdict']}")
        out.append(f"Evidence {r['evidence']} · Reasoning {r['reasoning']} · Decision {r['decision']}")
        out += [f"- {x}" for x in r["reasons"]]
        out.append(f"- steps: {', '.join(r['steps']) or 'none'} (see the case trace)")
        out.append("")
    if judged is not None:
        out += ["## Judge notes (advisory, from a model; separate from the verdicts above)", ""]
        for cid, j in sorted(judged.items()):
            out.append(f"- {cid} ({j['model']}): claims supported {j['claims_supported']}, asks answered "
                       f"{j['asks_answered']}" + (f"; {'; '.join(j['issues'][:3])}" if j["issues"] else ""))
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--output", default=str(REPO / "output.csv"))
    ap.add_argument("--traces", default=str(CODE / "traces"))
    ap.add_argument("--requests", default=str(REPO / "dataset" / "marketing_requests.csv"))
    ap.add_argument("--dataset", default=str(REPO / "dataset"))
    ap.add_argument("--report", default=str(HERE / "evaluation.md"))
    ap.add_argument("--samples", metavar="CSV", help="score a run on the 37 samples instead")
    ap.add_argument("--judge", action="store_true")
    ap.add_argument("--run-id", default="judge")
    ap.add_argument("--pipeline-run-id", default="final", help="with --judge: rebuild usage_report.md for both runs")
    ap.add_argument("--max-cost", type=float, default=2.0)
    ap.add_argument("--concurrency", type=int, default=4)
    a = ap.parse_args(argv)
    if a.samples:
        import score_samples
        return score_samples.main([a.samples])
    results = evaluate(Path(a.output), Path(a.traces), Path(a.requests), Path(a.dataset))
    judged = None
    if a.judge:
        sys.path.insert(0, str(CODE))
        import judge
        judged = judge.run(results, read_csv(Path(a.output)), read_csv(Path(a.requests)), Path(a.traces),
                           run_id=a.run_id, max_cost=a.max_cost, concurrency=a.concurrency)
    Path(a.report).write_text(render(results, Path(a.output), judged), encoding="utf-8")
    if a.judge and Path(a.output).name == "output.csv":
        import usage_report
        usage_report.main(["--run-id", a.pipeline_run_id, "--judge-run-id", a.run_id, "--output", a.output])
    c = collections.Counter(r["verdict"] for r in results)
    print(f"evaluated {len(results)} cases: {dict(c)} -> {a.report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
