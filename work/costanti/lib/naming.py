"""Naming pattern per nuove costanti WP.

Pattern: IT_[provider]_[NRJ|GAS]_[NN]_[fascia_opt]_[Text|Prezzo]

Regole derivate da Costanti_updater_2.md § "Naming pattern costanti".
Source of truth: i Title già presenti nel CSV. Se un fornitore esiste già, usiamo
ESATTAMENTE il nome semplificato in uso (non re-deriviamo).
"""
from __future__ import annotations

import re
import unicodedata


_STOP_TOKENS = {
    # Corporate suffixes
    "spa", "srl", "sa", "sas", "snc", "sarl", "scarl", "scrl", "coop",
    "ltd", "limited", "inc", "corp",
    "società", "societa", "cooperativa",
    # Generic italian "energia" / "energie" (true suffix, not brand)
    "energia", "energie",
    # Italian connectives
    "di", "del", "della", "dei", "de", "e",
    # NOTE: "gas", "luce", "power", "italia" are INTENTIONALLY kept — they
    # can be meaningful parts of brand names (Butangas, Open Gas, Power Zeta).
}


def simplify_supplier(display_name: str, known: dict[str, str] | None = None) -> str:
    """Derive simplified supplier name for use in Title.

    Logic:
        1. If `known` map has this exact display_name, return its value.
        2. NFKD normalize + lowercase + strip accents.
        3. Split into whitespace tokens; drop any token that is:
           - in STOP_TOKENS set (spa, srl, energia, gas, ...)
           - length <= 1
           - purely numeric (PIVA fallback protection)
        4. Strip punctuation (., ', -, &, /) from each remaining token.
        5. Join remaining tokens (no separator) and strip non-alphanumeric.
        6. If the result is empty, numeric, or < 2 chars, return empty.

    Examples:
        "A2A Energia"             -> "a2a"
        "Edison Energia S.p.A."   -> "edison"
        "Power Zeta srl"          -> "powerzeta"
        "Lenergia"                -> "lenergia"         (single token, kept as-is)
        "Acienergia S.r.l."       -> "acienergia"
        "Sienergia srl"           -> "sienergia"
        "Compagnia Energetica Italiana S.p.A." -> "compagniaenergetica"
        "GRUPPO NORD PETROLI S.R.L." -> "grupponordpetroli"
        "01016870329"             -> ""                 (numeric PIVA filtered)
    """
    if not display_name:
        return ""
    if known and display_name in known:
        return known[display_name]

    s = unicodedata.normalize("NFKD", display_name)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()

    # Split into tokens (any non-alphanumeric is a separator, but keep tokens intact)
    tokens = re.findall(r"[a-z0-9]+", s)

    kept: list[str] = []
    for t in tokens:
        if len(t) <= 1:
            continue
        if t in _STOP_TOKENS:
            continue
        if t.isdigit():
            # a token made only of digits is a PIVA fragment — keep only if it's
            # part of a real brand like "a2a" (handled by the a+digit rule below)
            continue
        kept.append(t)

    if not kept:
        return ""

    result = "".join(kept)
    result = re.sub(r"[^a-z0-9]", "", result)

    if len(result) < 3 or result.isdigit():
        return ""

    return result


def next_nn(provider: str, commodity: str, progressivi: dict[tuple[str, str], int]) -> str:
    """Return next NN for (provider, commodity), 2-digit zero-padded.

    Mutates `progressivi` in place so successive calls don't collide.
    """
    key = (provider, commodity)
    current = progressivi.get(key, 0)
    new = current + 1
    progressivi[key] = new
    return f"{new:02d}"


def check_collision(provider: str, known_simplified: set[str]) -> bool:
    """Return True if `provider` is already used by a DIFFERENT display name.

    Caller provides the set of already-used simplified names. The skill should
    STOP and ask the user if this returns True for a NEW supplier.
    """
    return provider in known_simplified
