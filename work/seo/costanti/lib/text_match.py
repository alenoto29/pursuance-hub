"""Text normalization + fuzzy matching for offer names.

Estratto da work/seo/arera/2026-04-13/match_offerte.py — stessa logica, isolata
come modulo riusabile e testabile.
"""
from __future__ import annotations

import re
import unicodedata

STOPWORDS = {
    "di", "la", "il", "e", "a", "per", "con", "del", "della",
    "gas", "luce", "energia", "casa", "offerta", "tariffa",
}


def norm(s: str) -> str:
    """Normalize: NFKD, lowercase, alphanumeric only, collapsed whitespace."""
    if not s:
        return ""
    s = unicodedata.normalize("NFKD", str(s))
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def tokens(s: str) -> list[str]:
    """Tokenize a normalized string, dropping stopwords."""
    return [t for t in norm(s).split() if t and t not in STOPWORDS]


def score_match(query_name: str, query_supplier: str, offer_name: str, offer_supplier: str = "") -> float:
    """Score an offer name against a query. Higher = better.

    Combines:
      - Jaccard on name tokens (stopwords removed)
      - Bonus 0.3 if all query tokens subset of offer tokens
      - Bonus (min 0.8) for squashed substring match of all significant tokens
      - Bonus 0.2 if suppliers share at least one token
    """
    q_full = set(tokens(query_name))
    o_tok = set(tokens(offer_name))
    if not q_full or not o_tok:
        return 0.0

    # Remove supplier tokens from query name (papernest often prefixes
    # "Hera Comm - Più Controllo" while ARERA has only "PiuControllo").
    q_sup = set(tokens(query_supplier))
    q_tok = q_full - q_sup
    if not q_tok:
        q_tok = q_full

    inter = q_tok & o_tok
    union = q_tok | o_tok
    name_score = len(inter) / len(union) if union else 0.0

    if q_tok.issubset(o_tok):
        name_score += 0.3

    # Squashed substring match: "Piu Controllo" vs "PiuControllo"
    sig = [t for t in q_tok if len(t) >= 3]
    squash = norm(offer_name).replace(" ", "")
    if sig and all(t in squash for t in sig):
        name_score = max(name_score, 0.8)

    # Supplier bonus
    sup_score = 0.0
    o_sup = set(tokens(offer_supplier))
    if q_sup and o_sup and (q_sup & o_sup):
        sup_score = 0.2

    return name_score + sup_score


def best_match(query_name: str, query_supplier: str, candidates: list[dict], min_score: float = 0.4) -> tuple[float, dict] | None:
    """Return (score, offer) for the best candidate above min_score, or None.

    Each candidate must have keys: `nome_offerta`, `supplier_name`.
    """
    best: tuple[float, dict] | None = None
    for c in candidates:
        s = score_match(query_name, query_supplier, c.get("nome_offerta", ""), c.get("supplier_name", ""))
        if s >= min_score and (best is None or s > best[0]):
            best = (s, c)
    return best


def precompute_tokens(name: str, supplier: str) -> dict:
    """Return cached fields for a name+supplier pair (used in fast scoring loops)."""
    return {
        "name_tok": set(tokens(name)),
        "sup_tok": set(tokens(supplier)),
        "name_squash": norm(name).replace(" ", ""),
    }


def score_match_cached(q_cache: dict, o_cache: dict) -> float:
    """Fast version of score_match using pre-computed token sets/squashes.

    q_cache and o_cache must come from precompute_tokens(). Avoids re-running
    norm()/tokens() inside the hot loop.
    """
    q_full = q_cache["name_tok"]
    o_tok = o_cache["name_tok"]
    if not q_full or not o_tok:
        return 0.0

    q_sup = q_cache["sup_tok"]
    q_tok = q_full - q_sup
    if not q_tok:
        q_tok = q_full

    inter_len = len(q_tok & o_tok)
    union_len = len(q_tok | o_tok)
    name_score = inter_len / union_len if union_len else 0.0

    if q_tok.issubset(o_tok):
        name_score += 0.3

    sig = [t for t in q_tok if len(t) >= 3]
    if sig:
        squash = o_cache["name_squash"]
        if all(t in squash for t in sig):
            if name_score < 0.8:
                name_score = 0.8

    sup_score = 0.0
    o_sup = o_cache["sup_tok"]
    if q_sup and o_sup and (q_sup & o_sup):
        sup_score = 0.2

    return name_score + sup_score
