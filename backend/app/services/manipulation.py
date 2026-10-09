"""Multi-label manipulation technique detection (rules + optional ML model)."""

from __future__ import annotations

import re
from typing import Optional

from app.data.techniques import TECHNIQUES
from app.services.preprocess import Document

DETECTION_THRESHOLD = 0.35
MODEL_ONLY_THRESHOLD = 0.9  # model must be very sure to report without a matching phrase
RULE_WEIGHT, MODEL_WEIGHT = 0.7, 0.3

_COMPILED = {
    t["id"]: [(re.compile(rx, re.IGNORECASE), w, why) for rx, w, why in t["patterns"]]
    for t in TECHNIQUES
}


def _noisy_or(weights: list[float]) -> float:
    p = 1.0
    for w in weights:
        p *= 1.0 - w
    return min(0.97, 1.0 - p)


def _dedupe(evidence: list[dict]) -> list[dict]:
    """Within one technique keep the strongest evidence for overlapping spans."""
    evidence.sort(key=lambda e: (-e["weight"], e["start"]))
    kept: list[dict] = []
    for e in evidence:
        if all(e["end"] <= k["start"] or e["start"] >= k["end"] for k in kept):
            kept.append(e)
    kept.sort(key=lambda e: e["start"])
    return kept


def rule_evidence(doc: Document, metrics: dict) -> dict[str, list[dict]]:
    found: dict[str, list[dict]] = {}
    for tid, patterns in _COMPILED.items():
        ev = []
        for rx, w, why in patterns:
            for m in rx.finditer(doc.norm):
                s, e = m.start(), m.end()
                ev.append({"start": s, "end": e, "text": doc.original[s:e], "explanation": why, "weight": w})
        if tid == "repetition" and metrics.get("repetition_spans"):
            score = metrics["repetition_score"]
            ev = [{"start": s, "end": e, "text": doc.original[s:e], "explanation": why, "weight": round(score, 2)}
                  for s, e, why in metrics["repetition_spans"]]
        found[tid] = _dedupe(ev)

    if doc.lang == "mr":
        from app.services.marathi import TECHNIQUE_RE as MR_TECH
        for tid, patterns in MR_TECH.items():
            ev = found.get(tid, [])
            for rx, w, why in patterns:
                for m in rx.finditer(doc.original):
                    s, e = m.start(), m.end()
                    ev.append({"start": s, "end": e, "text": doc.original[s:e], "explanation": why, "weight": w})
            found[tid] = _dedupe(ev)

    return found


def detect_techniques(doc: Document, metrics: dict, model_probs: Optional[dict[str, float]], model_source: Optional[str]) -> list[dict]:
    evidence = rule_evidence(doc, metrics)
    results = []
    for t in TECHNIQUES:
        tid = t["id"]
        ev = evidence.get(tid, [])
        if tid == "repetition":
            rule = metrics.get("repetition_score", 0.0) if ev else 0.0
        else:
            rule = _noisy_or([e["weight"] for e in ev])
        model = model_probs.get(tid) if model_probs else None

        if model is None:
            conf, source = rule, "rules"
        elif rule > 0:
            conf, source = RULE_WEIGHT * rule + MODEL_WEIGHT * model, "rules+model"
            # agreement bonus: both layers confident
            if rule >= 0.5 and model >= 0.5:
                conf = min(0.97, conf + 0.05)
        elif model >= MODEL_ONLY_THRESHOLD:
            conf, source = 0.5 * model, "model"
        else:
            conf, source = 0.0, "rules"

        if conf < DETECTION_THRESHOLD:
            continue

        if ev:
            top = max(ev, key=lambda e: e["weight"])
            quoted = ", ".join(f"\"{e['text']}\"" for e in ev[:3])
            explanation = f"{top['explanation']} Evidence: {quoted}."
        else:
            explanation = (
                f"The {model_source or 'statistical'} model associates the overall wording with {t['name'].lower()}, "
                "but no specific trigger phrase was matched. Treat this as a weaker, unexplained signal."
            )
        results.append({
            "id": tid,
            "name": t["name"],
            "category": t["category"],
            "confidence": round(conf, 3),
            "rule_score": round(rule, 3),
            "model_score": round(model, 3) if model is not None else None,
            "source": source,
            "description": t["description"],
            "explanation": explanation,
            "evidence": ev,
        })
    results.sort(key=lambda r: -r["confidence"])
    return results


def build_highlights(techniques: list[dict]) -> list[dict]:
    highlights = []
    for t in techniques:
        for e in t["evidence"]:
            highlights.append({
                "start": e["start"], "end": e["end"], "text": e["text"],
                "technique_id": t["id"], "technique": t["name"],
                "confidence": t["confidence"], "explanation": e["explanation"],
            })
    highlights.sort(key=lambda h: (h["start"], -h["end"]))
    return highlights
