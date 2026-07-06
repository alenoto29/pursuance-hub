#!/usr/bin/env python3
"""
Estrae da snapshot 2026-05-04:
1. Top-10 offerte piu economiche per: luce ML fissa/variabile, gas ML fissa/variabile, luce PLACET fissa/variabile, gas PLACET fissa/variabile
2. Offerte con DATA_FINE compresa tra 2026-05-14 e 2026-05-17 (incluso)

Riusa parser di scripts/arera_comparator.py.
"""

import os, sys, csv
from datetime import datetime, date
import xml.etree.ElementTree as ET
from collections import defaultdict

ROOT = "/Users/alessandro.noto/Desktop/pursuance-hub"
sys.path.insert(0, os.path.join(ROOT, "work/seo/skills/arera-comparator/scripts"))
from arera_comparator import (
    parse_csv_placet, parse_xml_ml, detect_category,
    main_price_for_sort, CATEGORIES,
)

SNAP_DIR = os.path.join(ROOT, "work/seo/arera/2026-05-04")

# --- 1. Parse all 4 files ---
piva_map = {}
all_offers = []

# CSV first (build piva_map)
for fn in sorted(os.listdir(SNAP_DIR)):
    fp = os.path.join(SNAP_DIR, fn)
    cat = detect_category(fn)
    if not cat:
        continue
    if fn.endswith(".csv"):
        offers, pm = parse_csv_placet(fp, cat)
        piva_map.update(pm)
        all_offers.extend(offers)

# XML
for fn in sorted(os.listdir(SNAP_DIR)):
    fp = os.path.join(SNAP_DIR, fn)
    cat = detect_category(fn)
    if not cat or not fn.endswith(".xml"):
        continue
    offers = parse_xml_ml(fp, cat, piva_map)
    all_offers.extend(offers)

print(f"Totale offerte 4.5: {len(all_offers)}", file=sys.stderr)

# --- 2. Filter domestico-only for ranking (avoid business offers polluting podium) ---
def is_domestic(o):
    ct = (o.get("client_type") or "").lower()
    return "dom" in ct or ct == ""

# --- 3. Cheapest per category (no zero, domestico) ---
groups = defaultdict(list)
for o in all_offers:
    if o.get("zero_flag"):
        continue
    if not is_domestic(o):
        continue
    if o["price_type"] not in ("fissa", "variabile"):
        continue
    if not o["prices"]:
        continue
    key = f"{o['category']}_{o['price_type']}"
    groups[key].append(o)

CATEGORY_LABELS = {
    "E_MLIBERO_fissa": "Luce Mercato Libero — FISSA",
    "E_MLIBERO_variabile": "Luce Mercato Libero — VARIABILE",
    "G_MLIBERO_fissa": "Gas Mercato Libero — FISSA",
    "G_MLIBERO_variabile": "Gas Mercato Libero — VARIABILE",
    "E_PLACET_fissa": "Luce PLACET — FISSA",
    "E_PLACET_variabile": "Luce PLACET — VARIABILE",
    "G_PLACET_fissa": "Gas PLACET — FISSA",
    "G_PLACET_variabile": "Gas PLACET — VARIABILE",
}

print("\n" + "=" * 80)
print("TOP-10 OFFERTE PIU ECONOMICHE (2026-05-04, solo domestico)")
print("=" * 80)
for key in CATEGORY_LABELS:
    label = CATEGORY_LABELS[key]
    ranked = sorted(groups.get(key, []), key=main_price_for_sort)[:10]
    print(f"\n## {label}")
    if not ranked:
        print("  (nessuna offerta)")
        continue
    print(f"{'#':>2} | {'Fornitore':<35} | {'Nome offerta':<55} | Prezzo | CCV €/a")
    print("-" * 130)
    for i, o in enumerate(ranked, 1):
        sup = (o["supplier"] or "")[:35]
        nm = (o["name"] or "")[:55]
        p = main_price_for_sort(o)
        is_gas = o["category"].startswith("G_")
        if o["price_type"] == "variabile":
            prc = f"{p:.6f} α"
        elif is_gas:
            prc = f"{p:.6f} €/Smc"
        else:
            prc = f"{p:.6f} €/kWh"
        ccv = f"{o['ccv']:.2f}" if o.get("ccv") is not None else "—"
        print(f"{i:>2} | {sup:<35} | {nm:<55} | {prc:>14} | {ccv}")

# --- 4. Expiring 14.5–17.5 ---
print("\n\n" + "=" * 80)
print("OFFERTE IN SCADENZA TRA 2026-05-14 E 2026-05-17 (incluso)")
print("=" * 80)

WIN_START = date(2026, 5, 14)
WIN_END = date(2026, 5, 17)

def parse_dt(s):
    if not s:
        return None
    s = s.strip().split("_")[0]  # strip time
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None

expiring = []

# CSV: data_fine column
for fn in sorted(os.listdir(SNAP_DIR)):
    if not fn.endswith(".csv"):
        continue
    cat = detect_category(fn)
    if not cat:
        continue
    fp = os.path.join(SNAP_DIR, fn)
    with open(fp, "r", encoding="utf-8", errors="ignore") as f:
        reader = csv.DictReader(f)
        for row in reader:
            df = parse_dt(row.get("data_fine"))
            if df and WIN_START <= df <= WIN_END:
                expiring.append({
                    "category": cat,
                    "supplier": (row.get("denominazione") or "").strip(),
                    "name": (row.get("nome_offerta") or "").strip(),
                    "tipo": (row.get("tipo_offerta") or "").strip(),
                    "data_fine": df.isoformat(),
                })

# XML: ValiditaOfferta/DATA_FINE
for fn in sorted(os.listdir(SNAP_DIR)):
    if not fn.endswith(".xml"):
        continue
    cat = detect_category(fn)
    if not cat:
        continue
    fp = os.path.join(SNAP_DIR, fn)
    tree = ET.parse(fp)
    root = tree.getroot()
    ns = ""
    if "{" in root.tag:
        ns = root.tag.split("}")[0] + "}"

    def tag(n):
        return f"{ns}{n}"

    for off in root.findall(tag("offerta")):
        det = off.find(tag("DettaglioOfferta"))
        if det is None:
            continue
        nome = (det.findtext(tag("NOME_OFFERTA"), "") or "").strip()
        tipo_code = (det.findtext(tag("TIPO_OFFERTA"), "") or "").strip()
        tipo = {"01": "fissa", "02": "variabile"}.get(tipo_code, tipo_code)

        ids_el = off.find(tag("IdentificativiOfferta"))
        piva = (ids_el.findtext(tag("PIVA_UTENTE"), "") if ids_el is not None else "") or ""
        sup = piva_map.get(piva.strip(), piva.strip())

        # Search for ValiditaOfferta — can have multiple, take latest DATA_FINE
        latest = None
        for v in off.findall(tag("ValiditaOfferta")):
            df = parse_dt(v.findtext(tag("DATA_FINE"), ""))
            if df and (latest is None or df > latest):
                latest = df
        if latest and WIN_START <= latest <= WIN_END:
            expiring.append({
                "category": cat,
                "supplier": sup,
                "name": nome,
                "tipo": tipo,
                "data_fine": latest.isoformat(),
            })

# Group + print
print(f"\nTotale: {len(expiring)} offerte\n")
by_cat = defaultdict(list)
for x in expiring:
    by_cat[x["category"]].append(x)

for cat in sorted(by_cat.keys()):
    rows = sorted(by_cat[cat], key=lambda r: (r["data_fine"], r["supplier"], r["name"]))
    print(f"\n## {CATEGORIES.get(cat, cat)} ({len(rows)})")
    print(f"{'Scadenza':<12} | {'Tipo':<10} | {'Fornitore':<35} | Nome offerta")
    print("-" * 130)
    for r in rows:
        print(f"{r['data_fine']:<12} | {r['tipo']:<10} | {r['supplier'][:35]:<35} | {r['name']}")
