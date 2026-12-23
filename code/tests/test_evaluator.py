"""E1-E8, the evaluator's tamper checks, the judge (fake client), usage report and the D27/D28 logic."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

CODE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE))
sys.path.append(str(CODE / "evaluation"))

import fixtures  # noqa: E402
import judge  # noqa: E402
import usage_report  # noqa: E402
from draft import allocation_conflicts  # noqa: E402


@pytest.mark.parametrize("tag,title,fn,expected", fixtures.FIXTURES, ids=[f[0] for f in fixtures.FIXTURES])
def test_fixture(tmp_path, tag, title, fn, expected):
    ok, observed = fn(tmp_path)
    assert ok, observed


def test_judge_uses_another_tier_and_only_judges_the_selection(tmp_path):
    traces = tmp_path / "t"
    traces.mkdir()
    results = []
    for i in range(20):
        cid = f"case_{i}"
        steps = [{"step": "S4_draft", "model": "gemini-3.5-flash-lite"}, {"step": "final", "flags": ["x"] if i < 3 else []}]
        (traces / f"{cid}.jsonl").write_text("".join(json.dumps(s) + "\n" for s in steps), encoding="utf-8")
        results.append({"case_id": cid, "verdict": "PASS"})
    chosen = judge.selection(results, traces)
    assert {"case_0", "case_1", "case_2"} <= set(chosen) and len(chosen) == 3 + round(17 * 0.10)
    client = fixtures.fake_client(tmp_path, lambda s, c: '{"claims_supported": false, "asks_answered": true, "issues": ["x"]}')
    rows = {r["case_id"]: {"case_id": r["case_id"], "rationale": "r", "allocations_json": "[]"} for r in results}
    reqs = {c: {"question": "q", "budget_usd": "1", "objective": "cost_per_outcome"} for c in rows}
    out = judge.run(results, rows, reqs, traces, run_id="j", max_cost=1, client=client, cache_dir=tmp_path / "j")
    assert set(out) == set(chosen) and all(v["model"] == "gemini-3.6-flash" for v in out.values())


def test_usage_report_totals_by_run_and_stage():
    call = dict(ok=True, provider="gemini", input_tokens=100, output_tokens=10, est_cost_usd=0.5, retries=1)
    calls = [dict(call, run_id="a", stage="parse", model="m1"), dict(call, run_id="a", stage="draft", model="m2")]
    judged = [dict(call, run_id="a-judge", stage="judge", model="m3")]
    text = usage_report.report(calls, 2, ["a"], judged, ["a-judge"], (9.5, 100))
    assert "## Pipeline run" in text and "## Evaluator judge run" in text and "## Combined total" in text
    assert "| Model calls | 1 | 0.50 |" in text and "| Model calls | 3 | 1.50 |" in text and "**$9.50**" in text
    assert "| Model calls | 2 | 1.00 |" in text and "| Estimated cost (USD) | 1.0000 | 0.50000 |" in text
    assert "S2 question parsing" in text and "Drafting (and cascade)" in text and "| m1 |" in text and "| m3 |" in text


OPTIONS = [{"ad_id": "ad_1", "market": "Boston", "allocated_usd": 55}, {"ad_id": "ad_2", "market": "Seattle", "allocated_usd": 110},
           {"ad_id": "ad_2", "market": "Boston", "allocated_usd": 0}]


@pytest.mark.parametrize("text,conflict", [
    ("ad_1 is funded with $55.", False),
    ("ad_1 is funded with $110.", True),                       # another ad's amount
    ("We allocate 90 USD to ad_2.", True),                     # a figure nobody got
    ("ad_2 in Boston was funded.", True),                      # wrong market
    ("$15 stays unallocated.", False),
    ("$40 stays unallocated.", True),
    ("ad_2 is booked because it costs $6.00 per order.", False),   # a unit price, not a sum
    ("The $180 budget is allocated across two ads.", False),
])
def test_amounts_and_ads_must_agree_with_the_allocation(text, conflict):
    assert bool(allocation_conflicts(text, OPTIONS, 15, 180)) is conflict


def test_cascade_escalates_only_what_still_fails(tmp_path):
    from draft import Drafter
    from policy import decide
    from schemas import AgentDraft, RequestSpec
    from store import EvidenceStore
    from tools import Tools
    from validate import validate_input
    store = EvidenceStore()
    req, _ = validate_input(fixtures.RAW["case_01"], store)
    ev = Tools(store).assemble_evidence(req, RequestSpec())
    pr = decide(ev, RequestSpec(), AgentDraft(skipped=True), store)

    def make(reply, name, model):
        calls = []
        client = fixtures.fake_client(tmp_path, lambda s, c: calls.append(1) or reply)
        return Drafter(client, model=model, cache_dir=tmp_path / name), calls

    good = json.dumps({"rationale": "The uninstall limit decided it."})
    bad = json.dumps({"rationale": "It was 99.9 percent better."})
    cheap, cheap_calls = make(bad, "c", "gemini-3.5-flash-lite")
    strong, strong_calls = make(good, "s", "gemini-3.6-flash")
    cheap.escalate = strong
    draft, record = cheap.draft("case_01", ev, pr, RequestSpec(), store)
    assert len(cheap_calls) == 2 and len(strong_calls) == 1 and record["escalated"] and not record["problems"]
    assert draft.rationale == "The uninstall limit decided it." and record["final_model"] == "gemini-3.6-flash"
    fine, fine_calls = make(good, "f", "gemini-3.5-flash-lite")
    fine.escalate = strong
    strong_calls.clear()
    fine.draft("case_01", ev, pr, RequestSpec(), store)
    assert not strong_calls


def test_capitalised_id_and_recorded_price_are_not_conflicts():
    options = [{"ad_id": "ad_16", "market": "Seattle", "allocated_usd": 81, "primary": {"value": 3.94}},
               {"ad_id": "ad_15", "market": "Seattle", "allocated_usd": 0, "primary": {"value": 5.85}}]
    assert not allocation_conflicts("Ad_16 was chosen because it delivered outcomes at 3.94 USD.", options, 84, 165)
    assert allocation_conflicts("Ad_15 was chosen for Seattle.", options, 84, 165)


def test_one_case_error_does_not_end_the_run(tmp_path):
    _, pipe = fixtures.pipeline(tmp_path, fixtures.DATASET_DIR, name="boom")
    pipe.tools = None                                      # any unexpected error inside the case
    r = pipe.run_safely(fixtures.RAW["case_01"])
    assert r.status == "agent_failed" and not r.row.allocations and r.row.unallocated_budget_usd == 180
    assert "pipeline_error" in (pipe.trace_dir / "case_01.jsonl").read_text(encoding="utf-8")


def test_budget_used_up_and_held_ad_claims_are_rejected():
    options = [{"ad_id": "ad_1", "market": "T", "allocated_usd": 107, "not_funded_because": []},
               {"ad_id": "ad_2", "market": "T", "allocated_usd": 0, "not_funded_because": ["creative_unconfirmed"]}]
    assert allocation_conflicts("It fully utilized the available budget.", options, 13, 120)
    assert allocation_conflicts("ad_2 is ready to go live today.", options, 13, 120)
    assert allocation_conflicts("ad_2 is suitable for funding under the review.", options, 13, 120)
    assert not allocation_conflicts("ad_2 is not confirmed as meeting the requirement.", options, 13, 120)
    assert not allocation_conflicts("ad_2 would be eligible if its creative were confirmed.", options, 13, 120)


def test_record_named_in_the_request_is_cited():
    from main import named_record
    from store import EvidenceStore, read_requests
    from validate import validate_input
    store = EvidenceStore()
    raws = {r["case_id"]: r for r in read_requests(fixtures.DATASET_DIR / "marketing_requests.csv")}
    req, _ = validate_input(raws["case_377"], store)
    assert "another brand" in named_record("delivery_2218", req, store)
    assert named_record("delivery_01", req, store) is None                      # another case's placement


def test_book_as_a_noun_and_neither_are_not_funding_claims():
    options = [{"ad_id": "ad_210", "market": "T", "allocated_usd": 0}, {"ad_id": "ad_211", "market": "T", "allocated_usd": 140}]
    assert not allocation_conflicts("The book cover text on ad_210 names a sector.", options, 0, 140)
    assert not allocation_conflicts("Neither ad_210 nor ad_211 in another market was allocated funding.", options, 0, 140)
    assert allocation_conflicts("Book ad_210 for the next flight.", options, 0, 140)


def test_the_judge_cannot_change_a_verdict():
    import copy
    import importlib.util
    spec = importlib.util.spec_from_file_location("evaluator_main", CODE / "evaluation" / "main.py")
    ev = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ev)
    results = [{"case_id": "case_1", "verdict": "PASS", "evidence": "pass", "reasoning": "pass", "decision": "pass",
                "reasons": ["ok"], "steps": []}]
    before = copy.deepcopy(results)
    damning = {"case_1": {"model": "m", "claims_supported": False, "asks_answered": False, "issues": ["all wrong"]}}
    without, with_judge = ev.render(results, Path("output.csv")), ev.render(results, Path("output.csv"), damning)
    assert results == before
    verdicts = lambda t: t[t.index("## Cases"):].split("## Judge notes")[0]
    assert verdicts(with_judge).strip() == verdicts(without).strip() and "all wrong" not in verdicts(with_judge)
    assert with_judge.split("## Judge notes")[1].count("all wrong") == 1


def test_eligible_as_an_ordinary_word_and_hypotheticals_are_not_claims():
    options = [{"ad_id": "ad_2", "market": "T", "allocated_usd": 0, "not_funded_because": ["creative_unconfirmed"]},
               {"ad_id": "ad_1", "market": "T", "allocated_usd": 50, "not_funded_because": []}]
    assert not allocation_conflicts("ad_2 delivered 9 orders per eligible customer.", options, 0, 50)
    assert not allocation_conflicts("Confirming ad_2 would enable allocation.", options, 0, 50)
    assert allocation_conflicts("ad_2 is eligible and ready to go live.", options, 0, 50)
