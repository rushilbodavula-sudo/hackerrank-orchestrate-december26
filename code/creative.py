"""S4 creative gate (SPEC §15): does one ad meet the creative requirements stated for it?

The model judges and cites; code checks each citation, can force `fails` from the
ad record (never `meets`), and combines the results. Only `meets` will be fundable.
"""
from __future__ import annotations

import hashlib
import json
import re
import struct
from pathlib import Path
from typing import Optional

import config
from agent import StructuredParser
from schemas import Ad, CreativeAnswer, RequirementKind
from store import DATASET_DIR
from validate import _norm

CACHE_DIR = config.CODE_DIR / ".cache" / "creative"
_CTA_LABELS = ["shop now", "learn more", "install now", "download", "sign up", "book now", "request a demo",
               "see details", "get directions", "check availability", "check trade-in value"]


def media_path(rel: str) -> Path:
    p = DATASET_DIR / rel
    return p if p.exists() else DATASET_DIR.parent / rel


def video_seconds(path: Path) -> float:
    b = path.read_bytes()
    i = b.find(b"mvhd")
    ts, d = struct.unpack(">II", b[i + 16:i + 24]) if b[i + 4] == 0 else struct.unpack(">IQ", b[i + 24:i + 36])
    return d / ts


def pre_checks(ad: Ad, requirements: list[str]) -> dict[int, str]:
    """Heuristics (SPEC §16.5) that can only force `fails`: {requirement number: why}."""
    images = sum(m.kind == "image" for m in ad.media)
    videos = sum(m.kind == "video" for m in ad.media)
    out: dict[int, str] = {}
    for n, req in enumerate(requirements, 1):
        t = _norm(req)
        if re.search(r"exactly one image", t) and (images, videos) != (1, 0):
            out[n] = f"requires exactly one image; ad has {images} images, {videos} videos"
        elif re.search(r"caption[- ]only|no attached image or video", t) and (images or videos):
            out[n] = f"requires no media; ad has {images} images, {videos} videos"
        else:
            named = [c for c in _CTA_LABELS if re.search(rf"\b{re.escape(c)}\b", t)]
            if len(named) == 1 and not re.search(r"\b(not|no|without)\b", t) and _norm(ad.cta or "") != named[0]:
                out[n] = f"names the '{named[0]}' action; ad's button is '{ad.cta}'"
    return out


def citation_problem(cited, ad: Ad, durations: dict[str, float]) -> Optional[str]:
    """None if the cited detail exists. It cannot check that the observation is true."""
    images = [Path(m.path).name for m in ad.media if m.kind == "image"]
    if cited.kind == "copy_line":
        return None if cited.text and _norm(cited.text) in _norm(ad.ad_copy or "") else "quoted copy is not in the ad copy"
    if cited.kind == "cta":
        return None if cited.text and _norm(cited.text) == _norm(ad.cta or "") else "quoted button is not the ad's button"
    if cited.kind == "timestamp":
        name = Path(cited.media_file or "").name
        if name not in durations:
            return "timestamp names no video of this ad"
        if cited.start_s is None or cited.end_s is None or not 0 <= cited.start_s < cited.end_s <= durations[name] + 0.5:
            return "timestamp outside the video"
    if cited.kind == "image":
        if cited.media_file and Path(cited.media_file).name not in images:
            return "image is not one of this ad's images"
        if cited.image_index is not None and not 1 <= cited.image_index <= len(images):
            return "image index outside the ad"
        if not cited.media_file and cited.image_index is None:
            return "image citation names no image"
    return None


def combine(answer: CreativeAnswer, ad: Ad, requirements: list[str]) -> dict:
    """Checked per-requirement results and the overall verdict (computed here, not by the model)."""
    durations = {Path(m.path).name: video_seconds(media_path(m.path)) for m in ad.media if m.kind == "video"}
    forced = pre_checks(ad, requirements)
    by_no = {r.requirement_no: r for r in answer.results}
    results = []
    for n, req in enumerate(requirements, 1):
        r = by_no.get(n)
        verdict, cited, note = "cannot_determine", [], "not answered"
        if r is not None and not answer.parse_failed:
            verdict, cited, note = r.verdict, [c.model_dump(exclude_none=True) for c in r.cited], ""
            problems = [p for p in (citation_problem(c, ad, durations) for c in r.cited) if p]
            if verdict != "cannot_determine" and (not r.cited or problems):
                note = f"model said {verdict}; " + ("no citation" if not r.cited else "; ".join(problems))
                verdict = "cannot_determine"
        model_verdict = r.verdict if r is not None else None
        if n in forced:
            verdict, note = "fails", "pre-check: " + forced[n]
        results.append({"no": n, "requirement": req, "verdict": verdict, "model_verdict": model_verdict,
                        "cited": cited, "note": note})
    verdicts = [r["verdict"] for r in results]
    overall = "fails" if "fails" in verdicts else "meets" if results and set(verdicts) == {"meets"} else "cannot_determine"
    return {"ad_id": ad.ad_id, "overall": overall, "results": results}


class CreativeJudge(StructuredParser):
    PROMPT, MODEL_CLS, STAGE = "verify_creative.md", CreativeAnswer, "creative"
    MEDIA_RESOLUTION = "MEDIA_RESOLUTION_HIGH"  # DF-S4

    def default_cache_dir(self) -> Path:
        return CACHE_DIR

    def judge(self, case_id: str, ad: Ad, requirements: list[str]) -> dict:
        from google.genai import types
        listed = "\n".join(f"{n}. {r}" for n, r in enumerate(requirements, 1))
        names = [Path(m.path).name for m in ad.media]
        user: list = [f"<ad_copy>\n{ad.ad_copy or ''}\n</ad_copy>\n<cta>{ad.cta or '(no button)'}</cta>\n"
                      f"<requirements>\n{listed}\n</requirements>\n"
                      f"Media files: {', '.join(names) if names else '(this ad has no media)'}"]
        digest = hashlib.sha256()
        for m, name in zip(ad.media, names):
            data = media_path(m.path).read_bytes()
            digest.update(data)
            user += [f"Media file {name} ({m.kind}):",
                     types.Part.from_bytes(data=data, mime_type="video/mp4" if m.kind == "video" else "image/jpeg")]
        key = json.dumps([digest.hexdigest(), ad.ad_copy, ad.cta, requirements, self.MEDIA_RESOLUTION])
        outcome = self._cached(case_id, key, user)
        out = combine(outcome.spec, ad, requirements)
        out["parse_failed"] = outcome.spec.parse_failed
        out["errors"] = outcome.errors
        return out


CLASSIFIER_MODELS = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]


class RequirementClassifier(StructuredParser):
    """D25: is this sentence a checkable property of the creative's content?"""
    PROMPT, MODEL_CLS, STAGE = "classify_requirement.md", RequirementKind, "classify_requirement"

    def default_cache_dir(self) -> Path:
        return config.CODE_DIR / ".cache" / "reqkind"

    def kind(self, case_id: str, sentence: str) -> str:
        s = " ".join(sentence.split())
        out = self._cached(case_id, s, f"<sentence>\n{s}\n</sentence>\n\nReturn the JSON object.").spec
        return "content_property" if out.parse_failed else out.kind   # unknown keeps gating (fail closed)


# A sentence whose whole obligation is that something stay the same cannot be judged from one version (D25)
_ONLY_UNCHANGED = re.compile(r"^(the )?[\w' ]+( and [\w' ]+)? (must |should )?(stay|stays|remain|remains) unchanged\.?$", re.I)


def gates(classifiers: list, case_id: str, sentence: str) -> bool:
    """A sentence stops gating if it only says something stays unchanged, or if every classifier says it
    is not a content property."""
    if _ONLY_UNCHANGED.match(" ".join(sentence.split())):
        return False
    return any(c.kind(case_id, sentence) == "content_property" for c in classifiers)

