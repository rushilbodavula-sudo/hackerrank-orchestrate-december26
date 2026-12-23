"""S2b: terms stated in ad_limits.reason (SPEC §13.2).

Code picks the governing row by date (D6); the model only extracts from that row's
text; code grounds every extracted value in a verbatim quote and applies it.
Extraction never raises a cap.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
from typing import Optional

from schemas import AdLimit, LimitTerms
from validate import is_grounded

_MONEY = re.compile(r"\$\s?(\d[\d,]*(?:\.\d+)?)")


@dataclass
class AppliedLimit:
    """What code takes from the governing row of one (scope, ad)."""
    limit_id: Optional[str]
    cap_usd: Optional[float]
    block_price: Optional[float] = None
    contribution: Optional[float] = None
    incentive_reflected: bool = False
    creative_requirements: list[str] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)
    problem: Optional[str] = None          # makes the candidate unfundable
    terms: Optional[LimitTerms] = None
    dropped: list[dict] = field(default_factory=list)


def _numbers(text: str) -> set[float]:
    return {float(m.replace(",", "")) for m in re.findall(r"\d[\d,]*(?:\.\d+)?", text or "")}


def _has(quote: str, pattern: str) -> bool:
    return bool(re.search(pattern, quote, re.I))


def ground_limit_terms(terms: LimitTerms, reason: str) -> tuple[LimitTerms, list[dict]]:
    """Keep a term only if its quote is in the text and carries every value and boolean it sets."""
    dropped: list[dict] = []
    data = terms.model_dump()

    def why_not(name: str, item) -> Optional[str]:
        if not is_grounded(item.quote, reason):
            return "quote not found in text"
        q = item.quote
        if name in ("ceiling", "contribution", "block") and item.usd not in _numbers(q):
            return "amount not inside quote"
        if name == "test_slot":
            if item.value is not None and item.value not in _numbers(q):
                return "number not inside quote"
            if item.date_text is not None and not is_grounded(item.date_text, q):
                return "date not inside quote"
        return None

    for name in ("ceiling", "no_capacity", "contribution", "block", "not_transferable"):
        item = getattr(terms, name)
        if item is not None:
            why = why_not(name, item)
            if why:
                data[name] = None
                dropped.append({"field": name, "quote": item.quote, "why": why})
    for name in ("test_slot", "creative_requirement", "unrecognised"):
        keep = []
        for item in getattr(terms, name):
            why = why_not(name, item)
            if why:
                dropped.append({"field": name, "quote": item.quote, "why": why})
            else:
                keep.append(item.model_dump())
        data[name] = keep

    # a sentence already carried by a recognised term is not "unrecognised"
    used = [data[k]["quote"] for k in ("ceiling", "no_capacity", "contribution", "block", "not_transferable")
            if data[k]] + [i["quote"] for k in ("test_slot", "creative_requirement") for i in data[k]]
    data["unrecognised"] = [u for u in data["unrecognised"]
                            if not any(is_grounded(u["quote"], other) for other in used)]

    block = data["block"]
    if block:  # each boolean needs support inside the quote
        if block["indivisible"] and not _has(block["quote"], r"indivisible|partial|full block"):
            block["indivisible"] = False
            dropped.append({"field": "block.indivisible", "quote": block["quote"], "why": "not stated in quote"})
        if block["full_booking"] and not _has(block["quote"], r"\bfull\b|complete"):
            block["full_booking"] = False
            dropped.append({"field": "block.full_booking", "quote": block["quote"], "why": "not stated in quote"})
    c = data["contribution"]
    if c and c["incentive_basis"] != "unstated":
        need = r"before[^.]*(incentive|credit)" if c["incentive_basis"] == "before_incentive" \
            else r"reflect|includ|after[^.]*(incentive|credit)"
        if not _has(c["quote"], need):
            c["incentive_basis"] = "unstated"
    return LimitTerms(**data), dropped


def uncovered_amounts(terms: LimitTerms, reason: str, count_unrecognised: bool = True) -> list[float]:
    """Dollar amounts in the text that no extracted term accounts for. With count_unrecognised=False,
    an amount that only reached `unrecognised` still counts as missing (used to trigger the re-ask)."""
    covered: set[float] = set()
    for item in (terms.ceiling, terms.contribution, terms.block):
        if item is not None:
            covered.add(item.usd)
    covered.update(t.value for t in terms.test_slot if t.value is not None)
    for u in terms.unrecognised if count_unrecognised else []:
        covered.update(float(m.replace(",", "")) for m in _MONEY.findall(u.quote))
    return sorted({float(m.replace(",", "")) for m in _MONEY.findall(reason)} - covered)


class LimitReader:
    """Extraction + grounding for one reason text, memoised per run."""

    def __init__(self, parser):
        self.parser = parser  # agent.LimitParser
        self._memo: dict[str, tuple[LimitTerms, list[dict]]] = {}

    def read(self, case_id: str, reason: str) -> tuple[LimitTerms, list[dict]]:
        if reason in self._memo:
            return self._memo[reason]
        raw = self.parser.parse(case_id, reason).spec
        terms, dropped = ground_limit_terms(raw, reason)
        if not terms.parse_failed:
            missing = uncovered_amounts(terms, reason, count_unrecognised=False)
            if missing:
                raw2 = self.parser.reask_amounts(case_id, reason, missing).spec
                if not raw2.parse_failed:
                    terms, dropped = ground_limit_terms(raw2, reason)
                if uncovered_amounts(terms, reason):  # still unaccounted: flag, never guess (DF4)
                    data = terms.model_dump()
                    data["unrecognised"].append({"quote": reason})
                    terms = LimitTerms(**data)
        if not terms.parse_failed:
            self._memo[reason] = (terms, dropped)
        return terms, dropped


def usable_rows(rows: list[AdLimit], as_of: date) -> list[AdLimit]:
    """Rows known and effective by as_of, newest first."""
    ok = [r for r in rows if r.effective_on <= as_of and r.reported_on <= as_of]
    return sorted(ok, key=lambda r: (r.effective_on, r.reported_on, r.limit_id), reverse=True)


def numeric_cap(row: AdLimit) -> Optional[float]:
    return 0.0 if row.remaining_capacity == 0 else row.max_spend_usd


def apply_limit(case_id: str, rows: list[AdLimit], as_of: date, reader: LimitReader) -> Optional[AppliedLimit]:
    """The governing row is the newest one known and effective at as_of. Dates alone decide force (D14)."""
    usable = usable_rows(rows, as_of)
    if not usable:
        return None
    row = usable[0]
    terms, dropped = reader.read(case_id, row.reason)
    out = AppliedLimit(row.limit_id, numeric_cap(row), terms=terms, dropped=dropped)
    if terms.parse_failed:
        out.problem = "limit_terms_unparsed"
        out.flags.append("limit_terms_unparsed")
        return out
    if terms.no_capacity is not None and (out.cap_usd is None or out.cap_usd > 0):
        out.cap_usd = 0.0
        out.flags.append("limit_amount_mismatch")
    stated = [t.usd for t in (terms.ceiling, terms.block) if t is not None]
    if stated and out.cap_usd not in (None, 0.0) and any(abs(s - out.cap_usd) > 0.005 for s in stated):
        out.cap_usd = min(out.cap_usd, *stated)
        out.flags.append("limit_amount_mismatch")
    if terms.block is not None and (terms.block.indivisible or terms.block.full_booking):
        out.block_price = terms.block.usd
    if terms.contribution is not None:
        out.contribution = terms.contribution.usd
        out.incentive_reflected = terms.contribution.incentive_basis == "already_reflected"
    out.creative_requirements = [c.quote for c in terms.creative_requirement]
    if terms.unrecognised:
        out.flags.append("unrecognised_limit_term")
    return out
