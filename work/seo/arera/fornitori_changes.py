#!/usr/bin/env python3
"""
Fornitori Change Tracker — 2026-03-23 vs 2026-04-07

Per ogni fornitore (da lista URL papernest.it) mostra:
- Offerte rimosse
- Offerte aggiunte
- Offerte con prezzo variato
- Offerte invariate

Output: report HTML organizzato per fornitore.
"""

import csv
import html as html_mod
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime

# ---------------------------------------------------------------------------
# Constants (from arera_comparator)
# ---------------------------------------------------------------------------

CATEGORIES = {
    "E_MLIBERO": "Luce ML",
    "E_PLACET": "Luce PLACET",
    "G_MLIBERO": "Gas ML",
    "G_PLACET": "Gas PLACET",
}

TIPO_OFFERTA_XML = {"01": "fissa", "02": "variabile"}
TIPO_CLIENTE_XML = {"01": "domestico", "02": "non domestico", "03": "condominio"}
FASCIA_MAP = {"01": "F1", "02": "F2", "03": "F3", "91": "F91", "07": "F7", "08": "F8"}
FIXED_KW = ["fiss", "fix", "blocc", "prezzo fisso", "fixed"]
VARIABLE_KW = ["var", "index", "pun", "flex", "dinam", "variab"]

# Fornitori URLs (slug extracted from papernest.it URLs)
FORNITORI_SLUGS = [
    "4g-energia", "a2a", "abenergie", "acea", "acinque", "agesp",
    "agsm-aim-energia", "ajo-energia", "alegas", "alperia", "amgas-bari",
    "amgas-foggia", "antenore-energia", "ariel-energia", "argos",
    "asec-trade", "asm-energia", "astea-energia", "atena-vercelli",
    "audax-renewables", "axpo", "bluenergy", "camer-gas-e-power",
    "coop-luce-e-gas", "cva-energie", "dolomiti-energia",
    "domestika-energia", "duferco", "ecom", "edison", "egea",
    "eneide-energia", "enegan", "energrid", "enel", "engie", "enercom",
    "energia-comune", "energia-verde-italia", "energit", "eni-plenitude",
    "enostra", "eon", "esa-energie", "estenergy", "estra",
    "etra-energia", "europe-energy", "facile-energy", "gala", "gas-way",
    "gaxa", "gelsia", "gestori-energie-rinnovabili", "geko",
    "global-power", "green-network", "gritti-energia", "hera", "illumia",
    "iren", "italia-gas-luce", "jen-energia", "levigas",
    "lifegate-energy", "lirenas", "lumenergia", "lupatotina-gas",
    "made-in-energy", "met-energia", "metano-nord", "miogas", "nen",
    "nova-aeg", "nuovenergie", "nwg-energia", "octopus-energy",
    "omnia-energia", "onda-piu", "optima", "phlogas", "plt-puregreen",
    "poste-energia", "pulsee", "revoluce", "sei-energia", "sev-iren",
    "sidigas", "sinergas", "somet", "s4-energia",
    "semplice-gas-e-luce", "sgr", "simecom", "sinergy-luce-gas",
    "sorgenia", "spigas", "tate", "tea-energia", "union-gas-e-luce",
    "unoenergy", "vivi-energia", "volty", "wekiwi", "windtre", "withu",
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def to_float(value):
    if value is None:
        return None
    raw = str(value).strip()
    if not raw or raw in ("-", "n/a", "nd", "n.d.", "N/A", "N/D"):
        return None
    try:
        return float(raw.replace(",", "."))
    except ValueError:
        return None


def detect_category(filename):
    fn = filename.upper()
    for cat in ("E_MLIBERO", "E_PLACET", "G_MLIBERO", "G_PLACET"):
        if cat in fn:
            return cat
    return None


def detect_price_type_text(name, offer_id=""):
    text = f"{offer_id} {name}".lower()
    if any(kw in text for kw in FIXED_KW):
        return "fissa"
    if any(kw in text for kw in VARIABLE_KW):
        return "variabile"
    return "sconosciuto"


def slugify(text):
    """Normalize text to slug-like form for matching."""
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    text = text.strip("-")
    return text


def e(text):
    return html_mod.escape(str(text)) if text else ""


def fmt_price(v, decimals=6):
    if v is None:
        return "N/A"
    return f"{v:.{decimals}f}"


# ---------------------------------------------------------------------------
# Parsers (reused from arera_comparator)
# ---------------------------------------------------------------------------

def parse_csv_placet(filepath, category):
    offers = []
    piva_map = {}
    is_gas = category.startswith("G_")

    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        reader = csv.DictReader(f)
        for row in reader:
            denominazione = (row.get("denominazione") or "").strip()
            piva = (row.get("p_iva") or row.get("codice_fiscale") or "").strip()
            nome = (row.get("nome_offerta") or "").strip()
            cod = (row.get("cod_offerta") or "").strip()
            tipo_offerta_raw = (row.get("tipo_offerta") or "").strip().lower()
            tipo_cliente = (row.get("tipo_cliente") or "").strip().lower()

            if piva and denominazione:
                piva_map[piva] = denominazione

            if "fiss" in tipo_offerta_raw:
                price_type = "fissa"
            elif "var" in tipo_offerta_raw:
                price_type = "variabile"
            else:
                price_type = detect_price_type_text(nome, cod)

            prices = {}
            ccv = None

            if is_gas:
                if price_type == "fissa":
                    v = to_float(row.get("p_vol"))
                    if v is not None:
                        prices["PREZZO"] = v
                    ccv = to_float(row.get("p_fix_f"))
                else:
                    v = to_float(row.get("alpha"))
                    if v is not None:
                        prices["ALPHA"] = v
                    ccv = to_float(row.get("p_fix_v"))
            else:
                if price_type == "fissa":
                    for csv_col, key in [
                        ("p_vol_f1", "F1"), ("p_vol_f2", "F2"), ("p_vol_f3", "F3"),
                        ("p_vol_bf1", "BF1"), ("p_vol_bf23", "BF23"),
                        ("p_vol_mono", "MONO"),
                    ]:
                        v = to_float(row.get(csv_col))
                        if v is not None:
                            prices[key] = v
                    ccv = to_float(row.get("p_fix_f"))
                else:
                    v = to_float(row.get("alpha"))
                    if v is not None:
                        prices["ALPHA"] = v
                    ccv = to_float(row.get("p_fix_v"))

            has_zero = any(v == 0.0 for v in prices.values())
            zero_flag = has_zero and price_type == "fissa"

            offers.append({
                "id": cod,
                "name": nome,
                "supplier": denominazione,
                "piva": piva,
                "category": category,
                "price_type": price_type,
                "client_type": tipo_cliente,
                "prices": prices,
                "ccv": ccv,
                "zero_flag": zero_flag,
            })

    return offers, piva_map


def parse_xml_ml(filepath, category, piva_name_map):
    tree = ET.parse(filepath)
    root = tree.getroot()

    ns = ""
    if "{" in root.tag:
        ns = root.tag.split("}")[0] + "}"

    def tag(name):
        return f"{ns}{name}"

    is_gas = category.startswith("G_")
    offers = []

    for offerta in root.findall(tag("offerta")):
        ids_el = offerta.find(tag("IdentificativiOfferta"))
        if ids_el is None:
            continue
        piva = (ids_el.findtext(tag("PIVA_UTENTE"), "") or "").strip()
        cod = (ids_el.findtext(tag("COD_OFFERTA"), "") or "").strip()

        det = offerta.find(tag("DettaglioOfferta"))
        if det is None:
            continue
        nome = (det.findtext(tag("NOME_OFFERTA"), "") or "").strip()
        tipo_offerta_code = (det.findtext(tag("TIPO_OFFERTA"), "") or "").strip()
        tipo_cliente_code = (det.findtext(tag("TIPO_CLIENTE"), "") or "").strip()

        price_type = TIPO_OFFERTA_XML.get(tipo_offerta_code,
                                           detect_price_type_text(nome, cod))
        client_type = TIPO_CLIENTE_XML.get(tipo_cliente_code, tipo_cliente_code)

        supplier = piva_name_map.get(piva, "")
        if not supplier:
            contatti = det.find(tag("Contatti"))
            if contatti is not None:
                url = (contatti.findtext(tag("URL_SITO_VENDITORE"), "") or "").strip()
                if url:
                    domain = url.replace("https://", "").replace("http://", "")
                    domain = domain.replace("www.", "").split("/")[0]
                    supplier = domain
            if not supplier:
                supplier = piva

        energy_prices = defaultdict(float)
        ccv = None

        for comp in offerta.findall(tag("ComponenteImpresa")):
            macroarea = (comp.findtext(tag("MACROAREA"), "") or "").strip()
            for ip in comp.findall(tag("IntervalloPrezzi")):
                fascia = (ip.findtext(tag("FASCIA_COMPONENTE"), "") or "").strip()
                prezzo = to_float(ip.findtext(tag("PREZZO"), ""))
                um = (ip.findtext(tag("UNITA_MISURA"), "") or "").strip()

                if prezzo is None:
                    continue

                if um == "01" and macroarea == "01":
                    ccv = (ccv or 0) + prezzo
                elif um in ("03", "04"):
                    if fascia:
                        field = FASCIA_MAP.get(fascia, f"F{fascia}")
                    else:
                        field = "PREZZO" if is_gas else "MONO"
                    energy_prices[field] += prezzo

        prices = dict(energy_prices)
        has_zero = any(v == 0.0 for v in prices.values())
        zero_flag = has_zero and price_type == "fissa"

        offers.append({
            "id": cod,
            "name": nome,
            "supplier": supplier,
            "piva": piva,
            "category": category,
            "price_type": price_type,
            "client_type": client_type,
            "prices": prices,
            "ccv": ccv,
            "zero_flag": zero_flag,
        })

    return offers


# ---------------------------------------------------------------------------
# Supplier matching: URL slug → denominazione
# ---------------------------------------------------------------------------

def build_supplier_slug_map(all_offers):
    """Build mapping from slug → canonical supplier name."""
    suppliers = set()
    for o in all_offers:
        if o["supplier"]:
            suppliers.add(o["supplier"])

    slug_to_name = {}
    name_to_slug = {}

    for name in suppliers:
        slug = slugify(name)
        slug_to_name[slug] = name
        name_to_slug[name] = slug

    return slug_to_name, name_to_slug, suppliers



# Manual overrides for slugs that can't be auto-matched
SLUG_OVERRIDES = {
    # slug → exact substring to search in supplier name (case-insensitive)
    # Supplier names can be CSV "denominazione" or XML URL domain
    "coop-luce-e-gas": "ALLEANZA LUCE",
    "semplice-gas-e-luce": "SEMPLICE GAS",
    "union-gas-e-luce": "UNION GAS",
    "sinergy-luce-gas": "OLIMPIA",  # Sinergy = brand of Olimpia S.r.l.
    "eon": "E.ON",
    "windtre": "WIND TRE",
    "nen": "YADA",  # NEN = brand of Yada Energia S.R.L
    "duferco": "dufercoenergia",
    "poste-energia": "POSTEPAY",
    "eneide-energia": "ENEIDE",
    "audax-renewables": "AUDAX",
    "domestika-energia": "VERONA SERVICE",  # Domestika = brand of Verona Service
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
    "4g-energia": "4genergia",  # XML domain (no CSV PLACET)
    "gas-way": "gasway",
    "energia-comune": "ECOM",  # Energia Comune = brand of ECOM S.P.A.
    "nwg-energia": "NWG ENERGIA",
    "onda-piu": "ONDA PIU",  # not in ARERA data
    "green-network": "GREEN NETWORK ENERGY",  # not in ARERA data
}


def match_slug_to_supplier(slug, slug_to_name, all_supplier_names):
    """Match a URL slug to a supplier name. Returns best match or None."""
    # 0. Manual override — if slug has an override, ONLY use it (no fuzzy fallback)
    if slug in SLUG_OVERRIDES:
        needle = SLUG_OVERRIDES[slug].upper()
        for name in all_supplier_names:
            if needle in name.upper():
                return name
        return None  # override exists but no match → supplier not in data

    # 1. Direct slug match
    if slug in slug_to_name:
        return slug_to_name[slug]

    # 2. Partial match: slug is contained in supplier slug or vice versa
    # Filter out generic tokens to avoid false positives
    GENERIC = {"energia", "luce", "gas", "e", "spa", "srl", "di", "s", "p", "a", "r", "l"}
    slug_meaningful = set(slug.split("-")) - GENERIC

    best = None
    best_score = 0
    for s_slug, s_name in slug_to_name.items():
        s_meaningful = set(s_slug.split("-")) - GENERIC

        if not slug_meaningful or not s_meaningful:
            continue

        # Check if all meaningful tokens from the slug appear in the supplier
        if slug_meaningful <= s_meaningful or s_meaningful <= slug_meaningful:
            score = len(slug_meaningful & s_meaningful) / max(len(slug_meaningful | s_meaningful), 1)
            if score > best_score:
                best_score = score
                best = s_name

    if best and best_score >= 0.5:
        return best

    # 3. Strict token overlap (only on meaningful tokens, high threshold)
    best_score2 = 0
    best_match2 = None
    for s_slug, s_name in slug_to_name.items():
        s_meaningful = set(s_slug.split("-")) - GENERIC
        if not slug_meaningful or not s_meaningful:
            continue
        # Require at least 2 meaningful tokens in common, or full subset match
        common = slug_meaningful & s_meaningful
        if len(common) < 2 and not (slug_meaningful <= s_meaningful or s_meaningful <= slug_meaningful):
            continue
        score = len(common) / max(len(slug_meaningful | s_meaningful), 1)
        if score > best_score2 and score >= 0.6:
            best_score2 = score
            best_match2 = s_name

    return best_match2


# ---------------------------------------------------------------------------
# Per-supplier comparison
# ---------------------------------------------------------------------------

def compare_by_supplier(before_offers, after_offers, supplier_name):
    """Compare offers for a single supplier across both snapshots."""
    b_offers = [o for o in before_offers if o["supplier"] == supplier_name]
    a_offers = [o for o in after_offers if o["supplier"] == supplier_name]

    # Group by category
    results = {}
    all_cats = sorted(set(o["category"] for o in b_offers + a_offers))

    for cat in all_cats:
        b_cat = {(o["id"] or f"{o['name']}|{o['supplier']}"): o
                 for o in b_offers if o["category"] == cat}
        a_cat = {(o["id"] or f"{o['name']}|{o['supplier']}"): o
                 for o in a_offers if o["category"] == cat}

        removed = {k: b_cat[k] for k in b_cat if k not in a_cat}
        added = {k: a_cat[k] for k in a_cat if k not in b_cat}
        price_changed = {}
        unchanged = {}

        for k in b_cat:
            if k in a_cat:
                if (b_cat[k]["prices"] != a_cat[k]["prices"] or
                        b_cat[k].get("ccv") != a_cat[k].get("ccv")):
                    price_changed[k] = {"before": b_cat[k], "after": a_cat[k]}
                else:
                    unchanged[k] = a_cat[k]

        results[cat] = {
            "removed": removed,
            "added": added,
            "price_changed": price_changed,
            "unchanged": unchanged,
            "count_before": len(b_cat),
            "count_after": len(a_cat),
        }

    # Unique offer counts: deduplicate by name (same name with different
    # fasce/client types/regions = 1 real offer)
    unique_before = len({o["name"] for o in b_offers if o["name"]})
    unique_after = len({o["name"] for o in a_offers if o["name"]})

    # Per-category unique counts
    for cat in results:
        b_names = {o["name"] for o in b_offers if o["category"] == cat and o["name"]}
        a_names = {o["name"] for o in a_offers if o["category"] == cat and o["name"]}
        results[cat]["unique_before"] = len(b_names)
        results[cat]["unique_after"] = len(a_names)

    return results, len(b_offers), len(a_offers), unique_before, unique_after


# ---------------------------------------------------------------------------
# HTML Report
# ---------------------------------------------------------------------------

def price_cols_html(prices):
    if not prices:
        return '<td class="muted">—</td>'
    parts = []
    for k in sorted(prices.keys()):
        v = prices[k]
        if v is not None:
            parts.append(f"{e(k)}={v:.6f}")
    return "<td>" + " | ".join(parts) + "</td>" if parts else '<td class="muted">—</td>'


def delta_html(before_prices, after_prices, before_ccv, after_ccv):
    parts = []
    all_keys = sorted(set(list(before_prices) + list(after_prices)))
    for k in all_keys:
        b = before_prices.get(k)
        a = after_prices.get(k)
        if b is not None and a is not None and abs(a - b) > 0.000001:
            delta = a - b
            cls = "delta-up" if delta > 0 else "delta-down"
            sign = "+" if delta > 0 else ""
            arrow = "&#9650;" if delta > 0 else "&#9660;"
            parts.append(
                f'{e(k)}: {b:.6f} → {a:.6f} '
                f'<span class="{cls}">({sign}{delta:.6f} {arrow})</span>'
            )
        elif b is None and a is not None:
            parts.append(f'{e(k)}: <span class="new-val">NUOVO {a:.6f}</span>')
        elif b is not None and a is None:
            parts.append(f'{e(k)}: <span class="rem-val">{b:.6f} → RIM.</span>')

    if before_ccv != after_ccv:
        b_str = fmt_price(before_ccv, 2)
        a_str = fmt_price(after_ccv, 2)
        if before_ccv is not None and after_ccv is not None:
            d = after_ccv - before_ccv
            cls = "delta-up" if d > 0 else "delta-down"
            sign = "+" if d > 0 else ""
            parts.append(f'CCV: {b_str} → {a_str} <span class="{cls}">({sign}{d:.2f})</span>')
        else:
            parts.append(f"CCV: {b_str} → {a_str}")

    return "<br>".join(parts) if parts else "—"


def generate_html(supplier_data, date_before, date_after, unmatched_slugs):
    """Generate per-supplier HTML report."""

    # Global stats
    total_removed = 0
    total_added = 0
    total_changed = 0
    total_unchanged = 0
    total_before = 0
    total_after = 0
    total_unique_before = 0
    total_unique_after = 0

    for slug, info in supplier_data.items():
        total_before += info["count_before"]
        total_after += info["count_after"]
        total_unique_before += info["unique_before"]
        total_unique_after += info["unique_after"]
        for cat_data in info["changes"].values():
            total_removed += len(cat_data["removed"])
            total_added += len(cat_data["added"])
            total_changed += len(cat_data["price_changed"])
            total_unchanged += len(cat_data["unchanged"])

    # Sort suppliers: most changes first, then alphabetical
    def sort_key(item):
        slug, info = item
        n_changes = sum(
            len(d["removed"]) + len(d["added"]) + len(d["price_changed"])
            for d in info["changes"].values()
        )
        return (-n_changes, slug)

    sorted_suppliers = sorted(supplier_data.items(), key=sort_key)

    html = []

    html.append(f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cambiamenti Fornitori — {date_before} vs {date_after}</title>
<style>
:root {{
    --navy: #1f2340;
    --primary: #5a52ff;
    --teal: #02c5ae;
    --bg: #f4f5f7;
    --card: #ffffff;
    --text: #1e293b;
    --muted: #94a3b8;
    --border: #e2e8f0;
    --red: #dc2626;
    --red-bg: #fef2f2;
    --green: #16a34a;
    --green-bg: #f0fdf4;
    --amber: #d97706;
    --amber-bg: #fffbeb;
    --orange: #ea580c;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif; background: var(--bg); color: var(--text); line-height: 1.5; }}
.container {{ max-width: 1500px; margin: 0 auto; padding: 20px; }}
h1 {{ color: var(--navy); font-size: 1.8em; border-bottom: 3px solid var(--primary); padding-bottom: 8px; margin-bottom: 5px; }}
h2 {{ color: var(--navy); font-size: 1.3em; margin: 25px 0 10px; padding: 8px 12px; background: var(--card); border-left: 4px solid var(--primary); border-radius: 0 8px 8px 0; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }}
h3 {{ color: var(--text); font-size: 0.95em; margin: 12px 0 6px; }}
.subtitle {{ color: var(--muted); font-size: 0.95em; margin-bottom: 20px; }}
.summary {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 10px; margin: 20px 0 30px; }}
.stat {{ background: var(--card); border-radius: 10px; padding: 14px; text-align: center; box-shadow: 0 1px 3px rgba(0,0,0,0.08); }}
.stat-val {{ font-size: 1.8em; font-weight: 700; }}
.stat-label {{ font-size: 0.75em; color: var(--muted); text-transform: uppercase; letter-spacing: 0.05em; }}
.stat-val.green {{ color: var(--green); }}
.stat-val.red {{ color: var(--red); }}
.stat-val.amber {{ color: var(--amber); }}
.stat-val.primary {{ color: var(--primary); }}

/* Supplier index */
.supplier-index {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 6px; margin: 15px 0 30px; }}
.idx-item {{ display: flex; justify-content: space-between; align-items: center; padding: 6px 10px; background: var(--card); border-radius: 6px; font-size: 0.82em; text-decoration: none; color: var(--text); transition: background 0.15s; }}
.idx-item:hover {{ background: #eef; }}
.idx-name {{ font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: 140px; }}
.idx-count {{ font-size: 0.85em; font-weight: 700; color: var(--primary); min-width: 22px; text-align: right; }}
.idx-badges {{ display: flex; gap: 4px; flex-shrink: 0; }}
.idx-b {{ display: inline-block; padding: 1px 5px; border-radius: 8px; font-size: 0.75em; font-weight: 700; }}
.idx-b.r {{ background: var(--red-bg); color: var(--red); }}
.idx-b.g {{ background: var(--green-bg); color: var(--green); }}
.idx-b.a {{ background: var(--amber-bg); color: var(--amber); }}
.idx-b.z {{ background: #f1f5f9; color: var(--muted); }}

.supplier-section {{ scroll-margin-top: 20px; }}
.card {{ background: var(--card); border-radius: 8px; padding: 14px; margin: 8px 0; box-shadow: 0 1px 3px rgba(0,0,0,0.06); overflow-x: auto; }}
.cat-tag {{ display: inline-block; padding: 2px 8px; border-radius: 10px; font-size: 0.72em; font-weight: 600; background: #e0e7ff; color: #3730a3; margin-right: 6px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 0.8em; }}
th {{ background: var(--navy); color: #fff; padding: 6px 8px; text-align: left; white-space: nowrap; }}
td {{ padding: 5px 8px; border-bottom: 1px solid var(--border); vertical-align: top; }}
tr:hover {{ background: #f8fafc; }}
.row-removed {{ background: var(--red-bg); }}
.row-added {{ background: var(--green-bg); }}
.row-changed {{ background: var(--amber-bg); }}
.badge {{ display: inline-block; padding: 1px 6px; border-radius: 8px; font-size: 0.72em; font-weight: 600; }}
.badge-fissa {{ background: #dbeafe; color: #1e40af; }}
.badge-var {{ background: #f3e8ff; color: #6b21a8; }}
.zero-flag {{ background: #fff7ed; color: var(--orange); padding: 2px 5px; border-radius: 4px; font-size: 0.75em; font-weight: 700; }}
.delta-up {{ color: var(--red); font-weight: 600; }}
.delta-down {{ color: var(--green); font-weight: 600; }}
.new-val {{ color: var(--green); }}
.rem-val {{ color: var(--red); text-decoration: line-through; }}
.muted {{ color: var(--muted); }}
.no-changes {{ color: var(--muted); font-style: italic; padding: 8px 0; font-size: 0.9em; }}
.supplier-stats {{ display: flex; gap: 12px; font-size: 0.85em; color: var(--muted); margin-bottom: 8px; }}
.supplier-stats span {{ font-weight: 600; }}
.note {{ background: var(--amber-bg); border-left: 4px solid var(--amber); padding: 8px 12px; margin: 12px 0; border-radius: 0 6px 6px 0; font-size: 0.85em; }}
.back-top {{ position: fixed; bottom: 20px; right: 20px; background: var(--primary); color: #fff; width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; text-decoration: none; font-size: 1.2em; box-shadow: 0 2px 8px rgba(0,0,0,0.2); z-index: 100; }}
.back-top:hover {{ background: var(--navy); }}
/* Dropdown explorer */
.explorer {{ background: var(--card); border-radius: 12px; padding: 20px; margin: 20px 0 30px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }}
.explorer select {{ width: 100%; padding: 10px 14px; font-size: 1em; border: 2px solid var(--border); border-radius: 8px; background: #fff; color: var(--text); cursor: pointer; }}
.explorer select:focus {{ border-color: var(--primary); outline: none; }}
.explorer-body {{ display: none; margin-top: 16px; }}
.explorer-body.active {{ display: block; }}
.explorer-counts {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 8px; margin-bottom: 14px; }}
.explorer-counts .ec {{ background: var(--bg); border-radius: 8px; padding: 10px; text-align: center; }}
.explorer-counts .ec-val {{ font-size: 1.5em; font-weight: 700; }}
.explorer-counts .ec-label {{ font-size: 0.72em; color: var(--muted); text-transform: uppercase; }}
.explorer-list {{ margin-top: 10px; }}
.explorer-list h4 {{ font-size: 0.85em; margin: 10px 0 4px; }}
.explorer-list ul {{ list-style: none; padding: 0; font-size: 0.82em; }}
.explorer-list ul li {{ padding: 3px 8px; border-radius: 4px; margin: 2px 0; }}
.explorer-list ul li.rem {{ background: var(--red-bg); color: var(--red); }}
.explorer-list ul li.add {{ background: var(--green-bg); color: var(--green); }}
@media print {{ .back-top {{ display: none; }} .card {{ box-shadow: none; border: 1px solid var(--border); }} }}
@media (max-width: 768px) {{ .summary {{ grid-template-columns: repeat(2, 1fr); }} .supplier-index {{ grid-template-columns: 1fr; }} table {{ font-size: 0.72em; }} }}
</style>
</head>
<body>
<a href="#top" class="back-top" title="Torna su">↑</a>
<div class="container" id="top">
<h1>Cambiamenti Offerte per Fornitore</h1>
<div class="subtitle">Confronto <strong>{e(date_before)}</strong> vs <strong>{e(date_after)}</strong> — generato il {datetime.now().strftime("%Y-%m-%d %H:%M")}</div>

<div class="summary">
    <div class="stat"><div class="stat-val primary">{len(supplier_data)}</div><div class="stat-label">Fornitori</div></div>
    <div class="stat"><div class="stat-val primary">{total_unique_after}</div><div class="stat-label">Offerte Uniche Ora</div></div>
    <div class="stat"><div class="stat-val">{total_unique_before}</div><div class="stat-label">Offerte Uniche Prima</div></div>
    <div class="stat"><div class="stat-val green">+{total_added}</div><div class="stat-label">Aggiunte</div></div>
    <div class="stat"><div class="stat-val red">−{total_removed}</div><div class="stat-label">Rimosse</div></div>
    <div class="stat"><div class="stat-val amber">{total_changed}</div><div class="stat-label">Variate</div></div>
    <div class="stat"><div class="stat-val muted" style="font-size:1.2em">{total_after}</div><div class="stat-label">Righe Totali (con duplicati)</div></div>
</div>
""")

    # Explorer dropdown — build JSON data per supplier
    import json as _json
    explorer_data = {}
    for slug, info in sorted(supplier_data.items(), key=lambda x: x[0]):
        name = info["supplier_name"]
        removed_names = set()
        added_names = set()
        for cat_data in info["changes"].values():
            for o in cat_data["removed"].values():
                removed_names.add(o["name"])
            for o in cat_data["added"].values():
                added_names.add(o["name"])
        explorer_data[slug] = {
            "name": name,
            "ub": info["unique_before"],
            "ua": info["unique_after"],
            "removed": sorted(removed_names),
            "added": sorted(added_names),
        }
    explorer_json = _json.dumps(explorer_data, ensure_ascii=False)

    html.append(f'''
<div class="explorer">
    <label for="explorer-select" style="font-weight:700;font-size:0.9em;display:block;margin-bottom:6px;">Esplora Fornitore</label>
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
        h += '<div class="ec"><div class="ec-val">' + d.ub + '</div><div class="ec-label">Prima</div></div>';
        h += '<div class="ec"><div class="ec-val">' + d.ua + '</div><div class="ec-label">Ora</div></div>';
        var diff = d.ua - d.ub;
        var diffStr = (diff >= 0 ? "+" : "") + diff;
        var diffColor = diff > 0 ? "var(--green)" : diff < 0 ? "var(--red)" : "var(--muted)";
        h += '<div class="ec"><div class="ec-val" style="color:' + diffColor + '">' + diffStr + '</div><div class="ec-label">Delta</div></div>';
        h += '<div class="ec"><div class="ec-val" style="color:var(--red)">' + d.removed.length + '</div><div class="ec-label">Rimosse</div></div>';
        h += '<div class="ec"><div class="ec-val" style="color:var(--green)">' + d.added.length + '</div><div class="ec-label">Nuove</div></div>';
        h += '</div>';
        h += '<div class="explorer-list">';
        if(d.removed.length > 0){{
            h += '<h4 style="color:var(--red)">Offerte non più presenti (' + d.removed.length + ')</h4><ul>';
            d.removed.forEach(function(n){{ h += '<li class="rem">' + n + '</li>'; }});
            h += '</ul>';
        }}
        if(d.added.length > 0){{
            h += '<h4 style="color:var(--green)">Nuove offerte (' + d.added.length + ')</h4><ul>';
            d.added.forEach(function(n){{ h += '<li class="add">' + n + '</li>'; }});
            h += '</ul>';
        }}
        if(d.removed.length === 0 && d.added.length === 0){{
            h += '<p style="color:var(--muted);font-style:italic;margin-top:8px;">Nessuna offerta aggiunta o rimossa — solo variazioni di prezzo o invariate.</p>';
        }}
        h += '</div>';
        body.innerHTML = h;
        body.className = "explorer-body active";
    }});
}})();
</script>
''')

    # Unmatched warning
    if unmatched_slugs:
        html.append(f'<div class="note"><strong>Fornitori non trovati nei dati ARERA ({len(unmatched_slugs)}):</strong> {", ".join(sorted(unmatched_slugs))}</div>')

    # Supplier index
    html.append('<h3>Indice Fornitori</h3>')
    html.append('<div class="supplier-index">')
    for slug, info in sorted_suppliers:
        name = info["supplier_name"]
        ua = info["unique_after"]
        n_rem = sum(len(d["removed"]) for d in info["changes"].values())
        n_add = sum(len(d["added"]) for d in info["changes"].values())
        n_chg = sum(len(d["price_changed"]) for d in info["changes"].values())

        badges = ""
        if n_rem > 0:
            badges += f'<span class="idx-b r">-{n_rem}</span>'
        if n_add > 0:
            badges += f'<span class="idx-b g">+{n_add}</span>'
        if n_chg > 0:
            badges += f'<span class="idx-b a">~{n_chg}</span>'
        if n_rem == 0 and n_add == 0 and n_chg == 0:
            badges = '<span class="idx-b z">=</span>'

        html.append(
            f'<a href="#s-{slug}" class="idx-item">'
            f'<span class="idx-name">{e(name)}</span>'
            f'<span class="idx-count">{ua}</span>'
            f'<span class="idx-badges">{badges}</span></a>'
        )
    html.append('</div>')

    # Per-supplier sections
    for slug, info in sorted_suppliers:
        name = info["supplier_name"]
        changes = info["changes"]
        cb = info["count_before"]
        ca = info["count_after"]
        ub = info["unique_before"]
        ua = info["unique_after"]

        n_rem = sum(len(d["removed"]) for d in changes.values())
        n_add = sum(len(d["added"]) for d in changes.values())
        n_chg = sum(len(d["price_changed"]) for d in changes.values())
        n_unch = sum(len(d["unchanged"]) for d in changes.values())

        # Per-category unique counts
        cat_counts = []
        for cat in sorted(changes.keys()):
            cat_label = CATEGORIES.get(cat, cat)
            cat_uniq = changes[cat]["unique_after"]
            cat_counts.append(f"{cat_label}: {cat_uniq}")
        cat_breakdown = " &nbsp;| &nbsp;".join(cat_counts) if cat_counts else ""

        html.append(f'<div class="supplier-section" id="s-{slug}">')
        html.append(f'<h2>{e(name)} <span style="font-size:0.65em;color:var(--primary);font-weight:400">{ua} offerte uniche</span></h2>')
        html.append(
            f'<div class="supplier-stats">'
            f'Offerte uniche: <span>{ub}</span> → <span>{ua}</span> &nbsp;|&nbsp; '
            f'<span style="color:var(--green)">+{n_add}</span> &nbsp; '
            f'<span style="color:var(--red)">−{n_rem}</span> &nbsp; '
            f'<span style="color:var(--amber)">~{n_chg}</span> &nbsp; '
            f'={n_unch} '
            f'<span style="color:var(--muted);font-size:0.85em">(righe ARERA: {cb}→{ca})</span>'
            f'</div>'
        )
        if cat_breakdown:
            html.append(f'<div class="supplier-stats" style="font-size:0.8em">{cat_breakdown}</div>')

        if n_rem == 0 and n_add == 0 and n_chg == 0:
            html.append(f'<p class="no-changes">Nessun cambiamento — tutte le {n_unch} offerte invariate.</p>')
            html.append('</div>')
            continue

        for cat in sorted(changes.keys()):
            cat_data = changes[cat]
            cat_label = CATEGORIES.get(cat, cat)
            cr = len(cat_data["removed"])
            ca2 = len(cat_data["added"])
            cc = len(cat_data["price_changed"])
            cu = len(cat_data["unchanged"])

            if cr == 0 and ca2 == 0 and cc == 0:
                continue  # Skip categories with no changes

            html.append(f'<div class="card">')
            html.append(f'<h3><span class="cat-tag">{e(cat_label)}</span> '
                        f'<span style="color:var(--green)">+{ca2}</span> '
                        f'<span style="color:var(--red)">−{cr}</span> '
                        f'<span style="color:var(--amber)">~{cc}</span> '
                        f'={cu}</h3>')

            # Removed
            if cr > 0:
                html.append(f'<h3 style="color:var(--red);margin-top:10px">Rimosse ({cr})</h3>')
                html.append('<table><tr><th>ID</th><th>Nome</th><th>Tipo</th><th>Cliente</th><th>Prezzi</th><th>CCV</th></tr>')
                for o in sorted(cat_data["removed"].values(), key=lambda x: x["name"]):
                    pt_cls = "fissa" if o["price_type"] == "fissa" else "var"
                    html.append(
                        f'<tr class="row-removed"><td>{e(o["id"][:20])}</td>'
                        f'<td>{e(o["name"])}</td>'
                        f'<td><span class="badge badge-{pt_cls}">{e(o["price_type"])}</span></td>'
                        f'<td>{e(o["client_type"])}</td>'
                        f'{price_cols_html(o["prices"])}'
                        f'<td>{fmt_price(o["ccv"], 2)}</td></tr>'
                    )
                html.append('</table>')

            # Added
            if ca2 > 0:
                html.append(f'<h3 style="color:var(--green);margin-top:10px">Aggiunte ({ca2})</h3>')
                html.append('<table><tr><th>ID</th><th>Nome</th><th>Tipo</th><th>Cliente</th><th>Prezzi</th><th>CCV</th><th></th></tr>')
                for o in sorted(cat_data["added"].values(), key=lambda x: x["name"]):
                    flag = '<span class="zero-flag">⚠ ZERO</span>' if o["zero_flag"] else ""
                    pt_cls = "fissa" if o["price_type"] == "fissa" else "var"
                    html.append(
                        f'<tr class="row-added"><td>{e(o["id"][:20])}</td>'
                        f'<td>{e(o["name"])}</td>'
                        f'<td><span class="badge badge-{pt_cls}">{e(o["price_type"])}</span></td>'
                        f'<td>{e(o["client_type"])}</td>'
                        f'{price_cols_html(o["prices"])}'
                        f'<td>{fmt_price(o["ccv"], 2)}</td>'
                        f'<td>{flag}</td></tr>'
                    )
                html.append('</table>')

            # Changed
            if cc > 0:
                html.append(f'<h3 style="color:var(--amber);margin-top:10px">Variate ({cc})</h3>')
                html.append('<table><tr><th>ID</th><th>Nome</th><th>Tipo</th><th>Dettaglio</th></tr>')
                for ch in sorted(cat_data["price_changed"].values(), key=lambda x: x["after"]["name"]):
                    a = ch["after"]
                    d = delta_html(ch["before"]["prices"], ch["after"]["prices"],
                                   ch["before"].get("ccv"), ch["after"].get("ccv"))
                    pt_cls = "fissa" if a["price_type"] == "fissa" else "var"
                    html.append(
                        f'<tr class="row-changed"><td>{e(a["id"][:20])}</td>'
                        f'<td>{e(a["name"])}</td>'
                        f'<td><span class="badge badge-{pt_cls}">{e(a["price_type"])}</span></td>'
                        f'<td>{d}</td></tr>'
                    )
                html.append('</table>')

            html.append('</div>')  # card

        html.append('</div>')  # supplier-section

    html.append("""
<div style="margin-top:40px;padding:20px 0;border-top:1px solid var(--border);color:var(--muted);font-size:0.8em;text-align:center;">
    Report generato da Fornitori Change Tracker — pursuance-hub/work/seo/arera
</div>
</div></body></html>""")

    return "\n".join(html)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))

    # File paths
    before_date = "20260407"
    after_date = "20260413"

    def subdir(d):
        return f"{d[:4]}-{d[4:6]}-{d[6:]}"

    before_dir = os.path.join(base_dir, subdir(before_date))
    after_dir = os.path.join(base_dir, subdir(after_date))

    file_pairs = {
        "E_MLIBERO": ("xml", f"PO_Offerte_E_MLIBERO_{before_date}.xml", f"PO_Offerte_E_MLIBERO_{after_date}.xml"),
        "E_PLACET": ("csv", f"PO_Offerte_E_PLACET_{before_date}.csv", f"PO_Offerte_E_PLACET_{after_date}.csv"),
        "G_MLIBERO": ("xml", f"PO_Offerte_G_MLIBERO_{before_date}.xml", f"PO_Offerte_G_MLIBERO_{after_date}.xml"),
        "G_PLACET": ("csv", f"PO_Offerte_G_PLACET_{before_date}.csv", f"PO_Offerte_G_PLACET_{after_date}.csv"),
    }

    # Verify all files exist
    for cat, (ext, bf, af) in file_pairs.items():
        for d, fn in ((before_dir, bf), (after_dir, af)):
            fp = os.path.join(d, fn)
            if not os.path.exists(fp):
                print(f"ERRORE: file mancante: {fp}", file=sys.stderr)
                sys.exit(1)

    # Step 1: Parse CSV first (PIVA mapping)
    print("[Step 1] Parsing CSV (PLACET + PIVA map)...", file=sys.stderr)
    piva_map = {}
    before_offers = []
    after_offers = []

    for cat, (ext, bf, af) in file_pairs.items():
        if ext != "csv":
            continue
        bp = os.path.join(before_dir, bf)
        ap = os.path.join(after_dir, af)

        b_offers, pm = parse_csv_placet(bp, cat)
        piva_map.update(pm)
        before_offers.extend(b_offers)
        print(f"  {bf}: {len(b_offers)} offerte", file=sys.stderr)

        a_offers, pm = parse_csv_placet(ap, cat)
        piva_map.update(pm)
        after_offers.extend(a_offers)
        print(f"  {af}: {len(a_offers)} offerte", file=sys.stderr)

    print(f"  PIVA map: {len(piva_map)} fornitori", file=sys.stderr)

    # Step 2: Parse XML with PIVA map
    print("\n[Step 2] Parsing XML (Mercato Libero)...", file=sys.stderr)
    for cat, (ext, bf, af) in file_pairs.items():
        if ext != "xml":
            continue
        bp = os.path.join(before_dir, bf)
        ap = os.path.join(after_dir, af)

        b_offers = parse_xml_ml(bp, cat, piva_map)
        before_offers.extend(b_offers)
        print(f"  {bf}: {len(b_offers)} offerte", file=sys.stderr)

        a_offers = parse_xml_ml(ap, cat, piva_map)
        after_offers.extend(a_offers)
        print(f"  {af}: {len(a_offers)} offerte", file=sys.stderr)

    print(f"\nTotale: {len(before_offers)} (before) → {len(after_offers)} (after)", file=sys.stderr)

    # Step 3: Build slug → supplier mapping
    print("\n[Step 3] Matching URL slugs a fornitori ARERA...", file=sys.stderr)
    all_offers = before_offers + after_offers
    slug_to_name, name_to_slug, all_suppliers = build_supplier_slug_map(all_offers)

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
                "count_before": cb,
                "count_after": ca,
                "unique_before": ub,
                "unique_after": ua,
            }
            n_ch = sum(len(d["removed"]) + len(d["added"]) + len(d["price_changed"]) for d in changes.values())
            status = f"  {slug} → {supplier_name}: {ua} offerte uniche ({ca} righe)"
            if n_ch > 0:
                status += f" ({n_ch} cambiamenti)"
            print(status, file=sys.stderr)
        else:
            unmatched_slugs.add(slug)
            print(f"  ⚠ {slug} → NESSUN MATCH", file=sys.stderr)

    print(f"\nMatchati: {len(matched_slugs)}/{len(FORNITORI_SLUGS)} | Non trovati: {len(unmatched_slugs)}", file=sys.stderr)

    # Step 4: Generate HTML
    print("\n[Step 4] Generazione report HTML...", file=sys.stderr)
    d_before = f"{before_date[:4]}-{before_date[4:6]}-{before_date[6:]}"
    d_after = f"{after_date[:4]}-{after_date[4:6]}-{after_date[6:]}"

    html = generate_html(supplier_data, d_before, d_after, unmatched_slugs)

    output_path = os.path.join(base_dir, "fornitori_changes.html")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"\n{'='*60}", file=sys.stderr)
    print(f"Report salvato: {output_path}", file=sys.stderr)
    print(f"{'='*60}", file=sys.stderr)


if __name__ == "__main__":
    main()
