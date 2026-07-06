#!/usr/bin/env python3
"""P1 — extract_offers.py: parse price_history_by_fornitore.html and emit offerte JSON for a fornitore at a specific snap date."""

import argparse
import json
import sys
from pathlib import Path
from bs4 import BeautifulSoup
import lxml.etree as ET

NS = {"a": "http://www.acquirenteunico.it/schemas/SII_AU/OffertaRetail/01"}
TIPO_CLIENTE_MAP = {"01": "domestico", "02": "non domestico", "03": "condominio"}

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


def _xml_text(el, path):
    found = el.find(path, NS)
    return (found.text or "").strip() if found is not None and found.text else ""


def _xml_price_fields(offerta, commodity):
    """Extract the seller energy component and annual fixed charge."""
    energy = {"01": 0.0, "02": 0.0, "03": 0.0, "mono": 0.0}
    seen_energy = {key: False for key in energy}
    ccv = 0.0
    seen_ccv = False
    energy_unit = "03" if commodity == "luce" else "04"

    for component in offerta.findall("a:ComponenteImpresa", NS):
        macroarea = _xml_text(component, "a:MACROAREA")
        for interval in component.findall("a:IntervalloPrezzi", NS):
            raw_price = _xml_text(interval, "a:PREZZO")
            unit = _xml_text(interval, "a:UNITA_MISURA")
            band = _xml_text(interval, "a:FASCIA_COMPONENTE") or "mono"
            try:
                price = float(raw_price.replace(",", "."))
            except ValueError:
                continue
            if macroarea == "01" and unit in {"01", "02"}:
                ccv += price
                seen_ccv = True
            elif unit == energy_unit:
                key = band if band in energy else "mono"
                energy[key] += price
                seen_energy[key] = True

    if commodity == "gas":
        f1 = energy["mono"] if seen_energy["mono"] else (energy["01"] if seen_energy["01"] else None)
        return f1, None, None, ccv if seen_ccv else None

    f1 = energy["01"] if seen_energy["01"] else (energy["mono"] if seen_energy["mono"] else None)
    f2 = energy["02"] if seen_energy["02"] else None
    f3 = energy["03"] if seen_energy["03"] else None
    return f1, f2, f3, ccv if seen_ccv else None


def extract_xml(xml_luce, xml_gas, fornitore_slug, supplier_piva, snap_date):
    offers = []
    seen_codes = set()
    parser = ET.XMLParser(resolve_entities=False, no_network=True, remove_comments=True)

    for xml_path, commodity, category in (
        (xml_luce, "luce", "E_MLIBERO"),
        (xml_gas, "gas", "G_MLIBERO"),
    ):
        root = ET.parse(str(xml_path), parser).getroot()
        for offerta in root.findall("a:offerta", NS):
            if _xml_text(offerta, ".//a:PIVA_UTENTE") != supplier_piva:
                continue
            cod = _xml_text(offerta, ".//a:COD_OFFERTA")
            if not cod or cod in seen_codes:
                continue
            seen_codes.add(cod)

            tipo_code = _xml_text(offerta, ".//a:TIPO_OFFERTA")
            tipo = {"01": "fisso", "02": "variabile"}.get(tipo_code, tipo_code)
            cliente_code = _xml_text(offerta, ".//a:TIPO_CLIENTE")
            f1, f2, f3, ccv = _xml_price_fields(offerta, commodity)
            data_fine = _xml_text(offerta, ".//a:DATA_FINE").split("_", 1)[0]

            offers.append({
                "nome": _xml_text(offerta, ".//a:NOME_OFFERTA"),
                "commodity": commodity,
                "tipo": tipo,
                "tipo_cliente": TIPO_CLIENTE_MAP.get(cliente_code, cliente_code),
                "categoria": category,
                "F1": f"{f1:.6f}" if f1 is not None else "—",
                "F2": f"{f2:.6f}" if f2 is not None else "—",
                "F3": f"{f3:.6f}" if f3 is not None else "—",
                "CCV": f"{ccv:.2f}" if ccv is not None else "—",
                "scadenza": data_fine or "—",
                "durata_mesi": _xml_text(offerta, ".//a:DURATA") or "—",
                "cod_offerta": cod,
            })

    return {
        "fornitore": fornitore_slug,
        "snap_date": snap_date,
        "total": len(offers),
        "offerte": offers,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source")
    ap.add_argument("--xml-luce")
    ap.add_argument("--xml-gas")
    ap.add_argument("--master")
    ap.add_argument("--piva")
    ap.add_argument("--fornitore", required=True)
    ap.add_argument("--snap-date", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.xml_luce and args.xml_gas:
        piva = args.piva
        if not piva and args.master:
            master = json.loads(Path(args.master).read_text())
            piva = master.get(args.fornitore, {}).get("piva")
        if not piva:
            ap.error("XML extraction requires --piva or a master entry with piva")
        data = extract_xml(args.xml_luce, args.xml_gas, args.fornitore, piva, args.snap_date)
    elif args.source:
        data = extract(args.source, args.fornitore, args.snap_date)
    else:
        ap.error("provide --source or both --xml-luce and --xml-gas")
    if data["total"] == 0:
        print(f"WARN: zero offerte found for {args.fornitore} at {args.snap_date}", file=sys.stderr)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(data, indent=2, ensure_ascii=False))
    print(f"Extracted {data['total']} offerte for {args.fornitore} -> {args.out}")


if __name__ == "__main__":
    main()
