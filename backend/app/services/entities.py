"""Named entity recognition.

Uses spaCy (en_core_web_sm) when installed, and always runs a regex extractor
for structured entities that matter for manipulation analysis (money, URLs,
phone numbers, e-mails, dates, percentages, known organisations).
"""

from __future__ import annotations

import logging
import re

from app.services.preprocess import Document, find_urls
from app.utils.config import ENABLE_SPACY

log = logging.getLogger("mindtrace.ner")

_nlp = None
_spacy_status = "not loaded"


def load_spacy() -> str:
    global _nlp, _spacy_status
    if ENABLE_SPACY == "0":
        _spacy_status = "disabled"
        return _spacy_status
    try:
        import spacy

        _nlp = spacy.load("en_core_web_sm", disable=["lemmatizer"])
        _spacy_status = "loaded (en_core_web_sm)"
    except ImportError:
        _spacy_status = "spaCy not installed - regex NER only"
    except Exception as exc:  # model not downloaded
        _spacy_status = f"spaCy model unavailable ({exc.__class__.__name__}) - regex NER only"
    return _spacy_status


def spacy_status() -> str:
    return _spacy_status


_MONTHS = r"jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?"
_PATTERNS: list[tuple[str, str]] = [
    ("EMAIL", r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
    ("MONEY", r"(?:[$€£₹]|\brs\.?\s?|\binr\s?|\busd\s?)\s?\d[\d,]*(?:\.\d+)?(?:\s?(?:k|m|bn|lakh|lakhs|crore|crores|million|billion))?\b|\b\d[\d,]*(?:\.\d+)?\s?(?:dollars|rupees|lakh|lakhs|crore|crores|usd|inr)\b"),
    ("PERCENT", r"\b\d+(?:\.\d+)?\s?%"),
    ("PHONE", r"(?<!\w)\+?\d{1,3}[\s-]?\(?\d{2,5}\)?[\s-]?\d{3,5}[\s-]?\d{3,5}(?!\w)"),
    ("TIME", r"\b\d{1,2}(?::\d{2})?\s?(?:am|pm|a\.m\.|p\.m\.)|\b\d{1,2}:\d{2}\b"),
    ("DATE", rf"\b(?:today|tomorrow|tonight|yesterday|this\s+(?:week|weekend|month)|next\s+(?:week|month|monday|tuesday|wednesday|thursday|friday|saturday|sunday)|monday|tuesday|wednesday|thursday|friday|saturday|sunday|midnight)\b|\b\d{{1,2}}[/-]\d{{1,2}}[/-]\d{{2,4}}\b|\b\d{{1,2}}(?:st|nd|rd|th)?\s+(?:{_MONTHS})\b|\b(?:{_MONTHS})\s+\d{{1,2}}(?:st|nd|rd|th)?\b"),
    ("DURATION", r"\b\d+\s+(?:hours?|hrs?|minutes?|mins?|days?|weeks?)\b"),
    ("ORG", r"\b(?:sbi|hdfc|icici|axis\s+bank|kotak|rbi|sebi|paytm|phonepe|google\s+pay|gpay|amazon|flipkart|paypal|netflix|apple|microsoft|google|facebook|meta|instagram|whatsapp|irs|fbi|income\s+tax\s+department|fedex|dhl|bluedart|india\s+post|uidai)\b"),
    ("ORG_CASED", r"\b[A-Z][A-Za-z&]+(?:\s+[A-Z][A-Za-z&]+)*\s+(?:Bank|Inc\.?|Ltd\.?|LLC|Corp\.?|Corporation|Pvt\.?\s+Ltd\.?|Technologies|Securities|Capital)\b"),
    ("ID_DOCUMENT", r"\b(?:kyc|aadhaa?r|pan\s+card|ssn|passport|otp|cvv|pin)\b"),
    ("FINANCIAL_ASSET", r"\b(?:stocks?|shares|crypto(?:currency)?|bitcoin|btc|ethereum|eth|nft|mutual\s+funds?|bonds?|forex)\b"),
]
# ORG_CASED relies on capitalisation, so it is the only case-sensitive pattern
_COMPILED = [
    ("ORG", re.compile(p)) if label == "ORG_CASED" else (label, re.compile(p, re.IGNORECASE))
    for label, p in _PATTERNS
]

_SPACY_KEEP = {"PERSON", "ORG", "GPE", "LOC", "PRODUCT", "NORP", "EVENT", "MONEY", "DATE", "TIME", "PERCENT"}


def extract_entities(doc: Document) -> list[dict]:
    text = doc.original
    found: list[dict] = []

    for url, s, e in find_urls(text):
        found.append({"text": url, "label": "URL", "start": s, "end": e})
    for label, rx in _COMPILED:
        for m in rx.finditer(text):
            value = m.group().strip()
            if not value:
                continue
            if label == "PHONE" and sum(c.isdigit() for c in value) < 8:
                continue
            found.append({"text": value, "label": label, "start": m.start(), "end": m.start() + len(value)})

    if _nlp is not None:
        try:
            for ent in _nlp(text[:5000]).ents:
                if ent.label_ in _SPACY_KEEP:
                    found.append({"text": ent.text, "label": ent.label_, "start": ent.start_char, "end": ent.end_char})
        except Exception as exc:  # pragma: no cover
            log.warning("spaCy NER failed: %s", exc)

    # remove overlaps: prefer earlier-listed (regex structured) entities, then longer spans
    priority = {"URL": 0, "EMAIL": 1, "MONEY": 2, "PHONE": 3, "PERCENT": 4}
    found.sort(key=lambda x: (priority.get(x["label"], 9), -(x["end"] - x["start"])))
    kept: list[dict] = []
    for ent in found:
        if all(ent["end"] <= k["start"] or ent["start"] >= k["end"] for k in kept):
            kept.append(ent)
    kept.sort(key=lambda x: x["start"])
    return kept
