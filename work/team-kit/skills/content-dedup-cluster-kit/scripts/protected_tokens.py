#!/usr/bin/env python3
"""DB of tokens that must survive a rewrite verbatim.

Reused by auto_rewrite to validate that the host agent did not drop or alter
prices, ARERA codes, CTA constants, link hrefs, or supplier proper nouns.
"""
from __future__ import annotations

import re

# Supplier proper nouns (whitelist — never reworded). Kept small/explicit for the
# Iren pilot; extend when generalizing to other fornitori.
SUPPLIER_NAMES = (
    "Iren", "Enel", "Eni", "A2A", "Edison", "Hera", "Sorgenia",
    "Acea", "Estra", "Dolomiti", "Iberdrola", "Plenitude",
)

_PATTERNS = (
    re.compile(r"\$IT_NRJ_[A-Z0-9_]+\$"),                       # CTA constants
    re.compile(r"https?://[^\s\"'<>)]+"),                       # link hrefs / urls
    re.compile(r"\d+(?:[.,]\d+)?\s?€/(?:kWh|Smc|mese|anno)"),   # unit prices
    re.compile(r"€\s?\d+(?:[.,]\d+)?"),                         # euro amounts
    re.compile(r"\d+(?:[.,]\d+)?\s?%"),                         # percentages
    re.compile(r"\b(?:PUN|PSV|CCV|PCV|F0|F1|F2|F3)\b"),         # ARERA codes
    re.compile(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b"),                 # dates
)


def extract_protected(text: str) -> set[str]:
    """Return the set of protected token strings found in `text`."""
    found: set[str] = set()
    for pattern in _PATTERNS:
        found.update(m.group(0) for m in pattern.finditer(text))
    for name in SUPPLIER_NAMES:
        if re.search(rf"\b{re.escape(name)}\b", text):
            found.add(name)
    return found


def tokens_preserved(before: str, after: str) -> tuple[bool, list[str]]:
    """True iff every protected token present in `before` is still in `after`.

    Returns (ok, missing_tokens). Counts multiplicity loosely (presence-based):
    SEO prose rarely needs duplicate prices, and presence is the safe invariant.
    """
    required = extract_protected(before)
    after_tokens = extract_protected(after)
    missing = sorted(tok for tok in required if tok not in after_tokens)
    return (not missing, missing)
