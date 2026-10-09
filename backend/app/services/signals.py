"""Linguistic signal analysis: surface-level pressure indicators.

These are measured, not predicted: counts and ratios computed directly from
the text, each mapped to a level with fixed, documented thresholds.
"""

from __future__ import annotations

import re
from collections import Counter

from app.services.preprocess import Document

STOPWORDS = set(
    """a an the and or but if of to in on at for from by with is are was were be been being it its this that
    these those i you he she we they me him her us them my your his our their mine yours not no do does did
    have has had will would can could should may might must shall as so than too very just also there here
    what which who whom when where why how all any both each few more most other some such only own same
    s t don now up down out over under again then once about into through during before after above below""".split()
)

IMPERATIVE_VERBS = set(
    """act buy call click tap visit verify update confirm send share forward pay transfer invest join sign register
    apply download install open reply respond contact submit enter provide claim grab order subscribe hurry
    don't dont stop start get make go check log login follow read watch try book complete give donate stay finish
    reset unlock activate redeem accept upgrade renew switch tell spread""".split()
)

CTA_RE = re.compile(
    r"\b(click\s+(here|the\s+link|below|now)|tap\s+(here|the\s+link|below)|call\s+(now|us|this\s+number)|"
    r"sign\s+up|register\s+now|buy\s+now|order\s+now|shop\s+now|apply\s+now|join\s+now|download\s+now|"
    r"reply\s+(now|yes|stop)|visit\s+(our|the|this)|log\s*in\s+(now|here|to)|verify\s+(now|your)|"
    r"using\s+the\s+link|link\s+below|claim\s+(now|your))\b",
    re.I,
)
URGENCY_WORDS = re.compile(r"\b(urgent|immediately|now|today|tonight|asap|hurry|quick(ly)?|expires?|deadline|soon|instantly)\b", re.I)
THREAT_WORDS = re.compile(r"\b(blocked|suspended|terminated|locked|arrest|legal|penalt\w*|fine|consequences|lose|closed|deactivated|seized|police)\b", re.I)
CERTAINTY_WORDS = re.compile(r"\b(always|never|guarantee\w*|definitely|certainly|absolutely|undeniabl\w+|everyone|nobody|100%|proven|obviously|clearly)\b", re.I)
HEDGE_WORDS = re.compile(r"\b(maybe|perhaps|might|possibly|could|i think|probably|seems?)\b", re.I)
SECOND_PERSON = {"you", "your", "you're", "yours", "yourself"}


def _level(value: float, low: float, med: float, high: float) -> str:
    if value >= high:
        return "high"
    if value >= med:
        return "medium"
    if value >= low:
        return "low"
    return "none"


def detect_repetition(doc: Document) -> tuple[float, list[tuple[int, int, str]]]:
    """Return (score in [0,1], evidence spans) for repeated content words/phrases."""
    content = [t for t in doc.tokens if t.lower not in STOPWORDS and len(t.lower) > 2 and not t.lower.isdigit()]
    counts = Counter(t.lower for t in content)
    n = max(len(content), 1)
    spans: list[tuple[int, int, str]] = []
    score = 0.0
    repeated = {w: c for w, c in counts.items() if c >= 3 or (c >= 2 and n <= 12)}
    for w, c in repeated.items():
        ratio = c / n
        score = max(score, min(1.0, (c - 1) * 0.2 + ratio))
        for t in content:
            if t.lower == w:
                spans.append((t.start, t.end, f"'{t.text}' is repeated {c} times, reinforcing the message through repetition."))
    # repeated bigrams, e.g. "buy now! buy now!"
    words = [t.lower for t in doc.tokens]
    bigrams = Counter(zip(words, words[1:]))
    for bg, c in bigrams.items():
        if c >= 2 and not (bg[0] in STOPWORDS and bg[1] in STOPWORDS):
            score = max(score, min(1.0, 0.35 + 0.15 * c))
    # repeated punctuation "!!!" or "???"
    for m in re.finditer(r"([!?])\1{2,}", doc.original):
        score = max(score, 0.4)
        spans.append((m.start(), m.end(), "Repeated punctuation exaggerates emotion or urgency."))
    if score < 0.4:
        return score, []
    spans.sort()
    return score, spans


def analyze_signals(doc: Document) -> tuple[list[dict], dict]:
    """Compute linguistic signals. Returns (signals for the report, raw metrics for the risk engine)."""
    text = doc.original
    words = doc.tokens
    n_words = max(len(words), 1)
    n_sent = max(len(doc.sentences), 1)

    caps_words = [t.text for t in words if len(t.text) >= 3 and t.text.isupper() and t.text.isalpha()]
    caps_ratio = len(caps_words) / n_words
    exclaims = text.count("!")
    exclaim_rate = exclaims / n_sent
    questions = text.count("?")

    imperatives = []
    for s in doc.sentences:
        first = re.match(r"[\"'(\s]*([A-Za-z']+)(\s+[A-Za-z']+)?", s.text)
        if not first:
            continue
        w1 = first.group(1).lower()
        w2 = (first.group(2) or "").strip().lower()
        if w1 in IMPERATIVE_VERBS or (w1 == "please" and w2 in IMPERATIVE_VERBS):
            imperatives.append(s.text[:60])
    imperative_ratio = len(imperatives) / n_sent

    ctas = [m.group() for m in CTA_RE.finditer(text)]
    urgency_hits = [m.group() for m in URGENCY_WORDS.finditer(text)]
    threat_hits = [m.group() for m in THREAT_WORDS.finditer(text)]
    certainty_hits = [m.group() for m in CERTAINTY_WORDS.finditer(text)]
    hedge_hits = [m.group() for m in HEDGE_WORDS.finditer(text)]
    second_person = sum(1 for t in words if t.lower in SECOND_PERSON)
    you_ratio = second_person / n_words
    rep_score, rep_spans = detect_repetition(doc)
    avg_sentence_len = len(words) / n_sent

    if doc.lang == "mr":
        from app.services.marathi import URGENCY_WORDS_MR, THREAT_WORDS_MR, CERTAINTY_WORDS_MR
        urgency_hits.extend(m.group() for m in URGENCY_WORDS_MR.finditer(text))
        threat_hits.extend(m.group() for m in THREAT_WORDS_MR.finditer(text))
        certainty_hits.extend(m.group() for m in CERTAINTY_WORDS_MR.finditer(text))

    urgency_density = min(1.0, len(urgency_hits) / max(n_words / 12, 1))
    threat_density = min(1.0, len(threat_hits) / max(n_words / 15, 1))
    certainty_density = min(1.0, max(0, len(certainty_hits) - 0.5 * len(hedge_hits)) / max(n_words / 15, 1))

    signals = [
        {
            "id": "capitalization", "name": "Capitalization", "value": round(caps_ratio, 3),
            "display": f"{len(caps_words)} ALL-CAPS word{'s' if len(caps_words) != 1 else ''}",
            "level": _level(caps_ratio if caps_words else 0, 0.01, 0.06, 0.15),
            "description": "Words written in capitals act like shouting and draw attention to pressure points.",
            "evidence": caps_words[:8],
        },
        {
            "id": "exclamation", "name": "Exclamation marks", "value": exclaims,
            "display": f"{exclaims} in {n_sent} sentence{'s' if n_sent != 1 else ''}",
            "level": _level(exclaim_rate, 0.2, 0.5, 1.0) if exclaims else "none",
            "description": "Frequent exclamation marks raise emotional intensity.",
            "evidence": [],
        },
        {
            "id": "imperatives", "name": "Commands", "value": len(imperatives),
            "display": f"{len(imperatives)} imperative sentence{'s' if len(imperatives) != 1 else ''}",
            "level": _level(imperative_ratio, 0.2, 0.4, 0.7) if imperatives else "none",
            "description": "Sentences that start with a verb directly instruct the reader.",
            "evidence": imperatives[:5],
        },
        {
            "id": "call_to_action", "name": "Calls to action", "value": len(ctas),
            "display": f"{len(ctas)} call{'s' if len(ctas) != 1 else ''} to action",
            "level": _level(len(ctas), 1, 2, 3),
            "description": "Explicit prompts to click, call, buy or reply.",
            "evidence": ctas[:5],
        },
        {
            "id": "urgency_words", "name": "Time-pressure words", "value": len(urgency_hits),
            "display": f"{len(urgency_hits)} time-pressure word{'s' if len(urgency_hits) != 1 else ''}",
            "level": _level(urgency_density, 0.15, 0.4, 0.7) if urgency_hits else "none",
            "description": "Words such as 'now', 'today' or 'immediately' compress decision time.",
            "evidence": list(dict.fromkeys(h.lower() for h in urgency_hits))[:6],
        },
        {
            "id": "threat_words", "name": "Threat vocabulary", "value": len(threat_hits),
            "display": f"{len(threat_hits)} threat-related word{'s' if len(threat_hits) != 1 else ''}",
            "level": _level(threat_density, 0.15, 0.4, 0.7) if threat_hits else "none",
            "description": "Vocabulary associated with penalties, loss or enforcement.",
            "evidence": list(dict.fromkeys(h.lower() for h in threat_hits))[:6],
        },
        {
            "id": "certainty", "name": "Absolute certainty", "value": len(certainty_hits),
            "display": f"{len(certainty_hits)} absolute term{'s' if len(certainty_hits) != 1 else ''}, {len(hedge_hits)} hedge{'s' if len(hedge_hits) != 1 else ''}",
            "level": _level(certainty_density, 0.15, 0.4, 0.7) if certainty_hits else "none",
            "description": "Absolute terms with few hedges signal overconfidence.",
            "evidence": list(dict.fromkeys(h.lower() for h in certainty_hits))[:6],
        },
        {
            "id": "second_person", "name": "Direct address", "value": round(you_ratio, 3),
            "display": f"{second_person} 'you/your' reference{'s' if second_person != 1 else ''}",
            "level": _level(you_ratio, 0.05, 0.1, 0.16) if second_person else "none",
            "description": "Heavy use of 'you' makes the message feel personally targeted.",
            "evidence": [],
        },
        {
            "id": "repetition", "name": "Repetition", "value": round(rep_score, 3),
            "display": "Repeated words or phrases" if rep_spans else "No notable repetition",
            "level": _level(rep_score, 0.4, 0.55, 0.75) if rep_spans else "none",
            "description": "Repeating words, phrases or punctuation reinforces a claim or emotion.",
            "evidence": list(dict.fromkeys(doc.original[s:e] for s, e, _ in rep_spans))[:6],
        },
        {
            "id": "sentence_length", "name": "Average sentence length", "value": round(avg_sentence_len, 1),
            "display": f"{avg_sentence_len:.1f} words / sentence",
            "level": "none",
            "description": "Short, punchy sentences are common in pressure messaging; reported for context only.",
            "evidence": [],
        },
    ]

    level_val = {"none": 0.0, "low": 0.33, "medium": 0.66, "high": 1.0}
    pressure_ids = ["capitalization", "exclamation", "imperatives", "call_to_action"]
    linguistic_pressure = sum(level_val[s["level"]] for s in signals if s["id"] in pressure_ids) / len(pressure_ids)

    metrics = {
        "caps_ratio": caps_ratio,
        "exclaims": exclaims,
        "imperatives": len(imperatives),
        "ctas": len(ctas),
        "urgency_density": urgency_density,
        "threat_density": threat_density,
        "certainty_density": certainty_density,
        "repetition_score": rep_score,
        "repetition_spans": rep_spans,
        "linguistic_pressure": linguistic_pressure,
        "you_ratio": you_ratio,
    }
    return signals, metrics
