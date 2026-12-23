"""Single choke point for model calls: retries with backoff, usage logging, cost estimate.

Every call (success or failure) appends one ModelCallLog line to
code/logs/model_calls.jsonl, tagged with the run_id. The API key is never logged:
error text is scrubbed of the key before it is written.
"""
from __future__ import annotations

import json
import random
import re
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Optional

from pydantic import ValidationError

import config
from schemas import ModelCallLog

LOG_DIR = config.CODE_DIR / "logs"
LOG_FILE = LOG_DIR / "model_calls.jsonl"
_lock = threading.Lock()


def estimate_cost(model: str, input_tokens: int, output_tokens: int, cached_tokens: int = 0) -> float:
    p = config.price_for(model)
    fresh = max(0, input_tokens - cached_tokens)
    return round((fresh * p.input_per_m + cached_tokens * p.cached_input_per_m + output_tokens * p.output_per_m) / 1e6, 8)


MAX_WAIT_S = 300.0  # longest single wait between attempts


class QuotaStop(BaseException):
    """The run must stop: retrying cannot help. Derives from BaseException so that the
    parsers' fail-closed `except Exception` handlers cannot swallow it."""

    def __init__(self, kind: str, message: str):
        super().__init__(f"{kind}: {message}")
        self.kind, self.message = kind, message


def quota_kind(exc: Exception) -> Optional[str]:
    """'billing' (402, credits depleted) or 'daily' (429 daily quota); None for anything retryable.
    Per-minute limits (rate_limit_exceeded, ...PerMinute...) are not matched and keep the backoff."""
    code = getattr(exc, "code", None)
    if code == 402:
        return "billing"
    if code == 429 and re.search(r"PerDay|per[ _-]day|\bdaily\b|quota_exceeded", str(exc), re.I):
        return "daily"
    return None


def quota_day(ts: datetime) -> str:
    """Daily request quotas reset at midnight Pacific time."""
    try:
        from zoneinfo import ZoneInfo
        return ts.astimezone(ZoneInfo("America/Los_Angeles")).date().isoformat()
    except Exception:  # no tz database: Pacific standard time
        return ts.astimezone(timezone(timedelta(hours=-8))).date().isoformat()


def requests_on(day: str, log_file: Path) -> dict[str, int]:
    """HTTP requests per model on a Pacific day, from the usage log (each retry is a request)."""
    out: dict[str, int] = {}
    for e in read_log(log_file=log_file):
        if quota_day(e.ts) == day:
            out[e.model] = out.get(e.model, 0) + e.retries + 1
    return out


def _server_delay(exc: Exception) -> float:
    """Seconds the API asked us to wait (429 RetryInfo); 0 if not given."""
    m = re.search(r"retryDelay\W+(\d+(?:\.\d+)?)s", str(exc))
    return float(m.group(1)) + 1 if m else 0.0


def _retryable(exc: Exception) -> bool:
    code = getattr(exc, "code", None)
    if isinstance(code, int) and (code == 429 or 500 <= code <= 599):
        return True
    name = type(exc).__name__.lower()
    return any(t in name for t in ("timeout", "connecterror", "readerror", "remoteprotocol", "connectionerror"))


class LLMClient:
    """Thin wrapper around google-genai's generate_content for JSON-schema output."""

    def __init__(self, run_id: str, max_retries: int = config.MAX_RETRIES, log_file: Path = LOG_FILE,
                 sleep: Callable[[float], None] = time.sleep, client: Any = None,
                 max_requests: Optional[int] = None, max_cost: Optional[float] = None):
        self.run_id, self.max_retries, self.log_file, self._sleep = run_id, max_retries, log_file, sleep
        self.max_requests, self.requests_made = max_requests, 0
        self.max_cost = max_cost
        # spend already logged under this run_id counts, so a resumed run keeps the same ceiling
        self.cost_spent = sum(e.est_cost_usd for e in read_log(run_id, log_file))
        self.stopped: Optional[QuotaStop] = None
        self._day = quota_day(datetime.now(timezone.utc))
        self._day_counts = requests_on(self._day, log_file)
        self._key = config.require_api_key()
        if client is None:
            from google import genai
            from google.genai import types
            client = genai.Client(api_key=self._key,
                                  http_options=types.HttpOptions(timeout=int(config.REQUEST_TIMEOUT_S * 1000)))
        self.client = client
        self.log_file.parent.mkdir(parents=True, exist_ok=True)

    def _scrub(self, text: str) -> str:
        return text.replace(self._key, "***") if self._key else text

    def _log(self, **fields) -> None:
        """Write one line per call. A record that fails validation is still written, never dropped."""
        try:
            text = ModelCallLog(**fields).model_dump_json()
        except ValidationError:
            text = json.dumps({**fields, "invalid_record": True}, default=str)
        line = self._scrub(text) + "\n"
        with _lock, open(self.log_file, "a", encoding="utf-8") as f:
            f.write(line)

    def _reserve(self, model: str) -> int:
        """Count one HTTP request against the run budget and the model's daily tally."""
        with _lock:
            if self.stopped:
                raise self.stopped
            if self.max_requests is not None and self.requests_made >= self.max_requests:
                self.stopped = QuotaStop("max_requests", f"--max-requests {self.max_requests} reached")
                raise self.stopped
            if self.max_cost is not None and self.cost_spent >= self.max_cost:
                self.stopped = QuotaStop("max_cost", f"--max-cost ${self.max_cost:g} reached (${self.cost_spent:.4f})")
                raise self.stopped
            self.requests_made += 1
            today = quota_day(datetime.now(timezone.utc))
            if today != self._day:
                self._day, self._day_counts = today, {}
            self._day_counts[model] = self._day_counts.get(model, 0) + 1
            return self._day_counts[model]

    def generate_json(self, *, case_id: str, stage: str, model: str, system: str, user,
                      json_schema: Optional[dict], turn: int = 0, temperature: float = 0.0,
                      media_resolution: Optional[str] = None) -> str:
        """Return the model's JSON text. Raises the last exception after retries are exhausted."""
        from google.genai import types
        cfg = dict(system_instruction=system, temperature=temperature, response_mime_type="application/json")
        if media_resolution:
            cfg["media_resolution"] = getattr(types.MediaResolution, media_resolution)
        if json_schema is not None:
            cfg["response_json_schema"] = json_schema
        retries, t0, last_exc = 0, time.perf_counter(), None
        today_n = 0

        def failure(exc: Exception, kind: Optional[str], attempts_retried: int) -> None:
            self._log(
                ts=datetime.now(timezone.utc), run_id=self.run_id, case_id=case_id, stage=stage, turn=turn,
                provider=config.PROVIDER, model=model, input_tokens=0, output_tokens=0,
                latency_ms=int((time.perf_counter() - t0) * 1000), retries=attempts_retried, est_cost_usd=0.0,
                ok=False, requests_today=today_n, quota=kind,
                error=self._scrub(f"{type(exc).__name__}: {str(exc)[:2000]}"))

        while True:
            try:
                today_n = self._reserve(model)
            except QuotaStop:
                if last_exc is not None:  # attempts already made must still be logged
                    failure(last_exc, None, retries - 1)
                raise
            try:
                resp = self.client.models.generate_content(model=model, contents=user,
                                                           config=types.GenerateContentConfig(**cfg))
            except Exception as exc:  # noqa: BLE001 - classified below
                last_exc = exc
                kind = quota_kind(exc)
                if kind is None and _retryable(exc) and retries < self.max_retries:
                    delay = min(max((2 ** retries) * random.uniform(0.5, 1.5), _server_delay(exc)), MAX_WAIT_S)
                    retries += 1
                    self._sleep(delay)
                    continue
                failure(exc, kind, retries)
                if kind:
                    self.stopped = QuotaStop(kind, self._scrub(str(exc)[:400]))
                    raise self.stopped
                raise
            else:  # the request was made: log it outside the try, so nothing here can hide or repeat it
                um = getattr(resp, "usage_metadata", None)
                inp = (getattr(um, "prompt_token_count", 0) or 0) if um else 0
                out = ((um.candidates_token_count or 0) + (um.thoughts_token_count or 0)) if um else 0
                cached = (um.cached_content_token_count or 0) if um else 0
                try:
                    cost = estimate_cost(model, inp, out, cached)
                except KeyError:
                    cost = 0.0
                with _lock:
                    self.cost_spent += cost
                self._log(ts=datetime.now(timezone.utc), run_id=self.run_id, case_id=case_id, stage=stage, turn=turn,
                          provider=config.PROVIDER, model=model, input_tokens=inp, output_tokens=out,
                          cached_input_tokens=cached, latency_ms=int((time.perf_counter() - t0) * 1000),
                          retries=retries, est_cost_usd=cost, ok=True, requests_today=today_n)
                return resp.text or ""


def read_log(run_id: Optional[str] = None, log_file: Path = LOG_FILE) -> list[ModelCallLog]:
    if not log_file.exists():
        return []
    out = []
    for line in log_file.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                e = ModelCallLog.model_validate_json(line)
            except ValidationError:  # written despite failing validation: still counts
                e = ModelCallLog.model_construct(**{k: v for k, v in json.loads(line).items() if k != "invalid_record"})
                if isinstance(e.ts, str):
                    e.ts = datetime.fromisoformat(e.ts)
            if run_id is None or e.run_id == run_id:
                out.append(e)
    return out
