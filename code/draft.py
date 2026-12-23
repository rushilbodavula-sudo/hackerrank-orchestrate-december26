"""S4b: the drafting call (SPEC §15.7-15.10, DF-S6 to DF-S10).

Code computes every figure and puts it in the material; the model writes text and
test designs. Code then checks IDs, timestamps, quoted copy, figures and length,
and drops what fails. Drafting never changes money.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import config
from agent import StructuredParser
from creative import media_path, video_seconds
from policy import block_primary
from schemas import (AgentDraft, AnalyzedComparison, CreativeRecommendation, DraftAnswer, EvidenceRef,
                     ProposedComparison)
from tools import Tools
from validate import _norm, ref_visible

CACHE_DIR = config.CODE_DIR / ".cache" / "draft"

# DF-S6 detectors (digest §4 question features). They only trigger a re-ask; they never decide.
DETECTORS = {
    "propose_test": r"\b(propose|design|sketch|draft|specify)\b[^.?]*\b(test|experiment|follow-up)\b|"
                    r"\bhow would you test\b|\bnext (useful )?test\b",
    "analyze_comparison": r"\b(completed|finished) (test|comparison|a/b)\b|\breport both (completed )?arms\b|"
                          r"\bwhat (the|did the)( \w+)? (comparison|test) (show|isolate|support)",
    "creative_recommendation": r"\b(propose|suggest|recommend)\b[^.?]*\bedit\b|\bkeep visible\b|\bnext edit\b",
    "peer_benchmark_ruling": r"\bpeer\b|\banother brand\b|\bbenchmark\b",
}
_PEER_WORDS = re.compile(DETECTORS["peer_benchmark_ruling"], re.I)


def _nums(text: str) -> set[float]:
    return {float(m.replace(",", "")) for m in re.findall(r"\d[\d,]*(?:\.\d+)?", text or "")}


def build_pack(case_id: str, ev, pr, spec, store) -> tuple[dict, list[str], list]:
    """(material for the model, ids of ads whose media is attached, completed comparisons)."""
    req = ev.request
    tools = Tools(store)
    funded = {(a.scope.scope_id, a.ad_variant_id): a.allocation_usd for a in pr.allocations}
    ads = sorted({c.ad_id for c in pr.candidates})
    peers = sorted(a.ad_id for a in store.ads.values()
                   if a.ad_source == "peer" and a.campaign_id == req.campaign_id) if _PEER_WORDS.search(req.question) else []
    options = []
    for c in sorted(pr.candidates, key=lambda c: (c.scope_id, c.ad_id)):
        m = c.metric
        o = {"ad_id": c.ad_id, "scope_id": c.scope_id, "market": c.region,
             "allocated_usd": funded.get((c.scope_id, c.ad_id), 0), "not_funded_because": c.block_reasons,
             "spend_usd": m.spend_usd, "qualifying_outcomes": m.qualifying_outcomes,
             "primary": m.primary.model_dump(mode="json"), "secondary": m.secondary.model_dump(mode="json"),
             "secondary_counts": [m.sec_numerator, m.sec_denominator], "meets_limit": m.meets_limit,
             "source_ids": m.outcome_report_ids + m.secondary_report_ids + m.delivery_ids
             + ([c.ad_limit_id] if c.ad_limit_id else [])}
        scope = store.scopes.get(c.scope_id)
        if scope is not None:
            o["placement"] = scope.channel.replace("_", " ")
        forecast = block_primary(c, req.objective)
        if c.projected_outcomes is not None:
            o["block"] = {"price_usd": c.block_price, "projected_outcomes": c.projected_outcomes}
        if forecast is not None:  # the figure that decided the money; the past one is labelled as past
            o["primary"] = dict(o["primary"], value=forecast[0], unit=forecast[1], status="projected")
            o["past_delivery_only_not_the_decision"] = {"value": m.primary.value, "outcomes": m.qualifying_outcomes}
        if m.sec_denominator and m.secondary.value is not None:
            more = tools.what_if_rate(m.sec_numerator, m.sec_denominator, 1, 0, req.secondary_operator,
                                      req.secondary_limit_pct)
            o["computed"] = {
                "points_inside_limit": tools.limit_cushion_pp(m.secondary.value, req.secondary_operator,
                                                              req.secondary_limit_pct),
                f"{req.secondary_metric}_if_one_more_numerator_event": more.new_pct,
                "still_meets_limit_if_one_more_numerator_event": more.new_meets,
                "largest_count_that_meets": tools.max_numerator_within_limit(m.sec_denominator, req.secondary_operator,
                                                                             req.secondary_limit_pct),
                "outcomes_per_100_usd": tools.per_100_spend(m.qualifying_outcomes or 0, m.spend_usd)}
        options.append(o)
    comparisons = []
    for cmp in ev.comparisons:
        d = cmp.model_dump(mode="json")
        d["arms"] = [dict(a, ad_copy={x: store.ads[x].ad_copy for x in a["ad_ids"]}) for a in d["arms"]]
        comparisons.append(d)
    pack = {
        "request": req.question,
        "settings": {"case_id": case_id, "budget_usd": req.budget_usd, "objective": req.objective,
                     "outcome_counted": req.success_event, "secondary_metric": req.secondary_metric,
                     "primary_metric_in_words": {
                         "cost_per_outcome": "cost per " + req.success_event.replace("_", " "),
                         "max_confirmed_outcomes": "number of confirmed " + req.success_event.replace("_", " ") + " outcomes",
                         "net_value": "net contribution"}[req.objective],
                     "secondary_limit_in_words": req.secondary_metric.replace("_", " "),
                     "secondary_must_be": f"{req.secondary_operator} {req.secondary_limit_pct:g}%",
                     "evidence_cutoff": str(req.as_of), "decision_deadline": str(req.decision_deadline)},
        "allocation": {"unallocated_usd": pr.unallocated, "options": options},
        "completed_comparisons": comparisons or "none exists for this request",
        "video_segments": {d: [s.model_dump(mode="json") for s in v] for d, v in ev.video_segments.items()},
        "client_ads": {a: {"copy": store.ads[a].ad_copy, "cta": store.ads[a].cta,
                           "media": [Path(m.path).name for m in store.ads[a].media]} for a in ads},
        "deliveries": {d: {"ad_id": store.deliveries[d].ad_id, "scope_id": store.deliveries[d].scope_id}
                       for o in options for d in o["source_ids"] if d in store.deliveries},
    }
    if peers:
        pack["peer_ads_not_the_clients"] = {
            a: {"brand": store.ads[a].brand, "copy": store.ads[a].ad_copy, "cta": store.ads[a].cta,
                "tracked_events": sorted({(o.event, o.measurement_definition or "") for d in store.deliveries.values()
                                          if d.ad_id == a for o in store.outcomes_by_delivery.get(d.delivery_id, [])
                                          if o.reported_on <= req.as_of})} for a in peers}
    if pr.feasibility is not None:
        pack["test_cost_and_timing"] = pr.feasibility.model_dump(mode="json")
    return pack, ads + peers, ev.comparisons


_FUNDING = re.compile(r"\b(allocat\w+|fund(s|ed)?|booked|books?(?= (ad_|the ad\b))|chosen|choose[sn]?|select(s|ed)?|receives?|gets|committed)\b", re.I)
_NEGATED = re.compile(r"\b(would|could|if|until|whether|not|no|neither|nor|without|nothing|none|zero|cannot|unfunded|fail\w*|reopen\w*|instead|pending|blocked|closed|held|hold)\b|\$0\b", re.I)


def funding_claims(rationale: str, funded_ads: set[str], all_ads: set[str],
                   funded_places: set[tuple] = frozenset(), places: set[tuple] = frozenset()) -> list[str]:
    """Sentences that say money goes to ads none of which was funded (SPEC §15.10). A sentence with a
    negation is left alone, so this catches plain contradictions only."""
    out = []
    for sentence in re.split(r"(?<=[.!?])\s+", rationale):
        named = {a.lower() for a in re.findall(r"\bad_\d+\b", sentence, re.I)} & all_ads
        if not _FUNDING.search(sentence) or _NEGATED.search(sentence):
            continue
        misplaced = [(a, m) for a, m in places - funded_places
                     if re.search(rf"\b{a} in (the )?{re.escape(m)}\b", sentence, re.I)]
        if (named and not named & funded_ads) or misplaced:
            out.append(sentence.strip())
    return out


_MONEY = re.compile(r"\$\s?(\d[\d,]*(?:\.\d+)?)|\b(\d[\d,]*(?:\.\d+)?)\s*(?:USD|dollars)\b", re.I)
_UNIT_AFTER = re.compile(r"^\s*(per\b|each\b|/|a\b|cost\b|cpa\b|net\b|of net|contribution\b|in net)", re.I)
_UNIT_BEFORE = re.compile(r"(cost[ _]per[ _]\w+( \w+){0,4}|net( contribution| value)?)\s*(of|at|is|was|:)?\s*$", re.I)
_LEFT = re.compile(r"unallocated|unspent|left over", re.I)
_ALL_SPENT = re.compile(r"\b(fully|entire(ly)?|all of (the|this)|whole of the)\b[^.]{0,40}\bbudget\b|\bbudget\b[^.]{0,30}\bfully\b",
                        re.I)
# praise said of the ad itself; "per eligible customer" or "an eligible audience" is not
_PRAISE = re.compile(r"\b(is|are|was|remains|stays|being)\b[^.;]{0,25}\b(ready|suitable|eligible|approved|cleared)\b|"
                     r"\b(ready|cleared|approved|suitable)\b (to|for) (go|roll|fund|launch|use)|\bgo(es)? live\b|\bqualifies\b|"
                     r"\bmeets? the (\w+ )?(placement|creative) (review|requirements?)\b", re.I)
_PLAIN_NO = re.compile(r"\b(not|no|neither|nor|without|nothing|cannot|held|hold|unconfirmed|unverified|until|would|if|whether)\b", re.I)


def _amounts(sentence: str) -> list[float]:
    """Money amounts that are sums, not per-unit prices or net-value figures."""
    out = []
    for m in _MONEY.finditer(sentence):
        if _UNIT_AFTER.match(sentence[m.end():]) or _UNIT_BEFORE.search(sentence[:m.start()]):
            continue
        out.append(float((m.group(1) or m.group(2)).replace(",", "")))
    return out


# clauses that can carry their own funding status; a comparison ("ahead of ad_12") starts a new one
_CLAUSE = re.compile(r";|, and |, so |\b(?:showing|while|but|whereas|although|though|because|since|than|ahead of|instead of|"
                     r"rather than|compared (?:with|to))\b", re.I)
# verbs that say where money went; the noun "allocation" often only describes the evidence for it
_STATUS = re.compile(r"\b(allocated|funded|funds?|unfunded|funding|booked|chosen|selected|receives?|gets|committed|go(es)? to|"
                     r"held|nothing)\b", re.I)
# only words that deny money: a metric name such as "failure rate" must not count
_DENIED = re.compile(r"\b(not|no(?!-)|neither|nor|never|nothing|none|zero|unfunded|without|held|cannot|excluded|rejected)\b"
                     r"|n't\b|\$0\b", re.I)
_NOT_A_STATUS = re.compile(r"\b(would|could|should|might|may|if|until|unless|whether|another|additional|further|more|"
                           r"extra|enough|second|again)\b", re.I)


def _place_names(options: list[dict]) -> dict[str, tuple[str, set]]:
    """name in the text -> (market or placement, the scopes it covers), from this case's scopes."""
    names: dict[str, tuple[str, set]] = {}
    for o in options:
        placement = (o.get("placement") or "").lower()
        for kind, name in (("market", o.get("market") or ""), ("placement", placement),
                           ("placement", placement.split(" ")[0] if placement.split(" ")[0] in
                            ("facebook", "instagram", "linkedin", "youtube") else ""),
                           ("placement", "reels" if "reels" in placement else ""),
                           ("placement", "stories" if "stories" in placement else "")):
            if name:
                names.setdefault(re.sub(r"[-–—]", "-", name.lower()), (kind, set()))[1].add(o["scope_id"])
    return names


def _group_wrong(ads: list, places: list, funded: set, expect_funded: bool) -> bool:
    if not ads or not places:
        return False
    hit = [[any((a, s) in funded for s in scopes) for _, scopes in places] for a in ads]
    if expect_funded and len(ads) > 1 and len(places) > 1:  # "A and B were funded in X and Y" pairs them up
        return not (all(any(row) for row in hit) and all(any(col) for col in zip(*hit)))
    return any(cell != expect_funded for row in hit for cell in row)


def place_status_conflicts(text: str, options: list[dict]) -> list[str]:
    """Sentences whose (ad, market or placement) pairs do not match what was or was not funded."""
    names = _place_names([o for o in options if o.get("scope_id")])
    if not names:
        return []
    funded = {(o["ad_id"], o["scope_id"]) for o in options if o["allocated_usd"]}
    pattern = re.compile(r"\b(ad_\d+)\b|\b(" + "|".join(re.escape(n) for n in sorted(names, key=len, reverse=True))
                         + r")\b", re.I)
    out = []
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        plain = re.sub(r"\bheld fixed\b", "", re.sub(r"[-–—]", "-", sentence), flags=re.I)
        for clause in _CLAUSE.split(plain):
            if not _STATUS.search(clause) or _NOT_A_STATUS.search(clause):
                continue
            expect_funded = not _DENIED.search(clause)
            groups, ads, places, lead, last_end = [], [], [], None, 0
            for m in pattern.finditer(clause):
                kind = "ad" if m[1] else "place"
                lead = lead or kind
                if kind == lead and (places if lead == "ad" else ads):
                    groups.append((ads, places))
                    ads, places = [], []
                if kind == "ad":
                    ads.append(m[1].lower())
                else:
                    name_kind, scopes = names[m[2].lower()]
                    gap = clause[last_end:m.start()]
                    # "Houston on Instagram Reels" is one place, not two
                    if places and places[-1][0] != name_kind and not re.search(r"\band\b|,|\bad_", gap) \
                            and places[-1][1] & scopes:
                        places[-1] = (name_kind, places[-1][1] & scopes)
                    else:
                        places.append((name_kind, scopes))
                last_end = m.end()
            groups.append((ads, places))
            if any(_group_wrong(ads_, places_, funded, expect_funded) for ads_, places_ in groups):
                out.append(sentence.strip())
                break
    return out


def allocation_conflicts(text: str, options: list[dict], unallocated: float, budget: float) -> list[str]:
    """D27: model text naming an ad or a dollar amount that conflicts with the allocation."""
    funded = [o for o in options if o["allocated_usd"]]
    ads = {o["ad_id"] for o in options}
    out = funding_claims(text, {o["ad_id"] for o in funded}, ads, {(o["ad_id"], o["market"]) for o in funded},
                         {(o["ad_id"], o["market"]) for o in options if o["market"]})
    total = sum(o["allocated_usd"] for o in funded)
    held = {o["ad_id"] for o in options if any(str(x).startswith("creative_") for x in o.get("not_funded_because", []))}
    held -= {o["ad_id"] for o in funded}
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        named = {a.lower() for a in re.findall(r"\bad_\d+\b", sentence, re.I)} & ads
        if unallocated > 0.01 and _ALL_SPENT.search(sentence) and not _PLAIN_NO.search(sentence):
            out.append(sentence.strip())
        elif named and named <= held and _PRAISE.search(sentence) and not _PLAIN_NO.search(sentence):
            out.append(sentence.strip())
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        left = re.search(r"(\d[\d,]*(?:\.\d+)?)\s*(?:USD|dollars)?\s*(?:stays |remains |is |left )?(?:unallocated|unspent|left over)",
                         sentence, re.I)
        if left and abs(float(left[1].replace(",", "")) - unallocated) > 0.01:
            out.append(sentence.strip())
            continue
        if not _FUNDING.search(sentence) or _NEGATED.search(sentence) or _LEFT.search(sentence):
            continue
        named = {a.lower() for a in re.findall(r"\bad_\d+\b", sentence, re.I)} & ads
        mine = [o for o in funded if not named or o["ad_id"] in named]
        allowed = {float(o["allocated_usd"]) for o in mine} | {float(total), float(unallocated), float(budget)}
        allowed.add(float(sum(o["allocated_usd"] for o in mine)))
        allowed |= {float(o["primary"]["value"]) for o in options  # a recorded metric is a price, not a booking
                    if (not named or o["ad_id"] in named) and (o.get("primary") or {}).get("value") is not None}
        if any(all(abs(x - y) > 0.01 for y in allowed) for x in _amounts(sentence)):
            out.append(sentence.strip())
    return out + [s for s in place_status_conflicts(text, options) if s not in out]


_IDENTIFIER = re.compile(r"\b[a-z]+(?:_[a-z]+)+\b")  # field names; record IDs end in digits and do not match
_GENERIC = {"rate", "share", "first", "eligible", "day", "the", "attributed", "of", "seven", "post"}


def names_primary(rule: str, req) -> bool:
    if req.objective == "cost_per_outcome":
        return bool(re.search(r"\bcost[- ]per\b|\bcpa\b", rule, re.I))
    if req.objective == "net_value":
        return bool(re.search(r"\bnet\b|\bcontribution\b", rule, re.I))
    words = [w for w in req.success_event.split("_") if w not in _GENERIC and len(w) > 3]
    return any(w[:5] in rule.lower() for w in words) or bool(re.search(r"\boutcomes?\b", rule, re.I))


def names_secondary(rule: str, req) -> bool:
    words = [w for w in req.secondary_metric.split("_") if w not in _GENERIC and len(w) > 3]
    limit = f"{req.secondary_limit_pct:g}"
    return any(w[:5] in rule.lower() for w in words) or bool(re.search(rf"(?<![\d.]){re.escape(limit)}\s*(%|percent)", rule))


_WORDING = {"headline", "body copy", "call-to-action label", "on-screen text"}
_QUOTED = re.compile(r"[\"“]([^\"”]{2,})[\"”]|(?<!\w)['‘]([^'’]{2,}?)['’](?!\w)")
_PURPOSE_ONLY = re.compile(r"\bto (test|see|gauge|measure|check) (the )?(audience )?(response|reaction|performance|engagement)\b",
                           re.I)
_SPOKEN = re.compile(r"\bvoice-?over\b|\bspoken\b|\bnarrat\w+|\baudio\b", re.I)
_NEEDS_MEDIA = {"image": "image", "video opening": "video", "video ending": "video", "audio or voiceover": "video"}


def change_problem(element: str, change: str, ad, reference: str = "") -> str | None:
    """The new version must be something a designer could make: the new words, or a brief."""
    if element in _NEEDS_MEDIA and not any(m.kind == _NEEDS_MEDIA[element] for m in ad.media):
        return f"the control ad has no {_NEEDS_MEDIA[element]}, so its {element} cannot be varied"
    if element in _WORDING and _SPOKEN.search(change):
        return "the change describes audio or voiceover, so that must be the varied element"
    quoted = [a or b for a, b in _QUOTED.findall(change)]
    if element in _WORDING:
        current = [_norm(x) for x in (ad.ad_copy, ad.cta, reference) if x]
        if not any(all(_norm(q).strip(" .") not in c for c in current) for q in quoted):
            return f"the change to the {element} must give the exact new words in double quotes"
    elif not quoted and (len(change.split()) < 8 or _PURPOSE_ONLY.search(change)):
        return f"the change to the {element} must be a brief a designer could execute: what is shown or heard instead"
    return None


def proposal_problem(p, pack: dict, req, store) -> str | None:
    """The structure a proposed test must have. None if it has it."""
    client = set(pack["client_ads"])
    if p.control_ad_id not in client:
        return "the control must be one of the client's existing ads"
    if not p.held_fixed:
        return "nothing is listed as held fixed"
    if not names_primary(p.decision_rule, req) or not names_secondary(p.decision_rule, req):
        return "the decision rule must name both the primary metric and the secondary metric"
    if p.kind == "full_ad_comparison":
        if p.other_ad_id not in client or p.other_ad_id == p.control_ad_id:
            return "a full-ad comparison needs a second, different client ad"
        return None
    if len(p.varied_elements) != 1 or not p.change.strip():
        return "exactly one element of the existing ad must change"
    ad = store.ads[p.control_ad_id]
    why = change_problem(p.varied_elements[0], p.change, ad, p.evidence_reference or "")
    if why:
        return why
    ref, source = (p.evidence_reference or "").strip(), p.evidence_source_id or ""
    if not ref:
        return "the element needs a cited timestamp, image detail or copy line"
    if source != p.control_ad_id:
        segment = store.segments.get(source)
        if not segment or store.deliveries[segment["delivery_id"]].ad_id != p.control_ad_id \
                or not ref_visible(store, source, req.as_of, req.case_id)[0]:
            return "the cited source is not the control ad or one of its video segments"
    stamp = re.search(r"(\d\d):(\d\d(?:\.\d+)?)\s*[–-]\s*(\d\d):(\d\d(?:\.\d+)?)", ref)
    if stamp:
        start, end = int(stamp[1]) * 60 + float(stamp[2]), int(stamp[3]) * 60 + float(stamp[4])
        lengths = [video_seconds(media_path(m.path)) for m in ad.media if m.kind == "video"]
        if not lengths or not 0 <= start < end <= max(lengths) + 0.5:
            return "the cited time is not inside the control ad's video"
    elif not ad.media and _norm(ref).strip("\"'") not in _norm(ad.ad_copy or ""):
        return "the ad has no media, so the citation must be an exact copy line"
    return None


def check(answer: DraftAnswer, pack_text: str, pack: dict, ev, store) -> tuple[DraftAnswer, list[str]]:
    """Drop every item that fails a deterministic check. Returns (what survives, problems)."""
    req, problems = ev.request, []
    known = _nums(pack_text)
    client = set(pack["client_ads"])
    cmp_ids = {c.comparison_id for c in ev.comparisons}

    def figures(where: str, text: str) -> bool:
        stray = sorted(_nums(text) - known)
        if stray:
            problems.append(f"{where}: figures not in the material {stray[:4]}")
        return not stray

    def plain(where: str, text: str) -> bool:
        found = _IDENTIFIER.findall(text)
        if found:
            problems.append(f"{where}: uses a field name ({found[0]}); write it in ordinary words")
        return not found

    def agrees(where: str, text: str) -> bool:
        wrong = allocation_conflicts(text, pack["allocation"]["options"], pack["allocation"]["unallocated_usd"],
                                     req.budget_usd)
        if wrong:
            problems.append(f"{where}: funding status or amount does not match the allocation for that ad and place: "
                            f"{wrong[0][:120]}")
        return not wrong

    creatives = []
    for i, r in enumerate(answer.creative_recommendations):
        where = f"creative_recommendations[{i}]"
        if r.ad_variant_id is not None and r.ad_variant_id not in client:
            problems.append(f"{where}: {r.ad_variant_id} is not a client ad of this request")
            continue
        if r.source_id and not ref_visible(store, r.source_id, req.as_of, req.case_id)[0]:
            problems.append(f"{where}: source_id {r.source_id} is unknown or after the cutoff")
            continue
        stamp = re.fullmatch(r"\s*(\d\d):(\d\d(?:\.\d+)?)\s*[–-]\s*(\d\d):(\d\d(?:\.\d+)?)\s*", r.reference or "")
        if stamp:
            start = int(stamp[1]) * 60 + float(stamp[2])
            end = int(stamp[3]) * 60 + float(stamp[4])
            videos = [video_seconds(media_path(m.path)) for m in store.ads[r.ad_variant_id].media
                      if m.kind == "video"] if r.ad_variant_id else []
            if not videos or not 0 <= start < end <= max(videos) + 0.5:
                problems.append(f"{where}: timestamp {r.reference} is not inside this ad's video")
                continue
        texts = f"{r.element} {r.proposed_change} {r.reason or ''}"
        if not figures(where, texts) or not agrees(where, texts) or not plain(where, texts):
            continue
        creatives.append(r)
    analyses = []
    for i, a in enumerate(answer.analyses if cmp_ids else []):  # with no comparison there is nothing to analyse
        if a.comparison_id not in cmp_ids:
            problems.append(f"analyses[{i}]: {a.comparison_id} is not a completed comparison of this request")
        elif figures(f"analyses[{i}]", a.finding) and agrees(f"analyses[{i}]", a.finding) \
                and plain(f"analyses[{i}]", a.finding):
            analyses.append(a)
    proposals = []
    for i, p in enumerate(answer.proposals):
        where = f"proposals[{i}]"
        why = proposal_problem(p, pack, req, store)
        words = " ".join(p.varied_elements + p.held_fixed + [p.change, p.decision_rule])
        if why:
            problems.append(f"{where}: {why}")
        elif figures(where, words) and agrees(where, p.decision_rule) and plain(where, words):
            proposals.append(p)
    rationale = " ".join(answer.rationale.split())
    if len(rationale) > 600:
        problems.append("rationale: over 600 characters")
        rationale = ""
    elif not figures("rationale", rationale) or not agrees("rationale", rationale) \
            or not plain("rationale", rationale):
        rationale = ""
    evidence = [e for e in answer.evidence if ref_visible(store, e.source_id, req.as_of, req.case_id)[0]]
    if len(evidence) < len(answer.evidence):
        problems.append("evidence: some source_id is unknown or after the cutoff")
    clean = answer.model_copy(update={"creative_recommendations": creatives, "analyses": analyses,
                                      "proposals": proposals, "rationale": rationale, "evidence": evidence})
    return clean, problems


def missed_asks(answer: DraftAnswer, question: str, has_comparison: bool) -> list[str]:
    """DF-S6 safety net: a pattern in the question with no matching output."""
    have = {"propose_test": bool(answer.proposals), "creative_recommendation": bool(answer.creative_recommendations),
            "peer_benchmark_ruling": any(a.kind == "peer_benchmark_ruling" for a in answer.asks),
            "analyze_comparison": bool(answer.analyses) or (not has_comparison and bool(
                re.search(r"\bno (completed )?(test|comparison)\b|\bthere is no(ne)?\b", answer.rationale, re.I)))}
    return [k for k, pattern in DETECTORS.items() if re.search(pattern, question, re.I) and not have[k]]


class Drafter(StructuredParser):
    PROMPT, MODEL_CLS, STAGE = "draft.md", DraftAnswer, "draft"
    MEDIA_RESOLUTION = "MEDIA_RESOLUTION_HIGH"
    escalate: "Drafter | None" = None  # D28: the stronger model, only for cases that still fail

    def default_cache_dir(self) -> Path:
        return CACHE_DIR

    def draft(self, case_id: str, ev, pr, spec, store) -> tuple[AgentDraft, dict]:
        from google.genai import types
        pack, ad_ids, comparisons = build_pack(case_id, ev, pr, spec, store)
        pack_text = json.dumps(pack, ensure_ascii=False, default=str)
        user: list = [f"<material>\n{pack_text}\n</material>"]
        digest = hashlib.sha256(pack_text.encode("utf-8"))
        for ad_id in ad_ids:
            for m in store.ads[ad_id].media:
                data = media_path(m.path).read_bytes()
                digest.update(data)
                user += [f"Media of {ad_id}: {Path(m.path).name}",
                         types.Part.from_bytes(data=data, mime_type="video/mp4" if m.kind == "video" else "image/jpeg")]
        first = self._cached(case_id, digest.hexdigest(), user)
        answer, problems = check(first.spec, pack_text, pack, ev, store)
        missed = [] if first.spec.parse_failed else missed_asks(answer, ev.request.question, bool(comparisons))
        record = {"problems_first": problems, "missed_first": missed, "reasked": False, "cache_hit": first.cache_hit}
        if (problems or missed) and not first.spec.parse_failed:
            note = "Your previous answer had these problems:\n" + "\n".join(f"- {p}" for p in problems)
            if missed:
                note += ("\n- The request appears to ask for these, with no matching output: " + ", ".join(missed)
                         + ". Add them if the request does ask for them.")
            note += f"\nPrevious answer:\n{first.spec.model_dump_json()[:6000]}\nReturn the full corrected JSON object."
            second = self._cached(case_id, digest.hexdigest() + "\x00reask:" + note[:200], user + [note])
            if not second.spec.parse_failed:
                answer, problems = check(second.spec, pack_text, pack, ev, store)
                missed = missed_asks(answer, ev.request.question, bool(comparisons))
                record["reasked"] = True
        failed = first.spec.parse_failed and not record["reasked"]
        record.update(escalated=False, final_model=self.model, problems_before_escalation=list(problems))
        if (problems or failed) and self.escalate is not None:
            note = "Another attempt had these problems; avoid them:\n" + "\n".join(f"- {p}" for p in problems)
            third = self.escalate._cached(case_id, digest.hexdigest() + "\x00escalate:" + note[:200], user + [note])
            record["escalated"] = True
            if not third.spec.parse_failed:
                answer, problems = check(third.spec, pack_text, pack, ev, store)
                missed = missed_asks(answer, ev.request.question, bool(comparisons))
                record["final_model"], failed = self.escalate.model, False
        record.update(problems=problems, missed=missed, parse_failed=failed,
                      asks=[a.model_dump() for a in answer.asks])
        return to_agent_draft(answer.model_copy(update={"parse_failed": failed}), ev), record


_ALWAYS_HELD = (("audience", "audience"), ("placement", "placement"), ("offer", "offer"), ("copy", "the rest of the copy"))


def held_fixed(p) -> list[str]:
    """What a proposed test keeps the same. A single-element test holds these by definition; a whole-ad
    comparison cannot hold anything about the ads themselves."""
    if p.kind == "full_ad_comparison":
        return ["audience", "placement", "offer", "delivery dates", "spend per ad"]
    listed = [h.strip() for h in p.held_fixed if h.strip()]
    return listed + [label for key, label in _ALWAYS_HELD
                     if key not in p.varied_elements and not any(key in h.lower() for h in listed)]


def to_agent_draft(answer: DraftAnswer, ev) -> AgentDraft:
    """Code fills every comparison field that comes from records."""
    by_id = {c.comparison_id: c for c in ev.comparisons}
    comps = []
    for a in answer.analyses:
        c = by_id[a.comparison_id]
        comps.append(AnalyzedComparison(status="analyzed", comparison_id=a.comparison_id,
                                        arms=[arm.arm_id for arm in c.arms], varied=c.changed_element,
                                        held_fixed=c.held_fixed, finding=a.finding))
    evidence = list(answer.evidence)
    for p in answer.proposals:
        if p.kind == "full_ad_comparison":
            arms = [f"{p.control_ad_id} (whole ad)", f"{p.other_ad_id} (whole ad)"]
            varied = ["the whole ad: the two ads differ in several ways, so no single element gets the credit"]
        else:
            element = p.varied_elements[0]
            arms = [f"{p.control_ad_id} as it runs now",
                    f"{p.control_ad_id}, new {element} version. {p.change} (based on {p.evidence_reference})"]
            varied = [element]
            evidence.append(EvidenceRef(source_id=p.evidence_source_id,
                                        detail=f"Basis for testing the {element}: {p.evidence_reference}"[:300]))
        comps.append(ProposedComparison(status="proposed", arms=arms, varied=varied, held_fixed=held_fixed(p),
                                        decision_rule=p.decision_rule))
    # an element test is also a recommendation about that element; add it if the model did not
    recs = list(answer.creative_recommendations)
    for p in answer.proposals:
        if p.kind == "element_test" and not any(r.ad_variant_id == p.control_ad_id for r in recs):
            recs.append(CreativeRecommendation(
                ad_variant_id=p.control_ad_id, element=p.varied_elements[0], proposed_change=f"Test this change: {p.change}",
                reference=p.evidence_reference, reason="Basis for the proposed test.", source_id=p.evidence_source_id))
    return AgentDraft(creative_recommendations=recs, comparisons=comps,
                      evidence_refs=evidence, rationale=answer.rationale, failed=answer.parse_failed)
