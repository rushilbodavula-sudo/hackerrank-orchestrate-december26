"""D26 / SPEC §17: apply a constraint if either parser quotes it; hold the case when the two values conflict.

Both specs are already grounded (every value sits inside a verbatim quote). The
primary parser's spec is the base; the second one can only add constraints (or
supply a method the first missed). Free-text fields come from the primary.
"""
from __future__ import annotations

from schemas import RequestSpec


def _entity(kind: str, x) -> tuple:
    if kind == "shared_caps":
        return (tuple(sorted(x.ad_ids)), tuple(sorted(x.scope_ids)), x.effective_on)
    if kind == "signed_terms":
        return (x.ad_id, x.effective_on)
    if kind == "blocks":
        return (x.ad_id, x.scope_id)
    if kind == "minimums":
        return (x.unit, x.applies_to)
    if kind == "question_caps":
        return (x.ad_id, x.scope_id, (x.region or "").lower())
    raise KeyError(kind)


def _amount(kind: str, x) -> float:
    return {"shared_caps": lambda: x.usd, "signed_terms": lambda: x.usd_per_outcome, "blocks": lambda: x.total_usd,
            "minimums": lambda: x.n, "question_caps": lambda: x.usd}[kind]()


def _merge_list(kind: str, a: list, b: list, conflicts: list[str], differences: list[str]) -> list:
    values_a: dict[tuple, set] = {}
    values_b: dict[tuple, set] = {}
    for store, items in ((values_a, a), (values_b, b)):
        for x in items:
            store.setdefault(_entity(kind, x), set()).add(_amount(kind, x))
    if values_a != values_b:
        differences.append(kind)
    for key in set(values_a) & set(values_b):
        va, vb = values_a[key], values_b[key]
        if not (va <= vb or vb <= va):  # each states an amount the other does not: they disagree on the value
            conflicts.append(kind)
    out = list(a)
    for x in b:
        if _amount(kind, x) not in values_a.get(_entity(kind, x), set()):
            out.append(x)
    return out


def _key(field: str, v):
    if v is None:
        return None
    if field == "projection_method":
        return (v.basis, v.rounding)
    if field == "block_exclusivity":
        return v.mode
    if field == "restrict_to_regions":
        return tuple(sorted(r.lower() for r in v.regions))
    if field == "incentive_basis":
        return v.basis
    return True  # presence-only fields


def merge_specs(a: RequestSpec, b: RequestSpec) -> tuple[RequestSpec, list[str], list[str], list]:
    """Returns (merged spec, fields in conflict, fields that differed, extra creative requirements from b)."""
    if b.parse_failed:
        return a, [], ["second_parse_failed"], []
    if a.parse_failed:
        return b, [], ["first_parse_failed"], []
    conflicts: list[str] = []
    differences: list[str] = []
    update: dict = {}
    for f in ("shared_caps", "signed_terms", "blocks", "minimums", "question_caps"):
        update[f] = _merge_list(f, getattr(a, f), getattr(b, f), conflicts, differences)
    for f in ("projection_method", "block_exclusivity", "restrict_to_regions", "incentive_basis",
              "blocks_no_partial", "full_budget_alternatives", "require_positive_net", "test_from_remaining_balance"):
        va, vb = getattr(a, f), getattr(b, f)
        ka, kb = _key(f, va), _key(f, vb)
        if ka == kb:
            continue
        differences.append(f)
        if va is None:
            update[f] = vb
        elif vb is not None:
            if f == "projection_method" and "unstated" in (va.rounding, vb.rounding) and va.basis == vb.basis:
                update[f] = va if va.rounding != "unstated" else vb
            else:
                conflicts.append(f)
    if a.closed_regions or b.closed_regions:
        regions = list(a.closed_regions.regions) if a.closed_regions else []
        more = [r for r in (b.closed_regions.regions if b.closed_regions else []) if r.lower() not in {x.lower() for x in regions}]
        if more or (a.closed_regions is None) != (b.closed_regions is None):
            differences.append("closed_regions")
        base = a.closed_regions or b.closed_regions
        update["closed_regions"] = base.model_copy(update={"regions": regions + more})
    extra = []
    qa, qb = a.required_creative_element, b.required_creative_element
    if (qa is None) != (qb is None):
        differences.append("required_creative_element")
        if qa is None:
            update["required_creative_element"] = qb
    elif qa is not None and qa.quote not in qb.quote and qb.quote not in qa.quote:
        differences.append("required_creative_element")
        extra.append(qb)  # two different stated requirements: both apply
    return a.model_copy(update=update), sorted(set(conflicts)), sorted(set(differences)), extra
