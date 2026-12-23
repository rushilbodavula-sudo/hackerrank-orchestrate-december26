"""S2 plumbing tests with a fake Gemini client (no network, no real key)."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import config  # noqa: E402
from agent import LimitParser, RequestParser, request_spec_json_schema  # noqa: E402
from llm_log import LLMClient, read_log  # noqa: E402
from validate import ground_spec  # noqa: E402

FAKE_KEY = "fake-key-for-tests-0123456789"
Q = ("Require at least 9 confirmed outcomes before funding an unproven option. The signed contribution terms "
     "published and effective on 2026-12-15 are $22 per qualifying unit for ad_09 and $25 for ad_11. Boston is closed for this buy.")


class FakeErr(Exception):
    def __init__(self, code, msg="boom"):
        super().__init__(f"{msg} key={FAKE_KEY}")
        self.code = code


class FakeModels:
    def __init__(self, script):
        self.script, self.calls = list(script), []

    def generate_content(self, model, contents, config):
        self.calls.append(contents)
        item = self.script.pop(0)
        if isinstance(item, Exception):
            raise item
        um = SimpleNamespace(prompt_token_count=1000, candidates_token_count=200, thoughts_token_count=50,
                             cached_content_token_count=0)
        return SimpleNamespace(text=item, usage_metadata=um)


def make(tmp_path, monkeypatch, script):
    monkeypatch.setenv(config.API_KEY_ENV, FAKE_KEY)
    fake = SimpleNamespace(models=FakeModels(script))
    client = LLMClient(run_id="t", log_file=tmp_path / "calls.jsonl", sleep=lambda s: None, client=fake)
    return RequestParser(client, cache_dir=tmp_path / "s2"), fake, tmp_path / "calls.jsonl"


GOOD = json.dumps({
    "minimums": [{"n": 9, "unit": "count", "metric": "confirmed outcomes", "applies_to": "unproven_only",
                  "quote": "Require at least 9 confirmed outcomes"}],
    "signed_terms": [
        {"ad_id": "ad_09", "usd_per_outcome": 22, "effective_on": "2026-12-15", "quote": "$22 per qualifying unit for ad_09"},
        {"ad_id": "ad_11", "usd_per_outcome": 25, "effective_on": "2026-12-15", "quote": "$25 for ad_11"},
        {"ad_id": "ad_12", "usd_per_outcome": 30, "quote": "$30 for ad_12"},          # hallucinated -> dropped
    ],
    "closed_regions": {"regions": ["Boston"], "closure": "whole_market", "quote": "Boston is closed for this buy"},
    "referenced_ids": ["ad_09", "ad_11", "ad_99"],                                    # ad_99 not in text -> dropped
    "wants": [{"kind": "net_value_calc", "quote": "signed contribution terms"}],
    "unhandled_constraints": [{"text": "only unproven options need the minimum", "kind": "restriction",
                               "quote": "before funding an unproven option"}],
})


def test_missing_key_fails_clearly(monkeypatch):
    monkeypatch.delenv(config.API_KEY_ENV, raising=False)
    with pytest.raises(config.MissingKeyError) as e:
        config.require_api_key()
    assert "No work was started" in str(e.value)


def test_retry_then_success_logs_and_scrubs(tmp_path, monkeypatch):
    parser, fake, log = make(tmp_path, monkeypatch, [FakeErr(429), FakeErr(503), GOOD])
    out = parser.parse("case_x", Q)
    assert not out.spec.parse_failed and out.attempts == 1
    entries = read_log(log_file=log)
    assert len(entries) == 1 and entries[0].retries == 2 and entries[0].ok
    assert entries[0].output_tokens == 250                     # thinking tokens counted as output
    assert entries[0].est_cost_usd == pytest.approx((1000 * 0.25 + 250 * 1.50) / 1e6)
    assert FAKE_KEY not in log.read_text(encoding="utf-8")


def test_non_retryable_error_fails_closed_and_scrubs(tmp_path, monkeypatch):
    parser, fake, log = make(tmp_path, monkeypatch, [FakeErr(403)])
    out = parser.parse("case_x", Q)
    assert out.spec.parse_failed
    text = log.read_text(encoding="utf-8")
    assert '"ok":false' in text and FAKE_KEY not in text


def test_reask_once_then_fail_closed(tmp_path, monkeypatch):
    parser, fake, _ = make(tmp_path, monkeypatch, ['{"wants": ["not_a_want"]}', '{"bogus_field": 1}'])
    out = parser.parse("case_x", Q)
    assert out.spec.parse_failed and out.attempts == 2 and out.errors
    assert "failed validation" in fake.models.calls[1]


def test_reask_recovers(tmp_path, monkeypatch):
    parser, fake, _ = make(tmp_path, monkeypatch, ['not json', GOOD])
    out = parser.parse("case_x", Q)
    assert not out.spec.parse_failed and out.attempts == 2


def test_cache_hit_skips_call(tmp_path, monkeypatch):
    parser, fake, _ = make(tmp_path, monkeypatch, [GOOD])
    parser.parse("case_x", Q)
    out = parser.parse("case_y", Q)
    assert out.cache_hit and len(fake.models.calls) == 1


def test_schema_400_falls_back_to_inline(tmp_path, monkeypatch):
    parser, fake, _ = make(tmp_path, monkeypatch, [FakeErr(400, "schema rejected"), GOOD])
    out = parser.parse("case_x", Q)
    assert not out.spec.parse_failed and out.schema_mode == "inline_schema"
    assert "JSON Schema" in fake.models.calls[1]


def test_grounding_drops_hallucinations(tmp_path, monkeypatch):
    parser, _, _ = make(tmp_path, monkeypatch, [GOOD])
    spec, dropped = ground_spec(parser.parse("case_x", Q).spec, Q)
    assert [t.ad_id for t in spec.signed_terms] == ["ad_09", "ad_11"]
    assert spec.referenced_ids == ["ad_09", "ad_11"]
    assert {d["field"] for d in dropped} == {"signed_terms", "referenced_ids", "minimums.applies_to"}
    assert spec.closed_regions.regions == ["Boston"] and spec.minimums[0].n == 9


def test_llm_schema_hides_pipeline_flags():
    props = request_spec_json_schema()["properties"]
    assert "parse_failed" not in props and "skipped" not in props and "unhandled_constraints" in props


def test_api_failure_is_not_cached(tmp_path, monkeypatch):
    parser, _, _ = make(tmp_path, monkeypatch, [FakeErr(403)])
    assert parser.parse("case_1", "q").spec.parse_failed
    assert not list((tmp_path / "s2").glob("*.json"))


def test_limit_stage_is_logged(tmp_path, monkeypatch):
    _, _, log = make(tmp_path, monkeypatch, [])
    fake = SimpleNamespace(models=FakeModels(["{}"]))
    client = LLMClient(run_id="t", log_file=log, sleep=lambda s: None, client=fake)
    out = LimitParser(client, cache_dir=tmp_path / "s2b").parse("case_x", "Placement approval.")
    assert not out.spec.parse_failed and read_log(log_file=log)[-1].stage == "parse_limit"
