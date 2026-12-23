"""Select a stratified S2 check sample from the scored requests (fixed seed).

Two cases per question family (the families from REPO_DIGEST.md §4), de-duplicated,
plus every net_value request without outcome_value_usd. Writes the ids, one per
line, to code/evaluation/s2_sample_ids.txt and prints the family coverage.
"""
from __future__ import annotations

import csv
import random
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = Path(__file__).with_name("s2_sample_ids.txt")
SEED = 20261212

FAMILIES = {
    "signed_block_no_partial": r"complete block|No partial|signed amount|quoted budget",
    "full_budget_alternatives": r"full-budget alternative",
    "signed_contribution_terms": r"signed contribution",
    "test_slot_per_arm": r"per arm",
    "one_time_fee": r"\bfee\b",
    "peer_competitor": r"peer|competitor|Meesho|Dunkin|Square|Lindt|Best Buy|Ford Pro|Anker|New Balance|Gong cha|Google Pixel",
    "video_timestamp": r"timestamp|opening|playback|segment",
    "image_detail": r"image|still|photo|crop|carousel",
    "language": r"language|Spanish|Hindi|Marathi|Telugu|Welsh",
    "completed_ab": r"completed (comparison|test)|finished test|A/B",
    "propose_test": r"propose|design a (test|comparison)|recommend a .*test|draft",
    "min_outcomes": r"at least \d+ confirmed",
    "pending_report": r"pending|tomorrow|arrive",
    "cap_or_shared_cap": r"shared cap|spend cap|\bcap\b(?! the)|ceiling",
    "result_deadline": r"in time|before .* deadline|result .* by|settle (by|before)",
    "mature_evidence_rollout": r"mature evidence",
    "ineligible_archive_overseas": r"ineligible|archive|overseas|out of scope",
    "proxy_metric": r"deck|chart|report ranks|credits|story",
    "account_note_conditional": r"Account note|only if",
    "placement_required_creative": r"Placement approval requires",
    "reference_extract": r"reference extract",
    "shared_cap_dated": r"shared cap",
    "test_awaiting_approval": r"awaiting approval",
}


def main() -> int:
    rows = list(csv.DictReader(open(REPO / "dataset" / "marketing_requests.csv", encoding="utf-8", newline="")))
    rng = random.Random(SEED)
    chosen: list[str] = []
    coverage: dict[str, list[str]] = {}
    for fam, pat in FAMILIES.items():
        hits = [r["case_id"] for r in rows if re.search(pat, r["question"], re.I)]
        rng.shuffle(hits)
        picked = [c for c in hits if c in chosen][:1]           # at most one already-chosen case ...
        for c in hits:                                          # ... and at least one new one per family
            if len(picked) >= 2:
                break
            if c not in picked and c not in chosen:
                picked.append(c)
        coverage[fam] = picked
        chosen += [c for c in picked if c not in chosen]
    nv = [r["case_id"] for r in rows if r["objective"] == "net_value" and not r["outcome_value_usd"]]
    stratified = list(chosen)
    chosen += [c for c in nv if c not in chosen]
    OUT.write_text("\n".join(chosen) + "\n", encoding="utf-8")
    print(f"families={len(FAMILIES)} stratified={len(stratified)} net_value_no_value={len(nv)} total_unique={len(chosen)}")
    for fam, ids in coverage.items():
        print(f"  {fam:30s} {', '.join(ids) or '(none found)'}")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
