"""Code-written sentences and general checks on model text, applied as the row is built.

Money, costs, conditions and block reasons are stated by code. A model sentence that
covers the same ground, or that contradicts the allocation, is left out. Nothing here
calls a model or changes an allocation.
"""
from __future__ import annotations

import hashlib
import re
import unicodedata

from creative import media_path

_SPLIT = re.compile(r"(?<=[.!?])\s+")
_AD = re.compile(r"\bad_\d+\b", re.I)
_NEG = re.compile(r"\b(not|no|neither|nor|without|nothing|cannot|unconfirmed|unverified|held|hold|until|would|if|whether|"
                  r"fails?|failed)\b|n't\b", re.I)
_BOOKING = re.compile(r"\b(can|could|we) (be )?(reserved?|booked?|funded|fund|go live)\b|\b(is|was|are|were) "
                      r"(selected|chosen|reserved|booked|decided|funded|allocated)\b|\bnext spend\b|\bbacked by\b|"
                      r"\breserve \$|\ballocation (was )?decided\b|\bwon\b|\bdecides? (this|the) (allocation|direction)\b|"
                      r"\bearns? the\b|\bsupports? (running|booking|funding|rolling)\b", re.I)
_APPROVAL = re.compile(r"\b(meets?|satisf\w+|match(es)?|fulfil\w*|compliant|rollout-ready|approved|cleared|winning|ready|"
                       r"verified)\b", re.I)
_CREATIVE = ("creative_unverified", "creative_not_met", "creative_unconfirmed")
_REASONS = {"creative_not_met": "creative requirement not met", "creative_unconfirmed": "creative requirement not confirmed",
            "creative_unverified": "creative requirement not confirmed", "secondary_fails": "over the {metric} limit",
            "outcome_pending": "outcome result pending", "secondary_pending": "{metric} result pending",
            "zero_outcomes": "no qualifying outcomes", "cap_zero": "placement cap is zero",
            "closed_by_question": "closed by the request", "non_positive_net_value": "no positive net value",
            "non_positive_net": "no positive net value", "block_does_not_fit": "booking does not fit",
            "zero_projected_outcomes": "projects no outcomes", "below_min_outcomes": "below the minimum outcome count",
            "parser_conflict": "request reading unresolved", "parse_unavailable": "request could not be read",
            "no_outcome_report": "no outcome report", "no_secondary_report": "no {metric} report",
            "secondary_unavailable": "{metric} unavailable", "no_unit_value": "no signed unit value",
            "over_market_rate_cap": "over the stated per-market rate cap"}
_NOT_A_REASON = {"block_not_selected", "not_selected_single_block"}
_SETTLED_ZERO = re.compile(r"\b(?:recommend|propose|run)\b[^.]{0,60}?\btest\b[^.]{0,20}?\b(ad_\d+)\b only if[^.]{0,60}?"
                           r"settled count of zero", re.I)
_LABELS = ("body copy", "call-to-action label", "image", "video", "media format", "video playback window",
           "advertised edition and destination")


def _money(x: float) -> str:
    return f"${x:,.0f}" if float(x).is_integer() else f"${x:,.2f}"


def _words(metric: str) -> str:
    return metric.replace("_", " ")


def _norm(s: str | None) -> str:
    return " ".join((s or "").split()).lower()


def clean(text: str, store) -> str:
    """Wording the text writers get wrong: a doubled 'Ad ad_1', capitalised ids, internal scope ids."""
    text = re.sub(r"\b[Aa]d (?=[Aa]d_\d)", "", text)
    text = re.sub(r"\bAd_(?=\d)", "ad_", text)

    def name(number: str) -> str | None:
        scope = store.scopes.get(f"scope_{number}")
        return f"{scope.region or scope.country} {scope.channel.replace('_', ' ')} placement" if scope else None

    out = []
    for sentence in _SPLIT.split(text):
        names = {n: name(n) for n in re.findall(r"\bscope_(\d+)\b", sentence, re.I)}
        if len(set(names.values())) < len(names):
            continue  # it compares placements that read the same without their internal ids

        def place(m: re.Match) -> str:
            if names[m[2]] is None:
                return m[0]
            scope = store.scopes[f"scope_{m[2]}"]
            if m[1] and (scope.region or scope.country) in sentence[: m.start()]:
                return ""  # "in United States under scope_1": the place is already said
            return f"in the {names[m[2]]}" if m[1] else f"the {names[m[2]]}"

        out.append(re.sub(r"\s*(?:\b(under|in|within) )?\bscope_(\d+)\b",
                          lambda m: (" " + place(m)) if place(m) else "", sentence, flags=re.I).strip())
    return " ".join(out)


# ------------------------------------------------------------------ stated conditions
def condition(ev) -> tuple[str, bool] | None:
    """(ad, whether the follow-up test applies) for a request that allows it only on a settled count of zero."""
    m = _SETTLED_ZERO.search(ev.request.question)
    if not m:
        return None
    ad = m[1].lower()
    rows = [c.metric for c in ev.candidates if c.ad_id == ad]
    met = bool(rows) and all(r.primary.status != "pending" and r.qualifying_outcomes == 0 for r in rows)
    return ad, met


# ------------------------------------------------------------------ language requirements
_LANGUAGES = {"english": "LATIN", "telugu": "TELUGU", "hindi": "DEVANAGARI", "marathi": "DEVANAGARI"}
_COPY_WORDS = re.compile(r"\b(copy|caption|text|wording)\b", re.I)


def required_script(requirement: str) -> str | None:
    """The script a requirement about the copy's language asks for, if it names exactly one language."""
    named = {w for w in _LANGUAGES if re.search(rf"\b{w}\b", requirement, re.I)}
    if len(named) != 1 or not _COPY_WORDS.search(requirement):
        return None
    return _LANGUAGES[named.pop()]


def by_script(requirements: list[str], ad_id: str, ad_ids: list[str], store) -> tuple[str | None, list[str]]:
    """(code verdict or None, requirements left for the models). Code decides only when the ads of this
    case are written in different scripts, so the script alone tells them apart."""
    if len({_script(store.ads[a].ad_copy) for a in ad_ids}) < 2:
        return None, requirements
    mine = _script(store.ads[ad_id].ad_copy)
    wanted = {r: required_script(r) for r in requirements}
    decided = [s == mine for s in wanted.values() if s]
    if not decided:
        return None, requirements
    return ("meets" if all(decided) else "fails"), [r for r, s in wanted.items() if not s]


# ------------------------------------------------------------------ what differed in a comparison
def _script(text: str | None) -> str:
    counts: dict[str, int] = {}
    for ch in text or "":
        if ch.isalpha():
            name = unicodedata.name(ch, "").split(" ")[0]
            counts[name] = counts.get(name, 0) + 1
    return max(counts, key=counts.get) if counts else ""


def _digest(ad) -> tuple:
    return tuple(sorted(hashlib.sha256(media_path(m.path).read_bytes()).hexdigest() for m in ad.media))


def _windows(arm, store) -> set:
    return {(s["segment_start_ms"], s["segment_end_ms"]) for d in arm.delivery_ids
            for s in store.segments_by_delivery.get(d, [])}


def differences(comparison, store) -> list[str]:
    """What actually differs between the two arms' ads, read from the ad records."""
    if len(comparison.arms) != 2 or any(len(a.ad_ids) != 1 for a in comparison.arms):
        return []
    one, two = (store.ads[a.ad_ids[0]] for a in comparison.arms)
    out = []
    a, b = _norm(one.ad_copy), _norm(two.ad_copy)
    if a != b:
        if _script(one.ad_copy) != _script(two.ad_copy):
            out.append("body copy (language)")
        elif a and b and (a.endswith(b) or b.endswith(a)):
            out.append("body copy (an added opening line)")
        else:
            out.append("body copy")
    if _norm(one.cta) != _norm(two.cta):
        out.append(f"call-to-action label ({one.cta} against {two.cta})")
    if _digest(one) != _digest(two):
        kinds = {m.kind for m in one.media} | {m.kind for m in two.media}
        out.append("video" if kinds == {"video"} else "image" if kinds == {"image"} else "media format")
    else:
        w1, w2 = (_windows(arm, store) for arm in comparison.arms)
        if w1 and w2 and w1 != w2:
            out.append("video playback window")
    if re.search(r"destination|edition", " ".join(comparison.changed_element), re.I):
        out.append("advertised edition and destination")
    return out


_CREDIT = re.compile(r"changed element|element (that )?changed|what (actually )?changed|isolat|attribut|credit|"
                     r"the (only )?(change|difference) (was|is)|the two arms actually changed|presentation", re.I)


def fix_finding(finding: str, comparison, store) -> tuple[list[str] | None, str]:
    """(varied, finding). The list of differences comes from code; model sentences naming a change go."""
    diffs = differences(comparison, store)
    if not diffs:
        return None, finding
    kept = [s for s in _SPLIT.split(finding) if not _CREDIT.search(s)]
    note = f"What differed between the two ads: {'; '.join(diffs)}."
    if len(diffs) > 1:
        note += " No single one of these gets the credit."
    return diffs, " ".join(kept + [note])


# ------------------------------------------------------------------ code-written sentences
def _excluded(ev, pr) -> dict[str, list]:
    """reason phrase -> the options it keeps out."""
    funded = {(a.scope.scope_id, a.ad_variant_id) for a in pr.allocations}
    many = len({c.region for c in pr.candidates}) > 1
    out: dict[str, list] = {}
    for c in pr.candidates:
        if (c.scope_id, c.ad_id) in funded:
            continue
        codes = [r for r in c.block_reasons if r not in _NOT_A_REASON]
        if pr.allocations:
            codes = [r for r in codes if r in _CREATIVE]
        if not codes:
            continue
        phrase = _REASONS.get(codes[0], "an unresolved limit term").format(metric=_words(ev.request.secondary_metric))
        label = f"{c.ad_id} in {c.region}" if many else c.ad_id
        out.setdefault(phrase, [])
        if label not in out[phrase]:
            out[phrase].append(label)
    return out


def _would_change(ev, pr) -> str:
    """The nearest thing that would move money: an option held back for one reason only, if there is one."""
    req = ev.request
    funded = {(a.scope.scope_id, a.ad_variant_id) for a in pr.allocations}
    many = len({c.region for c in pr.candidates}) > 1
    name = lambda c: f"{c.ad_id} in {c.region}" if many else c.ad_id
    rest = [(c, set(c.block_reasons) - _NOT_A_REASON) for c in pr.candidates if (c.scope_id, c.ad_id) not in funded]
    limit = f"the {req.secondary_limit_pct:g}% {_words(req.secondary_metric)} limit"
    for c, why in rest:
        if why and why <= {"outcome_pending", "secondary_pending"}:
            return f"The pending result for {name(c)} could change this."
    for c, why in rest:
        if why == {"creative_not_met"}:
            return f"A version of {c.ad_id} that meets the creative requirement would change this."
        if why and why <= set(_CREATIVE):
            return f"Confirmation that {c.ad_id} meets the creative requirement would change this."
    for c, why in rest:
        if why == {"secondary_fails"}:
            return f"A later result putting {name(c)} within {limit} would change this."
    if pr.allocations:
        c = next(x for x in pr.candidates if (x.scope_id, x.ad_id) in funded)
        return f"A later result putting {name(c)} outside {limit} would change this."
    return "New eligible evidence would change this."


def _benchmark(ev, store) -> str | None:
    req = ev.request
    q = req.question
    if not re.search(r"\bbenchmark\b|\bengagement target\b", q, re.I):
        return None
    for d in re.findall(r"\bdelivery_\d+\b", q):
        if d in store.deliveries and store.ads[store.deliveries[d].ad_id].ad_source == "peer":
            return f"{d} is another brand's ad, so it sets no benchmark or target for this client."
    for d in re.findall(r"\bdelivery_\d+\b", q):
        delivery = store.deliveries.get(d)
        scope = store.scopes.get(delivery.scope_id) if delivery else None
        if scope is not None and not (scope.case_id == req.case_id and scope.eligible):
            return f"{d} ran in a placement not eligible for this request, so it sets no benchmark for this spend."
    peers = {a.brand for a in store.ads.values() if a.ad_source == "peer" and a.campaign_id == req.campaign_id}
    for brand in sorted(peers):
        if brand.lower() in q.lower():
            return f"{brand} is a peer brand: its results are not a benchmark or target for this client."
    return None


def _review_date(ev, pr, spec) -> str | None:
    q = ev.request.question
    if not re.search(r"\breview date\b|\breport by\b|\breview (is )?on\b", q, re.I):
        return None
    f, tp = pr.feasibility, spec.test_pricing
    if tp is not None and tp.result_needed_by is not None and f is not None and f.fits_deadline is not None:
        return f"The test would {'' if f.fits_deadline else 'not '}report in time for the review date."
    month = r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? \d{1,2}\b"
    if re.search(r"stated review date", q, re.I) and not re.search(month, q):
        return "The request states no review date."
    return None


def code_sentences(ev, pr, spec, store) -> tuple[list[str], list[re.Pattern]]:
    """(sentences to write, patterns of model sentences they replace), in priority order."""
    said, replaced = [], []

    def add(sentence: str | None, *patterns: str) -> None:
        if sentence:
            said.append(sentence)
            replaced.extend(re.compile(p, re.I) for p in patterns)

    add(pr.note, r"\bbook(ed|ing)?\b|\bplanned\b|\b(qualifying|confirmed) (orders|outcomes)\b|\buninstalls?\b")
    out = _excluded(ev, pr)
    if out:
        add("Not booked: " + "; ".join(f"{', '.join(v)} ({k})" for k, v in out.items()) + ".",
            r"creative (status|requirement)s? (is |was |are |were )?(unverified|unconfirmed)")
    cond = condition(ev)
    if cond:
        ad, met = cond
        pending = any(c.ad_id == ad and c.metric.primary.status == "pending" for c in ev.candidates)
        why = f"{ad} has a settled count of zero, so the follow-up test applies" if met else \
            f"{ad}'s count is {'still pending' if pending else 'not a settled zero'}, so no follow-up test is proposed"
        add(f"{why}.", r"\btest\b.*\b(condition|triggered|recommend)|\b(condition|triggered)\b|settled count")
    f, tp = pr.feasibility, spec.test_pricing
    if tp is not None and f is not None and f.estimated_cost_usd is not None:
        add(f"The test costs {_money(f.estimated_cost_usd)} and {_money(f.available_for_test_usd)} is left, so it "
            f"{'fits' if f.fits_budget else 'does not fit'}.",
            r"\btest (slot|cost)\b|\bper arm\b|\bsetup fee\b|\b(budget|balance)\b.{0,80}\btest\b|\btest\b.{0,80}\b(budget|balance|cost|afford)")
    for m in spec.minimums:
        if m.unit == "count":
            low = sorted({c.ad_id for c in pr.candidates if "below_min_outcomes" in c.block_reasons})
            add(f"{', '.join(low)} below the {m.n:g}-outcome minimum." if low else
                f"No option falls below the {m.n:g}-outcome minimum.",
                r"\bfewer than\b|\bminimum\b|\bat least \d|\brequired \d+|\bunproven\b")
            break
    add(_review_date(ev, pr, spec), r"\breview date\b|\bsettle\w* date\b|\bdeadline\b")
    add(_benchmark(ev, store), r"\bbenchmark\b|\bengagement target\b")
    add(_would_change(ev, pr), r"\bwould (change|alter|update|justify|allow)\b|\b(change|alter)s? (this|the) (plan|decision)\b|"
                               r"\b(be required|required) to (alter|change)\b|\bwould be required\b")
    return said, replaced


_CLAUSES = re.compile(r",|;|\b(?:whereas|while|because|but|although|since)\b", re.I)


def _asserts(pattern: re.Pattern, sentence: str) -> bool:
    """The pattern occurs in a clause that does not itself deny it."""
    return any(pattern.search(c) and not _NEG.search(c) for c in _CLAUSES.split(sentence))


def _allowed(sentence: str, ev, pr) -> bool:
    """False for a model sentence that contradicts the allocation or the records."""
    funded = {a.ad_variant_id for a in pr.allocations}
    held = {c.ad_id for c in pr.candidates if set(_CREATIVE) & set(c.block_reasons)} - funded
    named = {a.lower() for a in _AD.findall(sentence)}
    if _asserts(_BOOKING, sentence) and (not funded or (named and not named & funded)):
        return False
    backed = re.search(r"\bnext spend\b[^.]{0,30}?\bbacked by (ad_\d+)", sentence, re.I)
    if backed and backed[1].lower() not in funded:
        return False
    if named & held and _asserts(_APPROVAL, sentence):
        return False
    pending = {c.ad_id for c in ev.candidates if c.metric.primary.status == "pending"}
    settled_zero = any(c.metric.primary.status != "pending" and c.metric.qualifying_outcomes == 0 for c in ev.candidates)
    if pending and re.search(r"\bzero\b|\bno qualifying outcomes\b", sentence, re.I) and (named & pending or not settled_zero):
        return False
    test = re.search(r"\b(test|comparison|trial|experiment|arm|ab-test)", sentence, re.I)
    pair = re.search(r"\b(ad_\d+)\b[^.]{0,30}?\blower cost[^.]{0,120}?\bthan (?:ad )?(ad_\d+)", sentence, re.I)
    if pair and not test and ev.request.objective == "cost_per_outcome":
        best = {}
        for c in pr.candidates:
            v = c.metric.primary.value
            if v is not None:
                best[c.ad_id] = min(v, best.get(c.ad_id, v))
        a, b = pair[1].lower(), pair[2].lower()
        if a in best and b in best and best[a] > best[b]:
            return False
    if funded and re.search(r"\b(higher|greater)\b[^.]{0,40}\bper (qualifying )?unit\b", sentence, re.I):
        units = [c.unit_value for c in pr.candidates if c.unit_value is not None]
        mine = [c.unit_value for c in pr.candidates if c.ad_id in funded and c.unit_value is not None]
        if units and mine and max(mine) < max(units):
            return False
    return True


def finding(text: str, ev, pr) -> str:
    """A comparison finding keeps only sentences the allocation bears out."""
    return " ".join(s for s in _SPLIT.split(text) if _allowed(s, ev, pr))


def rationale(lead: str, explanation: str, ev, pr, spec, store, limit: int = 600) -> str:
    """The allocation sentence, the code sentences, then as much of the model's explanation as fits."""
    said, replaced = code_sentences(ev, pr, spec, store)
    text = lead
    for s in said:
        if len(text) + 1 + len(s) <= limit:
            text = f"{text} {s}"
    model = []
    size = len(text)
    for s in _SPLIT.split(clean(" ".join(explanation.split()), store)):
        if not s or any(p.search(s) for p in replaced) or not _allowed(s, ev, pr):
            continue
        if size + 1 + len(s) > limit:
            break
        model.append(s)
        size += 1 + len(s)
    # the explanation reads first, the change condition last
    if model and said:
        tail = said[-1]
        if text.endswith(tail):
            return " ".join([text[: -len(tail)].rstrip()] + model + [tail])
    return " ".join([text] + model)


def recommendations(recs: list[dict], ev, pr, store) -> list[dict]:
    """Drop praise of a held ad, pending-as-zero reasons and advice a failed condition rules out."""
    funded = {a.ad_variant_id for a in pr.allocations}
    held = {c.ad_id: c.block_reasons for c in pr.candidates if set(_CREATIVE) & set(c.block_reasons)}
    pending = {c.ad_id for c in ev.candidates if c.metric.primary.status == "pending"}
    cond = condition(ev)
    out = []
    for r in recs:
        ad = r.get("ad_variant_id")
        if cond and not cond[1] and ad == cond[0]:
            continue
        r = {k: clean(v, store) if k in ("proposed_change", "reason") and isinstance(v, str) else v for k, v in r.items()}
        if ad in held and ad not in funded:
            change = r.get("proposed_change") or ""
            if _APPROVAL.search(change) and re.search(r"requirement|review|approval|placement", change, re.I) \
                    and not _NEG.search(change):
                continue
            if _APPROVAL.search(r.get("reason") or ""):
                r["reason"] = "This ad is held: " + ("its creative requirement is not met."
                                                     if "creative_not_met" in held[ad] else
                                                     "its creative requirement is not confirmed.")
        if ad in pending and re.search(r"\bzero\b|\bno qualifying outcomes\b", r.get("reason") or "", re.I):
            r["reason"] = "Its outcome result is still pending."
        out.append(r)
    return out
