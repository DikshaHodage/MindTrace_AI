"""Likely-intent and domain detection (rules + optional TF-IDF classifier)."""

from __future__ import annotations

import re
from typing import Optional

from app.services.preprocess import Document

INTENT_LABELS = {
    "request_information": "Request information",
    "request_money": "Request money",
    "request_credentials": "Request credentials",
    "request_personal_info": "Request personal information",
    "make_purchase": "Make a purchase",
    "click_link": "Click a link",
    "share_information": "Share information",
    "change_behavior": "Change behavior",
    "persuade": "Persuade",
    "inform": "Inform",
    "entertain": "Entertain",
    "threaten": "Threaten",
    "recruit": "Recruit",
    "promote": "Promote",
}

_INTENT_NOUN = {
    "request_information": "information request", "request_money": "payment request",
    "request_credentials": "credential request", "request_personal_info": "personal-data request",
    "make_purchase": "purchase push", "click_link": "link-click request", "share_information": "share request",
    "change_behavior": "behavior-change request", "persuade": "persuasion", "inform": "information",
    "entertain": "entertainment", "threaten": "intimidation", "recruit": "recruitment", "promote": "promotion",
}

_INTENT_RULES: dict[str, list[tuple[str, float]]] = {
    "request_information": [
        (r"\b(can|could|would)\s+you\s+(please\s+)?(send|share|tell|let\s+me\s+know|check|confirm|give|forward|explain|clarify)\b", 0.65),
        (r"\b(let\s+me\s+know|any\s+updates?|what\s+time|when\s+(is|are|will)|do\s+you\s+know)\b", 0.5),
    ],
    "request_credentials": [
        (r"\b(password|passcode|otp|one[- ]time\s+password|pin|cvv|login\s+details|credentials|username)\b", 0.8),
        (r"\b(log\s*in|sign\s*in)\s+(to|with|now|here)\b", 0.55),
        (r"\bverify\s+your\s+(account|identity|login|card)\b", 0.6),
        (r"\b(reset|confirm)\s+your\s+password\b", 0.7),
    ],
    "request_personal_info": [
        (r"\bkyc\b", 0.75),
        (r"\b(aadhaa?r|pan\s+(card|number)|ssn|social\s+security|passport\s+(number|details)|date\s+of\s+birth|dob)\b", 0.8),
        (r"\b(personal|bank|account|card)\s+(details|information|info|number)\b", 0.65),
        (r"\bupdate\s+your\s+(details|information|profile|records|kyc)\b", 0.6),
        (r"\b(verify|confirm)\s+your\s+(details|information|identity|kyc|address)\b", 0.6),
    ],
    "request_money": [
        (r"\b(send|transfer|wire)\s+(me\s+|us\s+)?(money|funds|payment|\$|rs\.?|₹|inr)", 0.8),
        (r"\b(pay|payment|processing\s+fee|registration\s+fee|deposit|gift\s+cards?|upi|donat\w+)\b", 0.5),
        (r"\b(lend|loan)\s+me\b", 0.7),
    ],
    "make_purchase": [
        (r"\b(buy|purchase|order|shop|add\s+to\s+cart|checkout)\b", 0.55),
        (r"\b(\d{1,2}%\s+off|discount|sale|deal|coupon|promo\s+code)\b", 0.5),
    ],
    "click_link": [
        (r"\b(click|tap)\b", 0.6),
        (r"\b(link\s+below|the\s+link|this\s+link|following\s+link|visit\s+(our|this|the))\b", 0.55),
    ],
    "share_information": [
        (r"\b(share|forward|repost|retweet|spread\s+the\s+word|tell\s+(your|all\s+your)\s+friends)\b", 0.65),
    ],
    "change_behavior": [
        (r"\b(you\s+should|you\s+need\s+to|you\s+must|you\s+would)\s+(stay|stop|start|quit|change|work|finish|come|take)\b", 0.55),
        (r"\b(stay\s+late|work\s+(late|overtime|this\s+weekend)|finish\s+this\s+tonight)\b", 0.6),
        (r"\b(stop|quit)\s+\w+ing\b", 0.4),
    ],
    "persuade": [
        (r"\b(everyone\s+knows|the\s+truth|anyone\s+who\s+disagrees|wake\s+up|believe\s+(me|this)|facts?)\b", 0.55),
        (r"\b(invest|investors?|stock|crypto|shares|trading)\b", 0.5),
        (r"\b(don'?t\s+miss|opportunity|switching\s+to)\b", 0.4),
    ],
    "inform": [
        (r"\b(scheduled|appointment|meeting|reminder|please\s+note|fyi|update|notice|will\s+be\s+held|is\s+confirmed|has\s+been\s+(shipped|delivered|confirmed))\b", 0.55),
        (r"\b(arrive|attached|agenda|minutes|report|available)\b", 0.3),
    ],
    "entertain": [(r"\b(lol|haha+|lmao|joke|funny|meme|hilarious)\b", 0.7)],
    "threaten": [
        (r"\b(or\s+else|failure\s+to|legal\s+action|will\s+be\s+(blocked|suspended|terminated|arrested)|consequences|we\s+will\s+(report|take\s+action))\b", 0.65),
    ],
    "recruit": [
        (r"\b(join\s+(us|our|the)|we'?re\s+hiring|hiring\s+now|apply\s+now|work\s+from\s+home|become\s+a\s+(member|partner))\b", 0.65),
    ],
    "promote": [
        (r"\b(our\s+(new\s+)?(product|service|app|brand|platform)|introducing|new\s+launch|check\s+out|now\s+available)\b", 0.6),
        (r"\b(everyone\s+is\s+switching|best[- ]selling|try\s+it)\b", 0.45),
    ],
}
_INTENT_RE = {k: [(re.compile(p, re.I), w) for p, w in v] for k, v in _INTENT_RULES.items()}

_DOMAINS = {
    "banking": (r"\b(bank|account|kyc|card|otp|upi|atm|net\s*banking|debit|credit\s+card|ifsc)\b", "Banking"),
    "financial": (r"\b(invest\w*|stocks?|crypto\w*|bitcoin|returns?|profit\w*|trading|portfolio|shares|market|fund)\b", "Financial"),
    "commerce": (r"\b(product|buy|order|sale|discount|shop\w*|delivery|price|offer|brand|customers?)\b", "Commercial"),
    "workplace": (r"\b(team|manager|boss|deadline|project|office|meeting|colleagues?|client|stay\s+late|shift|hr)\b", "Workplace"),
    "social": (r"\b(truth|facts|agree|disagree|believe|vote|election|government|media|wake\s+up|people)\b", "Social / opinion"),
    "health": (r"\b(health|doctor|medicine|cure|weight|vaccine|disease|hospital|symptoms)\b", "Health"),
    "personal": (r"\b(family|friend|mom|dad|love|relationship|brother|sister)\b", "Personal"),
    "scheduling": (r"\b(appointment|scheduled|meeting|reservation|booking|arrive)\b", "Scheduling"),
}
_DOMAIN_RE = {k: (re.compile(p, re.I), label) for k, (p, label) in _DOMAINS.items()}


def detect_domain(doc: Document) -> tuple[str, str]:
    counts = {k: len(rx.findall(doc.norm)) for k, (rx, _) in _DOMAIN_RE.items()}
    best = max(counts, key=lambda k: counts[k])
    if counts[best] == 0:
        return "general", "General"
    # banking takes precedence over financial when both present (phishing context)
    if best == "financial" and counts["banking"] >= counts["financial"]:
        best = "banking"
    return best, _DOMAIN_RE[best][1]


def detect_intent(doc: Document, techniques: list[dict], urls: list, model_probs: Optional[dict[str, float]]) -> dict:
    tech = {t["id"]: t["confidence"] for t in techniques}
    scores: dict[str, float] = {}
    evidence: list[str] = []
    for intent, rules in _INTENT_RE.items():
        p = 1.0
        for rx, w in rules:
            for m in rx.finditer(doc.norm):
                p *= 1 - w
                evidence.append(f"{INTENT_LABELS[intent]}: \"{doc.original[m.start():m.end()]}\"")
        scores[intent] = 1 - p

    # ── Marathi intent patterns ────────────────────────────────────────
    if doc.lang == "mr":
        from app.services.marathi import INTENT_RE as MR_INTENT
        for intent, rules in MR_INTENT.items():
            p = 1.0
            for rx, w in rules:
                for m in rx.finditer(doc.original):
                    p *= 1 - w
                    evidence.append(f"{INTENT_LABELS.get(intent, intent)}: \"{doc.original[m.start():m.end()]}\"")
            scores[intent] = 1 - (1 - scores.get(intent, 0)) * p

    # technique-informed adjustments
    if "threat" in tech:
        scores["threaten"] = 1 - (1 - scores["threaten"]) * (1 - 0.8 * tech["threat"])
    persuasive = [tech.get(k, 0) for k in ("fomo", "social_proof", "status", "excessive_certainty", "flattery", "guilt")]
    if max(persuasive) > 0:
        scores["persuade"] = 1 - (1 - scores["persuade"]) * (1 - 0.6 * max(persuasive))
    if urls:
        scores["click_link"] = 1 - (1 - scores["click_link"]) * 0.5
    if "?" in doc.original and max(scores.values()) < 0.3:
        scores["request_information"] = max(scores["request_information"], 0.45)

    source = "rules"
    if model_probs:
        source = "rules+tfidf-baseline"
        for k in scores:
            if k in model_probs:
                scores[k] = 0.65 * scores[k] + 0.35 * model_probs[k]

    ranked = sorted(scores.items(), key=lambda kv: -kv[1])
    primary, conf = ranked[0]
    if conf < 0.2:
        primary, conf = "inform", max(conf, 0.3)

    # Specific requests (credentials/personal data/money) outrank generic intents when close
    sensitive = [k for k in ("request_credentials", "request_personal_info", "request_money") if scores[k] >= 0.5]
    if sensitive and primary not in sensitive:
        best_sensitive = max(sensitive, key=lambda k: scores[k])
        if scores[best_sensitive] >= conf - 0.25:
            primary, conf = best_sensitive, scores[best_sensitive]

    domain, domain_label = detect_domain(doc)
    prefix = "" if domain == "general" else domain_label.split(" /")[0] + " "
    summary = (prefix + _INTENT_NOUN[primary]).strip()
    summary = summary[0].upper() + summary[1:]

    return {
        "primary": primary,
        "label": INTENT_LABELS[primary],
        "summary": summary,
        "domain": domain_label,
        "confidence": round(conf, 3),
        "candidates": [{"intent": k, "label": INTENT_LABELS[k], "score": round(v, 3)} for k, v in ranked[:5] if v > 0.05],
        "evidence": list(dict.fromkeys(evidence))[:8],
        "source": source,
    }
