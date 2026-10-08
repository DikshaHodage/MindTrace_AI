"""Actionable recommendations based on analysis results.

Generates context-aware advice on how to respond to a message based on
detected techniques, risk level, emotions, intent, and target action.
"""

from __future__ import annotations

RISK_ADVICE = {
    "CRITICAL": {
        "urgency": "critical",
        "summary": "This message shows strong signs of manipulation or a scam. Do not act on it.",
        "primary_action": "Do not respond, click any links, or share any information.",
    },
    "HIGH": {
        "urgency": "high",
        "summary": "This message uses significant persuasion pressure. Proceed with extreme caution.",
        "primary_action": "Pause before taking any action. Verify the sender through an independent channel.",
    },
    "ELEVATED": {
        "urgency": "moderate",
        "summary": "This message contains notable persuasion patterns. Stay alert.",
        "primary_action": "Take time to evaluate the request objectively before responding.",
    },
    "MODERATE": {
        "urgency": "low",
        "summary": "Mild persuasion signals detected. Likely not harmful, but stay aware.",
        "primary_action": "Consider the request on its merits without feeling pressured.",
    },
    "LOW": {
        "urgency": "minimal",
        "summary": "No significant manipulation detected. This appears to be a normal message.",
        "primary_action": "Respond naturally based on the content of the message.",
    },
}

TECHNIQUE_RESPONSES: dict[str, dict] = {
    "threat": {
        "tip": "Threats are designed to bypass rational thought. A legitimate organization rarely threatens you via message.",
        "do": "Screenshot the message as evidence. Report it to relevant authorities if the threat involves violence or illegal activity.",
        "dont": "Do not comply with demands made under threat. Do not engage or escalate.",
    },
    "fear_appeal": {
        "tip": "Fear-based messages create artificial urgency to stop you from verifying the claim.",
        "do": "Contact the organization directly using a known phone number or official website (not links in the message).",
        "dont": "Do not click links, share passwords, or provide personal details in response to fear-inducing messages.",
    },
    "urgency": {
        "tip": "Artificial time pressure is the most common tactic in scams. Legitimate requests allow reasonable response time.",
        "do": "Deliberately slow down. Set the message aside for at least an hour before acting.",
        "dont": "Do not let a countdown or deadline override your judgment.",
    },
    "guilt": {
        "tip": "Guilt-tripping shifts responsibility unfairly onto you. Your boundaries are valid.",
        "do": "Acknowledge the other person's feelings without accepting blame. Set clear boundaries.",
        "dont": "Do not apologize for having boundaries or agree to something out of guilt alone.",
    },
    "emotional_pressure": {
        "tip": "Emotional manipulation exploits empathy. Genuine requests respect your ability to say no.",
        "do": "Validate the emotion expressed but evaluate the request separately from the emotional appeal.",
        "dont": "Do not make commitments while feeling emotionally overwhelmed.",
    },
    "fomo": {
        "tip": "Fear of missing out is manufactured. If an opportunity is real, it will not vanish the moment you pause to think.",
        "do": "Research the opportunity independently. Ask: would I want this if there was no time limit?",
        "dont": "Do not invest, sign up, or purchase anything based solely on the fear of missing out.",
    },
    "scarcity": {
        "tip": "Artificial scarcity creates panic buying. Real limited offers do not need aggressive messaging.",
        "do": "Verify the scarcity claim. Check competitor pricing and availability.",
        "dont": "Do not rush a purchase just because you are told stock is low.",
    },
    "social_proof": {
        "tip": "Claims like 'everyone is doing it' are often unverifiable or exaggerated.",
        "do": "Look for independent reviews and verified statistics rather than trusting the sender's claims.",
        "dont": "Do not assume popularity equals quality or safety.",
    },
    "authority": {
        "tip": "Legitimate authorities rarely contact you through informal channels demanding immediate action.",
        "do": "Verify the sender's identity through official channels. Check badge numbers, reference codes, or department names independently.",
        "dont": "Do not comply with authority claims from unverified sources.",
    },
    "flattery": {
        "tip": "Excessive compliments before a request are a softening tactic, not genuine appreciation.",
        "do": "Focus on the actual request being made, separate from the flattery.",
        "dont": "Do not let compliments cloud your evaluation of what is being asked.",
    },
    "reward_appeal": {
        "tip": "If something sounds too good to be true, it almost certainly is. Unsolicited prizes are a classic scam.",
        "do": "Ask yourself: did I enter a competition or sign up for this? If not, it is likely a scam.",
        "dont": "Do not pay fees to 'claim' a prize. Do not share bank details for reward deposits.",
    },
    "status": {
        "tip": "Exclusivity claims ('only for the elite', 'top 1%') are designed to bypass critical thinking through ego.",
        "do": "Evaluate the opportunity as if the exclusivity language were removed entirely.",
        "dont": "Do not let status appeals inflate the perceived value of an offer.",
    },
    "excessive_certainty": {
        "tip": "Absolute claims ('guaranteed', '100% risk-free') are red flags. Nothing in life is truly risk-free.",
        "do": "Ask for evidence, disclaimers, and terms. Look for what is not being said.",
        "dont": "Do not accept guarantees at face value, especially for financial products.",
    },
    "personalization_pressure": {
        "tip": "Messages claiming you were 'specially selected' are usually sent to thousands of people.",
        "do": "Treat the message as a mass communication, not a personal invitation.",
        "dont": "Do not feel obligated because the message uses your name or claims special selection.",
    },
    "repetition": {
        "tip": "Repeating the same point is a psychological pressure tactic, not emphasis.",
        "do": "Read the message once, identify the core request, and evaluate it without the repetition.",
        "dont": "Do not let repetition make a weak argument seem stronger.",
    },
}

EMOTION_RESPONSES: dict[str, dict] = {
    "fear": {
        "self_care": "If this message made you anxious, take a few deep breaths. You are safe to take your time.",
        "response_tip": "Respond only after the fear subsides. Fear-driven decisions are rarely good ones.",
    },
    "anger": {
        "self_care": "It is natural to feel angry at manipulative messages. Channel that energy into protecting yourself.",
        "response_tip": "Do not respond while angry. Draft a reply, wait an hour, then review it with fresh eyes.",
    },
    "sadness": {
        "self_care": "This message touches on sadness. If someone is genuinely hurting, you can show empathy without overcommitting.",
        "response_tip": "Offer emotional support with words, but do not make promises you cannot keep.",
    },
    "guilt": {
        "self_care": "Feeling guilty does not mean you did something wrong. Reflect on whether the guilt is justified.",
        "response_tip": "If the guilt is manufactured, you do not owe the sender what they are asking for.",
    },
    "excitement": {
        "self_care": "Excitement feels great, but it can cloud judgment. The opportunity will still exist after you think it through.",
        "response_tip": "Sleep on any financial decision driven by excitement. Review with a trusted friend.",
    },
    "trust": {
        "self_care": "The message builds trust signals, but trust should be earned over time, not demanded in one message.",
        "response_tip": "Verify credentials and claims independently before extending trust.",
    },
    "joy": {
        "self_care": "Enjoy the positive sentiment, but stay grounded when it comes with a request attached.",
        "response_tip": "If the joy is genuine, respond warmly. If it is a sales tactic, separate the feeling from the ask.",
    },
    "surprise": {
        "self_care": "Surprise can be disorienting. Give yourself a moment to process before reacting.",
        "response_tip": "Verify surprising claims before sharing them with others or acting on them.",
    },
}

ACTION_RESPONSES: dict[str, dict] = {
    "DISCLOSE": {
        "warning": "This message is asking you to share personal or sensitive information.",
        "advice": "Never share passwords, OTPs, PINs, Aadhaar/PAN numbers, or bank details through messages. Legitimate organizations never ask for these via text or email.",
    },
    "PAY": {
        "warning": "This message is requesting a payment or financial transfer.",
        "advice": "Verify the payment request through an independent channel. Call the sender directly using a known number. Never pay via gift cards or cryptocurrency for supposed debts or prizes.",
    },
    "INVEST": {
        "warning": "This message is encouraging a financial investment.",
        "advice": "Research the investment independently. Check if the entity is registered with SEBI or relevant regulators. Be wary of guaranteed returns.",
    },
    "CLICK": {
        "warning": "This message wants you to click a link.",
        "advice": "Hover over or long-press the link to preview the URL before clicking. Look for misspellings in domain names. When in doubt, navigate to the website directly through your browser.",
    },
    "BUY": {
        "warning": "This message is pushing a purchase.",
        "advice": "Compare prices elsewhere. Check reviews on independent platforms. Real deals do not require instant decisions.",
    },
    "SHARE": {
        "warning": "This message wants you to forward or share it.",
        "advice": "Before sharing, verify the claims in the message. Misinformation spreads when people share without checking.",
    },
    "COMPLY": {
        "warning": "This message demands compliance with a directive.",
        "advice": "Evaluate whether the request is reasonable and within the sender's authority. You have the right to push back on unreasonable demands.",
    },
    "RESPOND": {
        "warning": "This message is seeking your response or engagement.",
        "advice": "Responding to scam messages confirms your number is active. If the sender is unknown and the request suspicious, do not reply.",
    },
    "BELIEVE": {
        "warning": "This message is trying to shape your beliefs or opinions.",
        "advice": "Cross-reference claims with multiple credible sources. Be skeptical of information that invokes strong emotion or discourages questioning.",
    },
    "NONE": {
        "warning": "",
        "advice": "This message does not appear to require any specific action from you.",
    },
}


def build_recommendations(
    risk: dict,
    techniques: list[dict],
    emotion: dict,
    intent: dict,
    action: dict,
) -> dict:
    level = risk["level"]
    score = risk["score"]
    risk_info = RISK_ADVICE.get(level, RISK_ADVICE["LOW"])

    top_techniques = sorted(techniques, key=lambda t: -t["confidence"])[:3]
    technique_tips = []
    for t in top_techniques:
        tid = t["id"]
        if tid in TECHNIQUE_RESPONSES:
            resp = TECHNIQUE_RESPONSES[tid]
            technique_tips.append({
                "technique": t["name"],
                "technique_id": tid,
                "tip": resp["tip"],
                "do": resp["do"],
                "dont": resp["dont"],
            })

    dominant_emotions = emotion.get("dominant", [])[:2]
    emotion_guidance = []
    for emo in dominant_emotions:
        if emo in EMOTION_RESPONSES:
            resp = EMOTION_RESPONSES[emo]
            emotion_guidance.append({
                "emotion": emo,
                "self_care": resp["self_care"],
                "response_tip": resp["response_tip"],
            })

    action_code = action.get("action", "NONE")
    action_info = ACTION_RESPONSES.get(action_code, ACTION_RESPONSES["NONE"])

    quick_actions = _build_quick_actions(level, score, techniques, action_code)

    return {
        "urgency": risk_info["urgency"],
        "summary": risk_info["summary"],
        "primary_action": risk_info["primary_action"],
        "technique_tips": technique_tips,
        "emotion_guidance": emotion_guidance,
        "action_warning": action_info["warning"],
        "action_advice": action_info["advice"],
        "quick_actions": quick_actions,
        "safety_score": max(0, 100 - score),
    }


def _build_quick_actions(level: str, score: int, techniques: list[dict], action_code: str) -> list[dict]:
    actions = []

    if level in ("HIGH", "CRITICAL"):
        actions.append({"icon": "shield-alert", "label": "Block Sender", "description": "Block this sender to prevent further contact."})
        actions.append({"icon": "flag", "label": "Report as Scam", "description": "Report this message to your platform or carrier."})

    if any(t["id"] in ("threat", "fear_appeal") for t in techniques):
        actions.append({"icon": "phone", "label": "Verify Sender", "description": "Call the claimed organization using an official number to verify this message."})

    if action_code in ("DISCLOSE", "PAY", "INVEST"):
        actions.append({"icon": "lock", "label": "Protect Accounts", "description": "Change passwords and enable 2FA on accounts mentioned in this message."})

    if action_code == "CLICK":
        actions.append({"icon": "link", "label": "Check URL Safety", "description": "Use a URL checker like VirusTotal to scan links before clicking."})

    if any(t["id"] in ("guilt", "emotional_pressure") for t in techniques):
        actions.append({"icon": "heart", "label": "Set Boundaries", "description": "You can be empathetic without complying. A kind 'no' is a complete answer."})

    if level in ("LOW", "MODERATE") and not techniques:
        actions.append({"icon": "check-circle", "label": "Safe to Respond", "description": "No significant manipulation detected. Respond as you normally would."})

    if score >= 30:
        actions.append({"icon": "users", "label": "Get a Second Opinion", "description": "Share this analysis with a trusted friend or family member before acting."})

    return actions[:5]
