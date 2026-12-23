"""Code-written sentences, text cleanup, stated conditions, language by script and fixed booking options."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import booking  # noqa: E402
import textrules  # noqa: E402
from policy import decide  # noqa: E402
from schemas import AgentDraft, Block, BlockComponent, RequestSpec  # noqa: E402
from store import DATASET_DIR, EvidenceStore, read_requests  # noqa: E402
from tools import Tools  # noqa: E402
from validate import validate_input  # noqa: E402


@pytest.fixture(scope="module")
def ctx():
    store = EvidenceStore()
    raws = {r["case_id"]: r for r in read_requests(DATASET_DIR / "sample_marketing_requests.csv")}
    req, _ = validate_input(raws["case_01"], store)
    ev = Tools(store).assemble_evidence(req, RequestSpec())
    return store, ev, decide(ev, RequestSpec(), AgentDraft(skipped=True), store)


def test_doubled_ad_and_internal_scope_ids_are_rewritten(ctx):
    store = ctx[0]
    scope = next(iter(store.scopes))
    out = textrules.clean(f"Ad ad_13 won. Ad_12 ran under {scope}.", store)
    assert out.startswith("ad_13 won. ad_12 ran in the ") and "scope_" not in out


def test_placements_that_read_the_same_are_not_compared(ctx):
    store = ctx[0]
    seen = {}
    for s in store.scopes.values():
        key = (s.region, s.channel)
        if key in seen:
            a, b = seen[key], s.scope_id
            break
        seen[key] = s.scope_id
    assert textrules.clean(f"{a} beat {b}. The rest stays.", store) == "The rest stays."


def test_booking_and_approval_claims_about_unfunded_ads_are_left_out(ctx):
    store, ev, pr = ctx
    nothing = pr.__class__(candidates=pr.candidates, allocations=[], unallocated=120)
    for s in ("ad_13 is selected because it passes, whereas ad_12 fails.", "We can reserve $120 today.",
              "The comparison supports running ad_13."):
        assert not textrules._allowed(s, ev, nothing), s
    assert textrules._allowed("Neither ad was funded.", ev, nothing)


def test_the_change_condition_names_the_market(ctx):
    store, ev, pr = ctx
    assert " in " in textrules._would_change(ev, pr)


@pytest.mark.parametrize("requirement,script", [("Requires the offer in Telugu body copy.", "TELUGU"),
                                                 ("Only the English caption is signed off.", "LATIN"),
                                                 ("Show the English and Telugu copy.", None),
                                                 ("Show the Telugu store sign.", None)])
def test_language_requirements(requirement, script):
    assert textrules.required_script(requirement) == script


def test_a_conditional_test_needs_a_settled_zero(ctx):
    store, ev, _ = ctx
    req = ev.request.model_copy(update={"question": "Recommend a follow-up creative test for ad_13 only if the "
                                                    "current cohort has a settled count of zero."})
    assert textrules.condition(ev.model_copy(update={"request": req})) == ("ad_13", False)


def test_booking_options_respect_the_cap_in_every_market(ctx):
    _, ev, pr = ctx
    q = ("Video: spend $60 on ad_13 in Seattle for 12 orders from 20 installs with 3 expected uninstalls. Text: spend "
         "$60 on ad_12 in Boston for 8 orders from 20 installs with 1 expected uninstall. Bundle: $42 and $58. The "
         "bundle projects 1 uninstall from 12 Seattle installs and 1 from 18 Boston installs. There is also a 12% "
         "uninstall cap in every funded market.")
    part = lambda ad, region, usd, n: BlockComponent(quote="q", ad_id=ad, region=region, usd=usd, outcomes=n)
    spec = RequestSpec(blocks=[Block(quote="q", label="Video", components=[part("ad_13", "Seattle", 60, 12)]),
                               Block(quote="q", label="Text", components=[part("ad_12", "Boston", 60, 8)]),
                               Block(quote="q", label="Bundle", components=[part("ad_13", "Seattle", 42, 10),
                                                                            part("ad_12", "Boston", 58, 7)])])
    cands = [c.model_copy(update={"fundable": True, "pair_cap": 120}) for c in pr.candidates]
    req = ev.request.model_copy(update={"question": q, "budget_usd": 120})
    plan, why = booking.choose(req, spec, cands)
    assert sorted(plan.values()) == [42, 58] and "Bundle: 17" in why
    assert booking.choose(req.model_copy(update={"question": q.replace("every funded market", "total")}), spec, cands) is None
