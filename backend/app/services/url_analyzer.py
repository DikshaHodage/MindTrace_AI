"""Static URL analysis.

SAFETY: this module never opens, resolves or requests a URL. It only parses
the string with ``urllib.parse`` and applies lexical heuristics.
"""

from __future__ import annotations

import ipaddress
import re
from urllib.parse import unquote, urlsplit

SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly", "rebrand.ly", "cutt.ly",
    "shorturl.at", "tiny.cc", "rb.gy", "t.ly", "s.id", "v.gd", "bl.ink", "lnkd.in",
}
SUSPICIOUS_TLDS = {
    "xyz", "top", "club", "online", "site", "live", "tk", "ml", "ga", "cf", "gq", "win", "bid", "loan",
    "click", "link", "work", "rest", "fit", "support", "account", "security", "icu", "buzz", "monster", "cam",
}
BRANDS = [
    "paypal", "amazon", "apple", "microsoft", "google", "netflix", "facebook", "instagram", "whatsapp",
    "sbi", "hdfc", "icici", "axis", "kotak", "paytm", "phonepe", "flipkart", "rbi", "irs", "dhl", "fedex", "bank",
]
OFFICIAL_DOMAINS = {
    "paypal.com", "amazon.com", "amazon.in", "apple.com", "microsoft.com", "google.com", "netflix.com",
    "facebook.com", "instagram.com", "whatsapp.com", "onlinesbi.sbi", "sbi.co.in", "hdfcbank.com", "icicibank.com",
    "axisbank.com", "kotak.com", "paytm.com", "phonepe.com", "flipkart.com", "rbi.org.in", "irs.gov", "dhl.com", "fedex.com",
}
BAIT_WORDS = re.compile(r"(login|log-in|signin|sign-in|verify|verification|secure|account|update|confirm|kyc|banking|wallet|reward|prize|free|bonus|unlock|suspend|password|otp)", re.I)


def _level(score: int) -> str:
    if score >= 70:
        return "HIGH"
    if score >= 40:
        return "SUSPICIOUS"
    if score >= 15:
        return "CAUTION"
    return "LOW"


def analyze_url(url: str) -> dict:
    raw = url.strip()
    defanged = raw.replace("hxxp", "http").replace("[.]", ".")
    candidate = defanged if re.match(r"^[a-z][a-z0-9+.-]*://", defanged, re.I) else "http://" + defanged
    indicators: list[dict] = []

    def add(name: str, points: int, detail: str) -> None:
        indicators.append({"name": name, "points": points, "detail": detail})

    try:
        parts = urlsplit(candidate)
        host = (parts.hostname or "").lower()
    except ValueError:
        add("Malformed URL", 30, "The URL could not be parsed, which is common in obfuscated links.")
        score = 30
        return {"url": raw, "normalized": candidate, "domain": "", "risk_score": score, "risk_level": _level(score), "indicators": indicators, "visited": False}

    path_q = unquote(parts.path + ("?" + parts.query if parts.query else ""))
    labels = [l for l in host.split(".") if l]
    tld = labels[-1] if labels else ""
    registered = ".".join(labels[-2:]) if len(labels) >= 2 else host

    if parts.scheme == "http" and raw.lower().startswith("http://"):
        add("No HTTPS", 10, "The link uses unencrypted HTTP.")
    try:
        ipaddress.ip_address(host)
        add("IP address host", 35, "The link points to a raw IP address instead of a domain name.")
    except ValueError:
        pass
    if "@" in parts.netloc:
        add("Credentials in URL", 35, "An '@' in the address can hide the real destination.")
    if host.startswith("xn--") or ".xn--" in host:
        add("Punycode domain", 30, "Internationalised (punycode) domains can imitate real brands with look-alike letters.")
    if registered in SHORTENERS:
        add("URL shortener", 25, f"{registered} hides the final destination.")
    if tld in SUSPICIOUS_TLDS:
        add("High-risk TLD", 20, f".{tld} domains are disproportionately used for spam and phishing.")
    if len(labels) >= 5:
        add("Many subdomains", 15, f"{len(labels) - 2} subdomain levels can disguise the real domain.")
    if host.count("-") >= 2:
        add("Hyphenated domain", 10, "Multiple hyphens are common in look-alike phishing domains.")
    if re.search(r"\d", registered.split(".")[0]) and not host.replace(".", "").isdigit():
        add("Digits in domain", 8, "Digits mixed into a domain name can imitate letters (e.g. paypa1).")

    is_official = any(host == d or host.endswith("." + d) for d in OFFICIAL_DOMAINS)
    brand_hits = [b for b in BRANDS if b in host]
    deleet = host.translate(str.maketrans("0134578", "oleastb"))
    lookalike = [b for b in BRANDS if b in deleet and b not in host and len(b) > 3]
    if lookalike and not is_official:
        add("Look-alike brand domain", 35, f"Swaps letters for digits to imitate '{lookalike[0]}'.")
    elif brand_hits and not is_official:
        add("Brand impersonation", 30, f"Mentions '{brand_hits[0]}' but is not an official domain for that brand.")
    bait = sorted(set(m.lower() for m in BAIT_WORDS.findall(host + path_q)))
    if bait:
        add("Bait keywords", min(25, 8 * len(bait)), "Contains wording typical of phishing pages: " + ", ".join(bait[:5]) + ".")
    if len(candidate) > 90:
        add("Very long URL", 8, f"{len(candidate)} characters long; long URLs can hide suspicious parts.")
    if re.search(r"\.(exe|apk|scr|bat|msi|zip|js)(\?|$)", parts.path, re.I):
        add("Executable download", 30, "The link points directly to an executable or archive file.")
    if is_official and not indicators:
        add("Known official domain", 0, "Matches a known official domain. Still verify the full address carefully.")

    score = min(100, sum(i["points"] for i in indicators))
    return {
        "url": raw,
        "normalized": candidate,
        "domain": host,
        "risk_score": score,
        "risk_level": _level(score),
        "indicators": indicators,
        "visited": False,
    }
