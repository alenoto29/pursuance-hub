#!/usr/bin/env python3
"""
Score H1/H2 headings for AI-generation likelihood and SEO spam markers.

Produces two 0-100 scores per heading:
    - ai_score   : probability the heading was AI-generated (filler, templated)
    - spam_score : SEO spam markers (keyword stuffing, superlatives, query-like)

Plus page-level aggregates + reason codes.

Usage:
    python3 score_headings.py  # reads JSON on stdin:
        {"h1": "...", "h2s": ["...", "..."], "primary_keyword": "offerte luce"}

    or as module:
        from score_headings import score_heading, score_page
"""

import json
import re
import sys
from typing import Iterable


AI_PHRASES = [
    "e importante sottolineare",
    "e fondamentale",
    "e essenziale",
    "e necessario sottolineare",
    "nell attuale panorama",
    "in un contesto",
    "non e un segreto",
    "a 360 gradi",
    "gioca un ruolo",
    "al fine di",
    "innanzitutto",
    "da un lato",
    "per quanto riguarda",
    "a tal proposito",
    "gli esperti consigliano",
    "secondo recenti studi",
    "come confermano i dati",
    "e ampiamente riconosciuto",
    "lasciapassare",
    "mondo di agevolazioni",
    "opportunita concreta",
    "stile di vita",
    "scelta smart",
    "in modo consapevole",
    "scelta consapevole",
    "primo passo fondamentale",
]

SUPERLATIVES = [
    "migliori", "miglior", "migliore",
    "piu convenient", "piu vantaggios", "piu economic",
    "top", "best", "assoluto", "assoluta",
    "imperdibili", "imperdibile", "straordinari", "straordinaria",
]

QUERY_LIKE_STARTERS = ["come ", "cosa ", "quando ", "perche ", "quali ", "quale "]


def _norm(text: str) -> str:
    t = text.lower()
    t = t.replace("à", "a").replace("è", "e").replace("é", "e").replace("ì", "i").replace("ò", "o").replace("ù", "u")
    t = re.sub(r"[^\w\s]", " ", t, flags=re.UNICODE)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def _word_count(text: str) -> int:
    return len(re.findall(r"\w+", text, flags=re.UNICODE))


def score_heading(heading: str, primary_keyword: str = "") -> dict:
    reasons_ai = []
    reasons_spam = []
    ai_score = 0
    spam_score = 0

    norm = _norm(heading)
    n_chars = len(heading)
    n_words = _word_count(heading)

    for phrase in AI_PHRASES:
        if phrase in norm:
            ai_score += 25
            reasons_ai.append(f"ai_filler:'{phrase}'")

    sup_roots_seen = set()
    sup_hits = []
    for s in SUPERLATIVES:
        root = s[:6]
        if s in norm and root not in sup_roots_seen:
            sup_hits.append(s)
            sup_roots_seen.add(root)
    if len(sup_hits) >= 2:
        spam_score += 25
        reasons_spam.append(f"superlative_stack:{sup_hits[:3]}")
    elif len(sup_hits) == 1:
        spam_score += 10
        reasons_spam.append(f"superlative:{sup_hits[0]}")

    if primary_keyword:
        kw_norm = _norm(primary_keyword)
        kw_tokens = [t for t in kw_norm.split() if len(t) >= 3]
        if kw_tokens:
            text_tokens = norm.split()
            token_hits = sum(text_tokens.count(t) for t in kw_tokens)
            density = token_hits / max(n_words, 1)
            if density > 0.5:
                spam_score += 30
                reasons_spam.append(f"kw_stuffing:density={density:.2f}")
            elif density > 0.35:
                spam_score += 15
                reasons_spam.append(f"kw_heavy:density={density:.2f}")

    if n_chars > 80:
        spam_score += 15
        reasons_spam.append(f"too_long:{n_chars}ch")
    elif n_chars < 15:
        spam_score += 10
        reasons_spam.append(f"too_short:{n_chars}ch")

    if any(norm.startswith(s) for s in QUERY_LIKE_STARTERS):
        ai_score += 5
        reasons_ai.append("query_like_start")

    if re.search(r"\w+\s+\w+.*(\?|:).*\w+", heading) and "?" in heading and ":" in heading:
        ai_score += 10
        reasons_ai.append("double_structure")

    n_caps = sum(1 for w in heading.split() if w[:1].isupper() and len(w) > 2)
    if n_words and n_caps / n_words > 0.4 and n_words >= 4:
        spam_score += 30
        reasons_spam.append("title_case_excess")

    if ":" in heading:
        parts = heading.split(":", 1)
        if len(parts[0].split()) <= 5:
            ai_score += 20
            reasons_ai.append("colon_ai_structure")

    vague = ["davvero", "proprio", "veramente"]
    vague_hits = [v for v in vague if v in norm]
    if vague_hits:
        ai_score += 8 * len(vague_hits)
        reasons_ai.append(f"vague_intensifier:{vague_hits}")

    return {
        "heading": heading,
        "chars": n_chars,
        "words": n_words,
        "ai_score": min(100, ai_score),
        "spam_score": min(100, spam_score),
        "reasons_ai": reasons_ai,
        "reasons_spam": reasons_spam,
        "verdict": _verdict(ai_score, spam_score),
    }


def _verdict(ai: int, spam: int) -> str:
    worst = max(ai, spam)
    if worst >= 60:
        return "RED"
    if worst >= 30:
        return "YELLOW"
    return "GREEN"


def score_page(h1: str, h2s: Iterable[str], primary_keyword: str = "") -> dict:
    h1_result = score_heading(h1, primary_keyword) if h1 else None
    h2_results = [score_heading(h, primary_keyword) for h in h2s]

    start_words = [_norm(h).split(" ", 1)[0] for h in h2s if h]
    repeated_starter = None
    if start_words:
        counts = {}
        for w in start_words:
            counts[w] = counts.get(w, 0) + 1
        max_w, max_c = max(counts.items(), key=lambda kv: kv[1])
        if max_c >= 3 and max_c / len(start_words) >= 0.4:
            repeated_starter = {"word": max_w, "count": max_c, "total": len(start_words)}

    all_scores = ([h1_result] if h1_result else []) + h2_results
    if all_scores:
        avg_ai = sum(s["ai_score"] for s in all_scores) / len(all_scores)
        avg_spam = sum(s["spam_score"] for s in all_scores) / len(all_scores)
    else:
        avg_ai = avg_spam = 0

    return {
        "h1": h1_result,
        "h2s": h2_results,
        "repeated_h2_starter": repeated_starter,
        "page_avg_ai": round(avg_ai, 1),
        "page_avg_spam": round(avg_spam, 1),
        "page_verdict": _verdict(int(avg_ai), int(avg_spam)),
    }


def main() -> int:
    data = json.load(sys.stdin)
    result = score_page(
        h1=data.get("h1", ""),
        h2s=data.get("h2s", []),
        primary_keyword=data.get("primary_keyword", ""),
    )
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
