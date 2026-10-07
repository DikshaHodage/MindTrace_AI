"""Transparent 0-100 influence / manipulation risk score.

score = sum(component_raw * component_weight) + documented combination
adjustments, clipped to [0, 100]. Every component and adjustment is returned
with the report so the score can be audited. No randomness is involved.
"""

from __future__ import annotations

from app.data.techniques import TECHNIQUE_INDEX

WEIGHTS = {
    "manipulation": 35,
    "emotional_pressure": 15,
    "sensitive_action": 15,
    "urgency": 10,
    "threat": 10,
    "url": 10,
    "linguistic": 5,
}
NAMES = {
    "manipulation": "Manipulation techniques",
    "emotional_pressure": "Emotional pressure",
    "sensitive_action": "Sensitive requested action",
    "urgency": "Urgency",
    "threat": "Threat / fear signals",
    "url": "Suspicious URL indicators",
    "linguistic": "Linguistic pressure",
}
ACTION_SENSITIVITY = {
    "DISCLOSE": 1.0, "PAY": 0.9, "INVEST": 0.8, "DOWNLOAD": 0.6, "CLICK": 0.5, "BUY": 0.4, "CONTACT": 0.4,
    "SHARE": 0.3, "COMPLY": 0.3, "BELIEVE": 0.3, "RESPOND": 0.2, "NONE": 0.0,
}
SENSITIVE_INTENTS = {"request_credentials": 1.0, "request_personal_info": 0.9, "request_money": 0.9, "threaten": 0.7}

LEVELS = [
    (20, "LOW", "Few or no influence signals"),
    (40, "MODERATE", "Some persuasion signals"),
    (60, "ELEVATED", "Meaningful influence pressure"),
    (80, "HIGH", "Multiple strong influence signals"),
    (100, "CRITICAL", "Strong combination of high-risk signals"),
]


def level_for(score: int) -> tuple[str, str]:
    for upper, name, meaning in LEVELS:
        if score <= upper:
            return name, meaning
    return LEVELS[-1][1], LEVELS[-1][2]


def compute_risk(techniques: list[dict], emotion: dict, intent: dict, action: dict, urls: list[dict], metrics: dict, text: str) -> dict:
    tech = {t["id"]: t["confidence"] for t in techniques}

    # 1. manipulation: noisy-OR of confidence x technique severity
    p = 1.0
    for t in techniques:
        p *= 1 - t["confidence"] * TECHNIQUE_INDEX[t["id"]]["severity"]
    manipulation = 1 - p
    top_names = ", ".join(t["name"] for t in techniques[:3]) or "none"

    # 2. emotional pressure: intensity of emotions, damped when no technique targets them
    negative_or_arousing = [s for s in emotion["scores"] if s["emotion"] in ("fear", "guilt", "anger", "excitement", "sadness")]
    emo_raw = max((s["score"] for s in negative_or_arousing), default=0.0)
    emotional = 0.6 * emo_raw + 0.4 * emotion["intensity"]
    if emotion["intensity"] < 0.25:
        emotional *= 0.5

    # 3. sensitive action
    action_s = ACTION_SENSITIVITY.get(action["action"], 0) * action["confidence"]
    intent_s = SENSITIVE_INTENTS.get(intent["primary"], 0) * intent["confidence"]
    sensitive = max(action_s, intent_s)

    # 4. urgency, 5. threat
    urgency = max(tech.get("urgency", 0), 0.7 * metrics["urgency_density"])
    threat = max(tech.get("threat", 0), 0.85 * tech.get("fear_appeal", 0), 0.6 * metrics["threat_density"])

    # 6. URL
    url_raw = max((u["risk_score"] for u in urls), default=0) / 100
    url_reason = (
        f"Highest URL risk {int(url_raw * 100)}/100 across {len(urls)} link(s)" if urls else "No URLs present"
    )
    if not urls and action["action"] in ("CLICK", "DISCLOSE") and "link" in text.lower():
        url_raw = 0.3
        url_reason = "Refers to a link that is not shown, so its destination cannot be checked"

    # 7. linguistic pressure
    linguistic = metrics["linguistic_pressure"]

    raws = {
        "manipulation": (manipulation, f"{len(techniques)} technique(s) detected; strongest: {top_names}"),
        "emotional_pressure": (emotional, f"Emotional intensity {emotion['intensity']:.2f}; target emotion: {emotion['target_emotion_label']}"),
        "sensitive_action": (sensitive, f"Target action {action['action']} / intent '{intent['label']}'"),
        "urgency": (urgency, "Time pressure from urgency techniques and time-pressure vocabulary"),
        "threat": (threat, "Threats, fear appeals and penalty vocabulary"),
        "url": (url_raw, url_reason),
        "linguistic": (linguistic, "Capitals, exclamation marks, commands and calls to action"),
    }

    components = []
    total = 0.0
    for cid, weight in WEIGHTS.items():
        raw, reason = raws[cid]
        raw = max(0.0, min(1.0, raw))
        points = raw * weight
        total += points
        components.append({"id": cid, "name": NAMES[cid], "raw": round(raw, 3), "weight": weight, "points": round(points, 1), "reason": reason})

    adjustments = []
    if sensitive >= 0.5 and urgency >= 0.5:
        adjustments.append({"name": "Sensitive action under time pressure", "points": 8,
                            "detail": "Requests for money, data or investment combined with urgency are a classic scam pattern."})
    if tech.get("reward_appeal", 0) >= 0.5 and (intent["primary"] == "request_money" or action["action"] == "PAY"):
        adjustments.append({"name": "Pay-to-claim pattern", "points": 10,
                            "detail": "Asking for a payment in order to receive a prize or reward is the signature of advance-fee fraud."})
    if url_raw >= 0.6 and action["action"] in ("DISCLOSE", "CLICK", "PAY"):
        adjustments.append({"name": "Risky link with sensitive request", "points": 6,
                            "detail": "A suspicious link paired with a request to click, pay or share data is a common phishing pattern."})
    if sensitive >= 0.5 and threat >= 0.5:
        adjustments.append({"name": "Sensitive action under threat", "points": 5,
                            "detail": "Pairing a sensitive request with threats or fear raises the risk of coercion."})
    strong = [t for t in techniques if t["confidence"] >= 0.5]
    if len(strong) >= 4:
        adjustments.append({"name": "Stacked techniques", "points": 5,
                            "detail": f"{len(strong)} techniques with confidence >= 0.5 reinforce each other."})
    if not techniques and url_raw < 0.4:
        cap = 20.0
        if total > cap:
            adjustments.append({"name": "No manipulation techniques", "points": round(cap - total, 1),
                                "detail": "Without detected techniques the score is capped in the LOW band."})

    total += sum(a["points"] for a in adjustments)
    score = int(round(max(0.0, min(100.0, total))))
    level, meaning = level_for(score)
    return {"score": score, "level": level, "meaning": meaning, "components": components, "adjustments": adjustments}
