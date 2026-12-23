"""The advisory model judge (D5, SPEC §9). It never changes a deterministic verdict."""
from __future__ import annotations

import json
import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import config
from agent import StructuredParser
from llm_log import LLMClient
from schemas import JudgeAnswer

SEED, SHARE = 20261213, 0.10


def selection(results: list[dict], traces: Path) -> list[str]:
    """Every flagged case plus a fixed-seed 10% of the rest (D5)."""
    flagged, rest = [], []
    for r in results:
        path = traces / f"{r['case_id']}.jsonl"
        flags = []
        if path.exists():
            last = path.read_text(encoding="utf-8").strip().splitlines()[-1]
            flags = json.loads(last).get("flags", [])
        (flagged if flags or r["verdict"] != "PASS" else rest).append(r["case_id"])
    sample = random.Random(SEED).sample(sorted(rest), round(len(rest) * SHARE)) if rest else []
    return sorted(set(flagged) | set(sample))


def judge_model(traces: Path, case_id: str) -> str:
    """A different tier from whatever drafted the case (D5)."""
    path = traces / f"{case_id}.jsonl"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            step = json.loads(line)
            if step["step"] == "S4_draft":
                return "gemini-3.6-flash" if "lite" in step.get("final_model", step["model"]) else config.MODEL_JUDGE
    return config.MODEL_JUDGE


class Judge(StructuredParser):
    PROMPT, MODEL_CLS, STAGE = "judge.md", JudgeAnswer, "judge"

    def default_cache_dir(self) -> Path:
        return config.CODE_DIR / ".cache" / "judge"

    def review(self, case_id: str, request: dict, row: dict) -> dict:
        material = {"request": request["question"], "budget_usd": request["budget_usd"],
                    "objective": request["objective"],
                    "answer": {k: (json.loads(v) if k.endswith("_json") else v) for k, v in row.items()}}
        text = json.dumps(material, ensure_ascii=False)
        out = self._cached(case_id, text, f"<answer_under_review>\n{text}\n</answer_under_review>").spec
        return {"model": self.model, "claims_supported": out.claims_supported, "asks_answered": out.asks_answered,
                "issues": out.issues, "parse_failed": out.parse_failed}


def run(results: list[dict], rows: dict, requests: dict, traces: Path, *, run_id: str, max_cost: float,
        concurrency: int = 4, client: LLMClient | None = None, cache_dir: Path | None = None) -> dict:
    client = client or LLMClient(run_id=run_id, max_cost=max_cost)
    judges: dict[str, Judge] = {}

    def one(case_id: str):
        model = judge_model(traces, case_id)
        judge = judges.setdefault(model, Judge(client, model=model, cache_dir=cache_dir))
        return case_id, judge.review(case_id, requests[case_id], rows[case_id])

    with ThreadPoolExecutor(max_workers=max(1, concurrency)) as ex:
        out = dict(ex.map(one, [c for c in selection(results, traces) if c in rows]))
    # an unreadable judge answer is not a finding
    return {c: j for c, j in out.items() if not j["parse_failed"]}
