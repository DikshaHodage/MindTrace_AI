"""Download and convert Google GoEmotions dataset for MindTrace training.

GoEmotions: 58k Reddit comments labeled with 27 fine-grained emotions.
Source: https://github.com/google-research/google-research/tree/master/goemotions

This script downloads the three TSV data splits, maps the 27 GoEmotions
labels to MindTrace's 8-emotion taxonomy, and writes a unified CSV that
can supplement the synthetic dataset for emotion model training.

Usage (from project root):
    python data/scripts/download_goemotions.py
Output:
    data/external/goemotions_mapped.csv
"""

from __future__ import annotations

import csv
import io
import sys
from pathlib import Path
from urllib.request import urlopen
from urllib.error import URLError

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "external"

BASE_URL = "https://storage.googleapis.com/gresearch/goemotions/data/full_dataset"
FILES = [
    "goemotions_1.csv",
    "goemotions_2.csv",
    "goemotions_3.csv",
]

GO_EMOTIONS = [
    "admiration", "amusement", "anger", "annoyance", "approval", "caring",
    "confusion", "curiosity", "desire", "disappointment", "disapproval",
    "disgust", "embarrassment", "excitement", "fear", "gratitude", "grief",
    "joy", "love", "nervousness", "optimism", "pride", "realization",
    "relief", "remorse", "sadness", "surprise", "neutral",
]

# Map 27 GoEmotions + neutral → MindTrace's 8 emotions
EMOTION_MAP: dict[str, str] = {
    "admiration": "joy",
    "amusement": "joy",
    "anger": "anger",
    "annoyance": "anger",
    "approval": "trust",
    "caring": "trust",
    "confusion": "surprise",
    "curiosity": "surprise",
    "desire": "excitement",
    "disappointment": "sadness",
    "disapproval": "anger",
    "disgust": "anger",
    "embarrassment": "guilt",
    "excitement": "excitement",
    "fear": "fear",
    "gratitude": "joy",
    "grief": "sadness",
    "joy": "joy",
    "love": "joy",
    "nervousness": "fear",
    "optimism": "excitement",
    "pride": "joy",
    "realization": "surprise",
    "relief": "joy",
    "remorse": "guilt",
    "sadness": "sadness",
    "surprise": "surprise",
    "neutral": "neutral",
}


def download_file(url: str) -> str:
    print(f"  Downloading {url.split('/')[-1]}...", end=" ", flush=True)
    try:
        with urlopen(url, timeout=30) as resp:
            data = resp.read().decode("utf-8")
        print(f"OK ({len(data):,} bytes)")
        return data
    except URLError as e:
        print(f"FAILED: {e}")
        return ""


def parse_goemotions_csv(raw: str) -> list[dict]:
    rows = []
    reader = csv.reader(io.StringIO(raw))
    for line in reader:
        if len(line) < 2:
            continue
        text = line[0].strip()
        if not text or text == "text":
            continue

        # Columns after text are emotion labels (comma-separated IDs) or individual binary columns
        # GoEmotions full CSV has: text, id, author, subreddit, link_id, parent_id, created_utc,
        # rater_id, example_very_unclear, then 28 binary emotion columns
        if len(line) >= 37:  # Full format with emotion columns
            emotions = []
            for i, emo in enumerate(GO_EMOTIONS):
                col_idx = 9 + i  # Emotion columns start at index 9
                if col_idx < len(line) and line[col_idx].strip() == "1":
                    emotions.append(emo)
            if not emotions:
                emotions = ["neutral"]
        else:
            continue

        # Map to MindTrace taxonomy
        mapped = [EMOTION_MAP[e] for e in emotions if e in EMOTION_MAP]
        if not mapped:
            mapped = ["neutral"]

        # Pick dominant emotion (most frequent mapping)
        from collections import Counter
        dominant = Counter(mapped).most_common(1)[0][0]

        rows.append({
            "text": text,
            "emotion": dominant,
            "original_emotions": "|".join(emotions),
            "source": "goemotions",
        })
    return rows


def main() -> None:
    print("GoEmotions Dataset Downloader for MindTrace")
    print("=" * 50)

    all_rows: list[dict] = []
    for fname in FILES:
        url = f"{BASE_URL}/{fname}"
        raw = download_file(url)
        if raw:
            rows = parse_goemotions_csv(raw)
            all_rows.extend(rows)
            print(f"    Parsed {len(rows)} examples")

    if not all_rows:
        print("\nFailed to download any data. Check your internet connection.")
        sys.exit(1)

    # Deduplicate by text
    seen = set()
    unique = []
    for r in all_rows:
        if r["text"] not in seen:
            seen.add(r["text"])
            unique.append(r)

    # Stats
    from collections import Counter
    emotion_dist = Counter(r["emotion"] for r in unique)
    print(f"\nTotal unique examples: {len(unique)}")
    print("Emotion distribution (MindTrace taxonomy):")
    for emo, cnt in emotion_dist.most_common():
        print(f"  {emo:15s} {cnt:6d} ({cnt/len(unique)*100:.1f}%)")

    # Write output
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / "goemotions_mapped.csv"
    with out_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["text", "emotion", "original_emotions", "source"])
        w.writeheader()
        w.writerows(unique)

    print(f"\nWrote {len(unique)} rows to {out_path}")
    print("This dataset can be used to train/fine-tune the emotion classifier.")


if __name__ == "__main__":
    main()
