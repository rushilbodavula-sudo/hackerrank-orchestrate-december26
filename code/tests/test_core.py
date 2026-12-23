"""Core deterministic tests: calculators, grounding, policy constraint branches, file gate.

Run from the repository root:  code/.venv/Scripts/python -m pytest code/tests -q
"""
import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from main import Pipeline, build_row  # noqa: E402
from policy import decide  # noqa: E402
from schemas import AgentDraft, Minimum, Quoted, ClosedRegions, RequestSpec, SignedTerm  # noqa: E402
from store import DATASET_DIR, EvidenceStore, read_requests  # noqa: E402
from tools import Tools  # noqa: E402
from validate import file_gate, ground_spec, to_csv_text, validate_input  # noqa: E402


@pytest.fixture(scope="module")
def store():
    return EvidenceStore()


@pytest.fixture(scope="module")
def raws():
    rows = read_requests(DATASET_DIR / "sample_marketing_requests.csv") + read_requests(DATASET_DIR / "marketing_requests.csv")
    return {r["case_id"]: r for r in rows}


def _run(store, raw, spec=RequestSpec()):
    req, errs = validate_input(raw, store)
    assert not errs
    spec, _ = ground_spec(spec, req.question)
    ev = Tools(store).assemble_evidence(req, spec)
    return req, ev, decide(ev, spec, AgentDraft(), store)


# ---------------------------------------------------------------- calculators
def test_max_tolerable_and_what_if():
    assert Tools.max_numerator_within_limit(23, "<=", 6) == 1          # 1/23 = 4.35%, 2/23 = 8.70%
    w = Tools.what_if_rate(1, 16, d_num=1, operator="<=", limit=9)      # one more return in 16
    assert w.new_pct == 12.5 and w.base_meets is True and w.new_meets is False
    w = Tools.what_if_rate(47, 50, d_num=-1, operator=">=", limit=94)   # floor met exactly, then 92%
    assert w.base_meets is True and w.new_pct == 92.0 and w.new_meets is False


def test_feasibility_arithmetic():
    f = Tools.test_feasibility(25, 2, 0, 60, date(2026, 11, 22), None, None, None)
    assert f.estimated_cost_usd == 50 and f.fits_budget is True and f.fits_deadline is None
    f = Tools.test_feasibility(25, 2, 0, 30, date(2026, 11, 22), 3, 4, date(2026, 11, 28))
    assert f.fits_budget is False and f.settles_on == date(2026, 11, 29) and f.fits_deadline is False


# ---------------------------------------------------------------- grounding + constraints
def test_ungrounded_constraint_is_dropped(store, raws):
    q = raws["case_01"]["question"]
    spec = RequestSpec(minimums=[Minimum(n=50, unit="count", metric="outcomes", quote="at least 50 confirmed outcomes")])
    clean, dropped = ground_spec(spec, q)
    assert clean.minimums == [] and [d["field"] for d in dropped] == ["minimums"]


def test_closed_region_blocks_scope(store, raws):
    base = _run(store, raws["case_01"])[2]
    assert {a.scope.scope_id for a in base.allocations} == {"scope_110", "scope_29"}
    # quote must exist in the question: case_01 mentions "Seattle"
    spec = RequestSpec(closed_regions=ClosedRegions(regions=["Seattle"], quote="Seattle", closure="whole_market"))
    pr = _run(store, raws["case_01"], spec)[2]
    assert {a.scope.scope_id for a in pr.allocations} == {"scope_110"}
    assert any("closed_by_question" in c.block_reasons for c in pr.candidates if c.scope_id == "scope_29")


def test_min_outcomes_blocks(store, raws):
    raw = raws["case_43"]  # "Require at least 9 confirmed outcomes before funding an unproven option."
    spec = RequestSpec(minimums=[Minimum(n=9, unit="count", metric="outcomes", quote="Require at least 9 confirmed outcomes")])
    pr = _run(store, raw, spec)[2]
    for c in pr.candidates:
        if (c.metric.qualifying_outcomes or 0) < 9:
            assert "below_min_outcomes" in c.block_reasons and not c.fundable


def test_signed_terms_unlock_net_value(store, raws):
    raw = raws["case_36"]  # net_value, unit values only in the question text
    assert not _run(store, raw)[2].allocations
    spec = RequestSpec(signed_terms=[
        SignedTerm(ad_id="ad_09", usd_per_outcome=22, effective_on=date(2026, 12, 15), quote="$22 per qualifying unit for ad_09"),
        SignedTerm(ad_id="ad_11", usd_per_outcome=25, effective_on=date(2026, 12, 15), quote="$25 for ad_11"),
    ])
    req, ev, pr = _run(store, raw, spec)
    vals = {c.ad_id: c.metric.primary.value for c in ev.candidates}
    assert all(v is not None for v in vals.values())


def test_input_error_fails_closed(store, raws):
    bad = dict(raws["case_01"], budget_usd="abc", secondary_operator="=<")
    req, errs = validate_input(bad, store)
    assert req is None and any("budget_usd" in e for e in errs) and any("secondary_operator" in e for e in errs)


# ---------------------------------------------------------------- gate
def test_gate_catches_tampering(store, raws, tmp_path):
    pipe = Pipeline(store, use_llm=False, trace_dir=tmp_path / "t", cache_dir=tmp_path / "c", fresh=True)
    res = pipe.run(raws["case_01"])
    req, _ = validate_input(raws["case_01"], store)
    text = to_csv_text([res.row])
    assert file_gate(text, ["case_01"], {"case_01": req}, store) == []
    tampered = text.replace(",15,", ",16,", 1)
    assert any("reconcile" in e for e in file_gate(tampered, ["case_01"], {"case_01": req}, store))
    assert any("count" in e for e in file_gate(text, ["case_01", "case_02"], {"case_01": req}, store))
