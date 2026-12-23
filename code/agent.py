"""Structured LLM parsing shared by the pipeline's model stages.

StructuredParser asks a model for JSON matching a Pydantic schema, validates the reply,
re-asks once on a validation failure, and caches results on disk. Its subclasses are
RequestParser (S2: question text -> RequestSpec) and LimitParser (spending-limit notes ->
LimitTerms); draft.py, judge.py and creative.py build their own stages on StructuredParser.
main.py drives the per-case flow; there is no free-running agent loop.

S2 contract:
- Input is the question text only, so the cache key is exactly
  sha256(question + prompt hash + model id) and identical questions share a parse.
- Output is validated against RequestSpec (Pydantic). On a validation failure the
  model is re-asked once with the errors; if it fails again, the result is
  RequestSpec(parse_failed=True) (fail closed: policy then applies CSV-column rules only).
- The deterministic quote-grounding check (validate.ground_spec) runs after parsing,
  in the caller, on cached and fresh results alike.
"""
from __future__ import annotations

import copy
import hashlib
import json
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from pydantic import ValidationError

import config
from llm_log import LLMClient
from schemas import LimitTerms, RequestSpec
from validate import is_grounded

PROMPT_DIR = config.CODE_DIR / "prompts"
S2_CACHE_DIR = config.CODE_DIR / ".cache" / "s2"
S2B_CACHE_DIR = config.CODE_DIR / ".cache" / "s2b"
_LLM_EXCLUDED = {"parse_failed", "skipped"}


def prompt_text(name: str) -> str:
    return (PROMPT_DIR / name).read_text(encoding="utf-8")


def prompt_hash(name: str) -> str:
    return hashlib.sha256(prompt_text(name).encode("utf-8")).hexdigest()[:16]


def request_spec_json_schema() -> dict:
    """RequestSpec schema as shown to the model (pipeline-only flags removed)."""
    return llm_json_schema(RequestSpec)


def llm_json_schema(model_cls) -> dict:
    schema = copy.deepcopy(model_cls.model_json_schema())
    for k in _LLM_EXCLUDED:
        schema.get("properties", {}).pop(k, None)
    if "required" in schema:
        schema["required"] = [r for r in schema["required"] if r not in _LLM_EXCLUDED]
    return schema


@dataclass
class ParseOutcome:
    spec: RequestSpec
    cache_hit: bool
    attempts: int
    errors: list[str] = field(default_factory=list)
    schema_mode: str = "response_json_schema"
    cache_key: str = ""


def _user_message(question: str) -> str:
    return f"<question>\n{question}\n</question>\n\nReturn the JSON object for this request."


def _validate(model_cls, text: str):
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        return None, [f"invalid JSON: {e}"]
    if isinstance(data, dict):
        for k in _LLM_EXCLUDED:
            data.pop(k, None)
    try:
        return model_cls.model_validate(data), []
    except ValidationError as e:
        return None, [f"{'.'.join(str(x) for x in err['loc'])}: {err['msg']}" for err in e.errors()][:20]


def _quotes_from(model, text: str) -> bool:
    """True if every quote anywhere in the extracted object is a verbatim part of `text`."""
    def walk(node):
        if isinstance(node, dict):
            if "quote" in node and not is_grounded(node["quote"], text):
                return False
            return all(walk(v) for v in node.values())
        if isinstance(node, list):
            return all(walk(v) for v in node)
        return True

    return walk(model.model_dump(mode="json"))


class StructuredParser:
    """Cached, schema-constrained extraction: one call, one re-ask on a validation failure, then fail closed.
    Cache key = sha256(input text + prompt hash + model id)."""
    PROMPT: str
    MODEL_CLS: type
    STAGE: str
    MEDIA_RESOLUTION: Optional[str] = None

    @staticmethod
    def _extend(user, text: str):
        """Append text to a plain or multimodal user message."""
        return user + [text] if isinstance(user, list) else f"{user}\n\n{text}"

    def __init__(self, client: LLMClient, model: str = config.MODEL_PARSE, cache_dir: Optional[Path] = None,
                 use_cache: bool = True):
        self.client, self.model, self.use_cache = client, model, use_cache
        self.cache_dir = cache_dir or self.default_cache_dir()
        self.system = prompt_text(self.PROMPT)
        self.phash = prompt_hash(self.PROMPT)
        self.schema = llm_json_schema(self.MODEL_CLS)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def default_cache_dir(self) -> Path:
        raise NotImplementedError

    def cache_key(self, text: str) -> str:
        return hashlib.sha256(f"{text}\x00{self.phash}\x00{self.model}".encode("utf-8")).hexdigest()[:32]

    def _cached(self, case_id: str, key_text: str, user: str) -> ParseOutcome:
        key = self.cache_key(key_text)
        path = self.cache_dir / f"{key}.json"
        if self._usable(path):
            blob = json.loads(path.read_text(encoding="utf-8"))
            return ParseOutcome(spec=self.MODEL_CLS.model_validate(blob["spec"]), cache_hit=True,
                                attempts=blob.get("attempts", 0), errors=blob.get("errors", []),
                                schema_mode=blob.get("schema_mode", ""), cache_key=key)
        outcome = self._call(case_id, user)
        outcome.cache_key = key
        blob = {"spec": outcome.spec.model_dump(mode="json"), "attempts": outcome.attempts,
                "errors": outcome.errors, "schema_mode": outcome.schema_mode, "model": self.model,
                "prompt_hash": self.phash, "first_case_id": case_id, "run_id": self.client.run_id}
        if outcome.spec.parse_failed and any(e.startswith("api:") for e in outcome.errors):
            return outcome  # transient API failure: never cache it, so a rerun retries
        tmp = path.with_suffix(f".{threading.get_ident()}.tmp")
        tmp.write_text(json.dumps(blob, ensure_ascii=False), encoding="utf-8")
        tmp.replace(path)
        return outcome

    def _usable(self, path: Path) -> bool:
        """With the cache off (--fresh), only answers obtained under this same run_id are reused."""
        if not path.exists():
            return False
        if self.use_cache:
            return True
        return json.loads(path.read_text(encoding="utf-8")).get("run_id") == self.client.run_id

    def _failed(self) -> object:
        return self.MODEL_CLS(parse_failed=True)

    def _call(self, case_id: str, user: str) -> ParseOutcome:
        schema: Optional[dict] = self.schema
        mode = "response_json_schema"
        errors: list[str] = []
        try:
            text = self._generate(case_id, user, schema, turn=0)
        except Exception as exc:  # schema rejected by the API -> one retry with the schema inline
            if getattr(exc, "code", None) == 400:
                schema, mode = None, "inline_schema"
                try:
                    text = self._generate(case_id, self._inline(user), None, turn=0)
                except Exception as exc2:  # noqa: BLE001
                    return ParseOutcome(self._failed(), False, 1, [f"api: {type(exc2).__name__}"], mode)
            else:
                return ParseOutcome(self._failed(), False, 1, [f"api: {type(exc).__name__}"], mode)
        spec, errs = _validate(self.MODEL_CLS, text)
        if spec is not None:
            return ParseOutcome(spec, False, 1, [], mode)
        errors += errs
        # one re-ask with the validation errors
        reask = self._extend(user if schema is not None else self._inline(user),
                             "Your previous output failed validation:\n" + "\n".join(f"- {e}" for e in errs)
                             + f"\n\nPrevious output:\n{text[:4000]}\n\nReturn a corrected JSON object only.")
        try:
            text2 = self._generate(case_id, reask, schema, turn=1)
        except Exception as exc:  # noqa: BLE001
            return ParseOutcome(self._failed(), False, 2, errors + [f"api: {type(exc).__name__}"], mode)
        spec, errs2 = _validate(self.MODEL_CLS, text2)
        if spec is not None:
            return ParseOutcome(spec, False, 2, errors, mode)
        return ParseOutcome(self._failed(), False, 2, errors + errs2, mode)

    def _inline(self, user: str) -> str:
        return self._extend(user, f"The JSON must match this JSON Schema:\n{json.dumps(self.schema)}")

    def _generate(self, case_id: str, user: str, schema: Optional[dict], turn: int) -> str:
        return self.client.generate_json(case_id=case_id, stage=self.STAGE, model=self.model, system=self.system,
                                         user=user, json_schema=schema, turn=turn,
                                         media_resolution=self.MEDIA_RESOLUTION)


class RequestParser(StructuredParser):
    PROMPT, MODEL_CLS, STAGE = "parse_request.md", RequestSpec, "parse"

    def default_cache_dir(self) -> Path:
        return S2_CACHE_DIR

    def parse(self, case_id: str, question: str) -> ParseOutcome:
        return self._cached(case_id, question, _user_message(question))

    def reask_terms(self, case_id: str, question: str, missing_ads: list[str]) -> ParseOutcome:
        """DF5: one targeted re-ask naming the ads that have no grounded per-unit value."""
        ads = ", ".join(missing_ads)
        user = (f"{_user_message(question)}\n\nA first reading returned no per-outcome value for: {ads}. "
                f"If the question states a value per qualifying outcome for any of these ads, add one signed_terms entry "
                f"per ad, with its effective date if one is written, whether or not that date has passed. "
                f"If the question states none, leave signed_terms empty.")
        return self._cached(case_id, f"{question}\x00terms:{ads}", user)


    def reask_method(self, case_id: str, question: str) -> ParseOutcome:
        """One targeted re-ask when a case has priced blocks but no projection method was extracted."""
        user = (f"{_user_message(question)}\n\nThe placements in this request have fixed-price bookings, and a first "
                f"reading returned no projection_method. If the question says how to project the outcomes of a booking, "
                f"fill projection_method with its quote. If it does not say, leave projection_method null.")
        return self._cached(case_id, f"{question}\x00method", user)


class LimitParser(StructuredParser):
    """S2b: extraction from one ad_limits.reason text. The model sees only that text."""
    PROMPT, MODEL_CLS, STAGE = "parse_limit.md", LimitTerms, "parse_limit"

    def __init__(self, client: LLMClient, model: str = config.MODEL_LIMITS, **kw):
        super().__init__(client, model=model, **kw)

    def default_cache_dir(self) -> Path:
        return S2B_CACHE_DIR

    def parse(self, case_id: str, reason: str) -> ParseOutcome:
        return self._cached(case_id, reason, f"<reason>\n{reason}\n</reason>\n\nReturn the JSON object for this text.")

    # ---------------------------------------------------------------- batched extraction
    BATCH_SIZE = 10

    def _cache_path(self, reason: str) -> Path:
        return self.cache_dir / f"{self.cache_key(reason)}.json"

    def batch_schema(self) -> dict:
        terms = copy.deepcopy(self.schema)
        defs = terms.pop("$defs", {})
        item = {"type": "object", "properties": {"id": {"type": "integer"}, "terms": terms},
                "required": ["id", "terms"], "additionalProperties": False}
        return {"type": "object", "properties": {"results": {"type": "array", "items": item}},
                "required": ["results"], "additionalProperties": False, "$defs": defs}

    def parse_batch(self, items: list[tuple[str, str]]) -> dict:
        """Extract up to BATCH_SIZE uncached reasons per request. Each result is validated on its own,
        only a bad one is re-asked (singly), and each is cached under its own reason."""
        todo = [(c, r) for c, r in items if not self._usable(self._cache_path(r))]
        stats = {"reasons": len(items), "cached": len(items) - len(todo), "batch_requests": 0, "reasked_singly": 0}
        for start in range(0, len(todo), self.BATCH_SIZE):
            chunk = todo[start:start + self.BATCH_SIZE]
            notes = "\n\n".join(f'<reason id="{i}">\n{r}\n</reason>' for i, (_, r) in enumerate(chunk, 1))
            user = (f"There are {len(chunk)} separate notes below. Treat each on its own: a result's quotes must be "
                    f"copied from that note only. Return {{\"results\": [{{\"id\": <note id>, \"terms\": {{...}}}}]}} "
                    f"with exactly one result per note.\n\n{notes}")
            stats["batch_requests"] += 1
            try:
                data = json.loads(self._generate(chunk[0][0], user, self.batch_schema(), turn=0))
                got = {x.get("id"): x.get("terms") for x in data["results"] if isinstance(x, dict)}
            except Exception:  # noqa: BLE001 - a failed or unreadable batch: each item is asked singly
                got = {}
            for i, (case_id, reason) in enumerate(chunk, 1):
                terms, errors = (None, ["missing from batch"]) if got.get(i) is None else \
                    _validate(LimitTerms, json.dumps(got[i]))
                if terms is not None and not _quotes_from(terms, reason):
                    terms, errors = None, ["a quote is not from this note"]
                if terms is None:
                    stats["reasked_singly"] += 1
                    self.parse(case_id, reason)
                    continue
                blob = {"spec": terms.model_dump(mode="json"), "attempts": 1, "errors": errors, "batched": True,
                        "schema_mode": "response_json_schema", "model": self.model, "prompt_hash": self.phash,
                        "first_case_id": case_id, "run_id": self.client.run_id}
                self._cache_path(reason).write_text(json.dumps(blob, ensure_ascii=False), encoding="utf-8")
        return stats

    def reask_amounts(self, case_id: str, reason: str, amounts: list[float]) -> ParseOutcome:
        listed = ", ".join(f"${a:g}" for a in amounts)
        user = (f"<reason>\n{reason}\n</reason>\n\nA first reading left these dollar amounts in no field: {listed}. "
                f"Return the full JSON object again, putting each amount in the field it belongs to with its quote, "
                f"or quoting its sentence under unrecognised.")
        return self._cached(case_id, f"{reason}\x00amounts:{listed}", user)
