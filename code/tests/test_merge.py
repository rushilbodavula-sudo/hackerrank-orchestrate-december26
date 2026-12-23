"""SPEC §17: either parser's quoted constraint applies; conflicting values hold the case."""
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from merge import merge_specs  # noqa: E402
from schemas import (  # noqa: E402
    BlockExclusivity, ClosedRegions, ProjectionMethod, Quoted, RequestSpec, SharedCap,
)


def cap(usd, on=date(2026, 1, 1)):
    return SharedCap(quote="q", ad_ids=["ad_1", "ad_2"], usd=usd, effective_on=on)


def pm(rounding="down", basis="historical_outcomes_per_spend"):
    return ProjectionMethod(quote="q", basis=basis, rounding=rounding)


def test_a_constraint_found_by_either_parser_applies():
    a = RequestSpec(shared_caps=[cap(100)])
    b = RequestSpec(projection_method=pm(), required_creative_element=Quoted(quote="x"))
    for left, right in ((a, b), (b, a)):
        m, conflicts, differs, _ = merge_specs(left, right)
        assert m.shared_caps[0].usd == 100 and m.projection_method and m.required_creative_element and not conflicts
        assert {"shared_caps", "projection_method", "required_creative_element"} <= set(differs)


def test_conflicting_values_hold():
    _, conflicts, _, _ = merge_specs(RequestSpec(shared_caps=[cap(100)]), RequestSpec(shared_caps=[cap(120)]))
    assert conflicts == ["shared_caps"]
    _, conflicts, _, _ = merge_specs(RequestSpec(projection_method=pm("down")), RequestSpec(projection_method=pm("nearest")))
    assert conflicts == ["projection_method"]
    one = BlockExclusivity(quote="q", mode="one_overall")
    each = BlockExclusivity(quote="q", mode="each_once")
    assert merge_specs(RequestSpec(block_exclusivity=one), RequestSpec(block_exclusivity=each))[1] == ["block_exclusivity"]


def test_extra_dated_entry_is_a_union_not_a_conflict():
    a = RequestSpec(shared_caps=[cap(100)])
    b = RequestSpec(shared_caps=[cap(100), cap(90, date(2026, 2, 1))])
    m, conflicts, _, _ = merge_specs(a, b)
    assert not conflicts and [c.usd for c in m.shared_caps] == [100, 90]


def test_unstated_rounding_is_not_a_conflict_and_closed_regions_union():
    m, conflicts, _, _ = merge_specs(RequestSpec(projection_method=pm("unstated")), RequestSpec(projection_method=pm("down")))
    assert not conflicts and m.projection_method.rounding == "down"
    def closed(r):
        return ClosedRegions(quote="q", regions=[r], closure="whole_market")
    m, conflicts, _, _ = merge_specs(RequestSpec(closed_regions=closed("Leeds")), RequestSpec(closed_regions=closed("York")))
    assert m.closed_regions.regions == ["Leeds", "York"] and not conflicts


def test_two_different_creative_requirements_both_apply():
    m, _, _, extra = merge_specs(RequestSpec(required_creative_element=Quoted(quote="use a red mug")),
                                 RequestSpec(required_creative_element=Quoted(quote="show the queue")))
    assert m.required_creative_element.quote == "use a red mug" and [q.quote for q in extra] == ["show the queue"]
