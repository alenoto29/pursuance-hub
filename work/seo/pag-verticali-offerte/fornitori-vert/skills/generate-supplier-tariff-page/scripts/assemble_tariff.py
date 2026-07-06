#!/usr/bin/env python3
"""Skill B (tariff axis) — assemble_tariff.py.

Main builder for prezzo-fisso / prezzo-variabile axes.

Differences from Skill A:
  - Intro: podio luce+gas (best of axis tipo for each commodity)
  - Testo: dashboard split (H2 luce + chart, H2 gas + chart)
  - Charts: SVG 3-line (PUN/PSV + best fisso + best variabile)

Reuses Skill A components for: 00_master_styles, 04_fisso_variabile,
05_timeline_cambio, 06_vsa, 07_numero_verde, 08_carousel_commenti,
_offer_card, _review_card.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

# Path setup
ROOT_B = Path(__file__).resolve().parent.parent  # skills/generate-supplier-tariff-page/
ROOT_A = ROOT_B.parent / "generate-supplier-page"  # skills/generate-supplier-page/
COMPONENTS_A = ROOT_A.parent.parent / "components"  # fornitori-vert/components/
COMPONENTS_B = ROOT_B / "components"
WORDING_LIB_A = ROOT_A / "references" / "wording_variants.json"
WORDING_LIB_B = ROOT_B / "references" / "wording_variants_tariff.json"
WORDING_STATE_B = ROOT_B / "state" / "wording_assignments.json"
PUN_PSV_DATA = ROOT_B / "data" / "pun_psv_2026.json"

# Import shared functions from Skill A
sys.path.insert(0, str(ROOT_A / "scripts"))
import assemble as A  # noqa: E402
from wording_picker import WordingPicker  # noqa: E402

# Local constants
INDEX_LABEL_MAP = {"luce": "PUN", "gas": "PSV"}
PRICE_UNIT_MAP = {"luce": "€/kWh", "gas": "€/Smc"}


# ─────────────────────────────────────────────────────────────────────────────
# Loading & substitution
# ─────────────────────────────────────────────────────────────────────────────

def load(name):
    """Load component: prefer skill B's components/, fallback to skill A's."""
    p_b = COMPONENTS_B / name
    if p_b.exists():
        return p_b.read_text(encoding="utf-8")
    p_a = COMPONENTS_A / name
    return p_a.read_text(encoding="utf-8")


def substitute(text, vars_dict):
    """Replace {{KEY}} in text using vars_dict. Unmatched placeholders left."""
    def repl(m):
        key = m.group(1).strip()
        if key in vars_dict:
            return str(vars_dict[key])
        return m.group(0)
    return re.sub(r"\{\{\s*([A-Z0-9_]+)\s*\}\}", repl, text)


# ─────────────────────────────────────────────────────────────────────────────
# Picker that consults Skill B's wording lib first, falls back to Skill A
# ─────────────────────────────────────────────────────────────────────────────

class TariffPicker:
    def __init__(self, fornitore, axis):
        self.fornitore = fornitore
        self.axis = axis
        self._a = WordingPicker(WORDING_LIB_A, WORDING_STATE_B, fornitore, axis)
        # Load skill B library raw for sections not in A
        self._b_lib = json.loads(WORDING_LIB_B.read_text())

    def pick(self, section, placeholders=None):
        placeholders = placeholders or {}
        if section in self._b_lib and isinstance(self._b_lib[section], list):
            variants = self._b_lib[section]
            # Same deterministic hashing as WordingPicker
            import hashlib
            key = f"{self.fornitore}|{self.axis}|{section}"
            idx = int(hashlib.sha1(key.encode()).hexdigest(), 16) % len(variants)
            text = variants[idx]
            for k, v in placeholders.items():
                text = text.replace("{" + k + "}", str(v))
            return text
        return self._a.pick(section, placeholders)


# ─────────────────────────────────────────────────────────────────────────────
# Filtering & picking top offerte per (commodity × axis_tipo)
# ─────────────────────────────────────────────────────────────────────────────

def filter_offerte_by_commodity_tipo(offerte_data, commodity, axis_tipo):
    """Return offerte where commodity matches AND tipo matches axis_tipo."""
    offerte = offerte_data.get("offerte", []) if isinstance(offerte_data, dict) else offerte_data
    out = []
    for o in offerte:
        # Filter out PLACET
        cat = (o.get("categoria") or "")
        if "PLACET" in cat:
            continue
        if (o.get("commodity") or "").lower() != commodity:
            continue
        if (o.get("tipo") or "").lower() != axis_tipo:
            continue
        # Drop if no usable price (luce uses F1, gas uses F1 mapped from MONO)
        f1 = o.get("F1")
        if not f1 or f1 == "—":
            continue
        out.append(o)
    return out


def pick_top_single(offerte, commodity):
    """Pick the cheapest by stima_mensile. Returns (top_offerta, rest)."""
    # Compute stima per offerta using Skill A's logic
    axis_for_stima = commodity  # luce / gas
    scored = []
    for o in offerte:
        stima = A._stima_mensile_eur(o, axis_for_stima)
        if stima is not None:
            scored.append((stima, o))
    if not scored:
        return None, list(offerte)
    scored.sort(key=lambda x: x[0])
    top_stima, top_offerta = scored[0]
    top_offerta = dict(top_offerta)
    top_offerta["_stima_eur_mensile"] = round(top_stima, 2)
    rest = [o for _, o in scored[1:]]
    return top_offerta, rest


# ─────────────────────────────────────────────────────────────────────────────
# SVG chart builder
# ─────────────────────────────────────────────────────────────────────────────

def _norm_name(s):
    if not s:
        return ""
    return " ".join(s.strip().lower().split())


def get_offer_history(historical_data, commodity, tipo, offer_name):
    """Look up the historical series by name match. Returns list of {date, price}."""
    target_norm = _norm_name(offer_name)
    history = historical_data.get("offerte_history", {})
    # Try exact (norm) match first
    for key, info in history.items():
        if info.get("commodity") != commodity:
            continue
        if info.get("tipo") != tipo:
            continue
        if _norm_name(info.get("nome", "")) == target_norm:
            return info.get("prices", [])
    # Fallback: substring match
    for key, info in history.items():
        if info.get("commodity") != commodity:
            continue
        if info.get("tipo") != tipo:
            continue
        if target_norm in _norm_name(info.get("nome", "")) or _norm_name(info.get("nome", "")) in target_norm:
            return info.get("prices", [])
    return []


def _interp_pun_psv(date_iso, monthly_series):
    """Get the monthly average for the YYYY-MM containing date_iso."""
    month_key = date_iso[:7]
    for entry in monthly_series:
        if entry["month"] == month_key:
            return entry["value"]
    return None


def build_chart_svg(commodity, best_fisso, best_var, historical, pun_psv, snap_dates):
    """Build an inline SVG with 3 polylines: index, fisso, variable.

    Returns (svg_html, takeaway_data) where takeaway_data is a dict with
    aggregated stats useful for caption bullets.
    """
    index_label = INDEX_LABEL_MAP[commodity]
    unit = PRICE_UNIT_MAP[commodity]
    monthly_series = pun_psv["pun_monthly"] if commodity == "luce" else pun_psv["psv_monthly"]

    # Fisso series: real from historical
    fisso_history = get_offer_history(historical, commodity, "fisso", best_fisso["nome"]) if best_fisso else []
    # Variable series: PUN + spread (constant spread from offerta's F1 value)
    var_spread = None
    if best_var:
        try:
            f1 = best_var.get("F1")
            if f1 and f1 != "—":
                var_spread = float(f1)
        except (TypeError, ValueError):
            pass
    if var_spread is None or var_spread == 0:
        var_spread = 0.02 if commodity == "luce" else 0.11  # fallback typical spread

    # Build aligned x-axis: union of snap dates + month-start dates from monthly_series
    # Use all snap_dates as x-points
    x_dates = sorted(set(snap_dates))

    # Map snap date -> fisso price (interpolate forward fill from history)
    fisso_by_date = {}
    if fisso_history:
        fisso_by_date = {p["date"]: p["price"] for p in fisso_history if p.get("price") is not None}

    # Fill fisso series with forward-fill (use previous known if missing)
    fisso_y = []
    last_known = None
    for d in x_dates:
        if d in fisso_by_date:
            last_known = fisso_by_date[d]
        fisso_y.append(last_known)

    # Index series: monthly avg projected onto snap dates
    index_y = []
    for d in x_dates:
        index_y.append(_interp_pun_psv(d, monthly_series))

    # Variable series: index + spread
    var_y = [(v + var_spread) if v is not None else None for v in index_y]

    # Compute y-axis range
    all_y = [y for y in fisso_y + index_y + var_y if y is not None]
    if not all_y:
        return "<p>Dati grafico non disponibili.</p>", {}
    y_min = min(all_y) * 0.85
    y_max = max(all_y) * 1.15
    if y_max == y_min:
        y_max = y_min + 0.01

    # SVG canvas
    W, H = 760, 380
    PAD_L, PAD_R, PAD_T, PAD_B = 64, 24, 24, 56
    plot_w = W - PAD_L - PAD_R
    plot_h = H - PAD_T - PAD_B

    def x_of(i):
        if len(x_dates) <= 1:
            return PAD_L + plot_w / 2
        return PAD_L + (i / (len(x_dates) - 1)) * plot_w

    def y_of(v):
        return PAD_T + (1 - (v - y_min) / (y_max - y_min)) * plot_h

    def poly_points(ys):
        pts = []
        for i, v in enumerate(ys):
            if v is None:
                continue
            pts.append(f"{x_of(i):.1f},{y_of(v):.1f}")
        return " ".join(pts)

    def circles(ys, cls):
        return "".join(
            f'<circle class="{cls}" cx="{x_of(i):.1f}" cy="{y_of(v):.1f}" r="3"/>'
            for i, v in enumerate(ys) if v is not None
        )

    # Y-axis ticks (4 ticks)
    n_yticks = 5
    yticks_html = ""
    for k in range(n_yticks):
        v = y_min + (y_max - y_min) * k / (n_yticks - 1)
        y = y_of(v)
        yticks_html += (
            f'<line class="ax-grid" x1="{PAD_L}" y1="{y:.1f}" x2="{W - PAD_R}" y2="{y:.1f}"/>'
            f'<text class="ax-label" x="{PAD_L - 8}" y="{y + 4:.1f}" text-anchor="end">{v:.3f}</text>'
        )

    # X-axis tick labels (subsample if too many)
    if len(x_dates) <= 6:
        x_indices = list(range(len(x_dates)))
    else:
        # Sample evenly ~6 labels
        step = max(1, len(x_dates) // 6)
        x_indices = list(range(0, len(x_dates), step))
        if x_indices[-1] != len(x_dates) - 1:
            x_indices.append(len(x_dates) - 1)

    xticks_html = ""
    for i in x_indices:
        x = x_of(i)
        d = x_dates[i]
        # Format YYYY-MM-DD -> "DD MMM"
        try:
            dt = datetime.strptime(d, "%Y-%m-%d")
            label = dt.strftime("%d %b").lower().replace("jan", "gen").replace("feb", "feb").replace("mar", "mar").replace("apr", "apr").replace("may", "mag").replace("jun", "giu").replace("jul", "lug").replace("aug", "ago").replace("sep", "set").replace("oct", "ott").replace("nov", "nov").replace("dec", "dic")
        except Exception:
            label = d[5:]
        xticks_html += (
            f'<line class="ax-tick" x1="{x:.1f}" y1="{H - PAD_B}" x2="{x:.1f}" y2="{H - PAD_B + 5}"/>'
            f'<text class="ax-label" x="{x:.1f}" y="{H - PAD_B + 18}" text-anchor="middle">{label}</text>'
        )

    # Lines
    pun_line = f'<polyline class="line-pun" points="{poly_points(index_y)}"/>'
    fisso_line = f'<polyline class="line-fisso" points="{poly_points(fisso_y)}"/>' if any(v is not None for v in fisso_y) else ""
    var_line = f'<polyline class="line-var" points="{poly_points(var_y)}"/>' if any(v is not None for v in var_y) else ""

    pun_dots = f'<g>{circles(index_y, "pt-pun")}</g>'
    fisso_dots = f'<g>{circles(fisso_y, "pt-fisso")}</g>' if fisso_line else ""
    var_dots = f'<g>{circles(var_y, "pt-var")}</g>' if var_line else ""

    # Legend (top-left inside SVG)
    legend_y = PAD_T + 8
    legend = (
        f'<g transform="translate({PAD_L + 8},{legend_y})">'
        f'<rect class="legend-box pt-pun" x="0" y="0" width="14" height="14"/>'
        f'<text class="legend-txt" x="20" y="11">{index_label}</text>'
        f'<rect class="legend-box pt-fisso" x="80" y="0" width="14" height="14"/>'
        f'<text class="legend-txt" x="100" y="11">Migliore {commodity} fisso</text>'
        f'<rect class="legend-box pt-var" x="240" y="0" width="14" height="14"/>'
        f'<text class="legend-txt" x="260" y="11">Migliore {commodity} variabile</text>'
        f'</g>'
    )

    # Axes
    y_axis_title = f'<text class="ax-title" x="14" y="{PAD_T + plot_h / 2}" transform="rotate(-90,14,{PAD_T + plot_h / 2})" text-anchor="middle">{unit}</text>'
    x_axis_line = f'<line class="ax-line" x1="{PAD_L}" y1="{H - PAD_B}" x2="{W - PAD_R}" y2="{H - PAD_B}"/>'
    y_axis_line = f'<line class="ax-line" x1="{PAD_L}" y1="{PAD_T}" x2="{PAD_L}" y2="{H - PAD_B}"/>'

    svg = (
        f'<div class="pvf-chart-svg-wrap">'
        f'<svg class="pvf-chart-svg" viewBox="0 0 {W} {H}" role="img" aria-label="Andamento {index_label} vs migliore {commodity} fisso vs migliore {commodity} variabile">'
        f'{yticks_html}'
        f'{x_axis_line}{y_axis_line}'
        f'{xticks_html}'
        f'{y_axis_title}'
        f'{pun_line}{fisso_line}{var_line}'
        f'{pun_dots}{fisso_dots}{var_dots}'
        f'{legend}'
        f'</svg>'
        f'</div>'
    )

    # Takeaway stats
    fisso_clean = [v for v in fisso_y if v is not None]
    var_clean = [v for v in var_y if v is not None]
    index_clean = [v for v in index_y if v is not None]
    takeaway = {
        "fisso_range": (min(fisso_clean), max(fisso_clean)) if fisso_clean else None,
        "var_range": (min(var_clean), max(var_clean)) if var_clean else None,
        "index_range": (min(index_clean), max(index_clean)) if index_clean else None,
        "var_spread": var_spread,
        "n_points": len(x_dates),
        "unit": unit,
    }
    return svg, takeaway


# ─────────────────────────────────────────────────────────────────────────────
# Builders
# ─────────────────────────────────────────────────────────────────────────────

def build_intro_tariff(master, top_luce, top_gas, axis, italy_my, picker):
    brand = master["nome_brand"]
    brand_hub = "https://www.papernest.it" + master["url_papernest_brand_hub"]
    brand_link = f'<a href="{brand_hub}" rel="noopener">{brand}</a>'
    tariff_word = "prezzo fisso" if axis == "prezzo-fisso" else "prezzo variabile"
    tariff_label = "fisso" if axis == "prezzo-fisso" else "variabile"
    tariff_opposite = "variabile" if axis == "prezzo-fisso" else "fisso"
    index_label = "PUN" if axis == "prezzo-fisso" else "PUN"  # luce default

    para1 = picker.pick("intro_paragraph_tariff", placeholders={
        "BRAND": brand,
        "BRAND_LEGAL": master["nome_legale"],
        "BRAND_LINK": brand_link,
        "TARIFF": tariff_word,
        "TARIFF_LABEL": tariff_label,
        "TARIFF_OPPOSITE": tariff_opposite,
        "INDEX": index_label,
        "ITALY_MY": italy_my,
    })

    def fmt(o, fallback_blurb):
        if not o:
            return ("—", "—", fallback_blurb)
        nome = (o.get("nome") or "—").title()
        stima = o.get("_stima_eur_mensile")
        price = f"{stima:.2f}".replace(".", ",") if stima else "—"
        durata = o.get("durata_mesi") or "12"
        blurb = f"prezzo {tariff_label}, durata {durata} mesi"
        return nome, price, blurb

    luce_nome, luce_price, luce_blurb = fmt(top_luce, f"prezzo {tariff_label}")
    gas_nome, gas_price, gas_blurb = fmt(top_gas, f"prezzo {tariff_label}")

    intro = substitute(load("01_intro_tariff.html"), {
        "INTRO_PARA_1": para1,
        "TARIFF_LABEL": tariff_label,
        "PODIO_LUCE_NOME": luce_nome,
        "PODIO_LUCE_PRICE": luce_price,
        "PODIO_LUCE_BLURB": luce_blurb,
        "PODIO_GAS_NOME": gas_nome,
        "PODIO_GAS_PRICE": gas_price,
        "PODIO_GAS_BLURB": gas_blurb,
        "ARERA_DATE": "$IT_today_date$",
        "CTA_INTRO": A.render_ppn_cta(axis),
    })
    return intro


def build_chart_accordion(commodity, best_fisso, best_var, historical, pun_psv, snap_dates, axis, picker):
    """Build the full accordion: summary + SVG + caption + takeaways + methodology."""
    if not best_fisso and not best_var:
        return ""
    svg_html, stats = build_chart_svg(commodity, best_fisso, best_var, historical, pun_psv, snap_dates)
    tariff_label = "fisso" if axis == "prezzo-fisso" else "variabile"
    tariff_opposite = "variabile" if axis == "prezzo-fisso" else "fisso"
    index_label = "PUN" if commodity == "luce" else "PSV"
    unit = stats.get("unit", "€")

    summary_sec = "chart_summary_luce" if commodity == "luce" else "chart_summary_gas"
    intro_sec = "chart_intro_para_luce" if commodity == "luce" else "chart_intro_para_gas"

    summary_text = picker.pick(summary_sec, placeholders={
        "BRAND": "",  # not strictly needed in summary
        "TARIFF": "prezzo " + tariff_label,
        "TARIFF_OPPOSITE": tariff_opposite,
        "INDEX": index_label,
    }).replace("  ", " ").strip()

    intro_para = picker.pick(intro_sec, placeholders={
        "BRAND": "",  # filled with empty since we use BEST_*_NAME instead
        "TARIFF": "prezzo " + tariff_label,
        "TARIFF_OPPOSITE": tariff_opposite,
        "INDEX": index_label,
        "BEST_FISSO_NAME": (best_fisso.get("nome") or "—").title() if best_fisso else "—",
        "BEST_VAR_NAME": (best_var.get("nome") or "—").title() if best_var else "—",
    })

    # Takeaway bullets
    takeaway_items = []
    if stats.get("fisso_range") and stats.get("index_range"):
        fr = stats["fisso_range"]
        ir = stats["index_range"]
        delta_f = fr[1] - fr[0]
        delta_i = ir[1] - ir[0]
        takeaway_items.append(
            f"<li>Il <strong>{index_label}</strong> si è mosso di <strong>{abs(delta_i):.3f} {unit}</strong> nel periodo; "
            f"la <strong>migliore {commodity} a prezzo {tariff_label}</strong> di <strong>{abs(delta_f):.3f} {unit}</strong>.</li>"
        )
    if stats.get("var_range") and stats.get("fisso_range"):
        vr = stats["var_range"]
        fr = stats["fisso_range"]
        if vr[1] > fr[1]:
            diff = vr[1] - fr[1]
            takeaway_items.append(
                f"<li>Al picco del periodo, la <strong>variabile</strong> ha superato la <strong>fissa</strong> di <strong>{diff:.3f} {unit}</strong>: chi aveva il prezzo bloccato ha pagato meno in quel momento.</li>"
            )
        elif fr[1] > vr[1]:
            diff = fr[1] - vr[1]
            takeaway_items.append(
                f"<li>Nei picchi del periodo, la <strong>fissa</strong> è risultata più alta della <strong>variabile</strong> di <strong>{diff:.3f} {unit}</strong>: chi era sul variabile ha pagato meno in quei momenti.</li>"
            )
    takeaway_items.append(
        f"<li>Il <strong>prezzo fisso</strong> blocca il valore in {unit} per la durata del contratto: la bolletta è prevedibile, immune a oscillazioni {index_label}.</li>"
    )
    takeaway_items.append(
        f"<li>Il <strong>prezzo variabile</strong> segue il {index_label} + spread fisso del fornitore: ottimo quando l'indice scende, doloroso quando sale.</li>"
    )
    takeaways_html = "\n".join(takeaway_items)

    methodology = (
        f"Dati offerte: ARERA Portale Offerte, snapshot da gennaio a {snap_dates[-1][:7] if snap_dates else ''} 2026. "
        f"Indice {index_label}: media mensile GME. Linea variabile ricostruita come {index_label} + spread del fornitore "
        f"(spread costante per contratto): è la formula con cui le offerte indicizzate vengono fatturate."
    )

    chart_html = substitute(load("03_chart_accordion.html"), {
        "CHART_SUMMARY_TEXT": summary_text,
        "CHART_SVG": svg_html,
        "CHART_INTRO_PARA": intro_para,
        "CHART_TAKEAWAYS": takeaways_html,
        "CHART_METHODOLOGY": methodology,
    })
    return chart_html


def build_dashboard_split(master, luce_offerte, gas_offerte, axis, italy_my, picker,
                          chart_luce_html, chart_gas_html):
    brand = master["nome_brand"]
    tariff_word = "prezzo fisso" if axis == "prezzo-fisso" else "prezzo variabile"

    h2_luce = picker.pick("h2_dashboard_luce", placeholders={
        "BRAND": brand,
        "TARIFF": tariff_word,
        "INDEX": "PUN",
        "ITALY_MY": italy_my,
    })
    h2_gas = picker.pick("h2_dashboard_gas", placeholders={
        "BRAND": brand,
        "TARIFF": tariff_word,
        "INDEX": "PSV",
        "ITALY_MY": italy_my,
    })

    intro_luce = picker.pick("intro_dashboard_luce", placeholders={
        "BRAND": brand,
        "TARIFF": tariff_word,
        "N_LUCE": str(len(luce_offerte)),
    })
    intro_gas = picker.pick("intro_dashboard_gas", placeholders={
        "BRAND": brand,
        "TARIFF": tariff_word,
        "N_GAS": str(len(gas_offerte)),
    })

    cards_luce = [A.render_offer_card(o, "luce", master, i, is_open=False) for i, o in enumerate(luce_offerte)]
    cards_gas = [A.render_offer_card(o, "gas", master, i + 100, is_open=False) for i, o in enumerate(gas_offerte)]

    return substitute(load("02_dashboard_split.html"), {
        "H2_LUCE": h2_luce,
        "INTRO_LUCE": intro_luce,
        "OFFER_CARDS_LUCE_LOOP": "\n".join(cards_luce),
        "CHART_ACCORDION_LUCE": chart_luce_html,
        "H2_GAS": h2_gas,
        "INTRO_GAS": intro_gas,
        "OFFER_CARDS_GAS_LOOP": "\n".join(cards_gas),
        "CHART_ACCORDION_GAS": chart_gas_html,
    })


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────

def main():
    ap = argparse.ArgumentParser(description="Assemble tariff axis page (prezzo-fisso / prezzo-variabile)")
    ap.add_argument("--fornitore", required=True)
    ap.add_argument("--axis", required=True, choices=["prezzo-fisso", "prezzo-variabile"])
    ap.add_argument("--master", required=True)
    ap.add_argument("--offerte", required=True)
    ap.add_argument("--historical", required=True, help="historical_prices.json")
    ap.add_argument("--reviews", required=True)
    ap.add_argument("--seo", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--italy-mese-anno", default=None)
    args = ap.parse_args()

    italy_my = args.italy_mese_anno or A._today_italian_my()
    master = json.loads(Path(args.master).read_text())[args.fornitore]
    offerte_data = json.loads(Path(args.offerte).read_text())
    historical = json.loads(Path(args.historical).read_text())
    reviews = json.loads(Path(args.reviews).read_text())
    seo = json.loads(Path(args.seo).read_text())
    pun_psv = json.loads(PUN_PSV_DATA.read_text())

    axis_tipo = "fisso" if args.axis == "prezzo-fisso" else "variabile"
    opposite_tipo = "variabile" if axis_tipo == "fisso" else "fisso"

    # Filter offerte per commodity × axis tipo
    luce_offerte = filter_offerte_by_commodity_tipo(offerte_data, "luce", axis_tipo)
    gas_offerte = filter_offerte_by_commodity_tipo(offerte_data, "gas", axis_tipo)
    luce_opposite = filter_offerte_by_commodity_tipo(offerte_data, "luce", opposite_tipo)
    gas_opposite = filter_offerte_by_commodity_tipo(offerte_data, "gas", opposite_tipo)

    if not luce_offerte and not gas_offerte:
        print(f"ERROR: no offerte found for {args.fornitore}/{args.axis}", file=sys.stderr)
        sys.exit(1)

    # Pick best of axis for luce + gas (podio + chart fisso line)
    top_luce, _ = pick_top_single(luce_offerte, "luce")
    top_gas, _ = pick_top_single(gas_offerte, "gas")
    # Pick best opposite tipo (chart variable line)
    top_luce_opp, _ = pick_top_single(luce_opposite, "luce")
    top_gas_opp, _ = pick_top_single(gas_opposite, "gas")

    picker = TariffPicker(args.fornitore, args.axis)

    snap_dates = historical.get("snap_dates", [])

    # Build chart accordions: best of axis = "fisso" position, opposite = "variabile" position
    # On prezzo-fisso page: green line = top_luce (fisso), orange = top_luce_opp (variabile)
    # On prezzo-variabile page: green line = top_luce (variabile), orange = top_luce_opp (fisso)
    # We pass them as "best_fisso" + "best_var" semantically; the SVG labels them generically.
    if axis_tipo == "fisso":
        chart_best_fisso_luce, chart_best_var_luce = top_luce, top_luce_opp
        chart_best_fisso_gas, chart_best_var_gas = top_gas, top_gas_opp
    else:
        # On prezzo-variabile page, swap so the "fisso line" stays green (real fisso)
        chart_best_fisso_luce, chart_best_var_luce = top_luce_opp, top_luce
        chart_best_fisso_gas, chart_best_var_gas = top_gas_opp, top_gas

    chart_luce_html = build_chart_accordion(
        "luce", chart_best_fisso_luce, chart_best_var_luce,
        historical, pun_psv, snap_dates, args.axis, picker,
    ) if (luce_offerte or chart_best_fisso_luce) else ""

    chart_gas_html = build_chart_accordion(
        "gas", chart_best_fisso_gas, chart_best_var_gas,
        historical, pun_psv, snap_dates, args.axis, picker,
    ) if (gas_offerte or chart_best_fisso_gas) else ""

    # Build pieces
    intro_html = build_intro_tariff(master, top_luce, top_gas, args.axis, italy_my, picker)
    dashboard_html = build_dashboard_split(master, luce_offerte, gas_offerte, args.axis,
                                            italy_my, picker, chart_luce_html, chart_gas_html)
    # Reuse Skill A's fv / timeline / vsa / nv / carousel
    # Need a thin wrapper: skill A's builders consume its own picker. We can pass the
    # picker._a (which is the underlying WordingPicker bound to A's library).
    a_picker = picker._a
    # Monkey-patch AXIS_LABEL_MAP for tariff axes so VSA/FV builders that interpolate
    # {AXIS} get "luce e gas" instead of "prezzo fisso"/"prezzo variabile" (which is the
    # tariff context, not commodity — would produce awkward phrasing).
    _saved_axis_label = A.AXIS_LABEL_MAP.get(args.axis)
    A.AXIS_LABEL_MAP[args.axis] = "luce e gas"
    A.POD_LABEL_MAP[args.axis] = "POD/PDR"
    # All offerte combined for fv stats
    all_offerte = luce_offerte + gas_offerte
    fake_top = {"top_fisso": top_luce or top_gas, "top_var": top_luce_opp or top_gas_opp,
                "top_fisso_price": (top_luce or top_gas or {}).get("_stima_eur_mensile"),
                "top_var_price": (top_luce_opp or top_gas_opp or {}).get("_stima_eur_mensile")}

    fv_html = A.build_fv(master, all_offerte, fake_top, args.axis, a_picker)
    timeline_html = A.build_timeline(master, args.axis, a_picker)
    vsa_html = A.build_vsa(master, args.axis, a_picker)
    nv_html = A.build_nv(master, args.axis, a_picker)
    carousel_html = A.build_carousel(master, reviews, args.axis, a_picker)
    # Restore axis label map
    if _saved_axis_label is not None:
        A.AXIS_LABEL_MAP[args.axis] = _saved_axis_label

    # Master styles: Skill A's styles + Skill B's chart styles
    master_styles_a = (COMPONENTS_A / "00_master_styles.html").read_text(encoding="utf-8")
    chart_styles_b = (COMPONENTS_B / "00_chart_styles.html").read_text(encoding="utf-8")
    master_styles = master_styles_a + "\n" + chart_styles_b

    codice_intro = master_styles + "\n" + intro_html
    codice_testo = "\n".join([
        dashboard_html,
        "$IT_NRJ0_simulatore_bolletta_fullwidth$",
        fv_html,
        "$IT_NRJ_CTA_fullwidth_general_nrj0$",
        timeline_html,
        vsa_html,
        nv_html,
        carousel_html,
        "$IT_AI_disclaimer$",
    ])

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "codice_intro.html").write_text(codice_intro, encoding="utf-8")
    (out / "codice_testo.html").write_text(codice_testo, encoding="utf-8")

    metadata = {
        "fornitore": args.fornitore,
        "axis": args.axis,
        "url": f"https://www.papernest.it/luce-gas/fornitori-energia-elettrica/{args.fornitore}/offerte/{args.axis}/",
        "h1": seo["h1"].replace("{ITALY_MESE_ANNO}", italy_my),
        "title": seo["title"].replace("{ITALY_MESE_ANNO}", italy_my),
        "meta_description": seo["meta_description"],
        "primary_keyword": seo.get("primary_keyword", ""),
        "build_date": datetime.utcnow().strftime("%Y-%m-%d"),
        "data_arera_snapshot": offerte_data.get("snap_date", "—"),
        "italy_mese_anno": italy_my,
        "schema_jsonld_path": "PLACEHOLDER (run schema_inject.py)",
        "internal_links_used": [],
        "outbound_link_only": master["sito_web"],
        "faq": seo.get("faq_candidates", []),
        "stats": {
            "total_offerte_axis": len(luce_offerte) + len(gas_offerte),
            "luce_total": len(luce_offerte),
            "gas_total": len(gas_offerte),
            "top_luce": (top_luce or {}).get("nome"),
            "top_gas": (top_gas or {}).get("nome"),
            "axis_tipo": axis_tipo,
            "historical_snaps": len(snap_dates),
            "historical_date_range": historical.get("date_range"),
        },
    }
    (out / "metadata.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False))
    print(f"Assembled {args.fornitore}/{args.axis} → {out}")
    print(f"  - codice_intro.html ({len(codice_intro)} chars)")
    print(f"  - codice_testo.html ({len(codice_testo)} chars)")
    print(f"  - metadata.json")
    print(f"  - luce: {len(luce_offerte)} offerte (top: {(top_luce or {}).get('nome', '—')})")
    print(f"  - gas:  {len(gas_offerte)} offerte (top: {(top_gas or {}).get('nome', '—')})")


if __name__ == "__main__":
    main()
