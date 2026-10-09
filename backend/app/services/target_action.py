"""Target action: what the message wants the reader to DO."""

from __future__ import annotations

import re

from app.services.preprocess import Document

ACTIONS = ["BUY", "CLICK", "SHARE", "DISCLOSE", "RESPOND", "INVEST", "DOWNLOAD", "CONTACT", "PAY", "COMPLY", "BELIEVE", "NONE"]

_RULES: dict[str, list[tuple[str, float]]] = {
    "BUY": [(r"\b(buy|purchase|order|shop|add\s+to\s+cart|checkout|grab\s+yours)\b", 0.65), (r"\b(\d{1,2}%\s+off|discount|sale)\b", 0.35), (r"\bswitch(ing)?\s+to\s+our\b", 0.5)],
    "INVEST": [(r"\b(invest\w*|buy(ing)?\s+(this\s+)?(stock|shares|crypto|coin|token)s?|trading\s+account|deposit\s+and\s+earn)\b", 0.75)],
    "CLICK": [(r"\b(click|tap)\b", 0.7), (r"\b(link\s+below|the\s+link|this\s+link|visit\s+(our|this|the))\b", 0.55)],
    "DISCLOSE": [
        (r"\b(verify|confirm|update|provide|share|enter|submit)\s+(your\s+)?(kyc|details|information|password|otp|pin|cvv|identity|account|card|aadhaa?r|pan|ssn)\b", 0.8),
        (r"\b(kyc|otp|password|cvv|pin\s+number|login\s+details)\b", 0.5),
    ],
    "PAY": [(r"\b(pay|send\s+(money|funds|\$|rs|₹)|transfer|wire|processing\s+fee|gift\s+cards?|donate)\b", 0.6)],
    "SHARE": [(r"\b(share|forward|repost|retweet|spread\s+the\s+word|tell\s+(your|all\s+your)\s+friends)\b", 0.7)],
    "RESPOND": [
        (r"\b(reply|respond|text\s+back|let\s+(me|us)\s+know|get\s+back\s+to)\b", 0.6),
        (r"\b(can|could|would)\s+you\s+(please\s+)?(send|share|tell|check|confirm|forward)\b", 0.5),
    ],
    "DOWNLOAD": [(r"\b(download|install|apk|open\s+the\s+attachment|attached\s+file)\b", 0.75)],
    "CONTACT": [(r"\b(call|whatsapp|contact|reach\s+out|dial|message\s+us)\b", 0.6), (r"\+?\d[\d\s-]{8,}\d", 0.4)],
    "COMPLY": [(r"\b(stay\s+late|finish\s+this|work\s+(late|overtime|the\s+weekend)|you\s+(should|must|need\s+to|would))\b", 0.55)],
    "BELIEVE": [(r"\b(everyone\s+knows|this\s+is\s+true|the\s+truth|anyone\s+who\s+disagrees|wake\s+up|trust\s+me|facts)\b", 0.6)],
}
_RE = {k: [(re.compile(p, re.I), w) for p, w in v] for k, v in _RULES.items()}

_INTENT_TO_ACTION = {
    "request_credentials": "DISCLOSE", "request_personal_info": "DISCLOSE", "request_money": "PAY",
    "make_purchase": "BUY", "click_link": "CLICK", "share_information": "SHARE",
    "change_behavior": "COMPLY", "recruit": "RESPOND", "request_information": "RESPOND",
}

_DESCRIPTIONS = {
    "BUY": ("Make a purchase", "Make an immediate purchase"),
    "INVEST": ("Make an investment", "Make an immediate investment"),
    "CLICK": ("Click a link", "Click the link right away"),
    "DISCLOSE": ("Disclose personal or account information", "Disclose personal or account information immediately"),
    "PAY": ("Send money or make a payment", "Send money or make a payment immediately"),
    "SHARE": ("Share or forward the content", "Share or forward the content quickly"),
    "RESPOND": ("Reply to the sender", "Reply to the sender right away"),
    "DOWNLOAD": ("Download a file or app", "Download a file or app immediately"),
    "CONTACT": ("Call or contact the sender", "Call or contact the sender immediately"),
    "COMPLY": ("Comply with a request to change behavior", "Comply with a request to change behavior right away"),
    "BELIEVE": ("Accept a claim without questioning it", "Accept a claim without questioning it"),
    "NONE": ("No specific action requested", "No specific action requested"),
}


def detect_target_action(doc: Document, intent: dict, techniques: list[dict], urls: list) -> dict:
    scores: dict[str, float] = {}
    evidence: list[str] = []
    for action, rules in _RE.items():
        p = 1.0
        for rx, w in rules:
            for m in rx.finditer(doc.norm):
                p *= 1 - w
                evidence.append(f"{action}: \"{doc.original[m.start():m.end()]}\"")
        scores[action] = 1 - p

    if doc.lang == "mr":
        from app.services.marathi import ACTION_RE as MR_ACTION
        for action, rules in MR_ACTION.items():
            p = 1.0
            for rx, w in rules:
                for m in rx.finditer(doc.original):
                    p *= 1 - w
                    evidence.append(f"{action}: \"{doc.original[m.start():m.end()]}\"")
            scores[action] = 1 - (1 - scores.get(action, 0)) * p

    mapped = _INTENT_TO_ACTION.get(intent["primary"])
    if mapped:
        scores[mapped] = 1 - (1 - scores[mapped]) * (1 - 0.6 * intent["confidence"])
    if urls:
        scores["CLICK"] = 1 - (1 - scores["CLICK"]) * 0.6
    # Investing is a more specific form of buying
    if scores["INVEST"] >= 0.5:
        scores["BUY"] *= 0.5
    # Disclosure is the riskier outcome of clicking a phishing link
    if scores["DISCLOSE"] >= 0.5 and scores["CLICK"] > 0:
        scores["DISCLOSE"] = min(0.97, scores["DISCLOSE"] + 0.1)

    ranked = sorted(((a, s) for a, s in scores.items()), key=lambda kv: -kv[1])
    action, conf = ranked[0]
    if conf < 0.3:
        action, conf = "NONE", 1 - conf

    urgent = any(t["id"] in ("urgency", "threat") and t["confidence"] >= 0.5 for t in techniques)
    description = _DESCRIPTIONS[action][1 if urgent else 0]

    return {
        "action": action,
        "description": description,
        "confidence": round(conf, 3),
        "secondary": [a for a, s in ranked[1:4] if s >= 0.4 and action != "NONE"],
        "evidence": list(dict.fromkeys(evidence))[:6],
    }
