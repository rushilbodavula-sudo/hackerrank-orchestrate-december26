"""usage_report.md from the model-call log, for one or more run_ids (D13, SPEC §14).

    code/.venv/Scripts/python code/evaluation/usage_report.py --run-id final --run-id final-judge
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parent

STAGES = {"parse": "S2 question parsing", "parse_limit": "S2b limit notes",
          "classify_requirement": "Requirement classifier", "creative": "Creative gate",
          "draft": "Drafting (and cascade)", "judge": "Evaluator judge"}


def load(log: Path, run_ids: list[str]) -> list[dict]:
    out = []
    for line in log.read_text(encoding="utf-8").splitlines():
        if line.strip():
            e = json.loads(line)
            if e.get("run_id") in run_ids:
                out.append(e)
    return out


def _sum(calls: list[dict]) -> dict:
    ok = [c for c in calls if c.get("ok")]
    tin, tout = sum(c.get("input_tokens", 0) for c in ok), sum(c.get("output_tokens", 0) for c in ok)
    return {"calls": len(calls), "failed": len(calls) - len(ok), "retries": sum(c.get("retries", 0) for c in calls),
            "input": tin, "output": tout, "total": tin + tout,
            "cached": sum(c.get("cached_input_tokens", 0) for c in ok),
            "cost": sum(c.get("est_cost_usd", 0.0) for c in calls)}


def _table(title: str, groups: dict[str, list[dict]]) -> list[str]:
    out = [f"## {title}", "", "| | Calls | Failed | Retries | Input tokens | Output tokens | Total tokens | Est. cost (USD) |",
           "|---|---|---|---|---|---|---|---|"]
    for name, calls in groups.items():
        s = _sum(calls)
        out.append(f"| {name} | {s['calls']:,} | {s['failed']:,} | {s['retries']:,} | {s['input']:,} | "
                   f"{s['output']:,} | {s['total']:,} | {s['cost']:.4f} |")
    return out + [""]


def _totals(calls: list[dict], cases: int) -> list[str]:
    s = _sum(calls)
    per = lambda v, f="{:,.1f}": f.format(v / cases) if cases else "n/a"
    return ["| Measure | Total | Per request |", "|---|---|---|",
            f"| Model calls | {s['calls']:,} | {per(s['calls'], '{:.2f}')} |",
            f"| Input tokens | {s['input']:,} | {per(s['input'])} |",
            f"| Output tokens | {s['output']:,} | {per(s['output'])} |",
            f"| Total tokens | {s['total']:,} | {per(s['total'])} |",
            f"| Estimated cost (USD) | {s['cost']:.4f} | {per(s['cost'], '{:.5f}')} |", ""]


def _section(title: str, calls: list[dict], cases: int, run_ids: list[str]) -> list[str]:
    ids = ", ".join(f"`{r}`" for r in run_ids) or "none"
    out = [f"## {title}", "", f"Run ids: {ids}.", ""]
    if not calls:
        return out + ["No calls are logged under this run id.", ""]
    by = lambda key: {k: [c for c in calls if key(c) == k] for k in sorted({key(c) for c in calls})}
    out += _totals(calls, cases)
    out += _table("By model", by(lambda c: c.get("model", "?")))
    out += _table("By stage and model", by(lambda c: f"{STAGES.get(c.get('stage'), c.get('stage'))} · {c.get('model')}"))
    if _sum(calls)["failed"]:
        errors = collections.Counter((c.get("error") or "")[:60] for c in calls if not c.get("ok"))
        out += ["### Failed calls", ""] + [f"- {n}× {e}" for e, n in errors.most_common(5)] + [""]
    return out


def report(calls: list[dict], cases: int, run_ids: list[str], judge_calls: list[dict] | None = None,
           judge_ids: list[str] | None = None, project: tuple[float, int] | None = None) -> str:
    judge_calls, judge_ids = judge_calls or [], judge_ids or []
    providers = sorted({c.get("provider", "?") for c in calls + judge_calls})
    out = ["# Model usage report", "",
           f"Provider: {', '.join(providers) or 'none'}. Scored requests: {cases}. Built from the model-call log. "
           "Costs are estimates from the published prices in `config.py`; output tokens include thinking tokens.", ""]
    out += _section("Pipeline run (produced output.csv)", calls, cases, run_ids)
    out += _section("Evaluator judge run (advisory)", judge_calls, cases, judge_ids)
    out += ["## Combined total (pipeline and judge)", ""] + _totals(calls + judge_calls, cases)
    out += ["## What is not included", "",
            "Development and rehearsal calls are not part of the figures above."]
    if project:
        out += [f"The project's total model spend to date, across every run in the log, is **${project[0]:.2f}** over "
                f"{project[1]:,} logged calls (about ten early calls were not logged; under one cent)."]
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-id", action="append", required=True, help="the pipeline run(s)")
    ap.add_argument("--judge-run-id", action="append", default=[])
    ap.add_argument("--log", default=str(CODE / "logs" / "model_calls.jsonl"))
    ap.add_argument("--output", default=str(CODE.parent / "output.csv"), help="the CSV whose rows are the requests")
    ap.add_argument("--report", default=str(HERE / "usage_report.md"))
    a = ap.parse_args(argv)
    calls, judge_calls = load(Path(a.log), a.run_id), load(Path(a.log), a.judge_run_id)
    if not calls:
        print(f"no calls logged under {a.run_id}", file=sys.stderr)
        return 1
    every = [json.loads(line) for line in Path(a.log).read_text(encoding="utf-8").splitlines() if line.strip()]
    project = (sum(c.get("est_cost_usd", 0.0) for c in every), len(every))
    csv.field_size_limit(10 ** 8)
    with open(a.output, encoding="utf-8", newline="") as f:
        cases = sum(1 for _ in csv.DictReader(f))
    Path(a.report).write_text(report(calls, cases, a.run_id, judge_calls, a.judge_run_id, project), encoding="utf-8")
    s = _sum(calls + judge_calls)
    print(f"{s['calls']} calls, ${s['cost']:.4f}, {cases} requests -> {a.report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
