"""Fixed booking options that the request prices and projects itself, under a per-market rate cap.

Applies only when the request states such a cap "in every funded market" and gives, for every
part of every option, the projected events and base it counts. Then code picks the set of
options with the most projected outcomes that fits the budget, the ad caps, the per-market
cap and the secondary limit on the combined counts.
"""
from __future__ import annotations

import re
from itertools import combinations
from typing import Optional

_MARKET_CAP = re.compile(r"(\d+(?:\.\d+)?)%[\w -]{0,40}?cap in every funded market", re.I)


def _counts(question: str, part) -> Optional[tuple[int, int]]:
    """(events, base) the request projects for one part of an option."""
    standalone = re.search(rf"\${part.usd:g} on {part.ad_id} in {re.escape(part.region)} for {part.outcomes} "
                           r"[\w ]+? from (\d+) \w+ with (\d+) expected", question, re.I)
    if standalone:
        return int(standalone[2]), int(standalone[1])
    for sentence in re.split(r"(?<=[.!?])\s+", question):
        if not re.search(r"\bbundle projects\b", sentence, re.I):
            continue
        base = re.search(rf"(\d+)(?: \w+)? from (\d+) {re.escape(part.region)}\b", sentence, re.I)
        if base:
            return int(base[1]), int(base[2])
    return None


def choose(req, spec, candidates) -> Optional[tuple[dict, str]]:
    """({(scope_id, ad_id): usd}, the sentence that says why), or None if the rule does not apply."""
    cap = _MARKET_CAP.search(req.question)
    if not cap or not spec.blocks:
        return None
    by_place = {(c.region or "", c.ad_id): c for c in candidates}
    options = []
    for block in spec.blocks:
        parts = []
        for part in block.components:
            counts = _counts(req.question, part) if part.ad_id and part.region and part.outcomes is not None else None
            if counts is None or not counts[1]:
                return None
            parts.append((part, counts, by_place.get((part.region, part.ad_id))))
        if not parts:
            return None
        options.append((block.label, parts))
    market_cap, limit = float(cap[1]), req.secondary_limit_pct
    best = None
    for size in range(1, len(options) + 1):
        for combo in combinations(options, size):
            parts = [p for _, ps in combo for p in ps]
            places = [(p.region, p.ad_id) for p, _, _ in parts]
            if len(places) != len(set(places)):
                continue  # the options overlap
            if any(c is None or not c.fundable or p.usd > c.pair_cap + 1e-9 for p, _, c in parts):
                continue
            if any(100 * events / base > market_cap + 1e-9 for _, (events, base), _ in parts):
                continue
            total = sum(p.usd for p, _, _ in parts)
            if total > req.budget_usd + 1e-9 or \
                    100 * sum(e for _, (e, _), _ in parts) / sum(b for _, (_, b), _ in parts) > limit + 1e-9:
                continue
            rank = (-sum(p.outcomes for p, _, _ in parts), total)
            if best is None or rank < best[0]:
                best = (rank, combo)
    if best is None:
        return {}, f"No booking option stays within the {market_cap:g}% cap in every funded market."
    plan = {(c.scope_id, c.ad_id): int(p.usd) for _, ps in best[1] for p, _, c in ps}
    labels = " and ".join(label for label, _ in best[1])
    return plan, (f"{labels}: {-best[0][0]} planned outcomes, the most of any option within the {market_cap:g}% cap "
                  f"in every funded market.")
