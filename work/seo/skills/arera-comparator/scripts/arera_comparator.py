#!/usr/bin/env python3
"""
ARERA Comparator v0.2

Confronta 2 snapshot ARERA (4 file ciascuno, mix XML+CSV) e genera un report HTML con:
1. Change Report: offerte aggiunte, rimosse, variate di prezzo
2. Classifica: migliori offerte per categoria (fisse/variabili), top 20

File supportati:
- PO_Offerte_E_MLIBERO_YYYYMMDD.xml  (Elettricità Mercato Libero)
- PO_Offerte_E_PLACET_YYYYMMDD.csv   (Elettricità PLACET)
- PO_Offerte_G_MLIBERO_YYYYMMDD.xml  (Gas Mercato Libero)
- PO_Offerte_G_PLACET_YYYYMMDD.csv   (Gas PLACET)

Usage:
    python3 arera_comparator.py /path/to/arera/dir --output report.html
    python3 arera_comparator.py --before-dir ./before --after-dir ./after -o report.html
"""

import argparse
import csv
import html as html_mod
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

CATEGORIES = {
    "E_MLIBERO": "Luce Mercato Libero",
    "E_PLACET": "Luce PLACET",
    "G_MLIBERO": "Gas Mercato Libero",
    "G_PLACET": "Gas PLACET",
}

RANKING_ORDER = [
    ("E_MLIBERO_fissa", "Luce Mercato Libero — Fisse"),
    ("E_MLIBERO_variabile", "Luce Mercato Libero — Variabili"),
    ("E_PLACET_fissa", "Luce PLACET — Fisse"),
    ("E_PLACET_variabile", "Luce PLACET — Variabili"),
    ("G_MLIBERO_fissa", "Gas Mercato Libero — Fisse"),
    ("G_MLIBERO_variabile", "Gas Mercato Libero — Variabili"),
    ("G_PLACET_fissa", "Gas PLACET — Fisse"),
    ("G_PLACET_variabile", "Gas PLACET — Variabili"),
]

TIPO_OFFERTA_XML = {"01": "fissa", "02": "variabile"}
TIPO_CLIENTE_XML = {"01": "domestico", "02": "non domestico", "03": "condominio"}
FASCIA_MAP = {"01": "F1", "02": "F2", "03": "F3", "91": "F91", "07": "F7", "08": "F8"}

FIXED_KW = ["fiss", "fix", "blocc", "prezzo fisso", "fixed"]
VARIABLE_KW = ["var", "index", "pun", "flex", "dinam", "variab"]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def to_float(value):
    if value is None:
        return None
    raw = str(value).strip()
    if not raw or raw in ("-", "n/a", "nd", "n.d.", "N/A"):
        return None
    try:
        return float(raw.replace(",", "."))
    except ValueError:
        return None


def detect_category(filename):
    fn = filename.upper()
    for cat, keywords in {
        "E_MLIBERO": ["E_MLIBERO"],
        "E_PLACET": ["E_PLACET"],
        "G_MLIBERO": ["G_MLIBERO"],
        "G_PLACET": ["G_PLACET"],
    }.items():
        if any(k in fn for k in keywords):
            return cat
    return None


def extract_date(filename):
    m = re.search(r"(\d{8})", filename)
    return m.group(1) if m else None


def detect_price_type_text(name, offer_id=""):
    text = f"{offer_id} {name}".lower()
    if any(kw in text for kw in FIXED_KW):
        return "fissa"
    if any(kw in text for kw in VARIABLE_KW):
        return "variabile"
    return "sconosciuto"


def main_price_for_sort(offer):
    """Extract the primary price for sorting. Lower = cheaper."""
    prices = offer["prices"]
    cat = offer.get("category", "")

    if cat.startswith("G_"):
        # Gas: total per-Smc cost = sum of ALL per-unit components
        # (PREZZO + F1 + other are additive charges from different ComponenteImpresa)
        total = sum(v for v in prices.values() if v is not None and v > 0)
        return total if total > 0 else float("inf")
    else:
        # Electricity: representative fascia price (MONO > F1 > BF1 > ALPHA)
        for key in ["MONO", "F1", "BF1", "ALPHA", "PREZZO"]:
            v = prices.get(key)
            if v is not None and v > 0:
                return v
        positives = [v for v in prices.values() if v is not None and v > 0]
        return min(positives) if positives else float("inf")


def e(text):
    """HTML-escape."""
    return html_mod.escape(str(text)) if text else ""


# ---------------------------------------------------------------------------
# CSV PLACET Parser
# ---------------------------------------------------------------------------

def parse_csv_placet(filepath, category):
    """Parse E_PLACET or G_PLACET CSV. Returns list of offer dicts + piva_map entries."""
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

            # Price type
            if "fiss" in tipo_offerta_raw:
                price_type = "fissa"
            elif "var" in tipo_offerta_raw:
                price_type = "variabile"
            else:
                price_type = detect_price_type_text(nome, cod)

            prices = {}
            ccv = None

            if is_gas:
                # G_PLACET: p_vol (fissa price), alpha (variabile spread)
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
                # E_PLACET: fasce prices (fissa) or alpha (variabile)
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

            # Zero flag: fissa with any zero price → suspicious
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


# ---------------------------------------------------------------------------
# XML ML Parser
# ---------------------------------------------------------------------------

def parse_xml_ml(filepath, category, piva_name_map):
    """Parse E_MLIBERO or G_MLIBERO XML. Returns list of offer dicts."""
    tree = ET.parse(filepath)
    root = tree.getroot()

    # Auto-detect namespace
    ns = ""
    if "{" in root.tag:
        ns = root.tag.split("}")[0] + "}"

    def tag(name):
        return f"{ns}{name}"

    is_gas = category.startswith("G_")
    offers = []

    for offerta in root.findall(tag("offerta")):
        # --- Identity ---
        ids_el = offerta.find(tag("IdentificativiOfferta"))
        if ids_el is None:
            continue
        piva = (ids_el.findtext(tag("PIVA_UTENTE"), "") or "").strip()
        cod = (ids_el.findtext(tag("COD_OFFERTA"), "") or "").strip()

        # --- Detail ---
        det = offerta.find(tag("DettaglioOfferta"))
        if det is None:
            continue
        nome = (det.findtext(tag("NOME_OFFERTA"), "") or "").strip()
        tipo_offerta_code = (det.findtext(tag("TIPO_OFFERTA"), "") or "").strip()
        tipo_cliente_code = (det.findtext(tag("TIPO_CLIENTE"), "") or "").strip()

        price_type = TIPO_OFFERTA_XML.get(tipo_offerta_code,
                                           detect_price_type_text(nome, cod))
        client_type = TIPO_CLIENTE_XML.get(tipo_cliente_code, tipo_cliente_code)

        # Supplier name from piva_map or URL
        supplier = piva_name_map.get(piva, "")
        if not supplier:
            contatti = det.find(tag("Contatti"))
            if contatti is not None:
                url = (contatti.findtext(tag("URL_SITO_VENDITORE"), "") or "").strip()
                if url:
                    # Extract readable name from URL
                    domain = url.replace("https://", "").replace("http://", "")
                    domain = domain.replace("www.", "").split("/")[0]
                    supplier = domain
            if not supplier:
                supplier = piva

        # --- Prices from ComponenteImpresa ---
        energy_prices = defaultdict(float)  # sum by fascia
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
                    # CCV: €/anno
                    ccv = (ccv or 0) + prezzo
                elif um in ("03", "04"):
                    # Energy price: €/kWh (03) or €/Smc (04)
                    if fascia:
                        field = FASCIA_MAP.get(fascia, f"F{fascia}")
                    else:
                        field = "PREZZO" if is_gas else "MONO"
                    energy_prices[field] += prezzo

        prices = dict(energy_prices)

        # Zero flag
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
# Comparison engine
# ---------------------------------------------------------------------------

def compare_snapshots(before_offers, after_offers):
    before_by_cat = defaultdict(dict)
    after_by_cat = defaultdict(dict)

    for o in before_offers:
        key = o["id"] or f"{o['name']}|{o['supplier']}"
        before_by_cat[o["category"]][key] = o
    for o in after_offers:
        key = o["id"] or f"{o['name']}|{o['supplier']}"
        after_by_cat[o["category"]][key] = o

    all_cats = sorted(set(list(before_by_cat) + list(after_by_cat)))
    changes = {}

    for cat in all_cats:
        b = before_by_cat.get(cat, {})
        a = after_by_cat.get(cat, {})

        removed = {k: b[k] for k in b if k not in a}
        added = {k: a[k] for k in a if k not in b}

        price_changed = {}
        unchanged = {}
        for k in b:
            if k in a:
                if b[k]["prices"] != a[k]["prices"] or b[k].get("ccv") != a[k].get("ccv"):
                    price_changed[k] = {"before": b[k], "after": a[k]}
                else:
                    unchanged[k] = a[k]

        changes[cat] = {
            "removed": removed,
            "added": added,
            "price_changed": price_changed,
            "unchanged": unchanged,
        }

    return changes


# ---------------------------------------------------------------------------
# Ranking engine
# ---------------------------------------------------------------------------

def rank_offers(offers, top_n=20):
    groups = defaultdict(list)
    for o in offers:
        if o["price_type"] in ("fissa", "variabile"):
            key = f"{o['category']}_{o['price_type']}"
            groups[key].append(o)

    rankings = {}
    for key, group in sorted(groups.items()):
        def sort_key(offer):
            if offer["zero_flag"]:
                return (1, float("inf"))
            return (0, main_price_for_sort(offer))

        rankings[key] = sorted(group, key=sort_key)[:top_n]

    return rankings


# ---------------------------------------------------------------------------
# HTML Report Generator
# ---------------------------------------------------------------------------

def fmt_price(v, decimals=6):
    if v is None:
        return "N/A"
    return f"{v:.{decimals}f}"


def price_cols_html(prices, bold_key=None):
    """Format prices dict as HTML table cells."""
    if not prices:
        return '<td class="muted">—</td>'
    parts = []
    for k in sorted(prices.keys()):
        v = prices[k]
        if v is not None:
            val = f"{v:.6f}"
            if k == bold_key:
                parts.append(f"<strong>{e(k)}</strong>={val}")
            else:
                parts.append(f"{e(k)}={val}")
    return "<td>" + " &nbsp;|&nbsp; ".join(parts) + "</td>" if parts else '<td class="muted">—</td>'


def delta_html(before_prices, after_prices, before_ccv, after_ccv):
    """Format price deltas as HTML."""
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
            parts.append(f'{e(k)}: <span class="rem-val">{b:.6f} → RIMOSSO</span>')

    if before_ccv != after_ccv:
        b_str = fmt_price(before_ccv)
        a_str = fmt_price(after_ccv)
        if before_ccv is not None and after_ccv is not None:
            d = after_ccv - before_ccv
            cls = "delta-up" if d > 0 else "delta-down"
            sign = "+" if d > 0 else ""
            parts.append(f'CCV: {b_str} → {a_str} <span class="{cls}">({sign}{d:.2f})</span>')
        else:
            parts.append(f"CCV: {b_str} → {a_str}")

    return "<br>".join(parts) if parts else "—"


def generate_html(changes, rankings, date_before, date_after, stats):
    """Generate complete HTML report."""
    # Compute summary stats
    total_removed = sum(len(c["removed"]) for c in changes.values())
    total_added = sum(len(c["added"]) for c in changes.values())
    total_changed = sum(len(c["price_changed"]) for c in changes.values())
    total_unchanged = sum(len(c["unchanged"]) for c in changes.values())

    html_parts = []

    # --- HEAD ---
    html_parts.append(f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Report ARERA — {date_before} vs {date_after}</title>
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
    --orange-bg: #fff7ed;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif; background: var(--bg); color: var(--text); line-height: 1.5; }}
.container {{ max-width: 1500px; margin: 0 auto; padding: 20px; }}
h1 {{ color: var(--navy); font-size: 1.8em; border-bottom: 3px solid var(--primary); padding-bottom: 8px; margin-bottom: 5px; }}
h2 {{ color: var(--navy); font-size: 1.4em; margin: 30px 0 15px; padding: 8px 0; border-bottom: 2px solid var(--border); }}
h3 {{ color: var(--text); font-size: 1.1em; margin: 20px 0 10px; }}
.subtitle {{ color: var(--muted); font-size: 0.95em; margin-bottom: 20px; }}
.summary {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 12px; margin: 20px 0 30px; }}
.stat {{ background: var(--card); border-radius: 10px; padding: 16px; text-align: center; box-shadow: 0 1px 3px rgba(0,0,0,0.08); }}
.stat-val {{ font-size: 2em; font-weight: 700; }}
.stat-label {{ font-size: 0.8em; color: var(--muted); text-transform: uppercase; letter-spacing: 0.05em; }}
.stat-val.green {{ color: var(--green); }}
.stat-val.red {{ color: var(--red); }}
.stat-val.amber {{ color: var(--amber); }}
.stat-val.primary {{ color: var(--primary); }}
.card {{ background: var(--card); border-radius: 10px; padding: 20px; margin: 15px 0; box-shadow: 0 1px 3px rgba(0,0,0,0.08); overflow-x: auto; }}
.cat-header {{ display: flex; align-items: center; gap: 10px; }}
.cat-count {{ font-size: 0.85em; color: var(--muted); }}
table {{ width: 100%; border-collapse: collapse; font-size: 0.82em; }}
th {{ background: var(--navy); color: #fff; padding: 8px 10px; text-align: left; white-space: nowrap; position: sticky; top: 0; z-index: 2; }}
td {{ padding: 6px 10px; border-bottom: 1px solid var(--border); vertical-align: top; }}
tr:hover {{ background: #f8fafc; }}
.row-removed {{ background: var(--red-bg); }}
.row-added {{ background: var(--green-bg); }}
.row-changed {{ background: var(--amber-bg); }}
.badge {{ display: inline-block; padding: 2px 8px; border-radius: 10px; font-size: 0.75em; font-weight: 600; white-space: nowrap; }}
.badge-fissa {{ background: #dbeafe; color: #1e40af; }}
.badge-var {{ background: #f3e8ff; color: #6b21a8; }}
.badge-dom {{ background: #e0f2fe; color: #075985; }}
.badge-bus {{ background: #fce7f3; color: #9d174d; }}
.badge-cond {{ background: #fef3c7; color: #92400e; }}
.zero-flag {{ background: var(--orange-bg); color: var(--orange); padding: 2px 6px; border-radius: 4px; font-size: 0.78em; font-weight: 700; }}
.rank-num {{ font-weight: 700; color: var(--primary); font-size: 1.1em; }}
.delta-up {{ color: var(--red); font-weight: 600; }}
.delta-down {{ color: var(--green); font-weight: 600; }}
.new-val {{ color: var(--green); }}
.rem-val {{ color: var(--red); text-decoration: line-through; }}
.section-nav {{ background: var(--navy); padding: 10px 20px; position: sticky; top: 0; z-index: 100; display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }}
.section-nav a {{ color: #fff; text-decoration: none; font-size: 0.82em; opacity: 0.75; padding: 4px 10px; border-radius: 6px; transition: opacity 0.2s; }}
.section-nav a:hover {{ opacity: 1; background: rgba(255,255,255,0.1); }}
.section-nav .sep {{ color: rgba(255,255,255,0.3); }}
.empty-msg {{ color: var(--muted); font-style: italic; padding: 10px 0; }}
.note {{ background: var(--amber-bg); border-left: 4px solid var(--amber); padding: 10px 15px; margin: 15px 0; border-radius: 0 8px 8px 0; font-size: 0.9em; }}
@media print {{ .section-nav {{ display: none; }} body {{ padding: 10px; }} .card {{ box-shadow: none; border: 1px solid var(--border); }} }}
@media (max-width: 768px) {{ .summary {{ grid-template-columns: repeat(2, 1fr); }} table {{ font-size: 0.75em; }} }}
</style>
</head>
<body>
""")

    # --- NAV ---
    html_parts.append('<div class="section-nav">')
    html_parts.append('<a href="#summary"><strong>Sommario</strong></a>')
    html_parts.append('<span class="sep">|</span>')
    for cat in sorted(changes.keys()):
        label = CATEGORIES.get(cat, cat)
        html_parts.append(f'<a href="#change-{cat}">{e(label)}</a>')
    html_parts.append('<span class="sep">|</span>')
    for key, title in RANKING_ORDER:
        if key in rankings:
            short = title.replace("Mercato Libero", "ML").replace(" — ", " ")
            html_parts.append(f'<a href="#rank-{key}">{e(short)}</a>')
    html_parts.append('</div>')

    # --- HEADER ---
    html_parts.append(f"""
<div class="container">
<h1>Report Confronto ARERA</h1>
<div class="subtitle">Snapshot <strong>{e(date_before)}</strong> vs <strong>{e(date_after)}</strong> &mdash; generato il {e(stats.get("generated",""))}</div>

<div class="summary" id="summary">
    <div class="stat"><div class="stat-val primary">{stats['total_before']}</div><div class="stat-label">Offerte Prima</div></div>
    <div class="stat"><div class="stat-val primary">{stats['total_after']}</div><div class="stat-label">Offerte Dopo</div></div>
    <div class="stat"><div class="stat-val green">+{total_added}</div><div class="stat-label">Aggiunte</div></div>
    <div class="stat"><div class="stat-val red">&minus;{total_removed}</div><div class="stat-label">Rimosse</div></div>
    <div class="stat"><div class="stat-val amber">{total_changed}</div><div class="stat-label">Variate</div></div>
    <div class="stat"><div class="stat-val">{total_unchanged}</div><div class="stat-label">Invariate</div></div>
</div>
""")

    # --- NOTES ---
    html_parts.append("""
<div class="note">
    <strong>Nota prezzi:</strong> ML (XML) in €/kWh o €/Smc. PLACET (CSV) in c€/kWh o c€/Smc.
    I valori sono la <em>componente venditore</em> (non il prezzo totale al cliente).
    CCV in €/anno. ⚠️ = valore zero su offerta fissa (possibile placeholder).
</div>
""")

    # ═══════════════════════════════════════════════
    # PART 1: Change Report
    # ═══════════════════════════════════════════════
    html_parts.append('<h2>1. Change Report</h2>')

    for cat in sorted(changes.keys()):
        cat_name = CATEGORIES.get(cat, cat)
        data = changes[cat]
        n_rem = len(data["removed"])
        n_add = len(data["added"])
        n_chg = len(data["price_changed"])
        n_unch = len(data["unchanged"])
        n_before = n_rem + n_chg + n_unch
        n_after = n_add + n_chg + n_unch

        html_parts.append(f"""
<div id="change-{cat}">
<h3 class="cat-header">{e(cat_name)}
    <span class="cat-count">Prima: {n_before} | Dopo: {n_after} |
    <span style="color:var(--green)">+{n_add}</span>
    <span style="color:var(--red)">&minus;{n_rem}</span>
    <span style="color:var(--amber)">~{n_chg}</span>
    ={n_unch}</span>
</h3>
""")

        # -- Removed --
        if n_rem > 0:
            html_parts.append(f'<div class="card"><h3 style="color:var(--red)">Rimosse ({n_rem})</h3>')
            html_parts.append('<table><tr><th>ID</th><th>Nome Offerta</th><th>Fornitore</th><th>Tipo</th><th>Cliente</th><th>Prezzi</th><th>CCV €/a</th></tr>')
            for o in sorted(data["removed"].values(), key=lambda x: x["name"]):
                html_parts.append(
                    f'<tr class="row-removed"><td>{e(o["id"][:25])}</td>'
                    f'<td>{e(o["name"])}</td><td>{e(o["supplier"])}</td>'
                    f'<td><span class="badge badge-{"fissa" if o["price_type"]=="fissa" else "var"}">{e(o["price_type"])}</span></td>'
                    f'<td>{e(o["client_type"])}</td>'
                    f'{price_cols_html(o["prices"])}'
                    f'<td>{fmt_price(o["ccv"], 2)}</td></tr>'
                )
            html_parts.append('</table></div>')

        # -- Added --
        if n_add > 0:
            html_parts.append(f'<div class="card"><h3 style="color:var(--green)">Aggiunte ({n_add})</h3>')
            html_parts.append('<table><tr><th>ID</th><th>Nome Offerta</th><th>Fornitore</th><th>Tipo</th><th>Cliente</th><th>Prezzi</th><th>CCV €/a</th><th></th></tr>')
            for o in sorted(data["added"].values(), key=lambda x: x["name"]):
                flag = '<span class="zero-flag">⚠️ ZERO</span>' if o["zero_flag"] else ""
                html_parts.append(
                    f'<tr class="row-added"><td>{e(o["id"][:25])}</td>'
                    f'<td>{e(o["name"])}</td><td>{e(o["supplier"])}</td>'
                    f'<td><span class="badge badge-{"fissa" if o["price_type"]=="fissa" else "var"}">{e(o["price_type"])}</span></td>'
                    f'<td>{e(o["client_type"])}</td>'
                    f'{price_cols_html(o["prices"])}'
                    f'<td>{fmt_price(o["ccv"], 2)}</td>'
                    f'<td>{flag}</td></tr>'
                )
            html_parts.append('</table></div>')

        # -- Price Changed --
        if n_chg > 0:
            html_parts.append(f'<div class="card"><h3 style="color:var(--amber)">Variazioni di Prezzo ({n_chg})</h3>')
            html_parts.append('<table><tr><th>ID</th><th>Nome Offerta</th><th>Fornitore</th><th>Tipo</th><th>Dettaglio Variazione</th></tr>')
            for ch in sorted(data["price_changed"].values(), key=lambda x: x["after"]["name"]):
                a = ch["after"]
                d = delta_html(ch["before"]["prices"], ch["after"]["prices"],
                               ch["before"].get("ccv"), ch["after"].get("ccv"))
                html_parts.append(
                    f'<tr class="row-changed"><td>{e(a["id"][:25])}</td>'
                    f'<td>{e(a["name"])}</td><td>{e(a["supplier"])}</td>'
                    f'<td><span class="badge badge-{"fissa" if a["price_type"]=="fissa" else "var"}">{e(a["price_type"])}</span></td>'
                    f'<td>{d}</td></tr>'
                )
            html_parts.append('</table></div>')

        # -- Unchanged count --
        if n_unch > 0 and n_rem == 0 and n_add == 0 and n_chg == 0:
            html_parts.append(f'<div class="card"><p class="empty-msg">Tutte le {n_unch} offerte sono invariate.</p></div>')
        elif n_unch > 0:
            html_parts.append(f'<div class="card"><p>Offerte invariate: <strong>{n_unch}</strong></p></div>')

        html_parts.append('</div>')

    # ═══════════════════════════════════════════════
    # PART 2: Rankings
    # ═══════════════════════════════════════════════
    html_parts.append('<h2>2. Classifica Migliori Offerte (snapshot più recente)</h2>')

    for key, title in RANKING_ORDER:
        ranked = rankings.get(key, [])
        html_parts.append(f'<div id="rank-{key}"><h3>{e(title)}</h3>')
        if not ranked:
            html_parts.append('<div class="card"><p class="empty-msg">Nessuna offerta in questa categoria.</p></div></div>')
            continue

        is_var = "_variabile" in key
        is_gas = key.startswith("G_")
        price_header = "Spread" if is_var else "Prezzi"
        unit_hint = "(alpha)" if is_var else ""

        # Gas rankings: add "Totale €/Smc" column
        total_col_header = '<th>Totale €/Smc</th>' if is_gas else ''
        html_parts.append(f'<div class="card"><table><tr>'
                          f'<th>#</th><th>Nome Offerta</th><th>Fornitore</th>'
                          f'<th>Cliente</th><th>{price_header} {unit_hint}</th>'
                          f'{total_col_header}'
                          f'<th>CCV €/anno</th><th></th></tr>')

        for i, o in enumerate(ranked, 1):
            ccv_str = fmt_price(o["ccv"], 2)
            flag = '<span class="zero-flag">⚠️ ZERO</span>' if o["zero_flag"] else ""
            ct = o["client_type"]
            ct_cls = "dom" if "dom" in ct else ("bus" if "non" in ct else "cond")

            # Gas: show total per-Smc cost (sum of all components)
            total_col = ""
            if is_gas:
                total = sum(v for v in o["prices"].values() if v is not None and v > 0)
                total_col = f'<td><strong>{total:.6f}</strong></td>' if total > 0 else '<td>—</td>'

            html_parts.append(
                f'<tr><td class="rank-num">{i}</td>'
                f'<td>{e(o["name"])}</td><td>{e(o["supplier"])}</td>'
                f'<td><span class="badge badge-{ct_cls}">{e(ct)}</span></td>'
                f'{price_cols_html(o["prices"])}'
                f'{total_col}'
                f'<td>{ccv_str}</td>'
                f'<td>{flag}</td></tr>'
            )

        html_parts.append('</table></div></div>')

    # --- FOOTER ---
    html_parts.append("""
<div style="margin-top:40px;padding:20px 0;border-top:1px solid var(--border);color:var(--muted);font-size:0.8em;text-align:center;">
    Report generato da ARERA Comparator v0.2 — pursuance-hub/work/seo/skills/arera-comparator
</div>
</div></body></html>""")

    return "\n".join(html_parts)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def collect_arera_files(directory):
    """Collect .csv and .xml files from a directory."""
    files = []
    if directory and os.path.isdir(directory):
        for f in sorted(os.listdir(directory)):
            if f.lower().endswith((".csv", ".xml")):
                files.append(os.path.join(directory, f))
    return files


def main():
    parser = argparse.ArgumentParser(description="ARERA Comparator v0.2")
    parser.add_argument("dir", nargs="?", help="Directory con tutti i file ARERA (auto-detect date)")
    parser.add_argument("--before-dir", help="Directory file snapshot precedente")
    parser.add_argument("--after-dir", help="Directory file snapshot successivo")
    parser.add_argument("--output", "-o", default="report.html", help="File output HTML")
    parser.add_argument("--top", type=int, default=20, help="Top N per classifica")
    args = parser.parse_args()

    # Collect files
    if args.dir:
        # Auto-detect: group files by date extracted from filename
        all_files = collect_arera_files(args.dir)
        dates = set()
        file_dates = {}
        for f in all_files:
            d = extract_date(os.path.basename(f))
            if d:
                dates.add(d)
                file_dates[f] = d
        dates = sorted(dates)
        if len(dates) < 2:
            print(f"Errore: trovate {len(dates)} date, servono almeno 2.", file=sys.stderr)
            print(f"Date trovate: {dates}", file=sys.stderr)
            sys.exit(1)
        date_before, date_after = dates[0], dates[-1]
        before_files = [f for f in all_files if file_dates.get(f) == date_before]
        after_files = [f for f in all_files if file_dates.get(f) == date_after]
    elif args.before_dir and args.after_dir:
        before_files = collect_arera_files(args.before_dir)
        after_files = collect_arera_files(args.after_dir)
        # Extract dates from filenames
        d1 = set(extract_date(os.path.basename(f)) for f in before_files) - {None}
        d2 = set(extract_date(os.path.basename(f)) for f in after_files) - {None}
        date_before = sorted(d1)[0] if d1 else "before"
        date_after = sorted(d2)[0] if d2 else "after"
    else:
        print("Errore: specificare una directory o --before-dir + --after-dir", file=sys.stderr)
        sys.exit(1)

    if not before_files or not after_files:
        print("Errore: mancano file in una delle due directory", file=sys.stderr)
        sys.exit(1)

    print(f"\n{'='*60}", file=sys.stderr)
    print(f"ARERA Comparator v0.2", file=sys.stderr)
    print(f"Before: {date_before} ({len(before_files)} file)", file=sys.stderr)
    print(f"After:  {date_after} ({len(after_files)} file)", file=sys.stderr)
    print(f"{'='*60}", file=sys.stderr)

    # Step 1: Parse CSV files first to build PIVA→name mapping
    piva_map = {}
    before_offers = []
    after_offers = []

    def parse_one(filepath, target_list):
        fn = os.path.basename(filepath)
        cat = detect_category(fn)
        if not cat:
            print(f"  ⚠ Skip (categoria non riconosciuta): {fn}", file=sys.stderr)
            return
        ext = os.path.splitext(fn)[1].lower()
        if ext == ".csv":
            offers, pm = parse_csv_placet(filepath, cat)
            piva_map.update(pm)
            print(f"  {fn}: {len(offers)} offerte [{CATEGORIES.get(cat, cat)}] (CSV)", file=sys.stderr)
        elif ext == ".xml":
            offers = []  # placeholder — will parse in step 2
            print(f"  {fn}: (XML — deferred to step 2)", file=sys.stderr)
            return filepath, cat  # signal to parse later
        else:
            print(f"  ⚠ Skip (formato non supportato): {fn}", file=sys.stderr)
            return
        target_list.extend(offers)

    # Parse CSV files first
    print(f"\n[Step 1] Parsing CSV files (PIVA mapping + PLACET offers)...", file=sys.stderr)
    xml_deferred_before = []
    xml_deferred_after = []

    for f in before_files:
        result = parse_one(f, before_offers)
        if result:
            xml_deferred_before.append(result)

    for f in after_files:
        result = parse_one(f, after_offers)
        if result:
            xml_deferred_after.append(result)

    print(f"  PIVA→nome mapping: {len(piva_map)} fornitori", file=sys.stderr)

    # Step 2: Parse XML files with PIVA mapping
    print(f"\n[Step 2] Parsing XML files (ML offers)...", file=sys.stderr)
    for filepath, cat in xml_deferred_before:
        offers = parse_xml_ml(filepath, cat, piva_map)
        print(f"  {os.path.basename(filepath)}: {len(offers)} offerte [{CATEGORIES.get(cat, cat)}]", file=sys.stderr)
        before_offers.extend(offers)

    for filepath, cat in xml_deferred_after:
        offers = parse_xml_ml(filepath, cat, piva_map)
        print(f"  {os.path.basename(filepath)}: {len(offers)} offerte [{CATEGORIES.get(cat, cat)}]", file=sys.stderr)
        after_offers.extend(offers)

    # Step 3: Compare
    print(f"\n[Step 3] Confronto snapshot...", file=sys.stderr)
    changes = compare_snapshots(before_offers, after_offers)
    for cat, data in sorted(changes.items()):
        print(
            f"  {CATEGORIES.get(cat, cat)}: "
            f"+{len(data['added'])} / -{len(data['removed'])} / "
            f"~{len(data['price_changed'])} / ={len(data['unchanged'])}",
            file=sys.stderr,
        )

    # Step 4: Rankings
    print(f"\n[Step 4] Classifica top {args.top}...", file=sys.stderr)
    rankings = rank_offers(after_offers, args.top)
    for key, ranked in sorted(rankings.items()):
        print(f"  {key}: {len(ranked)} offerte", file=sys.stderr)

    # Step 5: Generate HTML
    from datetime import datetime
    stats = {
        "total_before": len(before_offers),
        "total_after": len(after_offers),
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }

    d_before = f"{date_before[:4]}-{date_before[4:6]}-{date_before[6:]}" if len(date_before) == 8 else date_before
    d_after = f"{date_after[:4]}-{date_after[4:6]}-{date_after[6:]}" if len(date_after) == 8 else date_after

    html = generate_html(changes, rankings, d_before, d_after, stats)

    output_path = args.output
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"\n{'='*60}", file=sys.stderr)
    print(f"✅ Report HTML salvato: {output_path}", file=sys.stderr)
    print(f"   Offerte: {len(before_offers)} (before) → {len(after_offers)} (after)", file=sys.stderr)
    print(f"{'='*60}\n", file=sys.stderr)


if __name__ == "__main__":
    main()
