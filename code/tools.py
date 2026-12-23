"""Deterministic evidence-inspection functions (SPEC §4) and S3 evidence assembly.

Every function returns Pydantic models or lists of them, never prose. Every
function that takes `as_of` applies the cutoff itself (D6, known-by-cutoff:
a record counts only if reported_on <= as_of; limits also need
effective_on <= as_of), so no caller can see future data by accident.
"""
from __future__ import annotations

from datetime import date, timedelta
from fractions import Fraction
from typing import Iterable, Optional, Union

from schemas import (
    Ad, AdLimitResolution, ArmReadout, Brief, Candidate, CaseEvidence, ComparisonReadout,
    Delivery, ExcludedRecord, Feasibility, MetricRow, MetricValue, NetValueResult, NotFound,
    OutcomeReport, RateResult, RecordRef, RequestRecord, RequestSpec, RetrievalLog, Scope,
    SecondaryReport, VideoSegment, WhatIfResult,
)
from store import EvidenceStore

_STATUS_RANK = {"confirmed": 0, "partial_window": 1, "projected": 1, "pending": 2, "unavailable": 3}


def worst_status(statuses: Iterable[str]) -> str:
    statuses = list(statuses)
    return max(statuses, key=lambda s: _STATUS_RANK[s]) if statuses else "unavailable"


def meets(numerator: int, denominator: int, operator: str, limit: float) -> Optional[bool]:
    """Exact (rational) comparison of 100*num/den against the limit. Inclusive per operator."""
    if denominator in (None, 0) or numerator is None:
        return None
    rate = Fraction(100 * numerator, denominator)
    lim = Fraction(str(limit))
    return rate <= lim if operator == "<=" else rate >= lim


def pct(numerator: Optional[int], denominator: Optional[int]) -> Optional[float]:
    if numerator is None or not denominator:
        return None
    return round(100 * numerator / denominator, 2)


class Tools:
    def __init__(self, store: EvidenceStore):
        self.s = store

    # ================================================================ lookups
    def get_brief(self, campaign_id: str) -> Union[Brief, NotFound]:
        return self.s.briefs.get(campaign_id) or NotFound(kind="campaign", id=campaign_id)

    def list_case_scopes(self, case_id: str) -> list[Scope]:
        return sorted(self.s.scopes_by_case.get(case_id, []), key=lambda x: x.scope_id)

    def get_scope(self, scope_id: str) -> Union[Scope, NotFound]:
        return self.s.scopes.get(scope_id) or NotFound(kind="scope", id=scope_id)

    def get_ad(self, ad_id: str) -> Union[Ad, NotFound]:
        return self.s.ads.get(ad_id) or NotFound(kind="ad", id=ad_id)

    def search_ads(self, campaign_id: Optional[str] = None, brand: Optional[str] = None,
                   source: Optional[str] = None, text: Optional[str] = None) -> list[Ad]:
        out = []
        for a in self.s.ads.values():
            if campaign_id and a.campaign_id != campaign_id:
                continue
            if brand and brand.lower() not in a.brand.lower():
                continue
            if source and a.ad_source != source:
                continue
            if text and text.lower() not in (a.ad_copy or "").lower():
                continue
            out.append(a)
        return sorted(out, key=lambda a: a.ad_id)

    def list_deliveries(self, case_id: Optional[str] = None, scope_id: Optional[str] = None,
                        ad_id: Optional[str] = None, as_of: Optional[date] = None) -> list[Delivery]:
        if scope_id:
            pool = self.s.deliveries_by_scope.get(scope_id, [])
        elif case_id:
            pool = [d for sc in self.s.scopes_by_case.get(case_id, []) for d in self.s.deliveries_by_scope.get(sc.scope_id, [])]
        elif ad_id:
            pool = self.s.deliveries_by_ad.get(ad_id, [])
        else:
            pool = list(self.s.deliveries.values())
        out = [d for d in pool if (not ad_id or d.ad_id == ad_id) and (as_of is None or d.delivery_date <= as_of)]
        return sorted(out, key=lambda d: d.delivery_id)

    def get_delivery(self, delivery_id: str, as_of: date) -> Union[Delivery, NotFound]:
        d = self.s.deliveries.get(delivery_id)
        if d is None or d.delivery_date > as_of:
            return NotFound(kind="delivery", id=delivery_id)
        return d

    # ================================================================ reports
    def _resolve(self, reports: list, as_of: date, match, mismatch_reason: str):
        """Return (latest visible matching report | None, annotated list, exclusions)."""
        visible, annotated, excluded = [], [], []
        for r in reports:
            if not match(r):
                excluded.append((r, mismatch_reason))
                annotated.append(r.model_copy(update={"visible": r.reported_on <= as_of}))
            elif r.reported_on > as_of:
                excluded.append((r, "after_cutoff"))
                annotated.append(r.model_copy(update={"visible": False}))
            else:
                visible.append(r)
        visible.sort(key=lambda r: (r.reported_on, r.report_id))
        latest = visible[-1] if visible else None
        for r in visible:
            if r is latest:
                annotated.append(r.model_copy(update={"visible": True}))
            else:
                excluded.append((r, "superseded"))
                annotated.append(r.model_copy(update={"visible": True, "superseded_by": latest.report_id}))
        return latest, annotated, excluded

    def get_outcome_reports(self, delivery_id: str, as_of: date, event: Optional[str] = None) -> list[OutcomeReport]:
        _, annotated, _ = self._resolve(
            self.s.outcomes_by_delivery.get(delivery_id, []), as_of,
            lambda r: (event is None or r.event == event) and r.stage == "outcome", "wrong_event")
        return sorted(annotated, key=lambda r: r.report_id)

    def get_secondary_reports(self, delivery_id: str, as_of: date, metric: Optional[str] = None) -> list[SecondaryReport]:
        _, annotated, _ = self._resolve(
            self.s.secondaries_by_delivery.get(delivery_id, []), as_of,
            lambda r: metric is None or r.metric == metric, "wrong_metric")
        return sorted(annotated, key=lambda r: r.report_id)

    def _pooled(self, req: RequestRecord, deliveries: list[Delivery], unit_value: Optional[float],
                log: Optional[RetrievalLog] = None, scope_id: str = "", ad_id: str = "",
                incentive: Optional[float] = None) -> MetricRow:
        o_stat, outs, o_ids, s_stat, nums, dens, s_ids, windows, expected_o, expected_s = ([] for _ in range(10))
        for d in deliveries:
            o, _, o_ex = self._resolve(self.s.outcomes_by_delivery.get(d.delivery_id, []), req.as_of,
                                       lambda r: r.event == req.success_event and r.stage == "outcome", "wrong_event")
            s, _, s_ex = self._resolve(self.s.secondaries_by_delivery.get(d.delivery_id, []), req.as_of,
                                       lambda r: r.metric == req.secondary_metric, "wrong_metric")
            if log is not None:
                for r, why in o_ex:
                    log.excluded.append(ExcludedRecord(kind="outcome-report", id=r.report_id, reason=why,
                                                       detail=f"{r.event}/{r.stage} reported {r.reported_on}"))
                for r, why in s_ex:
                    log.excluded.append(ExcludedRecord(kind="secondary-report", id=r.report_id, reason=why,
                                                       detail=f"{r.metric} reported {r.reported_on}"))
            if o is None:
                o_stat.append("unavailable")
            else:
                o_ids.append(o.report_id)
                if log is not None:
                    log.retrieved.append(RecordRef(kind="outcome-report", id=o.report_id))
                if o.count is None:
                    o_stat.append("pending")
                    if o.settles_on:
                        expected_o.append(o.settles_on)
                else:
                    o_stat.append("confirmed")
                    outs.append(o.count)
            if s is None:
                s_stat.append("unavailable")
            else:
                s_ids.append(s.report_id)
                windows.append(s.window_days)
                if log is not None:
                    log.retrieved.append(RecordRef(kind="secondary-report", id=s.report_id))
                if s.numerator is None:
                    s_stat.append("pending")
                    if s.settles_on:
                        expected_s.append(s.settles_on)
                elif not s.denominator:
                    s_stat.append("unavailable")
                else:
                    s_stat.append("confirmed")
                    nums.append(s.numerator)
                    dens.append(s.denominator)

        spend = round(sum(d.spend_usd for d in deliveries), 2)
        p_status = worst_status(o_stat)
        n = sum(outs) if p_status == "confirmed" else None
        p_value: Optional[float] = None
        if p_status == "confirmed":
            if req.objective == "cost_per_outcome":
                if n:
                    p_value = round(spend / n, 2)
                else:
                    p_status = "unavailable"  # zero outcomes: report spend and 0, leave ratio blank
            elif req.objective == "max_confirmed_outcomes":
                p_value = float(n)
            else:  # net_value
                if unit_value is None:
                    p_status = "unavailable"
                else:
                    inc = (incentive if incentive is not None else (req.incentive_cost_usd or 0)) * n
                    p_value = round(n * unit_value - inc - spend, 2)
        primary = MetricValue(
            name=req.objective, value=p_value,
            unit="count" if req.objective == "max_confirmed_outcomes" else "USD",
            status=p_status, expected_on=max(expected_o) if p_status == "pending" and expected_o else None)

        sec_status = worst_status(s_stat)
        num = sum(nums) if sec_status == "confirmed" else None
        den = sum(dens) if sec_status == "confirmed" else None
        secondary = MetricValue(
            name=req.secondary_metric, value=pct(num, den), unit="percent", status=sec_status,
            expected_on=max(expected_s) if sec_status == "pending" and expected_s else None)
        return MetricRow(
            scope_id=scope_id, ad_id=ad_id, delivery_ids=[d.delivery_id for d in deliveries],
            spend_usd=spend, qualifying_outcomes=n, primary=primary, secondary=secondary,
            sec_numerator=num, sec_denominator=den,
            sec_window_days=windows[0] if len(set(windows)) == 1 else None,
            operator=req.secondary_operator, limit=req.secondary_limit_pct,
            meets_limit=meets(num, den, req.secondary_operator, req.secondary_limit_pct) if num is not None else None,
            outcome_report_ids=o_ids, secondary_report_ids=s_ids, pooled=len(deliveries) > 1)

    def get_metric_row(self, req: RequestRecord, scope_id: str, ad_id: str,
                       unit_value: Optional[float] = None) -> MetricRow:
        dels = self.list_deliveries(scope_id=scope_id, ad_id=ad_id, as_of=req.as_of)
        return self._pooled(req, dels, unit_value, scope_id=scope_id, ad_id=ad_id)

    # ================================================================ limits
    def get_ad_limits(self, scope_id: str, ad_id: str, as_of: date) -> AdLimitResolution:
        usable, future = [], []
        for lim in self.s.limits_by_pair.get((scope_id, ad_id), []):
            if lim.effective_on > as_of or lim.reported_on > as_of:
                future.append(lim)
            else:
                usable.append(lim)
        usable.sort(key=lambda l: (l.effective_on, l.reported_on, l.limit_id))
        in_force = usable[-1] if usable else None
        cap = None
        if in_force is not None:
            cap = 0.0 if in_force.remaining_capacity == 0 else in_force.max_spend_usd
        return AdLimitResolution(scope_id=scope_id, ad_id=ad_id, in_force=in_force, cap_usd=cap,
                                 superseded=usable[:-1], future=sorted(future, key=lambda l: l.limit_id))

    # ================================================================ comparisons / video
    def list_comparisons(self, case_id: str, as_of: date) -> list[str]:
        ids = set()
        for d in self.list_deliveries(case_id=case_id):
            for r in self.s.ab_by_delivery.get(d.delivery_id, []):
                if r["reported_on"] <= as_of.isoformat():
                    ids.add(r["comparison_id"])
        return sorted(ids)

    def get_comparison(self, comparison_id: str, req: RequestRecord) -> Union[ComparisonReadout, NotFound]:
        rows = [r for r in self.s.ab_by_comparison.get(comparison_id, []) if r["reported_on"] <= req.as_of.isoformat()]
        if not rows:
            return NotFound(kind="ab-test", id=comparison_id)
        arms = []
        for arm_id in sorted({r["arm_id"] for r in rows}):
            arm_rows = [r for r in rows if r["arm_id"] == arm_id]
            dels = [self.s.deliveries[r["delivery_id"]] for r in arm_rows if r["delivery_id"] in self.s.deliveries]
            m = self._pooled(req, dels, None)
            n = m.qualifying_outcomes
            arms.append(ArmReadout(
                arm_id=arm_id, delivery_ids=[d.delivery_id for d in dels],
                ad_ids=sorted({d.ad_id for d in dels}), scope_ids=sorted({d.scope_id for d in dels}),
                spend_usd=m.spend_usd, qualifying_outcomes=n,
                outcome_status="confirmed" if n is not None else m.primary.status,
                cost_per_outcome=round(m.spend_usd / n, 2) if n else None,
                sec_numerator=m.sec_numerator, sec_denominator=m.sec_denominator,
                secondary_pct=m.secondary.value, secondary_status=m.secondary.status,
                meets_limit=m.meets_limit,
                source_ids=[comparison_id] + m.outcome_report_ids + m.secondary_report_ids + m.delivery_ids))
        return ComparisonReadout(
            comparison_id=comparison_id, reported_on=max(r["reported_on"] for r in rows),
            assignment_method=sorted({r["assignment_method"] for r in rows}),
            changed_element=sorted({r["changed_element"] for r in rows}),
            held_fixed=sorted({r["held_fixed"] for r in rows}), arms=arms)

    def get_video_segments(self, delivery_id: str, as_of: date) -> list[VideoSegment]:
        out = []
        for r in sorted(self.s.segments_by_delivery.get(delivery_id, []), key=lambda r: r["segment_start_ms"]):
            if r["reported_on"] > as_of.isoformat():
                continue
            start = r["playbacks_at_start"]
            out.append(VideoSegment(
                **{**r, "reported_on": date.fromisoformat(r["reported_on"])},
                retention_pct=round(100 * r["playbacks_at_end"] / start, 2) if start else None,
                cta_clicks_per_100_starts=round(100 * r["cta_clicks"] / start, 2) if start and r["cta_clicks"] is not None else None))
        return out

    # ================================================================ calculators
    @staticmethod
    def rate(numerator: int, denominator: int) -> RateResult:
        return RateResult(numerator=numerator, denominator=denominator, pct=pct(numerator, denominator),
                          status="confirmed" if denominator else "unavailable")

    @staticmethod
    def what_if_rate(numerator: int, denominator: int, d_num: int = 0, d_den: int = 0,
                     operator: str = "<=", limit: float = 0) -> WhatIfResult:
        nn, nd = numerator + d_num, denominator + d_den
        return WhatIfResult(base_pct=pct(numerator, denominator), new_numerator=nn, new_denominator=nd,
                            new_pct=pct(nn, nd), operator=operator, limit=limit,
                            base_meets=meets(numerator, denominator, operator, limit),
                            new_meets=meets(nn, nd, operator, limit))

    @staticmethod
    def max_numerator_within_limit(denominator: int, operator: str, limit: float) -> Optional[int]:
        """Largest numerator that still meets a '<=' limit (or smallest for '>='... returns None)."""
        if operator != "<=" or not denominator:
            return None
        k = 0
        while k + 1 <= denominator and meets(k + 1, denominator, operator, limit):
            k += 1
        return k

    @staticmethod
    def limit_cushion_pp(value_pct: float, operator: str, limit: float) -> float:
        return round(limit - value_pct if operator == "<=" else value_pct - limit, 2)

    @staticmethod
    def per_100_spend(outcomes: int, spend: float) -> Optional[float]:
        return round(100 * outcomes / spend, 2) if spend else None

    @staticmethod
    def net_value(outcomes: int, unit_value: float, spend: float, incentive_cost: float = 0) -> NetValueResult:
        nv = round(outcomes * unit_value - outcomes * incentive_cost - spend, 2)
        return NetValueResult(outcomes=outcomes, unit_value=unit_value, spend=spend, incentive_cost=incentive_cost,
                              net_value=nv, net_per_dollar=round(nv / spend, 2) if spend else None)

    @staticmethod
    def test_feasibility(per_arm_usd: Optional[float], arms: int, fees_usd: float, available_usd: float,
                         as_of: date, delivery_days: Optional[int], reporting_days: Optional[int],
                         result_deadline: Optional[date]) -> Feasibility:
        cost = None if per_arm_usd is None else round(arms * per_arm_usd + (fees_usd or 0), 2)
        settles = None
        if delivery_days is not None and reporting_days is not None:
            settles = as_of + timedelta(days=delivery_days + reporting_days)
        fits_deadline = None
        if result_deadline is not None and settles is not None:
            fits_deadline = settles <= result_deadline
        return Feasibility(estimated_cost_usd=cost, available_for_test_usd=round(available_usd, 2),
                           fits_budget=None if cost is None else cost <= available_usd + 1e-9,
                           settles_on=settles, fits_deadline=fits_deadline)

    # ================================================================ S3 assembly
    def assemble_evidence(self, req: RequestRecord, spec: RequestSpec, applied: Optional[dict] = None) -> CaseEvidence:
        log = RetrievalLog()
        brief = self.s.briefs.get(req.campaign_id)
        unresolved: list[str] = []
        if brief:
            log.retrieved.append(RecordRef(kind="campaign", id=req.campaign_id))
        else:
            unresolved.append(req.campaign_id)

        unit_values = {t.ad_id: t.usd_per_outcome for t in spec.signed_terms
                       if t.effective_on is None or t.effective_on <= req.as_of}
        question_reflected = spec.incentive_basis is not None and spec.incentive_basis.basis == "already_reflected"
        applied = applied or {}
        scopes = self.list_case_scopes(req.case_id)
        candidates, ineligible_rows, limits = [], [], []
        for sc in scopes:
            log.retrieved.append(RecordRef(kind="scope", id=sc.scope_id))
            eligible = bool(sc.eligible)
            if not eligible:
                log.excluded.append(ExcludedRecord(kind="scope", id=sc.scope_id, reason="ineligible_scope",
                                                   detail=f"{sc.region} / {sc.audience}"))
            by_ad: dict[str, list[Delivery]] = {}
            for d in self.s.deliveries_by_scope.get(sc.scope_id, []):
                if d.delivery_date > req.as_of:
                    log.excluded.append(ExcludedRecord(kind="delivery", id=d.delivery_id, reason="delivery_after_cutoff",
                                                       detail=str(d.delivery_date)))
                    continue
                ad = self.s.ads.get(d.ad_id)
                if ad is None:
                    unresolved.append(d.ad_id)
                    continue
                if ad.ad_source != "campaign" or ad.campaign_id != req.campaign_id:
                    log.excluded.append(ExcludedRecord(kind="delivery", id=d.delivery_id, reason="peer_ad",
                                                       detail=f"{ad.ad_id} {ad.ad_source} {ad.campaign_id}"))
                    continue
                if eligible:
                    log.retrieved.append(RecordRef(kind="delivery", id=d.delivery_id))
                else:
                    log.excluded.append(ExcludedRecord(kind="delivery", id=d.delivery_id, reason="ineligible_scope"))
                by_ad.setdefault(d.ad_id, []).append(d)

            for ad_id in sorted(by_ad, key=_natural):
                ap = applied.get((sc.scope_id, ad_id))
                # DF / SPEC 13.5: column, then question, then the governing limit row
                sources = [(req.outcome_value_usd, False), (unit_values.get(ad_id), question_reflected),
                           (ap.contribution if ap else None, ap.incentive_reflected if ap else False)]
                stated = [(v, r) for v, r in sources if v is not None]
                uv, reflected = stated[0] if stated else (None, False)
                incentive = 0.0 if reflected else (req.incentive_cost_usd or 0.0)
                if not eligible:
                    ineligible_rows.append(self._pooled(req, by_ad[ad_id], uv, None, sc.scope_id, ad_id, incentive))
                    continue
                row = self._pooled(req, by_ad[ad_id], uv, log, sc.scope_id, ad_id, incentive)
                lim = self.get_ad_limits(sc.scope_id, ad_id, req.as_of)
                limits.append(lim)
                if lim.in_force:
                    log.retrieved.append(RecordRef(kind="ad-limit", id=lim.in_force.limit_id))
                for l in lim.superseded:
                    log.excluded.append(ExcludedRecord(kind="ad-limit", id=l.limit_id, reason="superseded",
                                                       detail=f"superseded by {lim.in_force.limit_id}"))
                for l in lim.future:
                    why = "not_yet_effective" if l.effective_on > req.as_of else "after_cutoff"
                    log.excluded.append(ExcludedRecord(kind="ad-limit", id=l.limit_id, reason=why,
                                                       detail=f"effective {l.effective_on}, reported {l.reported_on}"))
                cand = Candidate(
                    scope_id=sc.scope_id, ad_id=ad_id, region=sc.region, metric=row,
                    scope_cap=sc.max_spend_usd, ad_cap=lim.cap_usd,
                    ad_limit_id=lim.in_force.limit_id if lim.in_force else None,
                    unit_value=uv, incentive_per_outcome=incentive,
                    value_conflict=len({round(v, 4) for v, _ in stated}) > 1)
                if ap is not None:
                    cand = cand.model_copy(update={
                        "ad_cap": ap.cap_usd, "ad_limit_id": ap.limit_id, "block_price": ap.block_price,
                        "creative_requirements": ap.creative_requirements, "limit_problem": ap.problem})
                candidates.append(cand)

        comparisons = []
        for cid in self.list_comparisons(req.case_id, req.as_of):
            c = self.get_comparison(cid, req)
            if isinstance(c, ComparisonReadout):
                comparisons.append(c)
                log.retrieved.append(RecordRef(kind="ab-test", id=cid))
        for d in self.list_deliveries(case_id=req.case_id):
            for r in self.s.ab_by_delivery.get(d.delivery_id, []):
                if r["reported_on"] > req.as_of.isoformat():
                    log.excluded.append(ExcludedRecord(kind="ab-test", id=r["comparison_id"], reason="after_cutoff"))

        segments = {}
        for d in self.list_deliveries(case_id=req.case_id, as_of=req.as_of):
            segs = self.get_video_segments(d.delivery_id, req.as_of)
            if segs:
                segments[d.delivery_id] = segs
                log.retrieved.extend(RecordRef(kind="video-segment", id=s.segment_report_id) for s in segs)
            for r in self.s.segments_by_delivery.get(d.delivery_id, []):
                if r["reported_on"] > req.as_of.isoformat():
                    log.excluded.append(ExcludedRecord(kind="video-segment", id=r["segment_report_id"], reason="after_cutoff"))

        for rid in spec.referenced_ids:
            if self.s.id_kind(rid) is None:
                unresolved.append(rid)

        # de-duplicate the log while keeping order
        seen = set()
        log.retrieved = [r for r in log.retrieved if not ((r.kind, r.id) in seen or seen.add((r.kind, r.id)))]
        seen = set()
        log.excluded = [e for e in log.excluded if not ((e.kind, e.id, e.reason) in seen or seen.add((e.kind, e.id, e.reason)))]
        return CaseEvidence(
            request=req, brief=brief, scopes=scopes, candidates=candidates, ineligible_rows=ineligible_rows,
            limits=limits, comparisons=comparisons, video_segments=segments,
            unresolved_refs=sorted(set(unresolved)), retrieval=log)


def _natural(s: str):
    head, _, tail = s.rpartition("_")
    return (head, int(tail)) if tail.isdigit() else (s, 0)
