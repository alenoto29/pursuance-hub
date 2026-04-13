"""CSV WP costanti I/O: load/save + Title parsing.

CSV ha 20 colonne (A-T):
    0=Fornitore 1=ID_text 2=Title_text 3=Constant_text 4=Content_text 5=Status_text
    6=(empty)
    7=ID_price 8=Title_price 9=Constant_price 10=Content(K) 11=L 12=M 13=N 14=Status_price
    15=(empty)
    16=CCV_annuale 17=CCV_mensile 18=Stima_mensile 19=Stima+CCV
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

# Column indices
COL_FORNITORE = 0
COL_ID_TEXT = 1
COL_TITLE_TEXT = 2
COL_CONSTANT_TEXT = 3
COL_CONTENT_TEXT = 4       # nome offerta
COL_STATUS_TEXT = 5
COL_ID_PRICE = 7
COL_TITLE_PRICE = 8         # chiave di lookup
COL_CONSTANT_PRICE = 9
COL_K = 10                  # prezzo principale (target update)
COL_L = 11
COL_M = 12
COL_N = 13
COL_STATUS_PRICE = 14
COL_CCV_ANN = 16
COL_CCV_MEN = 17
COL_STIMA_MEN = 18
COL_STIMA_CCV = 19

NUM_COLS = 20

# Pattern Title: IT_[provider]_[NRJ|GAS]_[NN]_[fascia_opt]_[Text|Prezzo]
TITLE_RE = re.compile(
    r"^IT_([a-z0-9]+)_(NRJ|GAS)_(\d{2})(?:_(F0|F1|F2|F3|F23|F7|F8|BF1|BF23))?_(Text|Prezzo)$",
    re.IGNORECASE,
)


def parse_title(title: str) -> dict | None:
    """Parse a Title string. Returns None if pattern doesn't match.

    Example:
        "IT_a2a_NRJ_02_F1_Prezzo" ->
            {"provider": "a2a", "commodity": "NRJ", "nn": "02",
             "fascia": "F1", "side": "Prezzo"}
    """
    if not title:
        return None
    m = TITLE_RE.match(title.strip())
    if not m:
        return None
    return {
        "provider": m.group(1).lower(),
        "commodity": m.group(2).upper(),
        "nn": m.group(3),
        "fascia": (m.group(4) or "unica").upper(),
        "side": m.group(5).capitalize(),
    }


def build_title(provider: str, commodity: str, nn: str, fascia: str, side: str) -> str:
    """Build a Title string from components.

    fascia="unica" (for gas) → no fascia suffix.
    side: "Text" or "Prezzo"
    """
    fascia_norm = fascia.upper() if fascia else ""
    if fascia_norm and fascia_norm != "UNICA":
        return f"IT_{provider}_{commodity}_{nn}_{fascia_norm}_{side}"
    return f"IT_{provider}_{commodity}_{nn}_{side}"


def load(path: str | Path) -> tuple[list[str], list[list[str]]]:
    """Load the costanti CSV. Returns (header, rows)."""
    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        all_rows = list(reader)
    if not all_rows:
        raise ValueError(f"CSV {path} is empty")
    header, rows = all_rows[0], all_rows[1:]
    # Normalize row length to NUM_COLS (pad with empty strings)
    for i, r in enumerate(rows):
        if len(r) < NUM_COLS:
            rows[i] = r + [""] * (NUM_COLS - len(r))
        elif len(r) > NUM_COLS:
            rows[i] = r[:NUM_COLS]
    return header, rows


def save(path: str | Path, header: list[str], rows: list[list[str]]) -> None:
    """Save rows to CSV with standard quoting."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
        writer.writerow(header)
        writer.writerows(rows)


def build_title_lookup(rows: list[list[str]]) -> dict[str, list[int]]:
    """Build dict: Title_price → list of row indices.

    Una stessa Title può apparire su più righe (duplicati nel CSV WP reale).
    Restituiamo una lista per gestirli tutti.
    """
    lookup: dict[str, list[int]] = {}
    for i, r in enumerate(rows):
        t = r[COL_TITLE_PRICE].strip()
        if t:
            lookup.setdefault(t, []).append(i)
    return lookup


def build_provider_map(rows: list[list[str]]) -> tuple[dict[str, str], dict[str, str]]:
    """Build (provider_display→provider_simplified, simplified→display) maps.

    Deriva i nomi semplificati dai Title esistenti, che sono la fonte di verità
    (non hardcodare regole di semplificazione).
    """
    display_to_simple: dict[str, str] = {}
    simple_to_display: dict[str, str] = {}
    for r in rows:
        title = r[COL_TITLE_PRICE].strip()
        parsed = parse_title(title)
        if not parsed:
            continue
        display = r[COL_FORNITORE].strip()
        simple = parsed["provider"]
        if display and simple:
            if display not in display_to_simple:
                display_to_simple[display] = simple
            if simple not in simple_to_display:
                simple_to_display[simple] = display
    return display_to_simple, simple_to_display


def build_ambiguous_providers(rows: list[list[str]]) -> set[str]:
    """Return the set of simplified provider names used by MULTIPLE DISTINCT
    suppliers in the CSV.

    Esempio reale: il CSV WP ha `IT_energia_NRJ_05_*`, `IT_energia_NRJ_06_*`, …
    appartenenti a 17 fornitori diversi (ENERGIA PULITA, ENERGIA SOCIALE,
    ENERGIA VERDE ITALIA, …). Tutti condividono il simplified `energia`.

    Se per una NUOVA offerta added riusassimo `energia`, il progressivo NN
    esploderebbe sotto un nome già collettivo. Invece: quando il simplified
    ereditato è in questo set, va RIGENERATO via `naming.simplify_supplier` per
    ottenere un nome distinto (es. `pulita`, `sociale`, `verdeitalia`).

    Distinctness criterion: due display names sono "lo stesso fornitore" se
    `simplify_supplier()` produce la stessa stringa. Questo evita falsi positivi
    per varianti di scrittura ("A2A Energia" vs "A2A ENERGIA SPA" → entrambi `a2a`).
    """
    from collections import defaultdict

    from .naming import simplify_supplier

    simple_to_canonical: dict[str, set[str]] = defaultdict(set)
    for r in rows:
        title = r[COL_TITLE_PRICE].strip()
        parsed = parse_title(title)
        if not parsed:
            continue
        display = r[COL_FORNITORE].strip()
        if not display:
            continue
        # Normalize display to its canonical simplified form (independent of CSV inherited naming)
        canonical = simplify_supplier(display)
        if not canonical:
            canonical = display.lower()
        simple_to_canonical[parsed["provider"]].add(canonical)
    return {s for s, canonicals in simple_to_canonical.items() if len(canonicals) > 1}


def max_progressivo(rows: list[list[str]]) -> dict[tuple[str, str], int]:
    """For each (provider_simplified, commodity), return max NN seen."""
    result: dict[tuple[str, str], int] = {}
    for r in rows:
        parsed = parse_title(r[COL_TITLE_PRICE].strip())
        if not parsed:
            continue
        key = (parsed["provider"], parsed["commodity"])
        nn = int(parsed["nn"])
        if nn > result.get(key, 0):
            result[key] = nn
    return result


def max_id(rows: list[list[str]], col: int) -> int:
    """Return max numeric ID in a column (B or H), ignoring empty/non-numeric cells."""
    m = 0
    for r in rows:
        v = r[col].strip()
        if v.isdigit():
            n = int(v)
            if n > m:
                m = n
    return m
