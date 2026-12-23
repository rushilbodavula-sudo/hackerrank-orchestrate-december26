"""D10-D13: percent minimums, region exclusion, restated rules, logging and --fresh caching."""
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import config  # noqa: E402
from agent import RequestParser  # noqa: E402
from llm_log import LLMClient, read_log  # noqa: E402
from schemas import ClosedRegions, Minimum, RegionList, RequestSpec, UnhandledConstraint  # noqa: E402
from validate import ground_spec  # noqa: E402


def test_percentage_can_never_become_a_count():
    q = "The audited rate must be at least 85%. Require at least 9 confirmed outcomes."
    spec, _ = ground_spec(RequestSpec(minimums=[
        Minimum(n=85, unit="count", metric="audited rate", quote="The audited rate must be at least 85%."),
        Minimum(n=9, unit="count", metric="outcomes", quote="Require at least 9 confirmed outcomes.")]), q)
    assert [(m.n, m.unit) for m in spec.minimums] == [(85, "percent"), (9, "count")]


def test_region_restriction_needs_an_exclusion():
    q = "IKEA wants a New York City test. This week fund London only."
    spec, dropped = ground_spec(RequestSpec(restrict_to_regions=RegionList(
        regions=["New York City"], quote="IKEA wants a New York City test")), q)
    assert spec.restrict_to_regions is None and dropped
    spec, _ = ground_spec(RequestSpec(restrict_to_regions=RegionList(regions=["London"], quote="fund London only")), q)
    assert spec.restrict_to_regions is not None


def test_restated_rule_needs_a_real_cover():
    q = "Book at most one. Use the available room. Do it."
    def u(quote, field):
        return UnhandledConstraint(text="t", kind="restates_existing_rule", covering_field=field, quote=quote)
    spec, _ = ground_spec(RequestSpec(unhandled_constraints=[
        u("Use the available room.", "spend_caps"), u("Book at most one.", "block_exclusivity"), u("Do it.", None)]), q)
    assert [x.kind for x in spec.unhandled_constraints] == ["restates_existing_rule", "restriction", "restriction"]


def client(tmp_path, monkeypatch, run_id, replies):
    monkeypatch.setenv(config.API_KEY_ENV, "test-key")
    calls = []

    def generate_content(model, contents, config):
        calls.append(contents)
        return SimpleNamespace(text=replies.pop(0), usage_metadata=None)

    fake = SimpleNamespace(models=SimpleNamespace(generate_content=generate_content))
    return LLMClient(run_id=run_id, log_file=tmp_path / "calls.jsonl", client=fake), calls


def test_call_is_logged_even_if_the_record_is_invalid(tmp_path, monkeypatch):
    c, _ = client(tmp_path, monkeypatch, "r", ["{}"])
    assert c.generate_json(case_id="c", stage=None, model=config.MODEL_PARSE, system="s", user="u",
                           json_schema=None) == "{}"
    log = read_log("r", log_file=tmp_path / "calls.jsonl")
    assert len(log) == 1 and log[0].ok


def test_fresh_reuses_only_this_runs_calls(tmp_path, monkeypatch):
    old, old_calls = client(tmp_path, monkeypatch, "old", ["{}"])
    RequestParser(old, cache_dir=tmp_path / "s2").parse("c", "q")
    new, new_calls = client(tmp_path, monkeypatch, "final", ["{}"])
    parser = RequestParser(new, cache_dir=tmp_path / "s2", use_cache=False)
    parser.parse("c", "q")
    parser.parse("c", "q")
    assert len(old_calls) == 1 and len(new_calls) == 1


def test_dollar_amount_is_not_a_count_and_single_option_does_not_close_a_market():
    q = "Calculate the shortfall against the $25-per-arm minimum. The cheaper Leeds dealer has stopped booking."
    spec, dropped = ground_spec(RequestSpec(
        minimums=[Minimum(n=25, unit="count", metric="per arm", quote="$25-per-arm minimum")],
        closed_regions=ClosedRegions(regions=["Leeds"], closure="single_option",
                                     quote="The cheaper Leeds dealer has stopped booking.")), q)
    assert spec.minimums[0].unit == "usd" and not dropped      # recorded as money, never a count
    assert spec.closed_regions is None and spec.unhandled_constraints[0].kind == "restriction"


def test_money_floor_is_labelled_usd_and_never_applied_to_outcomes():
    q = "A useful comparison requires at least $24 of media per arm."
    spec, dropped = ground_spec(RequestSpec(minimums=[Minimum(n=24, unit="count", metric="media", quote=q)]), q)
    assert spec.minimums[0].unit == "usd" and not dropped


def test_relabel_uses_only_the_number_next_to_the_symbol():
    q = "Need 85% passing and 9 outcomes. Spend $24 per arm and get 9 outcomes."
    def m(n, quote):
        return Minimum(n=n, unit="count", metric="x", quote=quote)
    spec, _ = ground_spec(RequestSpec(minimums=[
        m(85, "Need 85% passing and 9 outcomes."), m(9, "Need 85% passing and 9 outcomes."),
        m(24, "Spend $24 per arm and get 9 outcomes."), m(9, "Spend $24 per arm and get 9 outcomes.")]), q)
    assert [(x.n, x.unit) for x in spec.minimums] == [(85, "percent"), (9, "count"), (24, "usd"), (9, "count")]


def test_max_cost_stops_the_run_and_counts_earlier_spend(tmp_path, monkeypatch):
    import pytest
    from llm_log import QuotaStop
    monkeypatch.setenv(config.API_KEY_ENV, "test-key")
    um = SimpleNamespace(prompt_token_count=1_000_000, candidates_token_count=0, thoughts_token_count=0,
                         cached_content_token_count=0)
    fake = SimpleNamespace(models=SimpleNamespace(generate_content=lambda **kw: SimpleNamespace(text="{}", usage_metadata=um)))
    def ask(c):
        return c.generate_json(case_id="c", stage="parse", model=config.MODEL_PARSE, system="s", user="u", json_schema=None)
    log = tmp_path / "calls.jsonl"
    first = LLMClient(run_id="r", log_file=log, client=fake, max_cost=0.2)
    ask(first)                                   # $0.25
    with pytest.raises(QuotaStop):
        ask(first)
    with pytest.raises(QuotaStop):
        ask(LLMClient(run_id="r", log_file=log, client=fake, max_cost=0.2))   # resumed run_id


def test_block_metrics_are_projected_values():
    from main import decision_metrics
    from tests.test_blocks import cand
    c = cand("ad_1", 50.0, 20)
    out = decision_metrics(SimpleNamespace(candidates=[c]), "max_confirmed_outcomes")[0]
    assert (out.primary.value, out.primary.status, out.qualifying_outcomes) == (10, "projected", 20)
