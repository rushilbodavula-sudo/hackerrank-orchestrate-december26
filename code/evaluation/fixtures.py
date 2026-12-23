"""SPEC §9.3 edge cases E1-E8, plus tamper checks on the evaluator. No network: fake model clients,
a temporary copy of the dataset and a temporary call log.

    code/.venv/Scripts/python code/evaluation/fixtures.py      # writes evaluation/evaluation_report.md
"""
from __future__ import annotations

import json
import os
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
CODE = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(CODE))  # code/main.py must win over evaluation/main.py
os.environ.setdefault("GEMINI_API_KEY", "offline-fixture-placeholder")

import config  # noqa: E402
from agent import RequestParser  # noqa: E402
from draft import Drafter  # noqa: E402
from llm_log import LLMClient  # noqa: E402
from main import Pipeline  # noqa: E402
from policy import decide  # noqa: E402
from rederive import Data, read_csv  # noqa: E402
from schemas import AgentDraft, CandidateExclusion, EvidenceRef, RequestSpec  # noqa: E402
from store import DATASET_DIR, EvidenceStore, read_requests  # noqa: E402
from tools import Tools  # noqa: E402
from validate import file_gate, to_csv_text, validate_input  # noqa: E402
from verdicts import judge_case  # noqa: E402

RAW = {r["case_id"]: r for r in read_requests(DATASET_DIR / "sample_marketing_requests.csv")}


class ApiDown(Exception):
    code = 503


def fake_client(tmp: Path, reply, run_id="fixture") -> LLMClient:
    """`reply(system, contents)` returns the model's text or raises."""
    def generate_content(model, contents, config):
        return SimpleNamespace(text=reply(config.system_instruction, contents), usage_metadata=None)

    return LLMClient(run_id=run_id, log_file=tmp / "calls.jsonl", sleep=lambda s: None,
                     client=SimpleNamespace(models=SimpleNamespace(generate_content=generate_content)))


def dataset_copy(tmp: Path) -> Path:
    out = tmp / "dataset"
    out.mkdir()
    for p in DATASET_DIR.iterdir():
        if p.suffix in (".sqlite", ".csv"):
            shutil.copy(p, out / p.name)
    shutil.copytree(DATASET_DIR / "campaign_briefs", out / "campaign_briefs")
    return out


def sql(dataset: Path, table: str, statement: str, *args):
    con = sqlite3.connect(dataset / f"{table}.sqlite")
    try:
        rows = con.execute(statement, args).fetchall()
        con.commit()
        return rows
    finally:
        con.close()


def pipeline(tmp: Path, dataset: Path, spec: dict | str | None = None, client=None, draft_reply=None, name="p"):
    store = EvidenceStore(dataset)
    parser = None
    if spec is not None or client is not None:
        text = spec if isinstance(spec, str) else json.dumps(spec or {})
        client = client or fake_client(tmp, lambda s, c: text)
        parser = RequestParser(client, cache_dir=tmp / f"s2-{name}")
    drafter = None
    if draft_reply is not None:
        model_client = fake_client(tmp, lambda s, c: draft_reply)
        drafter = Drafter(model_client, model=config.MODEL_DRAFT, cache_dir=tmp / f"d-{name}")
        drafter.escalate = Drafter(model_client, model=config.MODEL_DRAFT_ESCALATE, cache_dir=tmp / f"d-{name}")
    return store, Pipeline(store, use_llm=False, trace_dir=tmp / f"traces-{name}", cache_dir=tmp / f"cache-{name}",
                           fresh=False, parser=parser, drafter=drafter)


def funded(result) -> dict:
    return {(a.scope.scope_id, a.ad_variant_id): a.allocation_usd for a in result.row.allocations}


def passes_gate(store, raw, result) -> bool:
    req, _ = validate_input(raw, store)
    return not file_gate(to_csv_text([result.row]), [result.case_id], {req.case_id: req} if req else {}, store)


def delivery(dataset, scope, ad):
    return sql(dataset, "delivery_report", "select delivery_id from delivery_report where scope_id=? and ad_id=?",
               scope, ad)[0][0]


# ------------------------------------------------------------------------------------------ E1-E8
def e1_missing_id(tmp):
    ds = dataset_copy(tmp)
    sql(ds, "delivery_report", "update delivery_report set ad_id='ad_999' where scope_id='scope_110' and ad_id='ad_12'")
    raw = dict(RAW["case_01"], question=RAW["case_01"]["question"] + " See delivery_99999.")
    store, pipe = pipeline(tmp, ds, {"referenced_ids": ["delivery_99999"]})
    r = pipe.run(raw)
    refs = {e.source_id for e in r.row.evidence_refs}
    ok = ("unresolved_refs" in r.flags and ("scope_110", "ad_12") not in funded(r) and "delivery_99999" not in refs
          and "ad_999" not in refs and "Could not resolve" in r.row.rationale and passes_gate(store, raw, r))
    return ok, f"status {r.status}; flags {r.flags}; rationale mentions it: {'Could not resolve' in r.row.rationale}"


def e2_conflicting_evidence(tmp):
    ds = dataset_copy(tmp)
    did = delivery(ds, "scope_110", "ad_12")
    sql(ds, "outcome_reports", "delete from outcome_reports where delivery_id=? and stage='outcome'", did)
    for rid, count, on in (("outcome-report_990001", 30, "2026-06-01"), ("outcome-report_990002", 12, "2026-06-03")):
        sql(ds, "outcome_reports", "insert into outcome_reports values (?,?,?,?,?,?,?,?)", rid, did,
            "first_fulfilled_attributed_app_order", "outcome", count, on, None, None)
    sql(ds, "secondary_reports", "delete from secondary_reports where delivery_id=?", did)
    sql(ds, "secondary_reports", "insert into secondary_reports values (?,?,?,?,?,?,?,?)", "secondary-report_990001", did,
        "seven_day_uninstall_rate", None, 25, 7, "2026-06-05", "2026-06-06")
    sql(ds, "secondary_reports", "insert into secondary_reports values (?,?,?,?,?,?,?,?)", "secondary-report_990002", did,
        "seven_day_uninstall_rate", 0, 25, 7, "2026-06-06", None)
    raw = RAW["case_01"]
    store, pipe = pipeline(tmp, ds)
    r = pipe.run(raw)
    m = next(m for m in r.row.decision_metrics if (m.scope.scope_id, m.ad_variant_id) == ("scope_110", "ad_12"))
    refs = {e.source_id for e in r.row.evidence_refs}
    ok = (m.qualifying_outcomes == 12 and m.secondary.status == "pending" and m.secondary.meets_limit is None
          and ("scope_110", "ad_12") not in funded(r) and "secondary-report_990002" not in refs
          and "expected Jun 6" in r.row.rationale and passes_gate(store, raw, r))
    return ok, (f"outcomes used {m.qualifying_outcomes}; secondary {m.secondary.status}; funded "
                f"{('scope_110', 'ad_12') in funded(r)}; rationale gives date: {'expected Jun 6' in r.row.rationale}")


def e3_malformed_input(tmp):
    store, pipe = pipeline(tmp, DATASET_DIR)
    seen, ok = [], True
    for label, change in (("budget 'abc'", {"budget_usd": "abc"}), ("operator '=<'", {"secondary_operator": "=<"}),
                          ("net_value without a unit value", {"objective": "net_value", "outcome_value_usd": ""})):
        raw = dict(RAW["case_01"], **change, case_id="case_01")
        r = pipe.run(raw)
        budget = 0.0 if label.startswith("budget") else 180.0
        ok &= not r.row.allocations and r.row.unallocated_budget_usd == budget and passes_gate(store, raw, r)
        seen.append(f"{label}: {r.status}, unallocated {r.row.unallocated_budget_usd:g}")
    return ok, "; ".join(seen)


def e4_malformed_model_output(tmp):
    raw = RAW["case_01"]
    _, plain = pipeline(tmp, DATASET_DIR, name="plain")
    want = funded(plain.run(raw))
    store, pipe = pipeline(tmp, DATASET_DIR, draft_reply='{"not_a_field": 1}', name="bad")
    r = pipe.run(raw)
    ok = (funded(r) == want and "draft_failed" in r.flags and not r.row.comparisons and r.row.rationale.startswith("Fund")
          and not (pipe.cache_dir / "case_01.json").exists() and passes_gate(store, raw, r))
    return ok, f"allocation unchanged {funded(r) == want}; flags {r.flags}; templated rationale used"


def e5_hallucinated_id(tmp):
    raw = RAW["case_01"]
    reply = json.dumps({"creative_recommendations": [{"ad_variant_id": "ad_13", "element": "opening",
                        "proposed_change": "Lead with the phone shot.", "source_id": "video-segment_9999"}],
                        "evidence": [{"source_id": "video-segment_9999", "detail": "x"}], "rationale": "The limit decided it."})
    store, pipe = pipeline(tmp, DATASET_DIR, draft_reply=reply, name="h")
    r = pipe.run(raw)
    refs = {e.source_id for e in r.row.evidence_refs}
    # and the policy-level guard on model exclusions (P14)
    req, _ = validate_input(raw, store)
    spec = RequestSpec(skipped=True)
    ev = Tools(store).assemble_evidence(req, spec)
    bad = AgentDraft(exclusions=[CandidateExclusion(scope_id="scope_29", ad_id="ad_13", reason_code="other_evidence",
                     evidence=[EvidenceRef(source_id="video-segment_9999", detail="x")])])
    pr = decide(ev, spec, bad, store)
    ok = ("video-segment_9999" not in refs and not r.row.creative_recommendations and "draft_check_failed" in r.flags
          and ("scope_29", "ad_13") in funded(r) and "invalid_llm_evidence" in pr.flags
          and any(a.ad_variant_id == "ad_13" for a in pr.allocations) and passes_gate(store, raw, r))
    return ok, f"invented ID dropped; candidate still funded; flags {r.flags} and {pr.flags}"


def e6_ungrounded_constraint(tmp):
    raw = RAW["case_01"]
    _, plain = pipeline(tmp, DATASET_DIR, name="plain")
    want = funded(plain.run(raw))
    _, pipe = pipeline(tmp, DATASET_DIR, {"minimums": [{"n": 50, "unit": "count", "metric": "outcomes",
                       "quote": "Require at least 50 confirmed outcomes"}]}, name="g")
    r = pipe.run(raw)
    ok = funded(r) == want and "ungrounded:minimums" in r.flags
    return ok, f"allocation unchanged {funded(r) == want}; flags {r.flags}"


def e7_zero_denominators(tmp):
    ds = dataset_copy(tmp)
    a, b = delivery(ds, "scope_110", "ad_12"), delivery(ds, "scope_29", "ad_13")
    sql(ds, "secondary_reports", "update secondary_reports set numerator=0, denominator=0 where delivery_id=?", a)
    sql(ds, "outcome_reports", "update outcome_reports set count=0 where delivery_id=? and stage='outcome'", b)
    raw = RAW["case_01"]
    store, pipe = pipeline(tmp, ds)
    r = pipe.run(raw)
    m = {(x.scope.scope_id, x.ad_variant_id): x for x in r.row.decision_metrics}
    sa, sb = m[("scope_110", "ad_12")].secondary, m[("scope_29", "ad_13")]
    ok = (sa.status == "unavailable" and sa.meets_limit is None and sa.value is None and sb.primary.value is None
          and sb.qualifying_outcomes == 0 and not {("scope_110", "ad_12"), ("scope_29", "ad_13")} & set(funded(r))
          and passes_gate(store, raw, r))
    return ok, f"0/0 rate: {sa.status}, meets {sa.meets_limit}; 0 outcomes: value {sb.primary.value}; neither funded"


def e8_api_outage(tmp):
    def down(system, contents):
        raise ApiDown("service unavailable")

    raw = RAW["case_01"]
    client = fake_client(tmp, down)
    store = EvidenceStore(DATASET_DIR)
    broken = Pipeline(store, use_llm=False, trace_dir=tmp / "t", cache_dir=tmp / "c", fresh=False,
                      parser=RequestParser(client, cache_dir=tmp / "s2"),
                      second_parser=RequestParser(client, model=config.MODEL_PARSE_SECOND, cache_dir=tmp / "s2"))
    r = broken.run(raw)
    cached = (broken.cache_dir / "case_01.json").exists() or list((tmp / "s2").glob("*.json"))
    healthy = fake_client(tmp, lambda s, c: "{}")
    broken.parser = RequestParser(healthy, cache_dir=tmp / "s2")
    broken.second_parser = RequestParser(healthy, model=config.MODEL_PARSE_SECOND, cache_dir=tmp / "s2")
    again = broken.run(raw)
    ok = not r.row.allocations and "parse_failed" in r.flags and not cached and bool(again.row.allocations)
    return ok, (f"during outage: nothing funded, flags {r.flags}, nothing cached; after recovery "
                f"${sum(funded(again).values())} allocated")


# ------------------------------------------------------------------------- the evaluator catches bad rows
def tamper_checks(tmp):
    raw = RAW["case_01"]
    _, pipe = pipeline(tmp, DATASET_DIR, {}, name="t")
    r = pipe.run(raw)
    trace = {s["step"]: s for s in map(json.loads, (pipe.trace_dir / "case_01.jsonl").read_text(encoding="utf-8").splitlines())}
    path = tmp / "row.csv"
    path.write_text(to_csv_text([r.row]), encoding="utf-8")
    row, data = read_csv(path)["case_01"], Data(DATASET_DIR)

    def edit(key, fn):
        value = json.loads(row[key])
        fn(value)
        return dict(row, **{key: json.dumps(value)})

    def bump(a):
        a[0]["allocation_usd"] += 40

    cases = {
        "untouched row": (row, "PASS"),
        "allocation raised past its cap": (edit("allocations_json", bump), "FAIL"),
        "cites a report dated after the cutoff": (
            edit("evidence_refs_json", lambda e: e.append({"source_id": "secondary-report_05", "detail": "x"})), "FAIL"),
        "unallocated changed": (dict(row, unallocated_budget_usd="99"), "FAIL"),
        "secondary value changed": (edit("decision_metrics_json", lambda m: m[0]["secondary"].update(value=1.0)),
                                    "PASS_WITH_ISSUES"),
        "rationale claims an unfunded ad": (dict(row, rationale="Booked: ad_13 in Boston $55. It passed."),
                                            "PASS_WITH_ISSUES"),
    }
    seen, ok = [], True
    for label, (changed, expected) in cases.items():
        v = judge_case(data, raw | {"budget_usd": raw["budget_usd"]}, changed, trace)
        good = v["verdict"] == expected or (expected == "PASS" and v["verdict"] == "PASS_WITH_ISSUES" and not
                                            [x for x in v["reasons"] if not x.startswith("flag")])
        if label in ("secondary value changed", "rationale claims an unfunded ad"):
            good = v["reasoning"] == "fail"
        ok &= good
        seen.append(f"{label}: {v['verdict']} (reasoning {v['reasoning']})")
    return ok, "; ".join(seen)


FIXTURES = [
    ("E1", "Missing ID", e1_missing_id, "unresolved ID reported, not cited, candidate not funded"),
    ("E2", "Conflicting and future evidence", e2_conflicting_evidence, "latest snapshot (12) used; pending rate not funded; date named"),
    ("E3", "Malformed input", e3_malformed_input, "nothing allocated; row still passes the file gate"),
    ("E4", "Malformed model output", e4_malformed_model_output, "one re-ask, escalation, then template; money unchanged"),
    ("E5", "Invented record ID from a model", e5_hallucinated_id, "item dropped and flagged; money unchanged"),
    ("E6", "Constraint the request does not state", e6_ungrounded_constraint, "dropped by the quote check"),
    ("E7", "Zero denominator and zero outcomes", e7_zero_denominators, "unavailable, not funded"),
    ("E8", "API outage", e8_api_outage, "nothing funded or cached during the outage; recovers on rerun"),
    ("T", "Evaluator catches altered rows", tamper_checks, "each alteration is detected"),
]


def run_all() -> list[tuple]:
    out = []
    for tag, title, fn, expected in FIXTURES:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            try:
                ok, observed = fn(Path(tmp))
            except Exception as exc:  # noqa: BLE001 - a crash is a failed fixture, with the reason
                ok, observed = False, f"crashed: {type(exc).__name__}: {exc}"
        out.append((tag, title, ok, expected, observed))
    return out


def main() -> int:
    results = run_all()
    lines = ["# Edge-case fixtures (SPEC §9.3) and evaluator self-checks", "",
             "Run offline with fake model clients on a temporary copy of the data: "
             "`code/.venv/Scripts/python code/evaluation/fixtures.py`.", "",
             "| # | Case | Result | Expected | Observed |", "|---|---|---|---|---|"]
    lines += [f"| {t} | {n} | {'pass' if ok else '**FAIL**'} | {e} | {o} |" for t, n, ok, e, o in results]
    lines += ["", "E1-E8 differ from the SPEC table in two places: a model can no longer exclude candidates in the built "
              "pipeline, so E5 tests invented IDs in drafted text (and the exclusion guard directly); and an outage "
              "case is reported as flagged with nothing funded, not as a separate `agent_failed` status."]
    (HERE / "evaluation_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for t, n, ok, _, o in results:
        print(f"{t} {'pass' if ok else 'FAIL'} {n}: {o}")
    return 0 if all(r[2] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
