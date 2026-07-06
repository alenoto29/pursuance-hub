"""Price parsing and formatting.

Conversione tra formato italiano (virgola) e float Python, gestione stringhe
PUN/PSV per offerte variabili. Regole esaustive nella tabella `Costanti_updater_2.md`
del vecchio workflow.
"""
from __future__ import annotations

import re

# Pattern: numero decimale con virgola o punto, opzionalmente seguito da unità
_NUMBER_RE = re.compile(r"[-+]?\d+(?:[.,]\d+)?")
_UNIT_RE = re.compile(r"€/(kWh|Smc|anno|mese|pdp|pdr)", re.IGNORECASE)


def parse_price(raw: str) -> tuple[float | None, str, str]:
    """Parse a price string into (value, kind, unit).

    Returns:
        value: float or None if not parsable
        kind:  "fisso" | "variabile_pun" | "variabile_psv" | "pun_only" | "psv_only" | "empty"
        unit:  "€/kWh" | "€/Smc" | "" (if not determinable)

    Examples:
        "0,19100 €/kWh"            -> (0.19100, "fisso",          "€/kWh")
        "PUN + 0,039996 €/kWh*"    -> (0.039996, "variabile_pun",  "€/kWh")
        "PSV + 0.20000 €/Smc"      -> (0.20000, "variabile_psv",   "€/Smc")
        "PUN"                       -> (None, "pun_only",         "€/kWh")
        "PSV"                       -> (None, "psv_only",         "€/Smc")
        "0,00 €"                    -> (0.0, "fisso",              "")
        ""                          -> (None, "empty",             "")
    """
    if raw is None:
        return None, "empty", ""
    s = raw.strip()
    if not s:
        return None, "empty", ""

    # Clean asterisks and extra spaces
    s_clean = s.replace("*", "").strip()

    unit_match = _UNIT_RE.search(s_clean)
    unit = ""
    if unit_match:
        u = unit_match.group(1).lower()
        unit = f"€/{ {'kwh': 'kWh', 'smc': 'Smc', 'anno': 'anno', 'mese': 'mese', 'pdp': 'pdp', 'pdr': 'pdr'}[u]}"

    upper = s_clean.upper()
    has_pun = "PUN" in upper
    has_psv = "PSV" in upper

    num_match = _NUMBER_RE.search(s_clean)
    value: float | None = None
    if num_match:
        try:
            value = float(num_match.group(0).replace(",", "."))
        except ValueError:
            value = None

    if has_pun and value is not None:
        return value, "variabile_pun", unit or "€/kWh"
    if has_psv and value is not None:
        return value, "variabile_psv", unit or "€/Smc"
    if has_pun:
        return None, "pun_only", "€/kWh"
    if has_psv:
        return None, "psv_only", "€/Smc"
    if value is not None:
        return value, "fisso", unit

    return None, "empty", ""


def format_price_k(value: float | None, kind: str, commodity: str) -> str:
    """Format a price for colonna K of the costanti CSV (italian format).

    commodity: "NRJ" | "GAS"

    Rules (from Costanti_updater_2.md):
        fisso NRJ      -> "0,XXXXX €/kWh"  (5 decimals by default)
        fisso GAS      -> "0,XXXX €/Smc"   (4 decimals by default)
        variabile NRJ  -> "0,XXXXXX €/kWh" (6 decimals, spread only)
        variabile GAS  -> "0,XXXXX €/Smc"  (5 decimals, spread only)
        pun_only NRJ   -> "PUN"
        psv_only GAS   -> "PSV"

    The decimal precision preserves the source precision when possible; defaults
    above apply when the source is a plain float without a known precision.
    """
    if kind == "pun_only" or (value is None and commodity == "NRJ"):
        return "PUN"
    if kind == "psv_only" or (value is None and commodity == "GAS"):
        return "PSV"
    if value is None:
        return ""

    if commodity == "NRJ":
        unit = "€/kWh"
        decimals = 6 if kind.startswith("variabile") else 5
    else:
        unit = "€/Smc"
        decimals = 5 if kind.startswith("variabile") else 4

    num = f"{value:.{decimals}f}".replace(".", ",")
    return f"{num} {unit}"


def format_price_lmn(value: float | None, kind: str, commodity: str) -> str:
    """Format a price for colonne L, M, N of the costanti CSV.

    Regole:
        fisso          -> stesso valore di K
        variabile NRJ  -> "PUN + 0,XXXXXX €/kWh"
        variabile GAS  -> "PSV + 0,XXXXX €/Smc"
        pun_only       -> "PUN"
        psv_only       -> "PSV"
    """
    if kind == "pun_only":
        return "PUN"
    if kind == "psv_only":
        return "PSV"
    if kind == "fisso":
        return format_price_k(value, kind, commodity)
    if value is None:
        return "PUN" if commodity == "NRJ" else "PSV"

    if kind == "variabile_pun" or (kind.startswith("variabile") and commodity == "NRJ"):
        num = f"{value:.6f}".replace(".", ",")
        return f"PUN + {num} €/kWh"
    if kind == "variabile_psv" or (kind.startswith("variabile") and commodity == "GAS"):
        num = f"{value:.5f}".replace(".", ",")
        return f"PSV + {num} €/Smc"

    return format_price_k(value, "fisso", commodity)


def format_ccv_annual(value: float | None) -> str:
    """Format a CCV annuale value for colonna Q. Returns '0 €' if None."""
    if value is None or value == 0:
        return "0 €"
    if value == int(value):
        return f"{int(value)} €"
    return f"{value:.2f} €"


def format_ccv_monthly(annual: float | None) -> str:
    """Format a CCV mensile value for colonna R (annual / 12)."""
    if annual is None or annual == 0:
        return "0"
    monthly = annual / 12.0
    if monthly == int(monthly):
        return f"{int(monthly)} €"
    return f"{monthly:.2f} €"


def prices_equal(a: float | None, b: float | None, tol: float = 1e-6) -> bool:
    """Float comparison with tolerance. None == None, None != number."""
    if a is None and b is None:
        return True
    if a is None or b is None:
        return False
    return abs(a - b) <= tol
