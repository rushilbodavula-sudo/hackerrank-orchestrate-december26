"""Quota handling, the request counter and batched extraction. No model calls."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import config  # noqa: E402
from agent import LimitParser  # noqa: E402
from llm_log import MAX_WAIT_S, LLMClient, QuotaStop, quota_kind, read_log  # noqa: E402


class Err(Exception):
    def __init__(self, code, msg):
        super().__init__(msg)
        self.code = code


PER_MINUTE = "quotaId: GenerateRequestsPerMinutePerProjectPerModel, retryDelay: '9999s'"
PER_DAY = "quotaId: GenerateRequestsPerDayPerProjectPerModel"


def make(tmp_path, monkeypatch, script, **kw):
    monkeypatch.setenv(config.API_KEY_ENV, "test-key")
    calls, waits = [], []

    def generate_content(model, contents, config):
        calls.append(contents)
        item = script.pop(0)
        if isinstance(item, Exception):
            raise item
        um = SimpleNamespace(prompt_token_count=10, candidates_token_count=5, thoughts_token_count=0,
                             cached_content_token_count=0)
        return SimpleNamespace(text=item, usage_metadata=um)

    client = LLMClient(run_id="t", log_file=tmp_path / "calls.jsonl", sleep=waits.append,
                       client=SimpleNamespace(models=SimpleNamespace(generate_content=generate_content)), **kw)
    return client, calls, waits


def ask(client):
    return client.generate_json(case_id="c", stage="parse", model=config.MODEL_PARSE, system="s", user="u",
                                json_schema=None)


def test_quota_kinds():
    assert quota_kind(Err(402, "prepayment credits are depleted")) == "billing"
    assert quota_kind(Err(429, PER_DAY)) == "daily"
    assert quota_kind(Err(429, "{'code': 'quota_exceeded'}")) == "daily"
    assert quota_kind(Err(429, PER_MINUTE)) is None
    assert quota_kind(Err(429, "You exceeded your current quota, please check your plan")) is None


def test_per_minute_retries_with_capped_wait(tmp_path, monkeypatch):
    client, calls, waits = make(tmp_path, monkeypatch, [Err(429, PER_MINUTE), "{}"])
    assert ask(client) == "{}" and len(calls) == 2 and waits == [MAX_WAIT_S]


@pytest.mark.parametrize("exc", [Err(429, PER_DAY), Err(402, "credits")])
def test_daily_and_billing_stop_without_retry(tmp_path, monkeypatch, exc):
    client, calls, waits = make(tmp_path, monkeypatch, [exc, "{}"])
    with pytest.raises(QuotaStop):
        ask(client)
    with pytest.raises(QuotaStop):
        ask(client)                                   # nothing more is sent once stopped
    assert len(calls) == 1 and not waits
    assert read_log(log_file=tmp_path / "calls.jsonl")[-1].quota in ("daily", "billing")


def test_max_requests_and_daily_counter(tmp_path, monkeypatch):
    client, calls, _ = make(tmp_path, monkeypatch, ["{}", "{}", "{}"], max_requests=2)
    ask(client), ask(client)
    with pytest.raises(QuotaStop):
        ask(client)
    assert len(calls) == 2
    assert [e.requests_today for e in read_log(log_file=tmp_path / "calls.jsonl")] == [1, 2]
    again, _, _ = make(tmp_path, monkeypatch, ["{}"])       # a new run continues the day's tally
    ask(again)
    assert read_log(log_file=tmp_path / "calls.jsonl")[-1].requests_today == 3


def test_batch_reasks_only_the_bad_item_and_caches_per_reason(tmp_path, monkeypatch):
    good = {"not_transferable": {"quote": "cannot be transferred"}}
    batch = json.dumps({"results": [{"id": 1, "terms": good},
                                    {"id": 2, "terms": {"no_capacity": {"quote": "cannot be transferred"}}}]})
    client, calls, _ = make(tmp_path, monkeypatch, [batch, "{}"])
    parser = LimitParser(client, cache_dir=tmp_path / "s2b")
    items = [("case_1", "Money cannot be transferred."), ("case_2", "Placement approval.")]
    stats = parser.parse_batch(items)
    assert stats["batch_requests"] == 1 and stats["reasked_singly"] == 1 and len(calls) == 2
    assert "Placement approval." in calls[1] and "cannot be transferred" not in calls[1]
    assert parser.parse_batch(items)["cached"] == 2 and len(calls) == 2
