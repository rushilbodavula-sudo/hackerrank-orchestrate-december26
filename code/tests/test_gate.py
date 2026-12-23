"""The gate wired into funding (D24, D25). Fake judges; no model calls."""
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from main import Pipeline, unchecked_requests  # noqa: E402
from policy import decide  # noqa: E402
from schemas import AgentDraft, BlockExclusivity, Quoted, RequestSpec, UnhandledConstraint  # noqa: E402
from store import DATASET_DIR, EvidenceStore, read_requests  # noqa: E402
from tools import Tools  # noqa: E402
from validate import validate_input  # noqa: E402


@pytest.fixture(scope="module")
def store():
    return EvidenceStore()


@pytest.fixture(scope="module")
def req(store):
    raws = {r["case_id"]: r for r in read_requests(DATASET_DIR / "sample_marketing_requests.csv")}
    return validate_input(raws["case_01"], store)[0]


def judge(model, overall, calls):
    def run(case_id, ad, reqs):
        calls.append((model, ad.ad_id, tuple(reqs)))
        return {"overall": overall, "results": [], "parse_failed": False}
    return SimpleNamespace(model=model, phash="p", judge=run)


def run(store, req, first, second, spec=None, classifiers=()):
    spec = spec or RequestSpec(required_creative_element=Quoted(quote="show the phone"))
    ev = Tools(store).assemble_evidence(req, spec)
    calls, trace = [], []
    pipe = Pipeline.__new__(Pipeline)
    pipe.store, pipe.classifiers = store, list(classifiers)
    pipe.judges = [judge("a", first, calls), judge("b", second, calls)]
    flags = pipe._gate("case_01", req, spec, ev, [], None, trace)
    return decide(ev, spec, AgentDraft(skipped=True), store), flags, calls


def test_only_two_meets_release_money(store, req):
    pr, flags, calls = run(store, req, "meets", "meets")
    assert pr.allocations and not flags and len(calls) % 2 == 0
    for other in ("cannot_determine", "fails"):
        pr, flags, _ = run(store, req, "meets", other)
        assert not pr.allocations and flags == ["creative_held"]
    pr, flags, _ = run(store, req, "fails", "fails")
    assert not pr.allocations and not flags
    assert any("creative_not_met" in c.block_reasons for c in pr.candidates)


def test_blocked_candidates_are_not_judged(store, req):
    pr, _, calls = run(store, req, "meets", "meets")
    judged = {ad for _, ad, _ in calls}
    assert judged and all(c.ad_id in judged or len(c.block_reasons) > 0 for c in pr.candidates)


def test_non_content_sentence_does_not_gate(store, req):
    no = SimpleNamespace(model="m", phash="p", kind=lambda case_id, s: "request_to_produce")
    pr, flags, calls = run(store, req, "fails", "fails", classifiers=[no])
    assert pr.allocations and not calls and flags == ["requirement_not_gating"]


def test_applied_restriction_is_not_listed_as_unchecked():
    quote = "Use at most one reservation."
    spec = RequestSpec(
        block_exclusivity=BlockExclusivity(mode="one_overall", quote=quote),
        unhandled_constraints=[UnhandledConstraint(text="one only", kind="restriction", quote="Use at most one"),
                               UnhandledConstraint(text="zero misroutes", kind="restriction", quote="Require zero misroutes")])
    assert unchecked_requests(spec) == ["zero misroutes"]
