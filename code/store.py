"""S0: read-only, indexed access to the supplied dataset.

Everything is loaded once into plain Python records (no pandas, so no NaN
surprises) and indexed by the keys the tools need. Nothing here applies the
cutoff or any business rule; that is tools.py / policy.py.
"""
from __future__ import annotations

import csv
import re
import sqlite3
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Optional

from schemas import (
    Ad, AdLimit, Brief, Delivery, MediaRef, OutcomeReport, Scope, SecondaryReport,
)

CODE_DIR = Path(__file__).resolve().parent
REPO_DIR = CODE_DIR.parent
DATASET_DIR = REPO_DIR / "dataset"

TABLES = [
    "ads", "case_scopes", "delivery_report", "outcome_reports", "secondary_reports",
    "ad_limits", "ab_tests", "video_segment_metrics",
]


def _d(v) -> Optional[date]:
    return date.fromisoformat(v) if v else None


def _rows(path: Path, table: str) -> list[dict]:
    con = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in con.execute(f'SELECT * FROM "{table}"')]
    finally:
        con.close()


def parse_brief(path: Path) -> Brief:
    text = path.read_text(encoding="utf-8")

    def field(label: str) -> str:
        m = re.search(rf"\*\*{re.escape(label)}\*\*\s*(.+)", text)
        return m.group(1).strip() if m else ""

    def usd(label: str) -> Optional[float]:
        m = re.search(r"USD\s*([\d,.]+)", field(label))
        return float(m.group(1).replace(",", "").rstrip(".")) if m else None

    cid = re.search(r"`(campaign_\d+)`", text)
    title = re.search(r"^#\s+(.+)$", text, re.M)
    about = re.search(r"## What the campaign is about\s+(.+?)\n\s*\n", text, re.S)
    return Brief(
        campaign_id=cid.group(1) if cid else "",
        file=path.name,
        title=title.group(1).strip() if title else path.stem,
        about=about.group(1).strip() if about else "",
        primary_metric=field("Primary metric"),
        qualifying_outcome=field("Qualifying outcome"),
        total_budget_usd=usd("Total budget"),
        testing_allowance_usd=usd("Testing allowance"),
        decision_deadline_text=field("Decision deadline"),
    )


def media_refs(media_path: str) -> list[MediaRef]:
    out = []
    for p in (media_path or "").split("\n"):
        p = p.strip()
        if p:
            out.append(MediaRef(path=p, kind="video" if p.lower().endswith(".mp4") else "image"))
    return out


class EvidenceStore:
    def __init__(self, dataset_dir: Path = DATASET_DIR):
        self.dir = Path(dataset_dir)
        missing = [t for t in TABLES if not (self.dir / f"{t}.sqlite").exists()]
        if missing:
            raise FileNotFoundError(f"dataset is missing tables: {missing}")
        raw = {t: _rows(self.dir / f"{t}.sqlite", t) for t in TABLES}

        self.ads: dict[str, Ad] = {}
        for r in raw["ads"]:
            self.ads[r["ad_id"]] = Ad(
                ad_id=r["ad_id"], campaign_id=r["campaign_id"], ad_copy=r["ad_copy"], cta=r["cta"],
                media=media_refs(r["media_path"]), ad_source=r["ad_source"], brand=r["brand"],
            )
        self.scopes: dict[str, Scope] = {}
        self.scopes_by_case: dict[str, list[Scope]] = defaultdict(list)
        for r in raw["case_scopes"]:
            s = Scope(**{**r, "eligible": None if r["eligible"] is None else bool(r["eligible"])})
            self.scopes[s.scope_id] = s
            if s.case_id:
                self.scopes_by_case[s.case_id].append(s)

        self.deliveries: dict[str, Delivery] = {}
        self.deliveries_by_scope: dict[str, list[Delivery]] = defaultdict(list)
        self.deliveries_by_ad: dict[str, list[Delivery]] = defaultdict(list)
        for r in raw["delivery_report"]:
            d = Delivery(**{**r, "delivery_date": _d(r["delivery_date"])})
            self.deliveries[d.delivery_id] = d
            self.deliveries_by_scope[d.scope_id].append(d)
            self.deliveries_by_ad[d.ad_id].append(d)

        self.outcomes: dict[str, OutcomeReport] = {}
        self.outcomes_by_delivery: dict[str, list[OutcomeReport]] = defaultdict(list)
        for r in raw["outcome_reports"]:
            o = OutcomeReport(**{**r, "reported_on": _d(r["reported_on"]), "settles_on": _d(r["settles_on"])})
            self.outcomes[o.report_id] = o
            self.outcomes_by_delivery[o.delivery_id].append(o)

        self.secondaries: dict[str, SecondaryReport] = {}
        self.secondaries_by_delivery: dict[str, list[SecondaryReport]] = defaultdict(list)
        for r in raw["secondary_reports"]:
            s2 = SecondaryReport(**{**r, "reported_on": _d(r["reported_on"]), "settles_on": _d(r["settles_on"])})
            self.secondaries[s2.report_id] = s2
            self.secondaries_by_delivery[s2.delivery_id].append(s2)

        self.limits: dict[str, AdLimit] = {}
        self.limits_by_pair: dict[tuple[str, str], list[AdLimit]] = defaultdict(list)
        self.limits_by_scope: dict[str, list[AdLimit]] = defaultdict(list)
        for r in raw["ad_limits"]:
            lim = AdLimit(**{**r, "effective_on": _d(r["effective_on"]), "reported_on": _d(r["reported_on"])})
            self.limits[lim.limit_id] = lim
            self.limits_by_pair[(lim.scope_id, lim.ad_id)].append(lim)
            self.limits_by_scope[lim.scope_id].append(lim)

        self.ab_rows = raw["ab_tests"]
        self.ab_by_comparison: dict[str, list[dict]] = defaultdict(list)
        self.ab_by_delivery: dict[str, list[dict]] = defaultdict(list)
        for r in self.ab_rows:
            self.ab_by_comparison[r["comparison_id"]].append(r)
            self.ab_by_delivery[r["delivery_id"]].append(r)

        self.segments_by_delivery: dict[str, list[dict]] = defaultdict(list)
        self.segments: dict[str, dict] = {}
        for r in raw["video_segment_metrics"]:
            self.segments_by_delivery[r["delivery_id"]].append(r)
            self.segments[r["segment_report_id"]] = r

        self.briefs: dict[str, Brief] = {}
        for p in sorted((self.dir / "campaign_briefs").glob("*.md")):
            b = parse_brief(p)
            if b.campaign_id:
                self.briefs[b.campaign_id] = b

    # ------------------------------------------------------------------ id resolution
    def id_kind(self, source_id: str) -> Optional[str]:
        """Return the record kind for a source id, or None if it doesn't exist."""
        checks = [
            ("ad", self.ads), ("scope", self.scopes), ("delivery", self.deliveries),
            ("outcome-report", self.outcomes), ("secondary-report", self.secondaries),
            ("ad-limit", self.limits), ("ab-test", self.ab_by_comparison),
            ("video-segment", self.segments),
        ]
        for kind, table in checks:
            if source_id in table:
                return kind
        if source_id.startswith("campaign_") and source_id in self.briefs:
            return "campaign"
        return None


def read_requests(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))
