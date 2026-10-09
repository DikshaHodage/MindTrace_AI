"""Text preprocessing that preserves character offsets.

All downstream detectors report spans against the *original* text, so the
normalisation here only performs 1:1 character substitutions (smart quotes,
non-breaking spaces, dashes). Nothing is inserted or deleted.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_CHAR_MAP = str.maketrans({
    "‘": "'", "’": "'", "‛": "'", "′": "'",
    "“": '"', "”": '"', "‟": '"',
    "–": "-", "—": "-", "−": "-",
    " ": " ", " ": " ", " ": " ",
})

_TOKEN_RE = re.compile(r"[A-Za-z0-9ऀ-ॿ]+(?:'[A-Za-z]+)?")
_SENT_RE = re.compile(r"[^.!?\n]+[.!?]*", re.MULTILINE)
URL_RE = re.compile(
    r"(?:(?:https?://|hxxps?://|www\.)[^\s<>\"']+)"
    r"|(?:\b[a-z0-9][a-z0-9-]{0,62}(?:\.[a-z0-9-]{1,63})*\.(?:com|net|org|in|io|co|info|biz|xyz|top|club|online|site|live|app|ly|me|tk|ml|ga|cf|gq|ru|cn|link|click|shop|store|win|bid|loan|support|account|security)(?:/[^\s<>\"']*)?)",
    re.IGNORECASE,
)


@dataclass
class Token:
    text: str
    lower: str
    start: int
    end: int


@dataclass
class Sentence:
    text: str
    start: int
    end: int


_DEVANAGARI_RE = re.compile(r"[ऀ-ॿ]")


def detect_language(text: str) -> str:
    devanagari_chars = len(_DEVANAGARI_RE.findall(text))
    alpha_chars = sum(1 for c in text if c.isalpha())
    if alpha_chars == 0:
        return "en"
    ratio = devanagari_chars / alpha_chars
    if ratio >= 0.3:
        return "mr"
    return "en"


@dataclass
class Document:
    original: str
    norm: str  # same length as original, lower-cased + normalised characters
    lang: str = "en"
    tokens: list[Token] = field(default_factory=list)
    sentences: list[Sentence] = field(default_factory=list)

    @property
    def word_count(self) -> int:
        return len(self.tokens)


def preprocess(text: str) -> Document:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    norm = text.translate(_CHAR_MAP).lower()
    assert len(norm) == len(text)
    lang = detect_language(text)
    doc = Document(original=text, norm=norm, lang=lang)
    translated = text.translate(_CHAR_MAP)
    for m in _TOKEN_RE.finditer(translated):
        doc.tokens.append(Token(m.group(), m.group().lower(), m.start(), m.end()))
    for m in _SENT_RE.finditer(translated):
        raw = m.group()
        stripped = raw.strip()
        if not stripped:
            continue
        lead = len(raw) - len(raw.lstrip())
        start = m.start() + lead
        doc.sentences.append(Sentence(stripped, start, start + len(stripped)))
    return doc


def find_urls(text: str) -> list[tuple[str, int, int]]:
    out = []
    for m in URL_RE.finditer(text):
        url = m.group().rstrip(".,;:!?)]}'\"")
        if len(url) < 4:
            continue
        # skip the domain part of e-mail addresses (user@domain.com)
        if m.start() > 0 and text[m.start() - 1] in "@.":
            continue
        out.append((url, m.start(), m.start() + len(url)))
    return out
