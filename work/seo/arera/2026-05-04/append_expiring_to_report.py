#!/usr/bin/env python3
"""Genera sezione HTML scadenze 14.5-17.5 e la inietta nel report ARERA."""
import os, sys, csv, html as H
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
REPORT = os.path.join(ROOT, "work/seo/skills/arera-comparator/output/report_27_vs_4mag.html")

WIN_START = date(2026, 5, 14)
WIN_END = date(2026, 5, 17)

# --- Parse + cheapest podium ---
piva_map = {}
all_offers = []
for fn in sorted(os.listdir(SNAP_DIR)):
    fp = os.path.join(SNAP_DIR, fn)
    cat = detect_category(fn)
    if not cat:
        continue
    if fn.endswith(".csv"):
        offers, pm = parse_csv_placet(fp, cat)
        piva_map.update(pm)
        all_offers.extend(offers)
for fn in sorted(os.listdir(SNAP_DIR)):
    fp = os.path.join(SNAP_DIR, fn)
    cat = detect_category(fn)
    if not cat or not fn.endswith(".xml"):
        continue
    all_offers.extend(parse_xml_ml(fp, cat, piva_map))

def is_dom(o):
    ct = (o.get("client_type") or "").lower()
    return "dom" in ct or ct == ""

groups = defaultdict(list)
for o in all_offers:
    if o.get("zero_flag") or not is_dom(o) or not o["prices"]:
        continue
    if o["price_type"] not in ("fissa","variabile"):
        continue
    groups[f"{o['category']}_{o['price_type']}"].append(o)

CAT_LABELS = [
    ("E_MLIBERO_fissa", "Luce ML — Fissa", "€/kWh"),
    ("E_MLIBERO_variabile", "Luce ML — Variabile", "α"),
    ("G_MLIBERO_fissa", "Gas ML — Fissa", "€/Smc"),
    ("G_MLIBERO_variabile", "Gas ML — Variabile", "α"),
    ("E_PLACET_fissa", "Luce PLACET — Fissa", "€/kWh"),
    ("E_PLACET_variabile", "Luce PLACET — Variabile", "α"),
    ("G_PLACET_fissa", "Gas PLACET — Fissa", "€/Smc"),
    ("G_PLACET_variabile", "Gas PLACET — Variabile", "α"),
]

def e(s):
    return H.escape(str(s)) if s is not None else ""

# --- Cheapest section ---
cheap_html = ['<h2 id="cheapest-45">3. Top-10 offerte piu economiche (snapshot 2026-05-04, solo domestico)</h2>']
for key, label, unit in CAT_LABELS:
    ranked = sorted(groups.get(key, []), key=main_price_for_sort)[:10]
    cheap_html.append(f'<div class="card"><h3>{e(label)}</h3>')
    if not ranked:
        cheap_html.append('<p class="empty-msg">Nessuna offerta.</p></div>')
        continue
    cheap_html.append(f'<table><tr><th>#</th><th>Fornitore</th><th>Nome offerta</th><th>Prezzo ({e(unit)})</th><th>CCV €/anno</th></tr>')
    for i, o in enumerate(ranked, 1):
        p = main_price_for_sort(o)
        ccv = f"{o['ccv']:.2f}" if o.get("ccv") is not None else "—"
        cheap_html.append(
            f'<tr><td class="rank-num">{i}</td>'
            f'<td>{e(o["supplier"])}</td>'
            f'<td>{e(o["name"])}</td>'
            f'<td><strong>{p:.6f}</strong></td>'
            f'<td>{ccv}</td></tr>'
        )
    cheap_html.append('</table></div>')

# --- Expiring 14.5-17.5 ---
def parse_dt(s):
    if not s:
        return None
    s = s.strip().split("_")[0]
    for fmt in ("%d/%m/%Y","%Y-%m-%d","%d-%m-%Y"):
        try: return datetime.strptime(s, fmt).date()
        except ValueError: pass
    return None

expiring = []
for fn in sorted(os.listdir(SNAP_DIR)):
    fp = os.path.join(SNAP_DIR, fn)
    cat = detect_category(fn)
    if not cat:
        continue
    if fn.endswith(".csv"):
        with open(fp,"r",encoding="utf-8",errors="ignore") as f:
            for row in csv.DictReader(f):
                df = parse_dt(row.get("data_fine"))
                if df and WIN_START <= df <= WIN_END:
                    expiring.append({
                        "category": cat,
                        "supplier": (row.get("denominazione") or "").strip(),
                        "name": (row.get("nome_offerta") or "").strip(),
                        "tipo": (row.get("tipo_offerta") or "").strip(),
                        "data_fine": df.isoformat(),
                    })
    elif fn.endswith(".xml"):
        tree = ET.parse(fp); root = tree.getroot()
        ns = root.tag.split("}")[0] + "}" if "{" in root.tag else ""
        tag = lambda n: f"{ns}{n}"
        for off in root.findall(tag("offerta")):
            det = off.find(tag("DettaglioOfferta"))
            if det is None: continue
            nome = (det.findtext(tag("NOME_OFFERTA"), "") or "").strip()
            tcode = (det.findtext(tag("TIPO_OFFERTA"), "") or "").strip()
            tipo = {"01":"fissa","02":"variabile"}.get(tcode, tcode)
            ids_el = off.find(tag("IdentificativiOfferta"))
            piva = (ids_el.findtext(tag("PIVA_UTENTE"),"") if ids_el is not None else "") or ""
            sup = piva_map.get(piva.strip(), piva.strip())
            latest = None
            for v in off.findall(tag("ValiditaOfferta")):
                df = parse_dt(v.findtext(tag("DATA_FINE"), ""))
                if df and (latest is None or df > latest):
                    latest = df
            if latest and WIN_START <= latest <= WIN_END:
                expiring.append({
                    "category": cat, "supplier": sup, "name": nome,
                    "tipo": tipo, "data_fine": latest.isoformat(),
                })

# Group by cat
by_cat = defaultdict(list)
for x in expiring:
    by_cat[x["category"]].append(x)

exp_html = [
    f'<h2 id="expiring">4. Offerte in scadenza 14/05/2026 – 17/05/2026 (incluso) — Totale: {len(expiring)}</h2>'
]
for cat in ["E_MLIBERO","E_PLACET","G_MLIBERO","G_PLACET"]:
    rows = sorted(by_cat.get(cat, []), key=lambda r: (r["data_fine"], r["supplier"], r["name"]))
    exp_html.append(f'<div class="card"><h3>{e(CATEGORIES[cat])} ({len(rows)})</h3>')
    if not rows:
        exp_html.append('<p class="empty-msg">Nessuna offerta in scadenza.</p></div>')
        continue
    exp_html.append('<table><tr><th>Scadenza</th><th>Tipo</th><th>Fornitore</th><th>Nome offerta</th></tr>')
    for r in rows:
        exp_html.append(
            f'<tr><td><strong>{e(r["data_fine"])}</strong></td>'
            f'<td>{e(r["tipo"])}</td>'
            f'<td>{e(r["supplier"])}</td>'
            f'<td>{e(r["name"])}</td></tr>'
        )
    exp_html.append('</table></div>')

new_section = "\n".join(cheap_html + exp_html)

# --- Inject into report before footer ---
with open(REPORT, "r", encoding="utf-8") as f:
    content = f.read()

# Remove any pre-existing injected sections (idempotent)
import re
content = re.sub(
    r'<h2 id="cheapest-45">.*?(?=<div style="margin-top:40px)',
    "", content, flags=re.DOTALL,
)

marker = '<div style="margin-top:40px;padding:20px 0;border-top:1px solid var(--border)'
content = content.replace(marker, new_section + "\n" + marker, 1)

# Add nav links
nav_extra = '<span class="sep">|</span><a href="#cheapest-45"><strong>Top-10 4.5</strong></a><a href="#expiring"><strong>Scadenze 14-17.5</strong></a>'
content = content.replace('</div>\n\n<div class="container">', nav_extra + '</div>\n\n<div class="container">', 1)

with open(REPORT, "w", encoding="utf-8") as f:
    f.write(content)

print(f"Iniettate {len(expiring)} scadenze + 8 podi top-10 in {REPORT}")
