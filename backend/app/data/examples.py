"""Curated demo examples (hand-written for the competition demo, not real messages)."""

from __future__ import annotations

import json

from app.utils.config import DATA_DIR

_FALLBACK = [
    {
        "id": "bank_phishing",
        "title": "Bank phishing",
        "category": "Scam",
        "text": "URGENT: Your bank account will be blocked today. Verify your KYC immediately using the link below.",
        "expected": ["Urgency", "Fear", "Authority", "Sensitive information request"],
    },
    {
        "id": "investment",
        "title": "Investment persuasion",
        "category": "Finance",
        "text": "Only smart investors are buying this stock. Don't miss this once-in-a-lifetime opportunity. Invest TODAY before prices go up!",
        "expected": ["FOMO", "Status", "Scarcity", "Urgency"],
    },
    {
        "id": "marketing",
        "title": "Marketing pressure",
        "category": "Advertising",
        "text": "Everyone is switching to our product. Don't be the only person missing out!",
        "expected": ["Social proof", "FOMO"],
    },
    {
        "id": "workplace",
        "title": "Workplace pressure",
        "category": "Workplace",
        "text": "If you really cared about the team, you would stay late and finish this tonight.",
        "expected": ["Guilt", "Social pressure"],
    },
    {
        "id": "social_media",
        "title": "Social-media persuasion",
        "category": "Social media",
        "text": "Everyone knows this is true. Anyone who disagrees clearly doesn't understand the facts.",
        "expected": ["Social pressure", "Certainty", "Status"],
    },
    {
        "id": "normal",
        "title": "Normal message",
        "category": "Benign",
        "text": "Your appointment is scheduled for Monday at 10 AM. Please arrive 10 minutes early.",
        "expected": ["Low risk", "Informational"],
    },
]


def load_examples() -> list[dict]:
    path = DATA_DIR / "sample" / "demo_examples.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return _FALLBACK
