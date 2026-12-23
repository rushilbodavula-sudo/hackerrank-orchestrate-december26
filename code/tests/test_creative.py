"""Creative gate: citation checks, pre-checks and the combination rule. No model calls."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from creative import combine, pre_checks, video_seconds, media_path  # noqa: E402
from schemas import Ad, Cited, CreativeAnswer, MediaRef, RequirementResult  # noqa: E402
from store import EvidenceStore  # noqa: E402

AD = Ad(ad_id="ad_x", campaign_id="c", ad_copy="Order ahead in the app.", cta="Install Now", media=[],
        ad_source="campaign", brand="b")


def ans(*items):
    return CreativeAnswer(results=[RequirementResult(requirement_no=n, verdict=v, cited=c) for n, v, c in items])


def line(text):
    return [Cited(kind="copy_line", text=text, observation="o")]


def test_overall_needs_every_requirement_to_meet():
    reqs = ["a", "b"]
    assert combine(ans((1, "meets", line("Order ahead")), (2, "meets", line("in the app"))), AD, reqs)["overall"] == "meets"
    assert combine(ans((1, "meets", line("Order ahead"))), AD, reqs)["overall"] == "cannot_determine"      # 2 unanswered
    assert combine(ans((1, "meets", line("Order ahead")), (2, "fails", line("in the app"))), AD, reqs)["overall"] == "fails"
    assert combine(CreativeAnswer(parse_failed=True), AD, reqs)["overall"] == "cannot_determine"


def test_bad_or_missing_citation_downgrades():
    out = combine(ans((1, "meets", line("free delivery"))), AD, ["a"])
    assert out["overall"] == "cannot_determine" and "not in the ad copy" in out["results"][0]["note"]
    assert combine(ans((1, "meets", [])), AD, ["a"])["overall"] == "cannot_determine"


def test_pre_check_forces_fails_never_meets():
    assert pre_checks(AD, ["The destination requires Request a demo."])
    assert not pre_checks(AD, ["Show the promise with Install Now."])
    out = combine(ans((1, "meets", line("Order ahead"))), AD, ["The destination requires Request a demo."])
    assert out["overall"] == "fails"
    out = combine(ans((1, "cannot_determine", [])), AD, ["Show the promise with Install Now."])
    assert out["overall"] == "cannot_determine"


def test_timestamp_must_lie_inside_the_video():
    store = EvidenceStore()
    ad = next(a for a in store.ads.values() if a.media and a.media[0].kind == "video")
    name = Path(ad.media[0].path).name
    end = video_seconds(media_path(ad.media[0].path))
    def one(start, stop):
        cited = [Cited(kind="timestamp", media_file=name, start_s=start, end_s=stop, observation="o")]
        return combine(ans((1, "meets", cited)), ad, ["a"])["overall"]
    assert one(0, 1) == "meets" and one(0, end + 5) == "cannot_determine"
