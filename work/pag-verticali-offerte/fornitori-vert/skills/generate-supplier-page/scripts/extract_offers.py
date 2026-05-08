#!/usr/bin/env python3
"""P1 — extract_offers.py: parse price_history_by_fornitore.html and emit offerte JSON for a fornitore at a specific snap date."""

import argparse
import json
import sys
from pathlib import Path
from bs4 import BeautifulSoup

CAT_MAP = {
    "E_MLIBERO": "luce",
    "E_PLACET": "luce",
    "G_MLIBERO": "gas",
    "G_PLACET": "gas",
}

TIPO_MAP = {
    "fisso": "fisso",
    "fissa": "fisso",
    "prezzo fisso": "fisso",
    "variabile": "variabile",
    "prezzo variabile": "variabile",
}

HEADER_MAP = {
    "F1": "F1",
    "F2": "F2",
    "F3": "F3",
    "MONO": "F1",
    "CCV": "CCV",
    "Scadenza offerta": "scadenza",
    "Scadenza": "scadenza",
    "Durata (mesi)": "durata_mesi",
    "Durata": "durata_mesi",
    "COD_OFFERTA": "cod_offerta",
    "COD": "cod_offerta",
}

OFFER_FIELDS = ["F1", "F2", "F3", "CCV", "scadenza", "durata_mesi", "cod_offerta"]


SUPPLIER_SLUG_RULES = [
    ("a2a", ["a2a"]),
    ("eni", ["eni", "plenitude"]),
    ("enel", ["enel"]),
    ("edison", ["edison"]),
    ("iren", ["iren"]),
    ("hera", ["hera"]),
    ("acea", ["acea"]),
    ("sorgenia", ["sorgenia"]),
    ("octopus", ["octopus"]),
    ("wekiwi", ["wekiwi"]),
    ("illumia", ["illumia"]),
    ("e.on", ["eon", "e.on"]),
    ("engie", ["engie"]),
    ("dolomiti", ["dolomiti"]),
    ("agsm", ["agsm"]),
    ("nextenergy", ["nextenergy", "next-energy"]),
    ("greennetwork", ["greennetwork", "green-network"]),
]


def normalize_supplier_slug(s):
    """ARERA data-supplier blob (lowercase, no spaces, suffix-stripped) → canonical fornitore slug.
    Heuristic: strip corporate suffixes (spa/srl/societabenefit/inbreve/...) then prefix-match against SUPPLIER_SLUG_RULES.
    Fallback: return cleaned string (so unmapped suppliers still extract — adjust SUPPLIER_SLUG_RULES if needed)."""
    s = s.lower()
    for noise in ("spa", "srl", "societabenefit", "inbreve", "energiaegasitaliaspa", "energia"):
        s = s.replace(noise, "")
    s = s.replace("-", "").replace(".", "").replace(" ", "").strip()
    for canonical, prefixes in SUPPLIER_SLUG_RULES:
        if any(s.startswith(p.replace("-", "").replace(".", "")) for p in prefixes):
            return canonical
    return s


def normalize_tipo(t):
    return TIPO_MAP.get(t.strip().lower(), t.strip().lower())


def build_column_map(table):
    """Map column index -> normalized field name from <th> row. Skip 'Data snap' col."""
    head_row = table.find("tr")
    if not head_row:
        return {}
    cols = {}
    for i, th in enumerate(head_row.find_all("th")):
        label = th.get_text(strip=True)
        field = HEADER_MAP.get(label)
        if field:
            cols[i] = field
    return cols


def extract(source_path, fornitore_slug, snap_date):
    html = Path(source_path).read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")
    offers = []
    seen_names = set()

    for card in soup.find_all("div", class_="offer-card"):
        supplier_attr = card.get("data-supplier", "")
        if normalize_supplier_slug(supplier_attr) != fornitore_slug:
            continue

        meta = card.find("div", class_="offer-meta")
        if not meta:
            continue
        name_el = meta.find("span", class_="offer-name")
        if not name_el:
            continue
        nome = name_el.get_text(strip=True)
        if nome in seen_names:
            continue
        seen_names.add(nome)

        cat = card.get("data-cat", "")
        commodity = CAT_MAP.get(cat, "unknown")
        tipo = normalize_tipo(card.get("data-tipo", "unknown"))

        table = card.find("table")
        if not table:
            continue
        col_map = build_column_map(table)
        snap_row = None
        for tr in table.find_all("tr"):
            date_td = tr.find("td", class_="date-col")
            if date_td and date_td.get_text(strip=True) == snap_date:
                snap_row = tr
                break
        if not snap_row:
            continue

        cells = snap_row.find_all("td")
        offer = {
            "nome": nome,
            "commodity": commodity,
            "tipo": tipo,
            "categoria": cat,
        }
        for f in OFFER_FIELDS:
            offer[f] = "—"
        for i, cell in enumerate(cells):
            field = col_map.get(i)
            if field:
                offer[field] = cell.get_text(strip=True)
        offers.append(offer)

    return {
        "fornitore": fornitore_slug,
        "snap_date": snap_date,
        "total": len(offers),
        "offerte": offers,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True)
    ap.add_argument("--fornitore", required=True)
    ap.add_argument("--snap-date", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    data = extract(args.source, args.fornitore, args.snap_date)
    if data["total"] == 0:
        print(f"WARN: zero offerte found for {args.fornitore} at {args.snap_date}", file=sys.stderr)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(data, indent=2, ensure_ascii=False))
    print(f"Extracted {data['total']} offerte for {args.fornitore} -> {args.out}")


if __name__ == "__main__":
    main()
