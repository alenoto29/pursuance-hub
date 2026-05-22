#!/usr/bin/env python3
"""
Compute Gulpease readability index for Italian text.

Formula (Lucisano & Piemontese, 1988):
    Gulpease = 89 + (300 * sentences - 10 * letters) / words

Scale (anchored to education level needed for comprehension):
    0-40   : very hard  (university reading level)
    40-60  : hard       (high school)
    60-80  : easy       (middle school)
    80-100 : very easy  (elementary)

Target for papernest.it informational content: 55-70.
Below 50 = too hard, above 75 = too simple/childish.

Usage:
    python3 compute_gulpease.py < text.txt
    python3 compute_gulpease.py "Testo da analizzare."
    echo "Testo." | python3 compute_gulpease.py
"""

import re
import sys


SENT_SPLIT = re.compile(r"[.!?\u2026]+")
WORD_RE = re.compile(r"[A-Za-z\u00C0-\u017F]+")


def gulpease(text: str) -> dict:
    text = text.strip()
    if not text:
        return {"index": 0.0, "words": 0, "sentences": 0, "letters": 0, "band": "empty"}

    sentences = [s for s in SENT_SPLIT.split(text) if s.strip()]
    n_sent = len(sentences) or 1

    words = WORD_RE.findall(text)
    n_words = len(words)
    if n_words == 0:
        return {"index": 0.0, "words": 0, "sentences": n_sent, "letters": 0, "band": "empty"}

    n_letters = sum(len(w) for w in words)

    index = 89 + (300 * n_sent - 10 * n_letters) / n_words
    index = max(0.0, min(100.0, index))

    if index < 40:
        band = "very hard"
    elif index < 60:
        band = "hard"
    elif index < 80:
        band = "easy"
    else:
        band = "very easy"

    return {
        "index": round(index, 1),
        "words": n_words,
        "sentences": n_sent,
        "letters": n_letters,
        "avg_word_len": round(n_letters / n_words, 2),
        "avg_sent_len": round(n_words / n_sent, 2),
        "band": band,
    }


def main() -> int:
    if len(sys.argv) > 1:
        text = " ".join(sys.argv[1:])
    else:
        text = sys.stdin.read()

    result = gulpease(text)
    for k, v in result.items():
        print(f"{k}: {v}")

    target_min, target_max = 55, 70
    verdict = "OK" if target_min <= result["index"] <= target_max else "OUT OF TARGET"
    print(f"target: {target_min}-{target_max}  verdict: {verdict}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
