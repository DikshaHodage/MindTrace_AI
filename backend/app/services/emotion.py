"""Emotion analysis.

Two views are combined:
* expressed - emotion words present in the text (lexicon, optionally blended
  with a pretrained transformer when enabled)
* targeted  - emotions the detected techniques are designed to evoke in the
  reader (e.g. FOMO targets fear + excitement)
"""

from __future__ import annotations

import re
from typing import Optional

from app.data.techniques import TECHNIQUE_INDEX
from app.services.preprocess import Document

EMOTIONS = ["fear", "excitement", "anger", "sadness", "guilt", "trust", "joy", "surprise"]

_LEXICON = {
    "fear": r"afraid|scared|fear\w*|risk\w*|danger\w*|threat\w*|blocked|suspended|locked|lose|losing|loss|hacked|compromised|fraud\w*|warning|alert|worr\w+|panic|emergency|penalt\w+|arrest\w*|legal action|too late|frozen|terminated|deactivated|unauthori[sz]ed|regret",
    "excitement": r"amazing|incredible|exciting|huge|massive|skyrocket\w*|opportunit\w+|win|winner|won|jackpot|congratulations|exclusive|profit\w*|returns?|rich|wow|unbelievable|once-in-a-lifetime|boom|best|bonus|free|prize|deal",
    "anger": r"angry|outrag\w+|furious|hate|disgust\w*|unacceptable|ridiculous|idiot\w*|stupid|betray\w*|sick of|fed up|liars?|corrupt",
    "sadness": r"sad|sorry|unfortunately|heartbroken|devastated|lonely|suffer\w*|cry|crying|tears|grief|miss you|hopeless|helpless",
    "guilt": r"guilt\w*|ashamed|owe|let (?:\w+ )?down|disappoint\w*|selfish|fault|blame|if you really cared|ungrateful|least you could",
    "trust": r"official\w*|verified|secure\w*|safe|guarantee\w*|trusted|certified|authentic|genuine|approved|reliable|kyc|support team",
    "joy": r"happy|glad|delighted|love|enjoy|great|wonderful|thank\w*|pleased|celebrat\w+|welcome|excited to",
    "surprise": r"surpris\w+|shocking|you won'?t believe|suddenly|unexpected\w*|breaking|can'?t believe",
}
_LEX_RE = {e: re.compile(rf"\b(?:{p})\b", re.IGNORECASE) for e, p in _LEXICON.items()}

# Map Hugging Face emotion model labels onto our emotion set
_HF_MAP = {"anger": "anger", "disgust": "anger", "fear": "fear", "joy": "joy", "sadness": "sadness", "surprise": "surprise"}


def analyze_emotion(doc: Document, techniques: list[dict], hf_scores: Optional[dict[str, float]] = None) -> dict:
    n_words = max(doc.word_count, 1)
    scale = max(1.0, n_words / 25)  # longer texts need more hits for the same score

    expressed = {}
    for emo, rx in _LEX_RE.items():
        hits = len(rx.findall(doc.norm))
        expressed[emo] = min(1.0, (hits / scale) * 0.3)

    source = "lexicon+techniques"
    if hf_scores:
        source = "transformer+lexicon+techniques"
        for label, score in hf_scores.items():
            emo = _HF_MAP.get(label)
            if emo:
                expressed[emo] = max(expressed[emo], 0.5 * expressed[emo] + 0.5 * score)

    targeted = {e: 0.0 for e in EMOTIONS}
    for t in techniques:
        for emo in TECHNIQUE_INDEX[t["id"]].get("target_emotions", []):
            contrib = t["confidence"] * 0.85
            targeted[emo] = 1 - (1 - targeted[emo]) * (1 - contrib)

    scores = []
    for emo in EMOTIONS:
        combined = 1 - (1 - expressed[emo]) * (1 - targeted[emo])
        scores.append({"emotion": emo, "score": round(combined, 3), "expressed": round(expressed[emo], 3), "targeted": round(targeted[emo], 3)})
    scores.sort(key=lambda s: -s["score"])

    dominant = [s["emotion"] for s in scores if s["score"] >= 0.3][:3]
    target_sorted = sorted(EMOTIONS, key=lambda e: -targeted[e])
    target_names = [e for e in target_sorted if targeted[e] >= 0.3][:2]
    label = " + ".join(e.capitalize() for e in target_names) if target_names else (
        dominant[0].capitalize() if dominant else "Neutral")

    top = [s["score"] for s in scores[:3]]
    intensity = (0.6 * top[0] + 0.4 * (sum(top) / len(top))) if top else 0.0
    return {
        "scores": scores,
        "dominant": dominant,
        "target_emotion_label": label,
        "intensity": round(intensity, 3),
        "source": source,
    }
