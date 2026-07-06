#!/usr/bin/env python3
"""
Report ARERA 2026-05-04 → 2026-05-18
- Offerte aggiunte/rimosse/variate per fornitore
- Top-20 migliori offerte per categoria (no zero spread su fisso)
- Offerte in scadenza 20-31 maggio 2026
Output: fornitori_changes.html
"""

import csv
import html as html_mod
import json
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime, date

ROOT = "/Users/alessandro.noto/Desktop/pursuance-hub"
sys.path.insert(0, os.path.join(ROOT, "work/seo/skills/arera-comparator/scripts"))
from arera_comparator import (
    parse_csv_placet, parse_xml_ml, detect_category,
    main_price_for_sort, CATEGORIES,
)

BASE_DIR = os.path.join(ROOT, "work/seo/arera")
BEFORE_DATE = "20260504"
AFTER_DATE  = "20260518"
BEFORE_DIR  = os.path.join(BASE_DIR, "2026-05-04")
AFTER_DIR   = os.path.join(BASE_DIR, "18-5-2026")

TIPO_OFFERTA_XML = {"01": "fissa", "02": "variabile"}
TIPO_CLIENTE_XML = {"01": "domestico", "02": "non domestico", "03": "condominio"}
FASCIA_MAP = {"01": "F1", "02": "F2", "03": "F3", "91": "F91", "07": "F7", "08": "F8"}
FIXED_KW = ["fiss", "fix", "blocc", "prezzo fisso", "fixed"]
VARIABLE_KW = ["var", "index", "pun", "flex", "dinam", "variab"]

FORNITORI_SLUGS = [
    "4g-energia","a2a","abenergie","acea","acinque","agesp",
    "agsm-aim-energia","ajo-energia","alegas","alperia","amgas-bari",
    "amgas-foggia","antenore-energia","ariel-energia","argos",
    "asec-trade","asm-energia","astea-energia","atena-vercelli",
    "audax-renewables","axpo","bluenergy","camer-gas-e-power",
    "coop-luce-e-gas","cva-energie","dolomiti-energia",
    "domestika-energia","duferco","ecom","edison","egea",
    "eneide-energia","enegan","energrid","enel","engie","enercom",
    "energia-comune","energia-verde-italia","energit","eni-plenitude",
    "enostra","eon","esa-energie","estenergy","estra",
    "etra-energia","europe-energy","facile-energy","gala","gas-way",
    "gaxa","gelsia","gestori-energie-rinnovabili","geko",
    "global-power","green-network","gritti-energia","hera","illumia",
    "iren","italia-gas-luce","jen-energia","levigas",
    "lifegate-energy","lirenas","lumenergia","lupatotina-gas",
    "made-in-energy","met-energia","metano-nord","miogas","nen",
    "nova-aeg","nuovenergie","nwg-energia","octopus-energy",
    "omnia-energia","onda-piu","optima","phlogas","plt-puregreen",
    "poste-energia","pulsee","revoluce","sei-energia","sev-iren",
    "sidigas","sinergas","somet","s4-energia",
    "semplice-gas-e-luce","sgr","simecom","sinergy-luce-gas",
    "sorgenia","spigas","tate","tea-energia","union-gas-e-luce",
    "unoenergy","vivi-energia","volty","wekiwi","windtre","withu",
]

SLUG_OVERRIDES = {
    "coop-luce-e-gas": "ALLEANZA LUCE",
    "semplice-gas-e-luce": "SEMPLICE GAS",
    "union-gas-e-luce": "UNION GAS",
    "sinergy-luce-gas": "OLIMPIA",
    "eon": "E.ON",
    "windtre": "WIND TRE",
    "nen": "YADA",
    "duferco": "dufercoenergia",
    "poste-energia": "POSTEPAY",
    "eneide-energia": "ENEIDE",
    "audax-renewables": "AUDAX",
    "domestika-energia": "VERONA SERVICE",
    "geko": "gekospa",
    "sev-iren": "SEV S.P.A",
    "vivi-energia": "VIVIGAS",
    "revoluce": "REVOLUCE",
    "atena-vercelli": "ATENA TRADING",
    "esa-energie": "ESA S.P.A",
    "octopus-energy": "OCTOPUS",
    "alperia": "ALPERIA",
    "amgas-bari": "amgasbarisrl",
    "amgas-foggia": "AMGAS S.R.L",
    "italia-gas-luce": "ITALIA GAS E LUCE",
    "energit": "ENERGIT",
    "4g-energia": "4genergia",
    "gas-way": "gasway",
    "energia-comune": "ECOM",
    "nwg-energia": "NWG ENERGIA",
    "onda-piu": "ONDA PIU",
    "green-network": "GREEN NETWORK ENERGY",
}

CATEGORY_LABELS = {
    "E_MLIBERO_fissa":    "Luce Mercato Libero — FISSA",
    "E_MLIBERO_variabile":"Luce Mercato Libero — VARIABILE",
    "G_MLIBERO_fissa":    "Gas Mercato Libero — FISSA",
    "G_MLIBERO_variabile":"Gas Mercato Libero — VARIABILE",
    "E_PLACET_fissa":     "Luce PLACET — FISSA",
    "E_PLACET_variabile": "Luce PLACET — VARIABILE",
    "G_PLACET_fissa":     "Gas PLACET — FISSA",
    "G_PLACET_variabile": "Gas PLACET — VARIABILE",
}

# ─── helpers ─────────────────────────────────────────────────────────────────

def to_float(value):
    if value is None:
        return None
    raw = str(value).strip()
    if not raw or raw in ("-","n/a","nd","n.d.","N/A","N/D"):
        return None
    try:
        return float(raw.replace(",","."))
    except ValueError:
        return None

def slugify(text):
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii","ignore").decode("ascii")
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9]+"," ",text)
    text = re.sub(r"\s+","-",text).strip("-")
    return text

def e(text):
    return html_mod.escape(str(text)) if text else ""

def fmt_price(v, decimals=6):
    if v is None:
        return "N/A"
    return f"{v:.{decimals}f}"

def parse_dt(s):
    if not s:
        return None
    s = str(s).strip().split("_")[0]
    for fmt in ("%d/%m/%Y","%Y-%m-%d","%d-%m-%Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None

def is_domestic(o):
    ct = (o.get("client_type") or "").lower()
    return "dom" in ct or ct == ""

def is_valid_for_ranking(o):
    """Exclude zero-spread offers except pure-PUN/PSV variable."""
    if o.get("zero_flag"):
        return False
    if not o["prices"]:
        return False
    if o["price_type"] not in ("fissa","variabile"):
        return False
    # Variable with alpha=0 → pure PUN/PSV → OK
    # Variable with alpha=0 AND other non-zero components → also OK (CCV can exist)
    # Fixed with any 0 price → already excluded by zero_flag
    return True

# ─── load snapshots ───────────────────────────────────────────────────────────

def load_snapshot(snap_dir, date_str):
    piva_map = {}
    offers = []
    fns = sorted(os.listdir(snap_dir))

    # CSV first (piva map)
    for fn in fns:
        if not fn.endswith(".csv"):
            continue
        cat = detect_category(fn)
        if not cat:
            continue
        fp = os.path.join(snap_dir, fn)
        csv_offers, pm = parse_csv_placet(fp, cat)
        piva_map.update(pm)
        offers.extend(csv_offers)

    # XML
    for fn in fns:
        if not fn.endswith(".xml"):
            continue
        cat = detect_category(fn)
        if not cat:
            continue
        fp = os.path.join(snap_dir, fn)
        xml_offers = parse_xml_ml(fp, cat, piva_map)
        offers.extend(xml_offers)

    print(f"  [{date_str}] {len(offers)} offerte, {len(piva_map)} fornitori PIVA", file=sys.stderr)
    return offers, piva_map

# ─── supplier matching ────────────────────────────────────────────────────────

def build_supplier_slug_map(all_offers):
    suppliers = set(o["supplier"] for o in all_offers if o["supplier"])
    slug_to_name = {}
    for name in suppliers:
        slug_to_name[slugify(name)] = name
    return slug_to_name, suppliers

def match_slug_to_supplier(slug, slug_to_name, all_supplier_names):
    if slug in SLUG_OVERRIDES:
        needle = SLUG_OVERRIDES[slug].upper()
        for name in all_supplier_names:
            if needle in name.upper():
                return name
        return None

    if slug in slug_to_name:
        return slug_to_name[slug]

    GENERIC = {"energia","luce","gas","e","spa","srl","di","s","p","a","r","l"}
    slug_meaningful = set(slug.split("-")) - GENERIC

    best, best_score = None, 0
    for s_slug, s_name in slug_to_name.items():
        s_meaningful = set(s_slug.split("-")) - GENERIC
        if not slug_meaningful or not s_meaningful:
            continue
        if slug_meaningful <= s_meaningful or s_meaningful <= slug_meaningful:
            score = len(slug_meaningful & s_meaningful) / max(len(slug_meaningful | s_meaningful),1)
            if score > best_score:
                best_score = score; best = s_name

    if best and best_score >= 0.5:
        return best

    best2, best_score2 = None, 0
    for s_slug, s_name in slug_to_name.items():
        s_meaningful = set(s_slug.split("-")) - GENERIC
        if not slug_meaningful or not s_meaningful:
            continue
        common = slug_meaningful & s_meaningful
        if len(common) < 2 and not (slug_meaningful <= s_meaningful or s_meaningful <= slug_meaningful):
            continue
        score = len(common) / max(len(slug_meaningful | s_meaningful),1)
        if score > best_score2 and score >= 0.6:
            best_score2 = score; best2 = s_name

    return best2

# ─── comparison ───────────────────────────────────────────────────────────────

def compare_by_supplier(before_offers, after_offers, supplier_name):
    b = [o for o in before_offers if o["supplier"] == supplier_name]
    a = [o for o in after_offers  if o["supplier"] == supplier_name]

    results = {}
    all_cats = sorted(set(o["category"] for o in b + a))

    for cat in all_cats:
        b_cat = {(o["id"] or f"{o['name']}|{o['supplier']}"): o for o in b if o["category"] == cat}
        a_cat = {(o["id"] or f"{o['name']}|{o['supplier']}"): o for o in a if o["category"] == cat}

        removed = {k: b_cat[k] for k in b_cat if k not in a_cat}
        added   = {k: a_cat[k] for k in a_cat if k not in b_cat}
        price_changed, unchanged = {}, {}

        for k in b_cat:
            if k in a_cat:
                if (b_cat[k]["prices"] != a_cat[k]["prices"] or
                        b_cat[k].get("ccv") != a_cat[k].get("ccv")):
                    price_changed[k] = {"before": b_cat[k], "after": a_cat[k]}
                else:
                    unchanged[k] = a_cat[k]

        results[cat] = {
            "removed": removed, "added": added,
            "price_changed": price_changed, "unchanged": unchanged,
            "count_before": len(b_cat), "count_after": len(a_cat),
            "unique_before": len({o["name"] for o in b if o["category"] == cat and o["name"]}),
            "unique_after":  len({o["name"] for o in a if o["category"] == cat and o["name"]}),
        }

    ub = len({o["name"] for o in b if o["name"]})
    ua = len({o["name"] for o in a if o["name"]})
    return results, len(b), len(a), ub, ua

# ─── expiry extraction ────────────────────────────────────────────────────────

def extract_expiring(snap_dir, piva_map, win_start, win_end):
    expiring = []
    fns = sorted(os.listdir(snap_dir))

    for fn in fns:
        if not fn.endswith(".csv"):
            continue
        cat = detect_category(fn)
        if not cat:
            continue
        fp = os.path.join(snap_dir, fn)
        with open(fp,"r",encoding="utf-8",errors="ignore") as f:
            for row in csv.DictReader(f):
                df = parse_dt(row.get("data_fine"))
                if df and win_start <= df <= win_end:
                    expiring.append({
                        "category": cat,
                        "supplier": (row.get("denominazione") or "").strip(),
                        "name": (row.get("nome_offerta") or "").strip(),
                        "tipo": (row.get("tipo_offerta") or "").strip(),
                        "data_fine": df.isoformat(),
                        "tipo_cliente": (row.get("tipo_cliente") or "").strip(),
                    })

    for fn in fns:
        if not fn.endswith(".xml"):
            continue
        cat = detect_category(fn)
        if not cat:
            continue
        fp = os.path.join(snap_dir, fn)
        tree = ET.parse(fp)
        root = tree.getroot()
        ns = (root.tag.split("}")[0]+"}") if "{" in root.tag else ""
        tag = lambda n: f"{ns}{n}"

        for off in root.findall(tag("offerta")):
            det = off.find(tag("DettaglioOfferta"))
            if det is None: continue
            nome = (det.findtext(tag("NOME_OFFERTA"),"") or "").strip()
            tipo_code = (det.findtext(tag("TIPO_OFFERTA"),"") or "").strip()
            tipo = {"01":"fissa","02":"variabile"}.get(tipo_code, tipo_code)
            tipo_cl_code = (det.findtext(tag("TIPO_CLIENTE"),"") or "").strip()
            tipo_cl = {"01":"domestico","02":"non domestico","03":"condominio"}.get(tipo_cl_code, tipo_cl_code)

            ids_el = off.find(tag("IdentificativiOfferta"))
            piva = (ids_el.findtext(tag("PIVA_UTENTE"),"") if ids_el else "").strip()
            sup = piva_map.get(piva, piva)

            latest = None
            for v in off.findall(tag("ValiditaOfferta")):
                df = parse_dt(v.findtext(tag("DATA_FINE"),""))
                if df and (latest is None or df > latest):
                    latest = df
            if latest and win_start <= latest <= win_end:
                expiring.append({
                    "category": cat,
                    "supplier": sup,
                    "name": nome,
                    "tipo": tipo,
                    "data_fine": latest.isoformat(),
                    "tipo_cliente": tipo_cl,
                })

    return expiring

# ─── HTML helpers ─────────────────────────────────────────────────────────────

def price_cols_html(prices):
    if not prices:
        return '<td class="muted">—</td>'
    parts = [f"{e(k)}={v:.6f}" for k,v in sorted(prices.items()) if v is not None]
    return "<td>" + " | ".join(parts) + "</td>" if parts else '<td class="muted">—</td>'

def delta_html(before_prices, after_prices, before_ccv, after_ccv):
    parts = []
    for k in sorted(set(list(before_prices)+list(after_prices))):
        b = before_prices.get(k); a = after_prices.get(k)
        if b is not None and a is not None and abs(a-b) > 0.000001:
            delta = a-b
            cls = "delta-up" if delta > 0 else "delta-down"
            sign = "+" if delta > 0 else ""
            arrow = "&#9650;" if delta > 0 else "&#9660;"
            parts.append(f'{e(k)}: {b:.6f} → {a:.6f} <span class="{cls}">({sign}{delta:.6f} {arrow})</span>')
        elif b is None and a is not None:
            parts.append(f'{e(k)}: <span class="new-val">NUOVO {a:.6f}</span>')
        elif b is not None and a is None:
            parts.append(f'{e(k)}: <span class="rem-val">{b:.6f} → RIM.</span>')
    if before_ccv != after_ccv:
        b_s = fmt_price(before_ccv,2); a_s = fmt_price(after_ccv,2)
        if before_ccv is not None and after_ccv is not None:
            d = after_ccv - before_ccv
            cls = "delta-up" if d>0 else "delta-down"
            sign = "+" if d>0 else ""
            parts.append(f'CCV: {b_s} → {a_s} <span class="{cls}">({sign}{d:.2f})</span>')
        else:
            parts.append(f"CCV: {b_s} → {a_s}")
    return "<br>".join(parts) if parts else "—"

# ─── HTML generation ──────────────────────────────────────────────────────────

CSS = """
:root {
    --navy: #1f2340; --primary: #5a52ff; --teal: #02c5ae;
    --bg: #f4f5f7; --card: #ffffff; --text: #1e293b;
    --muted: #94a3b8; --border: #e2e8f0;
    --red: #dc2626; --red-bg: #fef2f2;
    --green: #16a34a; --green-bg: #f0fdf4;
    --amber: #d97706; --amber-bg: #fffbeb;
    --orange: #ea580c; --blue-bg: #eff6ff;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif; background: var(--bg); color: var(--text); line-height: 1.5; }
.container { max-width: 1500px; margin: 0 auto; padding: 20px; }
h1 { color: var(--navy); font-size: 1.8em; border-bottom: 3px solid var(--primary); padding-bottom: 8px; margin-bottom: 5px; }
h2 { color: var(--navy); font-size: 1.3em; margin: 25px 0 10px; padding: 8px 12px; background: var(--card); border-left: 4px solid var(--primary); border-radius: 0 8px 8px 0; box-shadow: 0 1px 3px rgba(0,0,0,.06); }
h2.section-top { border-left-color: var(--teal); }
h3 { color: var(--text); font-size: .95em; margin: 12px 0 6px; }
.subtitle { color: var(--muted); font-size: .95em; margin-bottom: 20px; }
.summary { display: grid; grid-template-columns: repeat(auto-fit,minmax(140px,1fr)); gap: 10px; margin: 20px 0 30px; }
.stat { background: var(--card); border-radius: 10px; padding: 14px; text-align: center; box-shadow: 0 1px 3px rgba(0,0,0,.08); }
.stat-val { font-size: 1.8em; font-weight: 700; }
.stat-label { font-size: .75em; color: var(--muted); text-transform: uppercase; letter-spacing: .05em; }
.stat-val.green { color: var(--green); }
.stat-val.red { color: var(--red); }
.stat-val.amber { color: var(--amber); }
.stat-val.primary { color: var(--primary); }
.supplier-index { display: grid; grid-template-columns: repeat(auto-fill,minmax(220px,1fr)); gap: 6px; margin: 15px 0 30px; }
.idx-item { display: flex; justify-content: space-between; align-items: center; padding: 6px 10px; background: var(--card); border-radius: 6px; font-size: .82em; text-decoration: none; color: var(--text); transition: background .15s; }
.idx-item:hover { background: #eef; }
.idx-name { font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: 140px; }
.idx-count { font-size: .85em; font-weight: 700; color: var(--primary); min-width: 22px; text-align: right; }
.idx-badges { display: flex; gap: 4px; flex-shrink: 0; }
.idx-b { display: inline-block; padding: 1px 5px; border-radius: 8px; font-size: .75em; font-weight: 700; }
.idx-b.r { background: var(--red-bg); color: var(--red); }
.idx-b.g { background: var(--green-bg); color: var(--green); }
.idx-b.a { background: var(--amber-bg); color: var(--amber); }
.idx-b.z { background: #f1f5f9; color: var(--muted); }
.supplier-section { scroll-margin-top: 20px; }
.card { background: var(--card); border-radius: 8px; padding: 14px; margin: 8px 0; box-shadow: 0 1px 3px rgba(0,0,0,.06); overflow-x: auto; }
.cat-tag { display: inline-block; padding: 2px 8px; border-radius: 10px; font-size: .72em; font-weight: 600; background: #e0e7ff; color: #3730a3; margin-right: 6px; }
table { width: 100%; border-collapse: collapse; font-size: .8em; }
th { background: var(--navy); color: #fff; padding: 6px 8px; text-align: left; white-space: nowrap; }
td { padding: 5px 8px; border-bottom: 1px solid var(--border); vertical-align: top; }
tr:hover { background: #f8fafc; }
.row-removed { background: var(--red-bg); }
.row-added { background: var(--green-bg); }
.row-changed { background: var(--amber-bg); }
.badge { display: inline-block; padding: 1px 6px; border-radius: 8px; font-size: .72em; font-weight: 600; }
.badge-fissa { background: #dbeafe; color: #1e40af; }
.badge-var   { background: #f3e8ff; color: #6b21a8; }
.zero-flag { background: #fff7ed; color: var(--orange); padding: 2px 5px; border-radius: 4px; font-size: .75em; font-weight: 700; }
.delta-up   { color: var(--red);   font-weight: 600; }
.delta-down { color: var(--green); font-weight: 600; }
.new-val { color: var(--green); }
.rem-val { color: var(--red); text-decoration: line-through; }
.muted { color: var(--muted); }
.no-changes { color: var(--muted); font-style: italic; padding: 8px 0; font-size: .9em; }
.supplier-stats { display: flex; gap: 12px; font-size: .85em; color: var(--muted); margin-bottom: 8px; }
.supplier-stats span { font-weight: 600; }
.note { background: var(--amber-bg); border-left: 4px solid var(--amber); padding: 8px 12px; margin: 12px 0; border-radius: 0 6px 6px 0; font-size: .85em; }
.back-top { position: fixed; bottom: 20px; right: 20px; background: var(--primary); color: #fff; width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; text-decoration: none; font-size: 1.2em; box-shadow: 0 2px 8px rgba(0,0,0,.2); z-index: 100; }
.back-top:hover { background: var(--navy); }
.explorer { background: var(--card); border-radius: 12px; padding: 20px; margin: 20px 0 30px; box-shadow: 0 2px 8px rgba(0,0,0,.08); }
.explorer select { width: 100%; padding: 10px 14px; font-size: 1em; border: 2px solid var(--border); border-radius: 8px; background: #fff; color: var(--text); cursor: pointer; }
.explorer select:focus { border-color: var(--primary); outline: none; }
.explorer-body { display: none; margin-top: 16px; }
.explorer-body.active { display: block; }
.explorer-counts { display: grid; grid-template-columns: repeat(auto-fit,minmax(120px,1fr)); gap: 8px; margin-bottom: 14px; }
.explorer-counts .ec { background: var(--bg); border-radius: 8px; padding: 10px; text-align: center; }
.explorer-counts .ec-val { font-size: 1.5em; font-weight: 700; }
.explorer-counts .ec-label { font-size: .72em; color: var(--muted); text-transform: uppercase; }
.explorer-list { margin-top: 10px; }
.explorer-list h4 { font-size: .85em; margin: 10px 0 4px; }
.explorer-list ul { list-style: none; padding: 0; font-size: .82em; }
.explorer-list ul li { padding: 3px 8px; border-radius: 4px; margin: 2px 0; }
.explorer-list ul li.rem { background: var(--red-bg); color: var(--red); }
.explorer-list ul li.add { background: var(--green-bg); color: var(--green); }
.rank-table td.rank { font-weight: 700; color: var(--primary); width: 30px; }
.rank-table td.price { font-family: monospace; white-space: nowrap; }
.rank-table td.ccv  { font-family: monospace; white-space: nowrap; color: var(--muted); }
.rank-table td.stima { font-family: monospace; white-space: nowrap; font-weight: 600; color: var(--navy); }
.section-divider { border: none; border-top: 3px solid var(--teal); margin: 40px 0 20px; }
.exp-date { font-weight: 700; color: var(--orange); }
@media print { .back-top { display: none; } .card { box-shadow: none; border: 1px solid var(--border); } }
@media (max-width: 768px) { .summary { grid-template-columns: repeat(2,1fr); } .supplier-index { grid-template-columns: 1fr; } table { font-size: .72em; } }
"""

def build_section_toc(sections):
    """Nav links for main sections."""
    links = "".join(
        f'<a href="#{sid}" style="display:inline-block;margin:3px 6px;padding:4px 10px;background:var(--card);border-radius:6px;font-size:.82em;text-decoration:none;color:var(--navy);border:1px solid var(--border)">{slabel}</a>'
        for sid, slabel in sections
    )
    return f'<div style="margin:12px 0 24px">{links}</div>'


def generate_html(supplier_data, after_offers_all, piva_map_after, expiring_list,
                  date_before, date_after, unmatched_slugs):
    # Global stats
    total_removed = total_added = total_changed = total_unchanged = 0
    total_before = total_after_count = 0
    total_unique_before = total_unique_after = 0

    for slug, info in supplier_data.items():
        total_before += info["count_before"]
        total_after_count += info["count_after"]
        total_unique_before += info["unique_before"]
        total_unique_after += info["unique_after"]
        for cat_data in info["changes"].values():
            total_removed  += len(cat_data["removed"])
            total_added    += len(cat_data["added"])
            total_changed  += len(cat_data["price_changed"])
            total_unchanged += len(cat_data["unchanged"])

    def sort_key(item):
        slug, info = item
        n = sum(len(d["removed"])+len(d["added"])+len(d["price_changed"]) for d in info["changes"].values())
        return (-n, slug)

    sorted_suppliers = sorted(supplier_data.items(), key=sort_key)

    html = []

    html.append(f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Report ARERA {date_before} → {date_after}</title>
<style>{CSS}</style>
</head>
<body>
<a href="#top" class="back-top" title="Torna su">↑</a>
<div class="container" id="top">
<h1>Report Offerte ARERA</h1>
<div class="subtitle">Confronto <strong>{e(date_before)}</strong> → <strong>{e(date_after)}</strong> &nbsp;·&nbsp; generato il {datetime.now().strftime("%Y-%m-%d %H:%M")}</div>
""")

    sections = [
        ("sec-changes", "Cambiamenti per Fornitore"),
        ("sec-best", "Migliori Offerte"),
        ("sec-expiry", "Scadenze 20–31 Maggio"),
    ]
    html.append(build_section_toc(sections))

    # ── Summary stats ──
    html.append(f"""
<div class="summary">
    <div class="stat"><div class="stat-val primary">{len(supplier_data)}</div><div class="stat-label">Fornitori</div></div>
    <div class="stat"><div class="stat-val primary">{total_unique_after}</div><div class="stat-label">Offerte Uniche Ora</div></div>
    <div class="stat"><div class="stat-val">{total_unique_before}</div><div class="stat-label">Offerte Uniche Prima</div></div>
    <div class="stat"><div class="stat-val green">+{total_added}</div><div class="stat-label">Aggiunte</div></div>
    <div class="stat"><div class="stat-val red">−{total_removed}</div><div class="stat-label">Rimosse</div></div>
    <div class="stat"><div class="stat-val amber">{total_changed}</div><div class="stat-label">Variate</div></div>
    <div class="stat"><div class="stat-val" style="font-size:1.2em">{total_after_count}</div><div class="stat-label">Righe Totali</div></div>
</div>
""")

    # ── Explorer dropdown ──
    explorer_data = {}
    for slug, info in sorted(supplier_data.items(), key=lambda x: x[0]):
        removed_names, added_names = set(), set()
        for cat_data in info["changes"].values():
            for o in cat_data["removed"].values(): removed_names.add(o["name"])
            for o in cat_data["added"].values():   added_names.add(o["name"])
        explorer_data[slug] = {
            "name": info["supplier_name"],
            "ub": info["unique_before"], "ua": info["unique_after"],
            "removed": sorted(removed_names), "added": sorted(added_names),
        }
    explorer_json = json.dumps(explorer_data, ensure_ascii=False)

    html.append(f'''
<div class="explorer">
    <label for="explorer-select" style="font-weight:700;font-size:.9em;display:block;margin-bottom:6px;">Esplora Fornitore</label>
    <select id="explorer-select"><option value="">— Scegli un fornitore —</option>''')
    for slug in sorted(explorer_data.keys(), key=lambda s: explorer_data[s]["name"].lower()):
        d = explorer_data[slug]
        html.append(f'<option value="{slug}">{e(d["name"])} ({d["ua"]} offerte)</option>')
    html.append(f'''</select>
    <div class="explorer-body" id="explorer-body"></div>
</div>
<script>
(function(){{
    var DATA = {explorer_json};
    var sel = document.getElementById("explorer-select");
    var body = document.getElementById("explorer-body");
    sel.addEventListener("change", function(){{
        var slug = sel.value;
        if(!slug){{ body.className="explorer-body"; body.innerHTML=""; return; }}
        var d = DATA[slug];
        var h = '<div class="explorer-counts">';
        h += '<div class="ec"><div class="ec-val">'+d.ub+'</div><div class="ec-label">Prima</div></div>';
        h += '<div class="ec"><div class="ec-val">'+d.ua+'</div><div class="ec-label">Ora</div></div>';
        var diff = d.ua - d.ub;
        var diffStr = (diff>=0?"+":"")+diff;
        var diffColor = diff>0?"var(--green)":diff<0?"var(--red)":"var(--muted)";
        h += '<div class="ec"><div class="ec-val" style="color:'+diffColor+'">'+diffStr+'</div><div class="ec-label">Delta</div></div>';
        h += '<div class="ec"><div class="ec-val" style="color:var(--red)">'+d.removed.length+'</div><div class="ec-label">Rimosse</div></div>';
        h += '<div class="ec"><div class="ec-val" style="color:var(--green)">'+d.added.length+'</div><div class="ec-label">Nuove</div></div>';
        h += '</div>';
        h += '<div class="explorer-list">';
        if(d.removed.length>0){{
            h += '<h4 style="color:var(--red)">Offerte non più presenti ('+d.removed.length+')</h4><ul>';
            d.removed.forEach(function(n){{ h += '<li class="rem">'+n+'</li>'; }});
            h += '</ul>';
        }}
        if(d.added.length>0){{
            h += '<h4 style="color:var(--green)">Nuove offerte ('+d.added.length+')</h4><ul>';
            d.added.forEach(function(n){{ h += '<li class="add">'+n+'</li>'; }});
            h += '</ul>';
        }}
        if(d.removed.length===0 && d.added.length===0){{
            h += '<p style="color:var(--muted);font-style:italic;margin-top:8px;">Nessuna offerta aggiunta o rimossa — solo variazioni di prezzo o invariate.</p>';
        }}
        h += '</div>';
        body.innerHTML = h;
        body.className = "explorer-body active";
    }});
}})();
</script>
''')

    if unmatched_slugs:
        html.append(f'<div class="note"><strong>Fornitori non trovati nei dati ARERA ({len(unmatched_slugs)}):</strong> {", ".join(sorted(unmatched_slugs))}</div>')

    # ─── SECTION 1: CHANGES ─────────────────────────────────────────────────
    html.append(f'<hr class="section-divider"><h2 id="sec-changes">Cambiamenti per Fornitore</h2>')

    # Index
    html.append('<div class="supplier-index">')
    for slug, info in sorted_suppliers:
        ua = info["unique_after"]
        n_rem = sum(len(d["removed"]) for d in info["changes"].values())
        n_add = sum(len(d["added"])   for d in info["changes"].values())
        n_chg = sum(len(d["price_changed"]) for d in info["changes"].values())
        badges = ""
        if n_rem: badges += f'<span class="idx-b r">-{n_rem}</span>'
        if n_add: badges += f'<span class="idx-b g">+{n_add}</span>'
        if n_chg: badges += f'<span class="idx-b a">~{n_chg}</span>'
        if not n_rem and not n_add and not n_chg:
            badges = '<span class="idx-b z">=</span>'
        html.append(
            f'<a href="#s-{slug}" class="idx-item">'
            f'<span class="idx-name">{e(info["supplier_name"])}</span>'
            f'<span class="idx-count">{ua}</span>'
            f'<span class="idx-badges">{badges}</span></a>'
        )
    html.append('</div>')

    # Per-supplier sections
    for slug, info in sorted_suppliers:
        name = info["supplier_name"]
        changes = info["changes"]
        ub = info["unique_before"]
        ua = info["unique_after"]
        n_rem = sum(len(d["removed"]) for d in changes.values())
        n_add = sum(len(d["added"])   for d in changes.values())
        n_chg = sum(len(d["price_changed"]) for d in changes.values())
        n_unch = sum(len(d["unchanged"])    for d in changes.values())

        cat_counts = []
        for cat in sorted(changes.keys()):
            cat_label = CATEGORIES.get(cat, cat)
            cat_counts.append(f"{cat_label}: {changes[cat]['unique_after']}")
        cat_breakdown = " &nbsp;| &nbsp;".join(cat_counts)

        html.append(f'<div class="supplier-section" id="s-{slug}">')
        html.append(f'<h2>{e(name)} <span style="font-size:.65em;color:var(--primary);font-weight:400">{ua} offerte uniche</span></h2>')
        html.append(
            f'<div class="supplier-stats">'
            f'Offerte uniche: <span>{ub}</span> → <span>{ua}</span> &nbsp;|&nbsp; '
            f'<span style="color:var(--green)">+{n_add}</span> &nbsp; '
            f'<span style="color:var(--red)">−{n_rem}</span> &nbsp; '
            f'<span style="color:var(--amber)">~{n_chg}</span> &nbsp; '
            f'={n_unch} '
            f'<span style="color:var(--muted);font-size:.85em">(righe ARERA: {info["count_before"]}→{info["count_after"]})</span>'
            f'</div>'
        )
        if cat_breakdown:
            html.append(f'<div class="supplier-stats" style="font-size:.8em">{cat_breakdown}</div>')

        if n_rem == 0 and n_add == 0 and n_chg == 0:
            html.append(f'<p class="no-changes">Nessun cambiamento — tutte le {n_unch} offerte invariate.</p>')
            html.append('</div>')
            continue

        for cat in sorted(changes.keys()):
            cat_data = changes[cat]
            cat_label = CATEGORIES.get(cat, cat)
            cr = len(cat_data["removed"]); ca_ = len(cat_data["added"])
            cc = len(cat_data["price_changed"]); cu = len(cat_data["unchanged"])
            if cr == 0 and ca_ == 0 and cc == 0:
                continue

            html.append('<div class="card">')
            html.append(
                f'<h3><span class="cat-tag">{e(cat_label)}</span> '
                f'<span style="color:var(--green)">+{ca_}</span> '
                f'<span style="color:var(--red)">−{cr}</span> '
                f'<span style="color:var(--amber)">~{cc}</span> '
                f'={cu}</h3>'
            )

            if cr > 0:
                html.append(f'<h3 style="color:var(--red);margin-top:10px">Rimosse ({cr})</h3>')
                html.append('<table><tr><th>ID</th><th>Nome</th><th>Tipo</th><th>Cliente</th><th>Prezzi</th><th>CCV</th></tr>')
                for o in sorted(cat_data["removed"].values(), key=lambda x: x["name"]):
                    pt_cls = "fissa" if o["price_type"]=="fissa" else "var"
                    html.append(
                        f'<tr class="row-removed"><td>{e(o["id"][:20])}</td>'
                        f'<td>{e(o["name"])}</td>'
                        f'<td><span class="badge badge-{pt_cls}">{e(o["price_type"])}</span></td>'
                        f'<td>{e(o["client_type"])}</td>'
                        f'{price_cols_html(o["prices"])}'
                        f'<td>{fmt_price(o["ccv"],2)}</td></tr>'
                    )
                html.append('</table>')

            if ca_ > 0:
                html.append(f'<h3 style="color:var(--green);margin-top:10px">Aggiunte ({ca_})</h3>')
                html.append('<table><tr><th>ID</th><th>Nome</th><th>Tipo</th><th>Cliente</th><th>Prezzi</th><th>CCV</th><th></th></tr>')
                for o in sorted(cat_data["added"].values(), key=lambda x: x["name"]):
                    flag = '<span class="zero-flag">⚠ ZERO</span>' if o["zero_flag"] else ""
                    pt_cls = "fissa" if o["price_type"]=="fissa" else "var"
                    html.append(
                        f'<tr class="row-added"><td>{e(o["id"][:20])}</td>'
                        f'<td>{e(o["name"])}</td>'
                        f'<td><span class="badge badge-{pt_cls}">{e(o["price_type"])}</span></td>'
                        f'<td>{e(o["client_type"])}</td>'
                        f'{price_cols_html(o["prices"])}'
                        f'<td>{fmt_price(o["ccv"],2)}</td>'
                        f'<td>{flag}</td></tr>'
                    )
                html.append('</table>')

            if cc > 0:
                html.append(f'<h3 style="color:var(--amber);margin-top:10px">Variate ({cc})</h3>')
                html.append('<table><tr><th>ID</th><th>Nome</th><th>Tipo</th><th>Dettaglio</th></tr>')
                for ch in sorted(cat_data["price_changed"].values(), key=lambda x: x["after"]["name"]):
                    a_o = ch["after"]
                    d = delta_html(ch["before"]["prices"], a_o["prices"],
                                   ch["before"].get("ccv"), a_o.get("ccv"))
                    pt_cls = "fissa" if a_o["price_type"]=="fissa" else "var"
                    html.append(
                        f'<tr class="row-changed"><td>{e(a_o["id"][:20])}</td>'
                        f'<td>{e(a_o["name"])}</td>'
                        f'<td><span class="badge badge-{pt_cls}">{e(a_o["price_type"])}</span></td>'
                        f'<td>{d}</td></tr>'
                    )
                html.append('</table>')

            html.append('</div>')
        html.append('</div>')

    # ─── SECTION 2: BEST OFFERS ──────────────────────────────────────────────
    html.append(f'<hr class="section-divider"><h2 id="sec-best" class="section-top">Migliori Offerte (snapshot {date_after})</h2>')
    html.append('<p style="font-size:.85em;color:var(--muted);margin-bottom:16px">Solo domestico · Escluse offerte fisso con prezzi = 0 · Variabile con α=0 inclusa (= puro PUN/PSV) · Top 20 per categoria · Stima mensile: luce 2700 kWh/a, gas 1400 Smc/a (ref. ARERA) · Variabile: PUN 0,1392 €/kWh + PSV 0,519 €/Smc (18-05-2026)</p>')

    # Reference annual consumption (ARERA standard household)
    REF_KWH = 2700   # luce kWh/anno
    REF_SMC = 1400   # gas Smc/anno
    # Market indices — update each snapshot
    REF_PUN = 0.1392  # €/kWh, 18-05-2026 (fonte: papernest.it)
    REF_PSV = 0.519   # €/Smc, 15-05-2026 (fonte: selectra.net)

    def monthly_estimate(o, p, is_gas, is_var):
        """
        Fissa:     (f1 * consumo + CCV) / 12
        Variabile: ((PUN_or_PSV + alpha) * consumo + CCV) / 12
        """
        if p >= float("inf") or p is None:
            return None
        consumo = REF_SMC if is_gas else REF_KWH
        ccv = o.get("ccv") or 0
        if is_var:
            base = REF_PSV if is_gas else REF_PUN
            return ((base + p) * consumo + ccv) / 12
        else:
            return (p * consumo + ccv) / 12

    groups = defaultdict(list)
    for o in after_offers_all:
        if not is_valid_for_ranking(o):
            continue
        if not is_domestic(o):
            continue
        key = f"{o['category']}_{o['price_type']}"
        groups[key].append(o)

    for key in [
        "E_MLIBERO_fissa","E_MLIBERO_variabile",
        "G_MLIBERO_fissa","G_MLIBERO_variabile",
        "E_PLACET_fissa","E_PLACET_variabile",
        "G_PLACET_fissa","G_PLACET_variabile",
    ]:
        label = CATEGORY_LABELS.get(key, key)
        ranked = sorted(groups.get(key, []), key=main_price_for_sort)[:20]

        html.append(f'<div class="card"><h3>{e(label)} ({len(ranked)} offerte)</h3>')
        if not ranked:
            html.append('<p class="no-changes">Nessuna offerta valida.</p>')
        else:
            is_gas = key.startswith("G_")
            is_var = key.endswith("_variabile")
            unit = "α" if is_var else ("€/Smc" if is_gas else "€/kWh")
            stima_label = "Stima/mese (€)"
            html.append(
                '<table class="rank-table">'
                '<tr><th>#</th><th>Fornitore</th><th>Offerta</th>'
                f'<th>Prezzo ({unit})</th><th>CCV €/a</th><th>{stima_label}</th></tr>'
            )
            for i, o in enumerate(ranked, 1):
                p = main_price_for_sort(o)
                p_str = f"{p:.6f}" if p < float("inf") else "—"
                ccv_str = f"{o['ccv']:.2f}" if o.get("ccv") is not None else "—"
                stima = monthly_estimate(o, p, is_gas, is_var)
                stima_str = f"€ {stima:.0f}" if stima is not None else "—"
                row_cls = ""
                if i == 1: row_cls = ' style="background:#f0fdf4"'
                elif i == 2: row_cls = ' style="background:#f7fee7"'
                html.append(
                    f'<tr{row_cls}>'
                    f'<td class="rank">{i}</td>'
                    f'<td>{e((o["supplier"] or "")[:50])}</td>'
                    f'<td>{e((o["name"] or "")[:70])}</td>'
                    f'<td class="price">{e(p_str)}</td>'
                    f'<td class="ccv">{e(ccv_str)}</td>'
                    f'<td class="stima">{e(stima_str)}</td>'
                    f'</tr>'
                )
            html.append('</table>')
        html.append('</div>')

    # ─── SECTION 3: EXPIRY 20-31 MAY ────────────────────────────────────────
    html.append(f'<hr class="section-divider"><h2 id="sec-expiry" class="section-top">Offerte in Scadenza 20–31 Maggio 2026</h2>')

    if not expiring_list:
        html.append('<p class="no-changes">Nessuna offerta in scadenza nel periodo 20–31 maggio.</p>')
    else:
        # Deduplicate by (category, supplier, name, data_fine)
        seen = set()
        deduped = []
        for x in expiring_list:
            key = (x["category"], x["supplier"], x["name"], x["data_fine"])
            if key not in seen:
                seen.add(key)
                deduped.append(x)

        by_cat = defaultdict(list)
        for x in deduped:
            by_cat[x["category"]].append(x)

        html.append(f'<p style="font-size:.85em;color:var(--muted);margin-bottom:16px">Totale: {len(deduped)} offerte (deduplicate)</p>')

        for cat in sorted(by_cat.keys()):
            cat_label = CATEGORIES.get(cat, cat)
            rows = sorted(by_cat[cat], key=lambda r: (r["data_fine"], r["supplier"], r["name"]))
            html.append(f'<div class="card"><h3>{e(cat_label)} ({len(rows)})</h3>')
            html.append(
                '<table><tr><th>Scadenza</th><th>Tipo</th><th>Cliente</th>'
                '<th>Fornitore</th><th>Nome offerta</th></tr>'
            )
            for r in rows:
                html.append(
                    f'<tr><td class="exp-date">{e(r["data_fine"])}</td>'
                    f'<td>{e(r["tipo"])}</td>'
                    f'<td>{e(r.get("tipo_cliente",""))}</td>'
                    f'<td>{e(r["supplier"][:50])}</td>'
                    f'<td>{e(r["name"])}</td></tr>'
                )
            html.append('</table></div>')

    html.append("""
<div style="margin-top:40px;padding:20px 0;border-top:1px solid var(--border);color:var(--muted);font-size:.8em;text-align:center;">
    Report ARERA — pursuance-hub/work/seo/arera/generate_report_20260518.py
</div>
</div></body></html>""")

    return "\n".join(html)


# ─── main ─────────────────────────────────────────────────────────────────────

def main():
    print("[1] Loading snapshots...", file=sys.stderr)
    before_offers, piva_before = load_snapshot(BEFORE_DIR, BEFORE_DATE)
    after_offers,  piva_after  = load_snapshot(AFTER_DIR,  AFTER_DATE)

    print(f"\n[2] Building supplier slug map...", file=sys.stderr)
    all_offers = before_offers + after_offers
    slug_to_name, all_suppliers = build_supplier_slug_map(all_offers)
    # merge piva maps
    piva_combined = {**piva_before, **piva_after}

    supplier_data = {}
    matched_slugs = set()
    unmatched_slugs = set()

    for slug in FORNITORI_SLUGS:
        supplier_name = match_slug_to_supplier(slug, slug_to_name, all_suppliers)
        if supplier_name:
            matched_slugs.add(slug)
            changes, cb, ca, ub, ua = compare_by_supplier(before_offers, after_offers, supplier_name)
            supplier_data[slug] = {
                "supplier_name": supplier_name,
                "changes": changes,
                "count_before": cb, "count_after": ca,
                "unique_before": ub, "unique_after": ua,
            }
            n_ch = sum(len(d["removed"])+len(d["added"])+len(d["price_changed"]) for d in changes.values())
            suffix = f" [{n_ch} cambiamenti]" if n_ch else ""
            print(f"  {slug} → {supplier_name}: {ua} uniche{suffix}", file=sys.stderr)
        else:
            unmatched_slugs.add(slug)
            print(f"  ⚠ {slug} → NO MATCH", file=sys.stderr)

    print(f"\n  Matchati: {len(matched_slugs)}/{len(FORNITORI_SLUGS)} | Non trovati: {len(unmatched_slugs)}", file=sys.stderr)

    print("\n[3] Extracting expiring offers 20-31 May...", file=sys.stderr)
    expiring = extract_expiring(
        AFTER_DIR, piva_combined,
        win_start=date(2026, 5, 20),
        win_end=date(2026, 5, 31),
    )
    print(f"  {len(expiring)} offerte in scadenza (pre-dedup)", file=sys.stderr)

    print("\n[4] Generating HTML...", file=sys.stderr)
    d_before = f"{BEFORE_DATE[:4]}-{BEFORE_DATE[4:6]}-{BEFORE_DATE[6:]}"
    d_after  = f"{AFTER_DATE[:4]}-{AFTER_DATE[4:6]}-{AFTER_DATE[6:]}"

    html = generate_html(
        supplier_data, after_offers, piva_combined, expiring,
        d_before, d_after, unmatched_slugs,
    )

    out_path = os.path.join(BASE_DIR, "fornitori_changes.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"\n{'='*60}", file=sys.stderr)
    print(f"Report: {out_path}", file=sys.stderr)
    print(f"{'='*60}", file=sys.stderr)


if __name__ == "__main__":
    main()
