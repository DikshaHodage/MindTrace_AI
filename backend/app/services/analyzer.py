"""Pipeline orchestrator.

USER MESSAGE -> preprocessing -> linguistic signals -> model scores ->
manipulation / emotion / intent -> entities -> target action -> URL analysis ->
risk engine -> explainable report
"""

from __future__ import annotations

import time

from app.ml.model_registry import registry
from app.services.emotion import analyze_emotion
from app.services.entities import extract_entities, spacy_status
from app.services.explainer import DISCLAIMER, build_explanation, build_profile
from app.services.intent import detect_intent
from app.services.manipulation import build_highlights, detect_techniques
from app.services.recommendations import build_recommendations
from app.services.preprocess import find_urls, preprocess
from app.services.risk_engine import compute_risk
from app.services.signals import analyze_signals
from app.services.target_action import detect_target_action
from app.services.url_analyzer import analyze_url

MAX_URLS = 10


def analyze_text(text: str) -> dict:
    t0 = time.perf_counter()
    doc = preprocess(text)

    signals, metrics = analyze_signals(doc)
    model_probs, model_source = registry.predict_techniques(text)
    techniques = detect_techniques(doc, metrics, model_probs, model_source)
    highlights = build_highlights(techniques)

    emotion = analyze_emotion(doc, techniques, registry.predict_emotion(text))
    urls = [analyze_url(u) for u, _, _ in find_urls(doc.original)[:MAX_URLS]]
    intent = detect_intent(doc, techniques, urls, registry.predict_intent(text))
    entities = extract_entities(doc)
    action = detect_target_action(doc, intent, techniques, urls)

    risk = compute_risk(techniques, emotion, intent, action, urls, metrics, text)
    explanation = build_explanation(techniques, intent, action, urls, risk, emotion)
    profile = build_profile(techniques, emotion, intent, action, risk, signals)
    recommendations = build_recommendations(risk, techniques, emotion, intent, action)

    return {
        "text": text,
        "char_count": len(text),
        "word_count": doc.word_count,
        "language": {"code": doc.lang, "name": "Marathi" if doc.lang == "mr" else "English"},
        "risk": risk,
        "techniques": techniques,
        "highlights": highlights,
        "emotion": emotion,
        "intent": intent,
        "target_action": action,
        "entities": entities,
        "signals": signals,
        "urls": urls,
        "profile": profile,
        "explanation": explanation,
        "recommendations": recommendations,
        "disclaimer": DISCLAIMER,
        "engine": {
            "rules": "active",
            "technique_model": model_source or "none (rules only)",
            "intent_model": "tfidf-baseline" if registry.intent_baseline is not None else "none (rules only)",
            "emotion_model": "transformer" if registry.emotion_transformer is not None else "lexicon",
            "ner": spacy_status(),
        },
        "processing_ms": round((time.perf_counter() - t0) * 1000, 1),
    }
