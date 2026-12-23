"""Runtime configuration. The API key is read from the environment (code/.env is
loaded with python-dotenv, without overriding variables already set) and is
never printed, logged, or written anywhere.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

CODE_DIR = Path(__file__).resolve().parent
ENV_FILE = CODE_DIR / ".env"
load_dotenv(ENV_FILE, override=False)

PROVIDER = os.environ.get("LLM_PROVIDER", "gemini")
API_KEY_ENV = os.environ.get("LLM_API_KEY_ENV", "GEMINI_API_KEY")

# Model IDs from the Gemini Developer API models page (see config.example.env for source and date).
MODEL_PARSE = os.environ.get("MODEL_PARSE") or "gemini-3.1-flash-lite"   # S2: cheapest stable tier
MODEL_LIMITS = os.environ.get("MODEL_LIMITS") or "gemini-3.5-flash-lite"  # S2b (D14)
MODEL_PARSE_SECOND = os.environ.get("MODEL_PARSE_SECOND") or "gemini-3.5-flash-lite"  # D26
GATE_MODELS = ("gemini-3.5-flash-lite", "gemini-3.6-flash")   # D24: both must say meets
MODEL_DRAFT = os.environ.get("MODEL_DRAFT") or "gemini-3.5-flash-lite"
MODEL_DRAFT_ESCALATE = os.environ.get("MODEL_DRAFT_ESCALATE") or "gemini-3.6-flash"  # D28 cascade
MODEL_JUDGE = os.environ.get("MODEL_JUDGE") or "gemini-3.5-flash-lite"   # evaluator: differs from agent (D5)

MAX_RETRIES = int(os.environ.get("MAX_RETRIES") or 4)
REQUEST_TIMEOUT_S = float(os.environ.get("REQUEST_TIMEOUT_S") or 90)


@dataclass(frozen=True)
class Price:
    input_per_m: float
    output_per_m: float          # output price includes thinking tokens
    cached_input_per_m: float
    source: str


# Paid tier, Standard, USD per 1M tokens. Source: https://ai.google.dev/gemini-api/docs/pricing
# (redirects to https://aistudio.google.com/docs/pricing), read 2026-12-12.
_SRC = "ai.google.dev/gemini-api/docs/pricing, read 2026-12-12"
PRICES: dict[str, Price] = {
    "gemini-3.1-flash-lite": Price(0.25, 1.50, 0.025, _SRC),
    "gemini-3.5-flash-lite": Price(0.30, 2.50, 0.03, _SRC),
    # Introductory price through 2026-12-31; doubles to 1.50 / 7.50 / 0.15 on 2027-01-01.
    "gemini-3.6-flash": Price(0.75, 3.75, 0.075, _SRC + " (introductory until 2026-12-31)"),
}


def price_for(model: str) -> Price:
    """Env overrides PRICE_<MODEL>_{INPUT,OUTPUT,CACHED}_PER_M win over the built-in table."""
    key = model.upper().replace("-", "_").replace(".", "_")
    base = PRICES.get(model)
    vals = []
    for field, idx in (("INPUT", 0), ("OUTPUT", 1), ("CACHED", 2)):
        env = os.environ.get(f"PRICE_{key}_{field}_PER_M")
        if env:
            vals.append(float(env))
        elif base:
            vals.append((base.input_per_m, base.output_per_m, base.cached_input_per_m)[idx])
        else:
            raise KeyError(f"no price configured for model {model!r}")
    return Price(*vals, source=base.source if base else "env override")


class MissingKeyError(RuntimeError):
    pass


def require_api_key() -> str:
    """Return the key or raise with a clear message. The value itself is never shown."""
    val = os.environ.get(API_KEY_ENV, "").strip().strip('"').strip("'")
    if not val:
        raise MissingKeyError(
            f"{API_KEY_ENV} is not set. Put a line '{API_KEY_ENV}=<your key>' in {ENV_FILE} "
            f"(git-ignored) or export it in your shell, then rerun. No work was started.")
    return val
