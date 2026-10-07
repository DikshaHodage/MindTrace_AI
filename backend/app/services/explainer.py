"""Explainability layer: grounded natural-language summary + communication profile.

All text is assembled from detected signals only. If a signal was not
detected it is never mentioned, so explanations cannot drift from evidence.
"""

from __future__ import annotations

SHORT = {
    "fomo": "fear of missing out", "urgency": "time pressure", "scarcity": "scarcity", "fear_appeal": "fear of loss",
    "guilt": "guilt", "flattery": "flattery", "social_proof": "social proof", "authority": "appeals to authority",
    "status": "status", "threat": "threats", "emotional_pressure": "emotional pressure", "repetition": "repetition",
    "excessive_certainty": "absolute certainty", "reward_appeal": "promised rewards",
    "personalization_pressure": "personal targeting",
}
CATEGORY_STYLE = {"Pressure": "Pressure-driven", "Emotional": "Emotion-driven", "Social": "Social / status-driven", "Linguistic": "Assertive"}

DISCLAIMER = (
    "MINDTRACE analyzes linguistic patterns. It does not know the sender's real intentions, and persuasive language is "
    "not automatically malicious. Scores are estimates that may contain false positives or negatives; use them to "
    "support, not replace, your own judgment."
)


READS_AS = {
    "inform": "informational", "request_information": "a request for information", "entertain": "light-hearted",
    "promote": "promotional", "persuade": "persuasive", "recruit": "a recruitment message",
}


def _join(items: list[str]) -> str:
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def build_explanation(techniques: list[dict], intent: dict, action: dict, urls: list[dict], risk: dict, emotion: dict | None = None) -> str:
    if not techniques:
        dominant = emotion.get("dominant", []) if emotion else []
        intensity = emotion.get("intensity", 0) if emotion else 0
        if dominant and intensity >= 0.3:
            emo_str = " and ".join(e.capitalize() for e in dominant[:2]).lower()
            base = f"No manipulation patterns were detected, but the message carries strong {emo_str}."
        else:
            base = f"No notable manipulation patterns were detected. The message reads as {READS_AS.get(intent['primary'], 'a ' + intent['label'].lower() + ' message')} with low influence pressure."
        if action["action"] != "NONE":
            base += f" It asks the reader to {action['description'][0].lower() + action['description'][1:]}."
    else:
        names = [SHORT[t["id"]] for t in techniques[:3]]
        verb = "uses" if len(names) == 1 else "combines"
        target = action["description"][0].lower() + action["description"][1:] if action["action"] != "NONE" else "accept its framing"
        base = f"The message {verb} {_join(names)} to encourage the reader to {target}."
        if len(techniques) > 3:
            extra = len(techniques) - 3
            base += " One further technique adds supporting pressure." if extra == 1 else f" {extra} further techniques add supporting pressure."
    risky_urls = [u for u in urls if u["risk_score"] >= 40]
    if risky_urls:
        u = max(risky_urls, key=lambda x: x["risk_score"])
        base += f" It contains a link to {u['domain'] or u['url']} with {len(u['indicators'])} suspicious indicator(s)."
    elif any(c["id"] == "url" and c["raw"] >= 0.3 for c in risk["components"]) and not urls:
        base += " It refers to a link whose destination is not visible and cannot be verified."
    return base


def build_profile(techniques: list[dict], emotion: dict, intent: dict, action: dict, risk: dict, signals: list[dict]) -> dict:
    tech = {t["id"]: t["confidence"] for t in techniques}
    comp = {c["id"]: c["raw"] for c in risk["components"]}

    cat_weight: dict[str, float] = {}
    for t in techniques:
        cat_weight[t["category"]] = cat_weight.get(t["category"], 0) + t["confidence"]
    if cat_weight:
        top = sorted(cat_weight, key=lambda c: -cat_weight[c])[:2]
        style = " + ".join(CATEGORY_STYLE[c].replace("-driven", "") if i == 0 and len(top) > 1 else CATEGORY_STYLE[c] for i, c in enumerate(top))
    else:
        style = "Informational / neutral"

    action_pressure = int(round(100 * min(1.0, 0.45 * comp["urgency"] + 0.35 * comp["sensitive_action"] + 0.2 * comp["linguistic"] + 0.2 * comp["threat"])))

    def has(*ids: str, minimum: float = 0.35) -> bool:
        return any(tech.get(i, 0) >= minimum for i in ids)

    if not techniques:
        strategy = "Communicate information without notable persuasive pressure."
    elif has("threat", "fear_appeal") and has("urgency") and comp["sensitive_action"] >= 0.5:
        strategy = "Alarm the reader with a threatened loss, then demand fast action before they can verify the sender."
    elif has("fomo", "scarcity", "reward_appeal", "status") and has("urgency", "scarcity", "fomo"):
        strategy = "Make the opportunity feel exclusive and fleeting so the reader commits before evaluating it."
    elif has("guilt", "emotional_pressure"):
        strategy = "Use obligation and emotional cost to make refusing feel wrong."
    elif has("social_proof", "excessive_certainty", "status") and action["action"] in ("BELIEVE", "SHARE", "NONE"):
        strategy = "Make agreement feel like the default and disagreement feel uninformed."
    elif has("social_proof", "fomo"):
        strategy = "Suggest that everyone else is already acting so the reader follows the crowd."
    elif has("authority"):
        strategy = "Borrow institutional credibility so the request is not questioned."
    elif has("reward_appeal", "flattery", "personalization_pressure"):
        strategy = "Lower the reader's guard with rewards, compliments or a sense of being specially chosen."
    else:
        strategy = "Use " + _join([SHORT[t["id"]] for t in techniques[:2]]) + " to steer the reader's decision."

    sig = {s["id"]: s["level"] for s in signals}
    if has("threat", "fear_appeal") and has("urgency"):
        tone = "Urgent and alarming"
    elif has("reward_appeal", "fomo", "scarcity", "status"):
        tone = "Hype / high-pressure promotional"
    elif has("guilt", "emotional_pressure"):
        tone = "Emotionally loaded"
    elif has("excessive_certainty", "social_proof"):
        tone = "Assertive / dismissive of doubt"
    elif sig.get("capitalization") in ("medium", "high") or sig.get("exclamation") in ("medium", "high"):
        tone = "Emphatic"
    elif emotion.get("intensity", 0) >= 0.4 and emotion.get("dominant"):
        top_emo = emotion["dominant"][0].capitalize()
        tone = f"Emotionally charged ({top_emo.lower()})"
    else:
        tone = "Neutral / informational"

    return {
        "influence_style": style,
        "emotional_intensity": int(round(100 * emotion["intensity"])),
        "action_pressure": action_pressure,
        "likely_strategy": strategy,
        "target_behavior": action["description"],
        "tone": tone,
    }
