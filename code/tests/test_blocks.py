"""Blocks, limit terms (S2b), net_value sources and the DF5 completeness check. No model calls."""
import sys
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from limits import AppliedLimit, LimitReader, apply_limit, ground_limit_terms  # noqa: E402
from main import Pipeline  # noqa: E402
from policy import decide, project_outcomes, select_blocks  # noqa: E402
from schemas import (  # noqa: E402
    AdLimit, AgentDraft, Block, BlockComponent, BlockExclusivity, Candidate, Contribution, LimitTerms, MetricRow,
    MetricValue, Money, ProjectionMethod, Quoted, RequestSpec, SignedTerm,
)
from store import DATASET_DIR, EvidenceStore, read_requests  # noqa: E402
from tools import Tools  # noqa: E402
from validate import ground_spec, validate_input  # noqa: E402

PM = ProjectionMethod(basis="historical_outcomes_per_spend", rounding="down",
                      quote="divide by historical spend and multiply by outcomes, round down")


@pytest.fixture(scope="module")
def store():
    return EvidenceStore()


@pytest.fixture(scope="module")
def raws():
    rows = read_requests(DATASET_DIR / "marketing_requests.csv")
    return {r["case_id"]: r for r in rows}


def cand(ad, price, outcomes, spend=100.0, scope="s1", **kw):
    mv = MetricValue(name="m", value=1.0, unit="count", status="confirmed")
    row = MetricRow(scope_id=scope, ad_id=ad, delivery_ids=[], spend_usd=spend, qualifying_outcomes=outcomes,
                    primary=mv, secondary=mv, sec_numerator=1, sec_denominator=10, sec_window_days=7,
                    operator="<=", limit=10, meets_limit=True, outcome_report_ids=[], secondary_report_ids=[],
                    pooled=False)
    c = Candidate(scope_id=scope, ad_id=ad, region="R", metric=row, scope_cap=None, ad_cap=price, ad_limit_id=None,
                  block_price=price, **kw)
    return c.model_copy(update={"projected_outcomes": project_outcomes(c, RequestSpec(projection_method=PM))})


def pick(cands, budget, objective="max_confirmed_outcomes", one=True):
    req = SimpleNamespace(budget_usd=budget, objective=objective)
    st = SimpleNamespace(scopes={"s1": SimpleNamespace(max_spend_usd=None)})
    return [c.ad_id for c in select_blocks(cands, req, st, [], one)]


# ---------------------------------------------------------------- block selection
def test_tie_prefers_lower_price_then_lexical_id():
    assert pick([cand("ad_2", 50.0, 20), cand("ad_1", 40.0, 25)], 100) == ["ad_1"]      # both project 10
    assert pick([cand("ad_2", 50.0, 20), cand("ad_1", 50.0, 20)], 100) == ["ad_1"]      # equal price


def test_no_block_fits_budget():
    assert pick([cand("ad_1", 120.0, 50), cand("ad_2", 130.0, 50)], 100) == []


def test_each_once_may_take_several_within_budget():
    assert pick([cand("ad_1", 60.0, 30), cand("ad_2", 60.0, 20)], 120, one=False) == ["ad_1", "ad_2"]


def test_projection_rounds_down_to_zero():
    c = cand("ad_1", 4.0, 20, spend=100.0)          # 0.8 outcomes
    assert c.projected_outcomes == 0
    assert project_outcomes(c, RequestSpec()) is None          # no stated method -> no fallback


def test_case_197_books_one_whole_block(store, raws):
    req, _ = validate_input(raws["case_197"], store)
    spec = RequestSpec(projection_method=PM,
                       block_exclusivity=BlockExclusivity(mode="one_overall", quote="at most one complete block"))
    prices = {"ad_75": 69.0, "ad_76": 142.0}
    base = Tools(store).assemble_evidence(req, spec)
    applied = {(c.scope_id, c.ad_id): AppliedLimit(None, prices[c.ad_id], block_price=prices[c.ad_id])
               for c in base.candidates}
    pr = decide(Tools(store).assemble_evidence(req, spec, applied), spec, AgentDraft(skipped=True), store)
    assert [(a.ad_variant_id, a.allocation_usd) for a in pr.allocations] == [("ad_76", 142)]
    assert pr.unallocated == req.budget_usd - 142

    no_method = spec.model_copy(update={"projection_method": None})
    pr = decide(Tools(store).assemble_evidence(req, no_method, applied), no_method, AgentDraft(skipped=True), store)
    assert not pr.allocations and "no_projection_method" in pr.flags


def test_creative_requirement_blocks_funding(store, raws):
    req, _ = validate_input(raws["case_197"], store)
    spec = RequestSpec()
    base = Tools(store).assemble_evidence(req, spec)
    applied = {(c.scope_id, c.ad_id): AppliedLimit(None, c.ad_cap, creative_requirements=["show X"])
               for c in base.candidates}
    pr = decide(Tools(store).assemble_evidence(req, spec, applied), spec, AgentDraft(skipped=True), store)
    assert not pr.allocations and "creative_unverified" in pr.flags


# ---------------------------------------------------------------- effective dates and value sources
def test_signed_term_effective_after_as_of_is_not_used(store, raws):
    req, _ = validate_input(raws["case_158"], store)
    ad = Tools(store).assemble_evidence(req, RequestSpec()).candidates[0].ad_id
    late = SignedTerm(ad_id=ad, usd_per_outcome=22, effective_on=date(2027, 1, 1), quote="x")
    c = next(c for c in Tools(store).assemble_evidence(req, RequestSpec(signed_terms=[late])).candidates if c.ad_id == ad)
    assert c.unit_value is None and c.metric.primary.status == "unavailable"


def test_question_value_outranks_limit_value_and_conflict_is_flagged(store, raws):
    req, _ = validate_input(raws["case_158"], store)
    spec = RequestSpec(signed_terms=[SignedTerm(ad_id="ad_123", usd_per_outcome=22, quote="x")])
    base = Tools(store).assemble_evidence(req, spec)
    applied = {(c.scope_id, c.ad_id): AppliedLimit(None, c.ad_cap, contribution=9.0) for c in base.candidates}
    cands = {c.ad_id: c for c in Tools(store).assemble_evidence(req, spec, applied).candidates}
    assert cands["ad_123"].unit_value == 22 and cands["ad_123"].value_conflict
    assert cands["ad_124"].unit_value == 9.0 and not cands["ad_124"].value_conflict


class FakeReader:
    def __init__(self, by_reason):
        self.by_reason = by_reason

    def read(self, case_id, reason):
        return self.by_reason.get(reason, LimitTerms()), []


def row(i, reason, on, cap=100.0):
    return AdLimit(limit_id=f"ad-limit_{i}", scope_id="s", ad_id="a", max_spend_usd=cap, remaining_capacity=None,
                   effective_on=on, reported_on=on, reason=reason)


def test_dates_alone_decide_which_row_governs():
    rows = [row(1, "first", date(2026, 1, 1), 100), row(2, "revision", date(2026, 1, 5), 90),
            row(3, "later", date(2026, 3, 1), 500)]
    ap = apply_limit("c", rows, date(2026, 2, 1), FakeReader({}))
    assert ap.limit_id == "ad-limit_2" and ap.cap_usd == 90


def test_extraction_never_raises_a_cap():
    reader = FakeReader({"r": LimitTerms(ceiling=Money(usd=999, quote="r"))})
    ap = apply_limit("c", [row(1, "r", date(2026, 1, 1), 50)], date(2026, 2, 1), reader)
    assert ap.cap_usd == 50 and "limit_amount_mismatch" in ap.flags


# ---------------------------------------------------------------- grounding
def test_limit_grounding_and_unaccounted_amount():
    reason = "Contribution is $9.20 per qualifying order. A second fee of $4 applies."
    terms, dropped = ground_limit_terms(LimitTerms(
        contribution=Contribution(usd=9.2, incentive_basis="before_incentive",
                                  quote="Contribution is $9.20 per qualifying order."),
        no_capacity=Quoted(quote="nothing left")), reason)
    assert terms.no_capacity is None and dropped                      # quote not in the text
    assert terms.contribution.incentive_basis == "unstated"           # basis not inside its quote

    class P:  # a parser that never accounts for the $4
        def parse(self, *a):
            return SimpleNamespace(spec=terms)

        reask_amounts = parse

    out, _ = LimitReader(P()).read("c", reason)
    assert out.unrecognised and out.unrecognised[0].quote == reason   # DF4: flagged, not guessed


def test_booleans_need_a_supporting_quote():
    q = "Book at most one complete block. Buy each option at most once."
    spec, dropped = ground_spec(RequestSpec(
        blocks_no_partial=Quoted(quote="no partial blocks please"),
        block_exclusivity=BlockExclusivity(mode="one_overall", quote="Buy each option at most once.")), q)
    assert spec.blocks_no_partial is None and spec.block_exclusivity is None
    assert {d["field"] for d in dropped} == {"blocks_no_partial", "block_exclusivity"}


def test_bundle_is_summed_in_code():
    q = "Bundle: spend $42 on Seattle ad_13 and $58 on Boston ad_12."
    b = Block(label="bundle", quote=q, components=[BlockComponent(usd=42, quote="$42 on Seattle ad_13"),
                                                    BlockComponent(usd=58, quote="$58 on Boston ad_12")])
    spec, dropped = ground_spec(RequestSpec(blocks=[b]), q)
    assert not dropped and spec.blocks[0].total_usd == 100
    spec, dropped = ground_spec(RequestSpec(blocks=[Block(label="b", quote=q, usd=100)]), q)
    assert not spec.blocks and dropped                                 # a computed total is not quotable


# ---------------------------------------------------------------- DF5
def test_completeness_check_reasks_once_for_missing_ads(store, raws):
    req, _ = validate_input(raws["case_158"], store)
    calls = []

    class P:
        model, phash = "m", "p"

        def reask_terms(self, case_id, question, ads):
            calls.append(ads)
            q = "$22 per qualifying unit for ad_123"
            return SimpleNamespace(spec=RequestSpec(signed_terms=[SignedTerm(ad_id="ad_123", usd_per_outcome=22, quote=q)]))

    pipe = Pipeline.__new__(Pipeline)
    pipe.parser, pipe.tools = P(), Tools(store)
    trace = []
    spec, still = pipe._complete_terms("case_158", req, RequestSpec(), {}, trace)
    assert calls == [["ad_123", "ad_124"]] and [t.ad_id for t in spec.signed_terms] == ["ad_123"]
    assert still == ["ad_124"]


def test_method_reask_only_when_blocks_exist_and_method_missing(store, raws):
    req, _ = validate_input(raws["case_197"], store)
    calls = []

    class P:
        def reask_method(self, case_id, question):
            calls.append(case_id)
            q = "divide its quoted budget by the historical spend on that ad and multiply by the qualifying outcomes"
            return SimpleNamespace(spec=RequestSpec(projection_method=ProjectionMethod(
                basis="historical_outcomes_per_spend", rounding="unstated", quote=q)))

    pipe = Pipeline.__new__(Pipeline)
    pipe.parser = P()
    blocks = {("s", "a"): AppliedLimit(None, 69.0, block_price=69.0)}
    out = pipe._complete_method("case_197", req, RequestSpec(), blocks, [])
    assert calls == ["case_197"] and out.projection_method is not None
    pipe._complete_method("case_197", req, RequestSpec(), {("s", "a"): AppliedLimit(None, 50.0)}, [])
    pipe._complete_method("case_197", req, out, blocks, [])
    assert calls == ["case_197"]


def test_one_booking_quotes_support_one_overall():
    q = "AT&T can book just one activation block in Dallas."
    spec, dropped = ground_spec(RequestSpec(block_exclusivity=BlockExclusivity(mode="one_overall", quote=q)), q)
    assert spec.block_exclusivity is not None and not dropped
