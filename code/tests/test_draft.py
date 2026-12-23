"""Drafting checks (SPEC §15.10) and the DF-S6 detector. No model calls."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from draft import build_pack, check, missed_asks, to_agent_draft  # noqa: E402
from policy import decide  # noqa: E402
from schemas import (AgentDraft, Analysis, CreativeRecommendation, DraftAnswer, Proposal,  # noqa: E402
                     RequestSpec)
from store import DATASET_DIR, EvidenceStore, read_requests  # noqa: E402
from tools import Tools  # noqa: E402
from validate import validate_input  # noqa: E402


@pytest.fixture(scope="module")
def ctx():
    store = EvidenceStore()
    raws = {r["case_id"]: r for r in read_requests(DATASET_DIR / "sample_marketing_requests.csv")}
    req, _ = validate_input(raws["case_01"], store)
    ev = Tools(store).assemble_evidence(req, RequestSpec())
    pr = decide(ev, RequestSpec(), AgentDraft(skipped=True), store)
    pack, _, _ = build_pack("case_01", ev, pr, RequestSpec(), store)
    return store, ev, pack, json.dumps(pack, default=str)


def run(ctx, **kw):
    store, ev, pack, text = ctx
    return check(DraftAnswer(**kw), text, pack, ev, store)


RULE = "Switch if the cost per order falls and the uninstall rate stays at or below 10%."


def good_proposal(**kw):
    fields = dict(kind="element_test", control_ad_id="ad_13", varied_elements=["video opening"], change="open on the phone screen showing a finished order before anything else happens",
                  evidence_source_id="ad_13", evidence_reference="00:03–00:04", held_fixed=["audience", "placement", "offer", "copy"],
                  decision_rule=RULE)
    return Proposal(**(fields | kw))


@pytest.mark.parametrize("change,why", [
    ({"varied_elements": ["video opening", "image"]}, "exactly one element"),
    ({"varied_elements": ["headline"], "change": "change the headline to test audience response"}, "exact new words"),
    ({"varied_elements": ["body copy"], "change": "change the spoken voiceover line that opens the video"}, "audio or voiceover"),
    ({"change": "try a different opening"}, "brief"),
    ({"varied_elements": ["headline"], "change": 'use "A quicker checkout."', "evidence_reference": "A quicker checkout"},
     "exact new words"),
    ({"control_ad_id": "ad_999"}, "existing ads"),
    ({"held_fixed": []}, "held fixed"),
    ({"decision_rule": "Switch if the cost per order falls."}, "secondary metric"),
    ({"decision_rule": "Switch if the uninstall rate stays at or below 10%."}, "primary metric"),
    ({"evidence_reference": None}, "needs a cited"),
    ({"evidence_reference": "00:40–00:45"}, "not inside"),
    ({"evidence_source_id": "ad_12"}, "not the control ad"),
    ({"kind": "full_ad_comparison", "other_ad_id": "ad_13"}, "second, different"),
])
def test_proposal_structure_is_checked(ctx, change, why):
    out, problems = run(ctx, proposals=[good_proposal(**change)])
    assert not out.proposals and why in problems[0]


def test_code_builds_the_arms_and_never_credits_one_element_in_a_whole_ad_comparison(ctx):
    store, ev, *_ = ctx
    out, problems = run(ctx, proposals=[good_proposal(), good_proposal(kind="full_ad_comparison", other_ad_id="ad_12",
                                                                        varied_elements=["video opening"])])
    assert not problems, problems
    element, whole = to_agent_draft(out, ev).comparisons
    assert element.arms[0] == "ad_13 as it runs now" and element.varied == ["video opening"] and "00:03" in element.arms[1]
    assert whole.arms == ["ad_13 (whole ad)", "ad_12 (whole ad)"] and "no single element" in whole.varied[0]


def test_field_names_are_rejected_in_text(ctx):
    out, problems = run(ctx, rationale="The unallocated_usd stays because of the limit.")
    assert not out.rationale and "field name" in problems[0]
    assert run(ctx, rationale="ad_13 failed the limit in ab-test_01.")[1] == []


def test_figures_must_come_from_the_material(ctx):
    out, problems = run(ctx, rationale="The video was 50.5% cheaper.")
    assert not out.rationale and "figures not in the material" in problems[0]
    assert run(ctx, rationale="The budget is $180.")[0].rationale


def test_unknown_comparison_ad_and_timestamp_are_dropped(ctx):
    rec = dict(element="e", proposed_change="c")
    out, problems = run(ctx, analyses=[Analysis(comparison_id="ab-test_99", finding="x")],
                        creative_recommendations=[CreativeRecommendation(ad_variant_id="ad_999", **rec),
                                                  CreativeRecommendation(ad_variant_id="ad_13", reference="00:40–00:45", **rec),
                                                  CreativeRecommendation(ad_variant_id="ad_13", reference="00:03–00:04", **rec)])
    assert not out.analyses and [r.reference for r in out.creative_recommendations] == ["00:03–00:04"] and len(problems) == 3


def test_comparison_fields_come_from_the_record(ctx):
    store, ev, *_ = ctx
    out, _ = run(ctx, analyses=[Analysis(comparison_id="ab-test_01", finding="Text passed.")],
                 proposals=[good_proposal()])
    d = to_agent_draft(out, ev)
    assert d.comparisons[0].arms == ["arm_01", "arm_02"] and d.comparisons[1].status == "proposed"


def test_detector_only_reports_what_is_missing():
    q = "Explain the finished test and propose a single follow-up test."
    assert set(missed_asks(DraftAnswer(), q, True)) >= {"propose_test", "analyze_comparison"}
    filled = DraftAnswer(proposals=[good_proposal()],
                         analyses=[Analysis(comparison_id="ab-test_01", finding="x")])
    assert missed_asks(filled, q, True) == []


def test_rationale_cannot_fund_an_unfunded_ad():
    from draft import funding_claims
    ads = {"ad_13", "ad_16"}
    assert funding_claims("Among Seattle ads, ad_13 is chosen at 6.2 USD.", {"ad_16"}, ads)
    assert not funding_claims("Fund ad_16 with 81 USD. ad_13 is not funded because it failed.", {"ad_16"}, ads)


def test_funding_claim_is_checked_per_market_and_code_states_the_allocation(ctx):
    from draft import funding_claims
    import textrules
    from main import allocation_sentence
    funded = {("ad_13", "Seattle"), ("ad_12", "Boston")}
    every = funded | {("ad_13", "Boston")}
    assert funding_claims("ad_13 in Boston and ad_13 in Seattle were funded.", {"ad_13", "ad_12"}, {"ad_13", "ad_12"}, funded, every)
    store, ev, *_ = ctx
    pr = decide(ev, RequestSpec(), AgentDraft(skipped=True), store)
    text = textrules.rationale(allocation_sentence(ev, pr), "The uninstall limit mattered. " + "x" * 700, ev, pr,
                                RequestSpec(), store)
    assert text.startswith("Booked: ") and "ad_12 in Boston $55" in text and "uninstall limit mattered" in text and len(text) <= 600


def test_held_fixed_is_complete_by_construction():
    from draft import held_fixed
    assert held_fixed(good_proposal(held_fixed=["audience", "CTA"])) == ["audience", "CTA", "placement", "offer", "the rest of the copy"]
    whole = good_proposal(kind="full_ad_comparison", other_ad_id="ad_12", held_fixed=["visual style"])
    assert "visual style" not in held_fixed(whole) and "audience" in held_fixed(whole)


def test_an_element_test_is_also_a_recommendation_once(ctx):
    store, ev, *_ = ctx
    d = to_agent_draft(DraftAnswer(proposals=[good_proposal()]), ev)
    assert [(r.ad_variant_id, r.element, r.reference) for r in d.creative_recommendations] == [("ad_13", "video opening", "00:03–00:04")]
    own = CreativeRecommendation(ad_variant_id="ad_13", element="e", proposed_change="c")
    assert len(to_agent_draft(DraftAnswer(proposals=[good_proposal()], creative_recommendations=[own]), ev).creative_recommendations) == 1


def test_the_element_list_is_closed():
    with pytest.raises(ValueError):
        good_proposal(varied_elements=["vibe"])


def test_ad_and_place_must_match_the_funding_status():
    from draft import place_status_conflicts as conflicts
    options = [{"ad_id": a, "scope_id": s, "market": m, "placement": "facebook feed", "allocated_usd": usd}
               for a, s, m, usd in (("ad_28", "s1", "Dallas–Fort Worth", 96), ("ad_29", "s1", "Dallas–Fort Worth", 0),
                                    ("ad_28", "s2", "Houston", 0), ("ad_29", "s2", "Houston", 75))]
    wrong = ("Ad_28 and ad_29 in Dallas–Fort Worth and ad_29 in Houston were funded on cost per outcome and "
             "number transfer failure rate data.")
    assert conflicts(wrong, options)
    assert conflicts("In Houston, ad_28 gets the money.", options)
    assert conflicts("Ad_29 in Houston was not funded.", options)
    assert not conflicts("Ad_28 in Dallas-Fort Worth and ad_29 in Houston were funded on transfer failure rate data.", options)
    assert not conflicts("Ad_29 in Dallas–Fort Worth was not funded, while ad_29 in Houston was funded.", options)
    assert not conflicts("In Houston, ad_29 was funded ahead of ad_28.", options)
    assert not conflicts("Ad_28 and ad_29 were funded in Dallas–Fort Worth and Houston.", options)
    assert not conflicts("Ad_28 would be funded in Houston if its transfer rate fell.", options)
    assert not conflicts("Ad_28 had a lower cost per outcome than ad_29 in Houston.", options)
    assert not conflicts("The allocation is supported by the Houston comparison showing ad_28 failing the limit.", options)
