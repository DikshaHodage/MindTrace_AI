"""Emotion analysis.

Three signal layers are combined:
* word-level   - emotion words present in the text (expanded lexicon)
* phrase-level  - multi-word patterns and contextual expressions
* emoji-level   - emoji sentiment signals
* targeted      - emotions the detected techniques are designed to evoke
* optional transformer blend when enabled
"""

from __future__ import annotations

import re
from typing import Optional

from app.data.techniques import TECHNIQUE_INDEX
from app.services.preprocess import Document

EMOTIONS = ["fear", "excitement", "anger", "sadness", "guilt", "trust", "joy", "surprise"]

# ── Word-level lexicon ──────────────────────────────────────────────────────────

_LEXICON = {
    "fear": (
        r"afraid|scared|scare|fear\w*|risk\w*|danger\w*|threat\w*|blocked|suspended|locked|"
        r"lose|losing|loss|hacked|compromised|fraud\w*|warning|alert|worr\w+|panic|emergency|"
        r"penalt\w+|arrest\w*|too late|frozen|terminated|deactivated|unauthori[sz]ed|regret|"
        r"terrif\w+|dread\w*|anxious|anxiety|nervous|creep\w*|eerie|haunt\w*|phobia|nightmare|"
        r"alarming|freak\w*|horror|paranoi\w*|uneasy|unsafe|vulner\w+"
    ),
    "excitement": (
        r"amazing|incredible|exciting|huge|massive|skyrocket\w*|opportunit\w+|win|winner|won|"
        r"jackpot|congratulations|exclusive|profit\w*|returns?|rich|wow|unbelievable|"
        r"once-in-a-lifetime|boom|best|bonus|free|prize|deal|awesome|fantastic|omg|"
        r"can'?t wait|thrilled|pumped|stoked|hyped|epic|insane|mind-?blowing|legendary|"
        r"fire|lit|goat|banger|lets?\s*go"
    ),
    "anger": (
        r"angry|outrag\w+|furious|hate|hating|hatred|disgust\w*|unacceptable|ridiculous|"
        r"idiot\w*|stupid|betray\w*|sick of|fed up|liars?|corrupt|fool\w*|ignor\w+|"
        r"frustrat\w+|annoy\w+|disrespect\w*|insult\w*|piss\w*|damn|hell|"
        r"tired\s+of|enough\s+of|rude|offensive|pathetic|toxic|absurd|nonsense|"
        r"trash|horrible|terrible|worst|awful|unbearable|irritat\w+|infuriat\w+|"
        r"resent\w*|bitter|hostile|contempt|spite|mock\w*|scam\w*|dare|daring|"
        r"audacity|nerve|guts|ass|jerk|moron|dumb|crap|suck\w*|wtf|stfu|lame|"
        r"useless|incompetent|arrogant|obnoxious|disgusting|vile|sick|nasty|"
        r"shameful|shameless|coward\w*|hypocrit\w*|manipulat\w*|exploit\w*|cheat\w*|"
        r"prick|loser|clown|fraud|snake|rat|backstab\w*|two-?faced|selfish"
    ),
    "sadness": (
        r"sad|sorry|unfortunately|heartbroken|devastated|lonely|suffer\w*|cry|crying|"
        r"tears|grief|miss\s+\w+|missing\s+\w+|miss\s+you|miss\s+me|hopeless|helpless|alone|empty|broken|lost|pain|hurt\w*|"
        r"abandon\w*|neglect\w*|depress\w*|miserable|worthless|unwanted|unloved|"
        r"regret\w*|sorrow|mourn\w*|tragic|despair|ache|aching|wound\w*|shatter\w*|"
        r"crushed|torn|numb|hollow|void|bleak|gloomy|dark\s+(?:place|times?|days?)|"
        r"give\s+up|can'?t\s+go\s+on|no\s+point|what'?s\s+the\s+point|nobody\s+cares|"
        r"homesick|nostalgic|nostalgia|lonesome|weep\w*|wept|sob\w*|whimper|"
        r"melanchol\w*|wistful|forlorn|dejected|dishearten\w*|downcast|crestfallen|"
        r"blue|down\s+in\s+the\s+dumps|heavy\s+heart|long\s+for|yearn\w*|pine\s+for|"
        r"left\s+behind|without\s+you|without\s+me|wish\s+you\s+were|gone\s+forever|"
        r"feel\s+(?:so\s+)?(?:low|down|empty|lost|bad)|not\s+okay|not\s+alright"
    ),
    "guilt": (
        r"guilt\w*|ashamed|owe|let (?:\w+ )?down|disappoint\w*|selfish|fault|blame|"
        r"if you really cared|ungrateful|least you could|should\s+have|my\s+fault|"
        r"i'?m\s+sorry|forgive|apologize|apology|remorse|regret|shouldn'?t\s+have|"
        r"my\s+bad|screwed\s+up|messed\s+up"
    ),
    "trust": (
        r"official\w*|verified|secure\w*|safe|guarantee\w*|trusted|certified|authentic|"
        r"genuine|approved|reliable|kyc|support\s+team|legitimate|credible|reputable|"
        r"transparent|honest|integrity|depend\w*|loyal\w*|faithful"
    ),
    "joy": (
        r"happy|glad|delighted|love|enjoy|great|wonderful|thank\w*|pleased|celebrat\w+|"
        r"welcome|excited\s+to|cheerful|blessed|grateful|proud|smile|smiling|laugh\w*|"
        r"beautiful|perfect|yay|hooray|woohoo|haha|lol|rofl|lmao|lovely|adorable|"
        r"sweet|kind|awesome|fantastic|brilliant|superb|magnificent|splendid|bliss\w*"
    ),
    "surprise": (
        r"surpris\w+|shocking|you won'?t believe|suddenly|unexpected\w*|breaking|"
        r"can'?t believe|what the|whoa|no way|seriously|really\?|oh my|omg|"
        r"unreal|jaw[- ]?drop\w*|plot\s+twist|bombshell|stunned|astonish\w*|"
        r"flabbergast\w*|baffled|bewildered|mind[- ]?blown"
    ),
}
_LEX_RE = {e: re.compile(rf"\b(?:{p})\b", re.IGNORECASE) for e, p in _LEXICON.items()}

# ── Phrase-level patterns (multi-word, contextual) ──────────────────────────────

_PHRASE_PATTERNS: list[tuple[re.Pattern, dict[str, float]]] = [
    # Anger / threat phrases
    (re.compile(r"\bdon'?t\s+you\s+dare\b", re.I), {"anger": 0.85}),
    (re.compile(r"\bhow\s+dare\s+you\b", re.I), {"anger": 0.9}),
    (re.compile(r"\bget\s+(?:out|lost|away)\b", re.I), {"anger": 0.6}),
    (re.compile(r"\bleave\s+me\s+alone\b", re.I), {"anger": 0.5, "sadness": 0.3}),
    (re.compile(r"\bback\s+(?:off|away)\b", re.I), {"anger": 0.6}),
    (re.compile(r"\bshut\s+(?:up|it|the)\b", re.I), {"anger": 0.75}),
    (re.compile(r"\bgo\s+to\s+hell\b", re.I), {"anger": 0.85}),
    (re.compile(r"\bf+u+c+k+\s*(?:you|off|this|that)?\b", re.I), {"anger": 0.9}),
    (re.compile(r"\bscrew\s+(?:you|this|that|off)\b", re.I), {"anger": 0.8}),
    (re.compile(r"\bi\s+(?:don'?t|do\s+not)\s+(?:care|give)\b", re.I), {"anger": 0.5}),
    (re.compile(r"\bnever\s+(?:talk|speak|come|contact)\b", re.I), {"anger": 0.6}),
    (re.compile(r"\bstay\s+away\b", re.I), {"anger": 0.55, "fear": 0.3}),
    (re.compile(r"\bi'?m\s+done\s+with\b", re.I), {"anger": 0.6}),
    (re.compile(r"\bi'?ve\s+had\s+(?:it|enough)\b", re.I), {"anger": 0.65}),
    (re.compile(r"\bwaste\s+(?:of\s+)?(?:time|my\s+time|breath)\b", re.I), {"anger": 0.55}),
    (re.compile(r"\byou'?re\s+(?:dead|finished|done)\b", re.I), {"anger": 0.8, "fear": 0.4}),
    (re.compile(r"\byou'?ll\s+(?:pay|regret|be\s+sorry)\b", re.I), {"anger": 0.7, "fear": 0.4}),
    (re.compile(r"\bnot\s+(?:a\s+)?fool\b", re.I), {"anger": 0.55}),

    # Fear phrases
    (re.compile(r"\bi'?m\s+(?:so\s+)?scared\b", re.I), {"fear": 0.8}),
    (re.compile(r"\bhelp\s+me\b", re.I), {"fear": 0.4, "sadness": 0.3}),
    (re.compile(r"\bwhat\s+(?:if|happens)\b", re.I), {"fear": 0.25}),
    (re.compile(r"\bor\s+else\b", re.I), {"fear": 0.5, "anger": 0.4}),
    (re.compile(r"\bi'?m\s+(?:so\s+)?(?:afraid|terrified|frightened|anxious|worried)\b", re.I), {"fear": 0.75}),
    (re.compile(r"\bplease\s+don'?t\s+(?:hurt|leave|go|do\s+this)\b", re.I), {"fear": 0.65, "sadness": 0.3}),
    (re.compile(r"\bi\s+(?:can'?t|cannot)\s+(?:breathe|sleep|think)\b", re.I), {"fear": 0.5, "sadness": 0.3}),
    (re.compile(r"\bsomething\s+(?:bad|terrible|awful)\s+(?:will|is\s+going\s+to)\b", re.I), {"fear": 0.65}),
    (re.compile(r"\bi\s+(?:have|had)\s+a\s+(?:bad|horrible)\s+feeling\b", re.I), {"fear": 0.5}),

    # Sadness phrases
    (re.compile(r"\bi\s+(?:can'?t|cannot)\s+(?:take|handle|deal)\b", re.I), {"sadness": 0.6, "anger": 0.2}),
    (re.compile(r"\bno\s+one\s+(?:cares|loves|understands)\b", re.I), {"sadness": 0.8}),
    (re.compile(r"\bi'?m\s+(?:so\s+)?(?:tired|exhausted|drained)\b", re.I), {"sadness": 0.5}),
    (re.compile(r"\bwhat'?s\s+the\s+point\b", re.I), {"sadness": 0.7}),
    (re.compile(r"\bi\s+give\s+up\b", re.I), {"sadness": 0.7}),
    (re.compile(r"\bleave\s+me\s+(?:alone|be)\b", re.I), {"sadness": 0.5, "anger": 0.3}),
    # "miss me/you/him/her" idioms and longing
    (re.compile(r"\bdon'?t\s+you\s+miss\s+me\b", re.I), {"sadness": 0.7, "guilt": 0.3}),
    (re.compile(r"\bdo\s+you\s+(?:even\s+)?miss\s+me\b", re.I), {"sadness": 0.65}),
    (re.compile(r"\bi\s+miss\s+(?:you|him|her|them|us)\b", re.I), {"sadness": 0.7}),
    (re.compile(r"\bi\s+miss\s+\w+\s+(?:so\s+much|already|every\s*day)\b", re.I), {"sadness": 0.8}),
    (re.compile(r"\bdo\s+you\s+(?:even\s+)?(?:care|think)\s+about\s+me\b", re.I), {"sadness": 0.6, "anger": 0.2}),
    (re.compile(r"\byou\s+(?:never|don'?t)\s+(?:call|text|write|visit|talk\s+to)\b", re.I), {"sadness": 0.6, "anger": 0.25}),
    (re.compile(r"\bnobody\s+(?:remembers|notices|loves|wants|needs)\s+me\b", re.I), {"sadness": 0.8}),
    (re.compile(r"\beveryone\s+(?:forgot|left|abandoned|ignores)\b", re.I), {"sadness": 0.75}),
    (re.compile(r"\bi\s+(?:feel|am)\s+(?:so\s+)?(?:alone|lonely|invisible|forgotten)\b", re.I), {"sadness": 0.75}),
    (re.compile(r"\bwish\s+(?:you|things|it|we)\s+(?:were|was|could)\b", re.I), {"sadness": 0.5}),
    (re.compile(r"\bi\s+(?:just\s+)?(?:want|need)\s+(?:someone|somebody|a\s+hug)\b", re.I), {"sadness": 0.6}),
    (re.compile(r"\bremember\s+(?:when|me|us)\b", re.I), {"sadness": 0.4}),
    (re.compile(r"\bcome\s+back\b", re.I), {"sadness": 0.5}),
    (re.compile(r"\bwhy\s+(?:did\s+you|would\s+you)\s+leave\b", re.I), {"sadness": 0.65, "anger": 0.2}),
    (re.compile(r"\bi'?m\s+(?:so\s+)?(?:broken|empty|numb|lost)\b", re.I), {"sadness": 0.75}),
    (re.compile(r"\blife\s+(?:is|feels)\s+(?:meaningless|pointless|empty)\b", re.I), {"sadness": 0.8}),
    (re.compile(r"\bnothing\s+(?:matters|makes\s+sense)\b", re.I), {"sadness": 0.7}),
    (re.compile(r"\bi\s+(?:don'?t|do\s+not)\s+(?:matter|belong)\b", re.I), {"sadness": 0.75}),

    # Joy / excitement phrases
    (re.compile(r"\bi'?m\s+so\s+happy\b", re.I), {"joy": 0.8}),
    (re.compile(r"\bbest\s+day\s+(?:ever|of)\b", re.I), {"joy": 0.7}),
    (re.compile(r"\bthank\s+(?:god|goodness|heavens)\b", re.I), {"joy": 0.5}),
    (re.compile(r"\blet'?s\s+go+\b", re.I), {"excitement": 0.5}),
    (re.compile(r"\bcan'?t\s+wait\b", re.I), {"excitement": 0.6}),

    # Guilt phrases
    (re.compile(r"\bit'?s\s+(?:all\s+)?(?:my|your)\s+fault\b", re.I), {"guilt": 0.7}),
    (re.compile(r"\bhow\s+could\s+you\b", re.I), {"anger": 0.5, "guilt": 0.4}),
    (re.compile(r"\bafter\s+(?:all|everything)\s+(?:i|we)\b", re.I), {"guilt": 0.6, "anger": 0.3}),
    (re.compile(r"\byou\s+(?:should|ought\s+to)\s+(?:be\s+)?(?:ashamed|sorry)\b", re.I), {"guilt": 0.7, "anger": 0.3}),
    (re.compile(r"\bi\s+(?:can'?t|cannot)\s+(?:forgive|forget)\b", re.I), {"guilt": 0.5, "anger": 0.4}),
    (re.compile(r"\byou\s+(?:promised|swore|said\s+you\s+would)\b", re.I), {"guilt": 0.6, "sadness": 0.3}),
    (re.compile(r"\bi\s+trusted\s+you\b", re.I), {"guilt": 0.6, "sadness": 0.4}),
    (re.compile(r"\blook\s+what\s+you'?ve?\s+done\b", re.I), {"guilt": 0.65, "anger": 0.4}),
]

# ── Emoji patterns ──────────────────────────────────────────────────────────────

_EMOJI_SIGNALS: list[tuple[re.Pattern, dict[str, float]]] = [
    # Anger / rage
    (re.compile(r"[\U0001F620\U0001F621\U0001F624\U0001F92C\U0001F47F\U0001F4A2]"), {"anger": 0.7}),
    # 😠 😡 😤 🤬 👿 💢
    (re.compile(r"[\U0001F44E\U0001F5A4]"), {"anger": 0.35}),
    # 👎 🖤(in angry context)

    # Fear / worry
    (re.compile(r"[\U0001F628\U0001F627\U0001F631\U0001F630\U0001F625]"), {"fear": 0.65}),
    # 😨 😧 😱 😰 😥

    # Sadness / crying
    (re.compile(r"[\U0001F622\U0001F62D\U0001F614\U0001F61E\U0001F629\U0001F62B\U0001F63F\U0001F494]"), {"sadness": 0.65}),
    # 😢 😭 😔 😞 😩 😫 🙀(cat crying) 💔

    # Joy / love
    (re.compile(r"[\U0001F600\U0001F601\U0001F602\U0001F603\U0001F604\U0001F605\U0001F606\U0001F60A\U0001F60D\U0001F618\U0001F970\U0001F929\U00002764\U0001F496\U0001F495\U0001F60E\U0001F973\U0001F389]"), {"joy": 0.5}),
    # 😀😁😂😃😄😅😆😊😍😘🥰🤩❤💖💕😎🥳🎉

    # Surprise
    (re.compile(r"[\U0001F632\U0001F62E\U0001F62F\U0001F633\U0001F92F]"), {"surprise": 0.55}),
    # 😲 😮 😯 😳 🤯

    # Excitement
    (re.compile(r"[\U0001F525\U0001F4AA\U0001F680\U0001F31F\U00002B50\U0001F3AF]"), {"excitement": 0.45}),
    # 🔥 💪 🚀 🌟 ⭐ 🎯

    # Guilt / prayer / pleading
    (re.compile(r"[\U0001F64F\U0001F625]"), {"guilt": 0.3, "sadness": 0.2}),
    # 🙏 😥

    # Disgust (maps to anger)
    (re.compile(r"[\U0001F922\U0001F92E\U0001F4A9]"), {"anger": 0.5}),
    # 🤢 🤮 💩

    # Skull / death (can be anger, threat, or humor)
    (re.compile(r"[\U0001F480\U00002620]"), {"anger": 0.3, "fear": 0.2}),
    # 💀 ☠

    # Warning / alert
    (re.compile(r"[\U000026A0\U0001F6A8\U0000203C\U00002757]"), {"fear": 0.3}),
    # ⚠ 🚨 ‼ ❗

    # Clown (mockery)
    (re.compile(r"[\U0001F921]"), {"anger": 0.4}),
    # 🤡

    # Eye roll / unamused
    (re.compile(r"[\U0001F644\U0001F612\U0001F611\U0001F610]"), {"anger": 0.35}),
    # 🙄 😒 😑 😐

    # Trust / handshake
    (re.compile(r"[\U0001F91D\U0001F44D\U00002705]"), {"trust": 0.35}),
    # 🤝 👍 ✅
]

# Map Hugging Face emotion model labels onto our emotion set
_HF_MAP = {"anger": "anger", "disgust": "anger", "fear": "fear", "joy": "joy", "sadness": "sadness", "surprise": "surprise"}


def analyze_emotion(doc: Document, techniques: list[dict], hf_scores: Optional[dict[str, float]] = None) -> dict:
    n_words = max(doc.word_count, 1)
    scale = max(1.0, n_words / 20)

    # ── Layer 1: word-level lexicon ─────────────────────────────────────────
    expressed = {}
    for emo, rx in _LEX_RE.items():
        hits = len(rx.findall(doc.norm))
        expressed[emo] = min(1.0, (hits / scale) * 0.55)

    # ── Layer 1b: Marathi lexicon (when Devanagari detected) ─────────────
    if doc.lang == "mr":
        from app.services.marathi import EMOTION_RE as MR_EMO_RE, PHRASE_PATTERNS as MR_PHRASES
        for emo, rx in MR_EMO_RE.items():
            hits = len(rx.findall(doc.original))
            expressed[emo] = min(1.0, expressed.get(emo, 0) + (hits / scale) * 0.6)
        for pattern, emo_map in MR_PHRASES:
            if pattern.search(doc.original):
                for emo, strength in emo_map.items():
                    expressed[emo] = min(1.0, expressed.get(emo, 0) + strength)

    # ── Layer 2: phrase-level patterns ──────────────────────────────────────
    text = doc.original
    for pattern, emo_map in _PHRASE_PATTERNS:
        if pattern.search(text):
            for emo, strength in emo_map.items():
                expressed[emo] = min(1.0, expressed.get(emo, 0) + strength)

    # ── Layer 3: emoji signals ──────────────────────────────────────────────
    for pattern, emo_map in _EMOJI_SIGNALS:
        matches = pattern.findall(text)
        if matches:
            count = len(matches)
            for emo, base_strength in emo_map.items():
                boost = base_strength * min(count, 3)
                expressed[emo] = min(1.0, expressed.get(emo, 0) + boost)

    # ensure all emotions have a value
    for emo in EMOTIONS:
        expressed.setdefault(emo, 0.0)

    # ── Optional transformer blend ──────────────────────────────────────────
    source = "lexicon+phrases+emoji+techniques"
    if hf_scores:
        source = "transformer+" + source
        for label, score in hf_scores.items():
            emo = _HF_MAP.get(label)
            if emo:
                expressed[emo] = max(expressed[emo], 0.5 * expressed[emo] + 0.5 * score)

    # ── Targeted emotions from detected techniques ──────────────────────────
    targeted = {e: 0.0 for e in EMOTIONS}
    for t in techniques:
        for emo in TECHNIQUE_INDEX[t["id"]].get("target_emotions", []):
            contrib = t["confidence"] * 0.85
            targeted[emo] = 1 - (1 - targeted[emo]) * (1 - contrib)

    # ── Combine expressed + targeted ────────────────────────────────────────
    scores = []
    for emo in EMOTIONS:
        combined = min(1.0, 1 - (1 - expressed[emo]) * (1 - targeted[emo]))
        scores.append({
            "emotion": emo,
            "score": round(combined, 3),
            "expressed": round(min(1.0, expressed[emo]), 3),
            "targeted": round(targeted[emo], 3),
        })
    scores.sort(key=lambda s: -s["score"])

    dominant = [s["emotion"] for s in scores if s["score"] >= 0.25][:3]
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
