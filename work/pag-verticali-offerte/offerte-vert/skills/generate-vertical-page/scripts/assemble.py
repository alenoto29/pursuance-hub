#!/usr/bin/env python3
"""Step 3 — assemble draft codice_intro + codice_testo from templates + data.

Strategy:
- Base templates: pages/01_intro.html (codice_intro) + pages/luce_testo.html (codice_testo).
- Template = luce-fisso build already validated in WP. Transform it for the
  target (commodity, tariffa) combo:

  1) Commodity rewrite: if commodity != luce, rewrite lexical pairs
     (luce↔gas, PUN↔PSV, kWh↔Smc, €/kWh↔€/Smc, consumo 270 kWh↔consumo 110 Smc).
     For dual (luce-gas): keep both, rewrite only neutral labels.
  2) Block 05 H2+paragraph: replace with copy-library variant selected
     via hash(commodity+tariffa).
  3) Block 08 H2+paragraph: same logic, OR remove entire block if commodity=gas.
  4) Block 03 tabella rows: replace with input.tabella (7 visibili + 5 accordion).
  5) Block 04 cluster cards: replace with input.cluster (6x3).
  6) Block 09 fornitori: replace with input.fornitori.
  7) Block 06/07 sentiment: update H2 per mapping, keep data.
  8) Remove Block 10 (FAQ accordion) — FAQ only in metadata from step 5.
  9) Link injection: regex-substitute target phrases with <a> using
     03_links.json picks (max 1 link per paragraph).
 10) Update mese/anno placeholders.

Output: .tmp/{c}_{t}/03_codice_intro.html + 03_codice_testo.html

Note: transformation is best-effort on a template already validated. Points
where hardcoded luce-fisso content is too intricate to transform safely are
marked with TODO inline — user must manually edit .tmp/03_*.html after this
step before proceeding to step 4 (wording_guard). The human gate between
step 4 and 5 catches residual issues.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
from datetime import date
from pathlib import Path

ITALIAN_MONTHS = [
    "gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno",
    "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre",
]

COMMODITY_REWRITES = {
    "gas": [
        (r"270 kWh", "80 Smc"),
        (r"2\.700 kWh", "960 Smc"),
        (r"2700 kWh", "960 Smc"),
        (r"3\.000 kWh", "1\.200 Smc"),
        (r"\bluce\b", "gas"),
        (r"\bLuce\b", "Gas"),
        (r"\bLUCE\b", "GAS"),
        (r"\bPUN\b", "PSV"),
        (r"\bkWh\b", "Smc"),
        (r"€/kWh", "€/Smc"),
        (r"energia elettrica", "gas"),
        (r"mercato all'ingrosso dell'energia elettrica", "mercato all'ingrosso del gas"),
        (r"mercato all'ingrosso dell'gas", "mercato all'ingrosso del gas"),
        (r"dell'gas\b", "del gas"),
        (r"\ball'ingrosso dell gas\b", "all'ingrosso del gas"),
        (r"\bla luce\b", "il gas"),
        (r"\bLa luce\b", "Il gas"),
        (r"\bdella luce\b", "del gas"),
        (r"\bnella luce\b", "nel gas"),
        (r"\bper la luce\b", "per il gas"),
        (r"\bper la gas\b", "per il gas"),
        (r"\bla gas\b", "il gas"),
        (r"\bLa gas\b", "Il gas"),
        (r"\bdella gas\b", "del gas"),
        (r"\bdel luce\b", "del gas"),
        (r"famiglia di 4 persone", "famiglia tipo"),
        (r"\bl'gas\b", "il gas"),
        (r"\bper l'gas\b", "per il gas"),
        (r"\bdell'gas\b", "del gas"),
        (r"famiglia composta da 4 persone", "famiglia tipo"),
        (r"\bdel gas naturale\b", "del gas naturale"),
        (r"consumo annuo luce", "consumo annuo gas"),
    ],
    "luce-gas": [
        (r"offerte luce a prezzo fisso", "offerte luce e gas a prezzo fisso"),
        (r"le migliori offerte luce", "le migliori offerte luce e gas"),
    ],
}

TARIFFA_REWRITES = {
    "variabile": [
        (r"prezzo fisso", "prezzo variabile"),
        (r"Prezzo fisso", "Prezzo variabile"),
        (r"PREZZO FISSO", "PREZZO VARIABILE"),
        (r"prezzi bloccati", "prezzi indicizzati"),
        (r"tariffe fisse", "tariffe variabili"),
        (r"prezzo bloccato", "prezzo indicizzato al PUN"),
        (r"fissa 12M", "variabile 12M"),
        (r"Fissa 12M", "Variabile 12M"),
    ],
}


def load_file(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def parse_decimal(s: str | None) -> float:
    if s is None or s == "":
        return 0.0
    return float(str(s).replace(",", "."))


def format_eur(value: float) -> str:
    return f"{value:.2f}".replace(".", ",")


def compute_stima_mensile(
    f1: str, index: str, consumo_annuo: float, ccv: str
) -> float:
    """((F1 + index) * consumo_annuo + CCV) / 12

    - f1 = spread fornitore (€/unità, 0 ammesso)
    - index = PUN o PSV (€/unità)
    - consumo_annuo = kWh o Smc all'anno
    - ccv = €/anno (può essere 0)
    """
    f1_v = parse_decimal(f1)
    index_v = parse_decimal(index)
    ccv_v = parse_decimal(ccv)
    return ((f1_v + index_v) * consumo_annuo + ccv_v) / 12


def apply_variable_pricing(data: dict) -> dict:
    """Compute stima_mensile/prezzo for variable-tariffa items.

    In-place mutation of data. No-op for tariffa=fisso.
    """
    commodity = data.get("commodity")
    tariffa = data.get("tariffa")
    if tariffa != "variabile":
        return data

    sc = data.get("seed_consumi", {})
    if commodity == "luce":
        consumo_annuo = sc.get("kwh_annui") or (sc.get("kwh_mensili", 225) * 12)
        index = data.get("pun_kwh", "0")
        f1_field, ccv_field = "f1_kwh", "ccv_anno"
    elif commodity == "gas":
        consumo_annuo = sc.get("smc_annui") or (sc.get("smc_mensili", 110) * 12)
        index = data.get("psv_smc", "0")
        f1_field, ccv_field = "f1_smc", "ccv_anno_gas"
    else:
        return data

    for p in data.get("podio", []):
        stima = compute_stima_mensile(p.get(f1_field, "0"), index, consumo_annuo, p.get(ccv_field, "0"))
        p["prezzo_mese"] = format_eur(stima)

    for row in data.get("tabella", {}).get("visibili", []):
        stima = compute_stima_mensile(row.get(f1_field, "0"), index, consumo_annuo, row.get(ccv_field, "0"))
        row["stima_mensile"] = f"€ {format_eur(stima)}"
    for row in data.get("tabella", {}).get("accordion", []):
        stima = compute_stima_mensile(row.get(f1_field, "0"), index, consumo_annuo, row.get(ccv_field, "0"))
        row["stima_mensile"] = f"€ {format_eur(stima)}"

    for cluster in data.get("cluster", []):
        for off in cluster.get("offerte", []):
            stima = compute_stima_mensile(off.get(f1_field, "0"), index, consumo_annuo, off.get(ccv_field, "0"))
            off["prezzo"] = f"€ {format_eur(stima)}/mese"

    return data


def today_italian() -> tuple[str, str]:
    t = date.today()
    return f"{ITALIAN_MONTHS[t.month - 1]} {t.year}", t.strftime("%d %B %Y")


def select_copy_variant(
    copy_library_path: Path, section_id: str, combo: str
) -> tuple[str, int] | None:
    """Pick variant for section_id (e.g. '05-luce-variabile') via deterministic hash.

    Returns (html_snippet, variant_index) or None if section missing.
    """
    text = copy_library_path.read_text(encoding="utf-8")
    section_re = re.compile(
        rf"^###\s+{re.escape(section_id)}\s*$(.*?)(?=^###\s|^---\s*$)",
        re.MULTILINE | re.DOTALL,
    )
    m = section_re.search(text)
    if not m:
        return None
    section = m.group(1)
    variants = re.findall(
        r"\*\*Variante \d+\*\*:\s*```\s*(.*?)```",
        section, flags=re.DOTALL,
    )
    if not variants:
        return None
    seed = hashlib.sha256(combo.encode()).hexdigest()
    idx = int(seed[:8], 16) % len(variants)
    return variants[idx].strip(), idx


def apply_commodity_rewrites(text: str, commodity: str) -> str:
    for pat, repl in COMMODITY_REWRITES.get(commodity, []):
        text = re.sub(pat, repl, text)
    return text


def apply_tariffa_rewrites(text: str, tariffa: str) -> str:
    for pat, repl in TARIFFA_REWRITES.get(tariffa, []):
        text = re.sub(pat, repl, text)
    return text


def locate_block(html_text: str, block_num: int) -> tuple[int, int] | None:
    """Return (start, end) char offsets of `<!-- Block NN ... -->` comment
    and the following content up to (but not including) next Block marker
    or `</div>` that closes .pvo-testo."""
    start_re = re.compile(
        rf"<!--[\s═=]*\s*Block\s+{block_num:02d}\s+—[^-]*?-->",
        re.DOTALL,
    )
    m_start = start_re.search(html_text)
    if not m_start:
        return None
    tail = html_text[m_start.end():]
    next_block = re.search(r"<!--[\s═=]*\s*Block\s+\d+\s+—", tail, flags=re.DOTALL)
    if next_block:
        return m_start.start(), m_start.end() + next_block.start()
    final_cta = re.search(r"<!--[\s═=]*\s*Final\s+CTA", tail, flags=re.DOTALL)
    if final_cta:
        return m_start.start(), m_start.end() + final_cta.start()
    end_marker = re.search(r"</div>\s*<script>", tail)
    if end_marker:
        return m_start.start(), m_start.end() + end_marker.start()
    return m_start.start(), len(html_text)


PROVIDER_PLACEHOLDERS = {
    "Eni Plenitude": {"bg": "#f5a800", "fg": "#1b194d", "text": "Eni"},
    "Enel Energia": {"bg": "#007ac2", "fg": "#ffffff", "text": "Enel"},
    "Enel": {"bg": "#007ac2", "fg": "#ffffff", "text": "Enel"},
    "Iren Mercato": {"bg": "#0057a8", "fg": "#ffffff", "text": "Iren"},
    "ENGIE": {"bg": "#00b5e2", "fg": "#ffffff", "text": "ENG"},
    "ENGIE Italia": {"bg": "#00b5e2", "fg": "#ffffff", "text": "ENG"},
    "A2A Energia": {"bg": "#0f3557", "fg": "#ffffff", "text": "A2A"},
    "Octopus Energy": {"bg": "#ec4ba2", "fg": "#ffffff", "text": "Oct."},
    "Edison": {"bg": "#e30613", "fg": "#ffffff", "text": "EDS"},
    "Edison Energia": {"bg": "#e30613", "fg": "#ffffff", "text": "EDS"},
    "Illumia": {"bg": "#ff6600", "fg": "#ffffff", "text": "ILL"},
    "Sorgenia": {"bg": "#8dc63f", "fg": "#ffffff", "text": "SRG"},
    "NeN": {"bg": "#4db88c", "fg": "#ffffff", "text": "NeN"},
    "Wekiwi": {"bg": "#4db88c", "fg": "#ffffff", "text": "WKW"},
}


def provider_placeholder_html(
    name: str,
    override_bg: str = "",
    override_fg: str = "",
    override_text: str = "",
) -> str:
    """Colored rectangle placeholder replacing provider logo. Lookup by name."""
    info = PROVIDER_PLACEHOLDERS.get(name, {})
    bg = override_bg or info.get("bg", "#5a52ff")
    fg = override_fg or info.get("fg", "#ffffff")
    text = override_text or info.get("text", (name[:3] or "—").upper())
    style_color = f";color:{fg}" if fg else ""
    return (
        f'<span class="pvo-provider-logo-placeholder" '
        f'style="background:{bg}{style_color}">{html.escape(text)}</span>'
    )


COMPARE_DATA = {
    "luce": {
        "fisso": {
            "banner": "Come funziona il prezzo fisso",
            "rows": [
                ("Aggiornamento prezzo", "Bloccato per tutta la durata del contratto (12 o 24 mesi) al valore €/kWh scelto alla firma"),
                ("Variazione mensile", "Nessuna. La spesa per la materia energia resta identica ogni mese"),
                ("Esposizione al PUN", "Zero. Il rischio sul mercato all'ingrosso è a carico del fornitore"),
                ("A chi conviene", "A chi vuole stabilità, consumi alti (oltre 3.000 kWh/anno) o teme rincari"),
                ("Flessibilità di uscita", "Libera senza penali durante la vita del contratto (regole ARERA)"),
                ("Tipico €/kWh materia energia", "0,12 – 0,14 €/kWh su offerte consolidate 2026"),
            ],
        },
        "variabile": {
            "banner": "Come funziona il prezzo variabile",
            "rows": [
                ("Aggiornamento prezzo", "Cambia ogni mese in base al PUN del mese precedente"),
                ("Variazione mensile", "Può oscillare del 10-30% mese su mese seguendo l'indice PUN"),
                ("Esposizione al PUN", "Totale. Il fornitore applica solo uno spread fisso sopra al PUN"),
                ("A chi conviene", "A chi monitora il mercato, ha consumi moderati, accetta rischio al rialzo"),
                ("Flessibilità di uscita", "Libera senza penali in qualsiasi momento"),
                ("Tipico €/kWh materia energia", "PUN ~0,23 €/kWh + spread 0,00–0,05 €/kWh fornitore"),
            ],
        },
    },
    "gas": {
        "fisso": {
            "banner": "Come funziona il prezzo fisso gas",
            "rows": [
                ("Aggiornamento prezzo", "Bloccato per tutta la durata del contratto (12 o 24 mesi) al valore €/Smc scelto alla firma"),
                ("Variazione mensile", "Nessuna. La spesa per la materia gas resta identica ogni mese"),
                ("Esposizione al PSV", "Zero. Il rischio sul mercato all'ingrosso è a carico del fornitore"),
                ("A chi conviene", "A chi vuole prevedibilità, ha consumi invernali elevati o teme rincari stagionali"),
                ("Flessibilità di uscita", "Libera senza penali durante la vita del contratto (regole ARERA)"),
                ("Tipico €/Smc materia gas", "0,38 – 0,55 €/Smc su offerte consolidate aprile 2026"),
            ],
        },
        "variabile": {
            "banner": "Come funziona il prezzo variabile gas",
            "rows": [
                ("Aggiornamento prezzo", "Cambia ogni mese in base al PSV (Punto di Scambio Virtuale) del mese precedente"),
                ("Variazione mensile", "Può oscillare del 15-40% mese su mese seguendo l'indice PSV"),
                ("Esposizione al PSV", "Totale. Il fornitore applica solo uno spread fisso sopra al PSV"),
                ("A chi conviene", "A chi ha consumi estivi bassi, accetta l'oscillazione e monitora il mercato gas"),
                ("Flessibilità di uscita", "Libera senza penali in qualsiasi momento"),
                ("Tipico €/Smc materia gas", "PSV variabile + spread 0,00–0,10 €/Smc fornitore"),
            ],
        },
    },
}


def build_comparativa_fisso_variabile(commodity: str) -> str:
    """Two-column tabella comparativa fisso vs variabile — matches gold
    standard papernest pagina live."""
    if commodity not in COMPARE_DATA:
        return ""
    fisso = COMPARE_DATA[commodity]["fisso"]
    variabile = COMPARE_DATA[commodity]["variabile"]

    def _col(side: dict) -> str:
        rows_html = "\n".join(
            f'      <div class="pvo-compare-row">\n'
            f'        <div class="pvo-compare-label">{html.escape(label)}</div>\n'
            f'        <div class="pvo-compare-val">{html.escape(val)}</div>\n'
            f'      </div>'
            for (label, val) in side["rows"]
        )
        return (
            f'  <div class="pvo-compare-col">\n'
            f'    <div class="pvo-compare-banner">{html.escape(side["banner"])}</div>\n'
            f'    <div class="pvo-compare-body">\n{rows_html}\n    </div>\n'
            f'  </div>'
        )

    return (
        '<style>\n'
        '.pvo-compare-wrap{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:16px 0 28px}\n'
        '@media(max-width:800px){.pvo-compare-wrap{grid-template-columns:1fr}}\n'
        '.pvo-compare-col{background:var(--pvo-white);border:1px solid var(--pvo-stone-200);border-radius:12px;overflow:hidden;box-shadow:var(--pvo-shadow-card)}\n'
        '.pvo-compare-banner{background:var(--pvo-primary);color:var(--pvo-white);padding:14px 16px;text-align:center;font-size:15px;font-weight:700;letter-spacing:.2px}\n'
        '.pvo-compare-body{padding:4px 0}\n'
        '.pvo-compare-row{display:grid;grid-template-columns:1fr 1.3fr;gap:12px;padding:12px 16px;border-bottom:1px solid var(--pvo-stone-200);align-items:start}\n'
        '.pvo-compare-row:last-child{border-bottom:none}\n'
        '.pvo-compare-row:nth-child(even){background:var(--pvo-primary-100)}\n'
        '.pvo-compare-label{font-size:12px;color:var(--pvo-muted);font-weight:700;line-height:1.35;text-transform:uppercase;letter-spacing:.05em}\n'
        '.pvo-compare-val{font-size:13px;color:var(--pvo-text);line-height:1.5}\n'
        '@media(max-width:400px){.pvo-compare-row{grid-template-columns:1fr;gap:4px}}\n'
        '</style>\n'
        '<div class="pvo-compare-wrap">\n'
        f'{_col(fisso)}\n'
        f'{_col(variabile)}\n'
        '</div>'
    )


def inject_comparativa_in_block_05(html_text: str, commodity: str) -> str:
    """Inject comparativa markup dentro Block 05 prima di `.pvo-chart-wrap`."""
    markup = build_comparativa_fisso_variabile(commodity)
    if not markup:
        return html_text
    chart_start = re.search(r'<div class="pvo-chart-wrap"', html_text)
    if not chart_start:
        return html_text
    return (
        html_text[:chart_start.start()]
        + markup
        + "\n\n  "
        + html_text[chart_start.start():]
    )


def build_block_05_gas_chart_svg() -> str:
    """Chart SVG for gas €/Smc — same structure of luce chart but gas Y-axis labels.
    Range €0,30 — €0,60 /Smc, typical materia gas 2024–2026.
    """
    return (
        '<div class="pvo-chart-wrap" id="pvo-chart-01" data-sc="">\n'
        '    <h3 class="pvo-chart-h3">Prezzo fisso vs variabile gas: come si sono mossi i prezzi €/Smc</h3>\n'
        '    <p class="pvo-chart-sub">Media mensile delle offerte gas a prezzo fisso e variabile sul mercato libero. Scegli uno scenario per osservare come potrebbero muoversi i prezzi nei mesi successivi.</p>\n'
        '    <p class="pvo-chart-scenarios-lbl">Cosa ti aspetti per i prossimi mesi?</p>\n'
        '    <div class="pvo-chart-btns">\n'
        '      <button type="button" class="pvo-chart-btn" data-sc="calm" aria-pressed="false">\n'
        '        <span class="pvo-chart-btn-icon">🌤️</span>\n'
        '        <span class="pvo-chart-btn-title">Inverno mite</span>\n'
        '        <span class="pvo-chart-btn-desc">Domanda bassa, PSV in discesa graduale</span>\n'
        '      </button>\n'
        '      <button type="button" class="pvo-chart-btn" data-sc="escalation" aria-pressed="false">\n'
        '        <span class="pvo-chart-btn-icon">🔥</span>\n'
        '        <span class="pvo-chart-btn-title">Tensione sul gas</span>\n'
        '        <span class="pvo-chart-btn-desc">Shock geopolitico o inverno rigido</span>\n'
        '      </button>\n'
        '      <button type="button" class="pvo-chart-btn" data-sc="volatile" aria-pressed="false">\n'
        '        <span class="pvo-chart-btn-icon">〰️</span>\n'
        '        <span class="pvo-chart-btn-title">Stagionalità alta</span>\n'
        '        <span class="pvo-chart-btn-desc">Oscillazioni bimestrali marcate</span>\n'
        '      </button>\n'
        '    </div>\n'
        '    <div class="pvo-chart-card">\n'
        '      <div class="pvo-chart-legend">\n'
        '        <div class="pvo-chart-legend-item"><span class="pvo-chart-legend-swatch" style="background:#5a52ff"></span>Gas fisso (media offerte)</div>\n'
        '        <div class="pvo-chart-legend-item"><span class="pvo-chart-legend-swatch" style="background:#02c5ae"></span>Gas variabile (PSV + spread)</div>\n'
        '      </div>\n'
        '      <svg class="pvo-chart-svg" viewBox="0 0 560 260" aria-hidden="true">\n'
        '        <line x1="48" y1="175.8" x2="548" y2="175.8" stroke="rgba(231,229,228,.9)" stroke-width="1"/>\n'
        '        <line x1="48" y1="144.5" x2="548" y2="144.5" stroke="rgba(231,229,228,.9)" stroke-width="1"/>\n'
        '        <line x1="48" y1="113.1" x2="548" y2="113.1" stroke="rgba(231,229,228,.9)" stroke-width="1"/>\n'
        '        <line x1="48" y1="81.8"  x2="548" y2="81.8"  stroke="rgba(231,229,228,.9)" stroke-width="1"/>\n'
        '        <line x1="48" y1="50.4"  x2="548" y2="50.4"  stroke="rgba(231,229,228,.9)" stroke-width="1"/>\n'
        '        <line x1="48" y1="19.0"  x2="548" y2="19.0"  stroke="rgba(231,229,228,.9)" stroke-width="1"/>\n'
        '        <text text-anchor="end" dominant-baseline="middle" x="43" y="175.8" fill="#9196a8" font-size="10" font-family="inherit">&euro;0,30</text>\n'
        '        <text text-anchor="end" dominant-baseline="middle" x="43" y="144.5" fill="#9196a8" font-size="10" font-family="inherit">&euro;0,36</text>\n'
        '        <text text-anchor="end" dominant-baseline="middle" x="43" y="113.1" fill="#9196a8" font-size="10" font-family="inherit">&euro;0,42</text>\n'
        '        <text text-anchor="end" dominant-baseline="middle" x="43" y="81.8"  fill="#9196a8" font-size="10" font-family="inherit">&euro;0,48</text>\n'
        '        <text text-anchor="end" dominant-baseline="middle" x="43" y="50.4"  fill="#9196a8" font-size="10" font-family="inherit">&euro;0,54</text>\n'
        '        <text text-anchor="end" dominant-baseline="middle" x="43" y="19.0"  fill="#9196a8" font-size="10" font-family="inherit">&euro;0,60</text>\n'
        '        <text text-anchor="middle" dominant-baseline="hanging" x="48"    y="222" fill="#9196a8" font-size="9" font-family="inherit">Gen 24</text>\n'
        '        <text text-anchor="middle" dominant-baseline="hanging" x="133.7" y="222" fill="#9196a8" font-size="9" font-family="inherit">Lug 24</text>\n'
        '        <text text-anchor="middle" dominant-baseline="hanging" x="219.4" y="222" fill="#9196a8" font-size="9" font-family="inherit">Gen 25</text>\n'
        '        <text text-anchor="middle" dominant-baseline="hanging" x="305.1" y="222" fill="#9196a8" font-size="9" font-family="inherit">Lug 25</text>\n'
        '        <text text-anchor="middle" dominant-baseline="hanging" x="390.9" y="222" fill="#9196a8" font-size="9" font-family="inherit">Gen 26</text>\n'
        '        <text text-anchor="middle" dominant-baseline="hanging" x="476.6" y="222" fill="#9196a8" font-size="9" font-family="inherit">Lug 26</text>\n'
        '        <text text-anchor="middle" dominant-baseline="hanging" x="548"   y="222" fill="#9196a8" font-size="9" font-family="inherit">Dic 26</text>\n'
        '        <line x1="433.7" y1="2" x2="433.7" y2="218" stroke="rgba(90,82,255,.28)" stroke-width="1.5" stroke-dasharray="4,4"/>\n'
        '        <text text-anchor="end"   dominant-baseline="hanging" x="430.7" y="2" fill="rgba(90,82,255,.6)" font-size="8" font-weight="bold" font-family="inherit">STORICO</text>\n'
        '        <text text-anchor="start" dominant-baseline="hanging" x="436.7" y="2" fill="rgba(90,82,255,.6)" font-size="8" font-weight="bold" font-family="inherit">PREVISIONE</text>\n'
        '        <polyline points="48.0,74.0 62.3,78.7 76.6,85.0 90.9,89.7 105.1,92.8 119.4,95.9 133.7,100.6 148.0,103.8 162.3,105.3 176.6,106.9 190.9,105.3 205.1,103.8 219.4,100.6 233.7,102.2 248.0,103.8 262.3,105.3 276.6,106.9 290.9,105.3 305.1,103.8 319.4,100.6 333.7,97.5 348.0,94.4 362.3,92.8 376.6,89.7 390.9,88.1 405.1,86.5 419.4,85.0 433.7,81.9" fill="none" stroke="#5a52ff" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>\n'
        '        <polyline points="48.0,133.5 62.3,168.0 76.6,163.3 90.9,158.6 105.2,147.6 119.4,136.6 133.7,125.6 148.0,119.4 162.3,131.9 176.6,119.4 190.9,113.1 205.1,97.4 219.4,84.9 233.7,102.1 248.0,133.5 262.3,120.9 276.6,131.9 290.9,141.3 305.1,136.6 319.4,131.9 333.7,144.5 348.0,128.8 362.3,116.3 376.6,105.3 390.9,78.6 405.2,74.0 419.4,113.1 433.7,128.8" fill="none" stroke="#02c5ae" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>\n'
        '        <circle cx="433.7" cy="81.9"  r="5" fill="#5a52ff" stroke="#fff" stroke-width="2"/>\n'
        '        <circle cx="433.7" cy="128.8" r="5" fill="#02c5ae" stroke="#fff" stroke-width="2"/>\n'
        '        <g class="pvo-chart-fc-calm">\n'
        '          <polyline points="433.7,81.9 448.0,83.5 462.3,86.6 476.6,89.7 490.9,92.9 505.1,96.0 519.4,97.5 533.7,100.7 548.0,103.8" fill="none" stroke="rgba(90,82,255,.55)" stroke-width="2.5" stroke-dasharray="7,5" stroke-linejoin="round" stroke-linecap="round"/>\n'
        '          <polyline points="433.7,128.8 448.0,131.9 462.3,135.0 476.6,138.1 490.9,141.3 505.1,144.5 519.4,147.6 533.7,149.2 548.0,152.3" fill="none" stroke="rgba(2,197,174,.55)" stroke-width="2.5" stroke-dasharray="7,5" stroke-linejoin="round" stroke-linecap="round"/>\n'
        '        </g>\n'
        '        <g class="pvo-chart-fc-escalation">\n'
        '          <polyline points="433.7,81.9 448.0,77.2 462.3,70.9 476.6,66.3 490.9,60.0 505.1,56.9 519.4,53.8 533.7,52.2 548.0,50.7" fill="none" stroke="rgba(255,75,75,.75)" stroke-width="2.5" stroke-dasharray="7,5" stroke-linejoin="round" stroke-linecap="round"/>\n'
        '          <polyline points="433.7,128.8 448.0,114.6 462.3,100.5 476.6,84.8 490.9,69.4 505.1,53.7 519.4,39.6 533.7,28.6 548.0,19.3" fill="none" stroke="rgba(255,140,60,.75)" stroke-width="2.5" stroke-dasharray="7,5" stroke-linejoin="round" stroke-linecap="round"/>\n'
        '        </g>\n'
        '        <g class="pvo-chart-fc-volatile">\n'
        '          <polyline points="433.7,81.9 448.0,74.0 462.3,89.7 476.6,69.3 490.9,91.3 505.1,75.6 519.4,94.4 533.7,78.7 548.0,88.1" fill="none" stroke="rgba(90,82,255,.55)" stroke-width="2.5" stroke-dasharray="7,5" stroke-linejoin="round" stroke-linecap="round"/>\n'
        '          <polyline points="433.7,128.8 448.0,113.1 462.3,144.5 476.6,105.3 490.9,147.6 505.1,100.5 519.4,152.3 533.7,109.9 548.0,144.5" fill="none" stroke="rgba(2,197,174,.55)" stroke-width="2.5" stroke-dasharray="7,5" stroke-linejoin="round" stroke-linecap="round"/>\n'
        '        </g>\n'
        '      </svg>\n'
        '    </div>\n'
        '    <p class="pvo-chart-note">* Dati storici e scenari a scopo illustrativo. Le proiezioni sono ipotetiche e non costituiscono consulenza finanziaria.</p>\n'
        '  </div>'
    )


def build_block_05_gas(tariffa: str) -> str:
    """Block 05 per gas (fisso/variabile). Niente H3 esuberanti: solo H2 + intro
    + 2 tabelle compare + chart + H3 'Come si calcola il prezzo fisso in bolletta' + paragrafo.
    Wording completamente diverso da luce-fisso e luce-variabile.
    """
    h2_main = f"Prezzo fisso o variabile: quale conviene oggi per il gas?"
    if tariffa == "fisso":
        intro_main = (
            "Scegliere tra <strong>prezzo fisso</strong> e <strong>prezzo variabile</strong> "
            "per il gas naturale dipende in primis dalla tua tolleranza al rischio sulla "
            "materia prima. Col <strong>fisso</strong> paghi ogni Smc alla cifra firmata "
            "in contratto, indipendentemente da come si muove il <strong>PSV</strong> (il "
            "prezzo all&#x27;ingrosso del gas sul Punto di Scambio Virtuale). Col "
            "<strong>variabile</strong> segui il PSV mese dopo mese e aggiungi solo lo "
            "spread del fornitore: guadagni nei trimestri calmi, paghi di più quando "
            "la domanda invernale tira o ci sono shock geopolitici. La tabella sotto "
            "mette a confronto le due formule sui parametri che contano davvero."
        )
        h3_calcolo = "Come si calcola il prezzo fisso in bolletta"
        p_calcolo = (
            "La <strong>bolletta gas</strong> a prezzo fisso si compone di tre blocchi. Il "
            "primo è la <strong>spesa per la materia gas</strong>: il valore €/Smc che "
            "hai firmato resta identico per tutta la durata del contratto, moltiplicato "
            "per gli Smc consumati letti al contatore. Il secondo blocco è la "
            "<strong>spesa per trasporto, distribuzione e misura</strong>, regolata da "
            "ARERA e aggiornata trimestralmente: comprende i costi di Snam Rete Gas per "
            "la rete nazionale e del distributore locale (2iReteGas, Italgas, Unareti). "
            "Il terzo sono gli <strong>oneri di sistema</strong> e le imposte "
            "(accisa, IVA 10% o 22%, addizionale regionale): anche questi fissati per "
            "legge, uguali per tutti i fornitori. Quando confronti due offerte gas a "
            "prezzo fisso l&#x27;unica voce che cambia è la prima — la materia gas — ed è "
            "per questo che la stima mensile nelle nostre tabelle si calcola lì sopra, "
            "partendo dai tuoi Smc annui reali."
        )
    else:
        intro_main = (
            "Tra <strong>prezzo fisso</strong> e <strong>prezzo variabile</strong> sul "
            "gas, la differenza concreta si vede in inverno. Il <strong>variabile</strong> "
            "indicizzato al <strong>PSV</strong> segue il mercato: quando la domanda "
            "industriale cala paghi meno, quando arriva l&#x27;ondata di freddo paghi di più. "
            "Il <strong>fisso</strong>, invece, blocca il valore €/Smc alla firma e te lo "
            "garantisce per 12 o 24 mesi, a prescindere dai picchi. La tabella qui sotto "
            "mette a confronto le due formule sui punti che pesano in bolletta."
        )
        h3_calcolo = "Come si calcola il prezzo variabile in bolletta"
        p_calcolo = (
            "Il <strong>prezzo variabile</strong> nella bolletta gas segue una formula "
            "trasparente: PSV del mese di riferimento pubblicato dal GME (€/MWh "
            "convertito in €/Smc tramite il PCS del metano), più uno <strong>spread "
            "fisso fornitore</strong> che tipicamente va da 0 a 10 centesimi/Smc. Il "
            "risultato lo moltiplichi per gli Smc letti al contatore. Alla voce materia "
            "gas si aggiungono poi <strong>trasporto e distribuzione</strong> (Snam "
            "più distributore locale, tariffe ARERA) e <strong>oneri e imposte</strong> "
            "(accisa, IVA, addizionali): tutte voci uguali per tutti i fornitori. "
            "Quando confronti due offerte variabili l&#x27;unica variabile reale è lo spread."
        )

    return (
        f'<h2 class="pvo-h2">{html.escape(h2_main)}</h2>\n'
        f'  <p class="pvo-intro-p">{intro_main}</p>\n\n'
        f'  {build_block_05_gas_chart_svg()}\n\n'
        f'  <h3 class="pvo-h3">{html.escape(h3_calcolo)}</h3>\n'
        f'  <p class="pvo-intro-p">{p_calcolo}</p>'
    )


def replace_block_05_for_gas(html_text: str, tariffa: str) -> str:
    """Replace entire Block 05 content with gas-specific markup (post-preserve).
    Must run BEFORE inject_comparativa_in_block_05 so compare tables are inserted
    into the new gas block.
    """
    span = locate_block(html_text, 5)
    if span is None:
        return html_text
    marker_end = _marker_end_offset(html_text, 5, span[0])
    if marker_end is None:
        return html_text
    new_block_content = build_block_05_gas(tariffa)
    return (
        html_text[:span[0]]
        + html_text[span[0]:marker_end]
        + "\n  "
        + new_block_content
        + "\n\n  "
        + html_text[span[1]:]
    )


def override_block_03_h2(html_text: str, commodity: str, tariffa: str) -> str:
    """Override Block 03 H2 with marketing-friendly variant per commodity/tariffa."""
    overrides = {
        ("gas", "fisso"): "Le migliori offerte fisse per il gas",
        ("gas", "variabile"): "Le migliori offerte variabili per il gas",
        ("luce-gas", "fisso"): "Le migliori offerte dual luce e gas a prezzo fisso",
    }
    new_h2 = overrides.get((commodity, tariffa))
    if not new_h2:
        return html_text
    span = locate_block(html_text, 3)
    if span is None:
        return html_text
    block = html_text[span[0]:span[1]]
    block = re.sub(
        r'<h2 class="pvo-h2">.*?</h2>',
        f'<h2 class="pvo-h2">{html.escape(new_h2)}</h2>',
        block, count=1, flags=re.DOTALL,
    )
    return html_text[:span[0]] + block + html_text[span[1]:]


def override_tabella_footnote(html_text: str, commodity: str) -> str:
    """Rewrite tabella footnote per gas — chiarire che 80 Smc/mese è profilo
    moderato, non coincide con famiglia tipo ARERA (1.400 Smc/anno)."""
    if commodity != "gas":
        return html_text
    new_footnote = (
        "Per le stime abbiamo usato come riferimento un profilo di consumo "
        "moderato pari a 80 Smc/mese (960 Smc/anno): copre cottura e acqua "
        "calda di una casa con caldaia a metano. Il cliente tipo domestico "
        "definito da ARERA consuma circa 1.400 Smc/anno — se sei in quella "
        "fascia, la tua stima sarà più alta del ~45%."
    )
    return re.sub(
        r'<span class="pvo-tabella-footnote"><em>[^<]+</em></span>',
        f'<span class="pvo-tabella-footnote"><em>{new_footnote}</em></span>',
        html_text, count=1,
    )


def inject_simulatore_shortcode(html_text: str) -> str:
    """Insert $IT_NRJ0_simulatore_bolletta_fullwidth$ shortcode inside .pvo-testo
    before Block 09 marker. Per SPEC: dopo chiusura orari (gas skip Block 08, ma
    simulatore va comunque prima del carousel fornitori)."""
    if "$IT_NRJ0_simulatore_bolletta_fullwidth$" in html_text:
        return html_text
    marker_re = re.compile(
        r"(<!--[\s═=]*\s*Block\s+09\s+—[^-]*?-->)", re.DOTALL
    )
    m = marker_re.search(html_text)
    if not m:
        return html_text
    shortcode = (
        '\n  $IT_NRJ0_simulatore_bolletta_fullwidth$\n\n  '
    )
    return html_text[:m.start()] + shortcode + html_text[m.start():]


def override_block_03_intro(html_text: str, commodity: str, tariffa: str) -> str:
    """Override Block 03 intro paragraph with commodity-specific copy, differentiating
    from luce-fisso and luce-variabile wording."""
    intro_map = {
        ("gas", "fisso"): (
            "Abbiamo messo a confronto 12 <strong>tariffe gas a prezzo fisso</strong> "
            "sul mercato libero e le abbiamo ordinate per <strong>stima mensile</strong> "
            "calcolata su un <strong>profilo moderato di 80 Smc/mese</strong> (960 Smc/anno, "
            "casa con caldaia a metano per cottura e acqua calda, sotto la media ARERA di "
            "1.400 Smc/anno del cliente tipo). Il dato €/Smc materia gas è verificato con gli "
            "ultimi aggiornamenti ARERA e confrontato con il PSV — il valore medio del gas "
            "scambiato sul mercato all&#x27;ingrosso, che il GME pubblica ogni fine mese — "
            "così puoi giudicare se il prezzo bloccato del fornitore è davvero un buon affare."
        ),
        ("gas", "variabile"): (
            "Dodici <strong>offerte gas variabili</strong> del mercato libero italiano, "
            "allineate per <strong>stima mensile</strong> su un <strong>profilo moderato "
            "di 80 Smc/mese</strong> (960 Smc/anno, sotto la media ARERA di 1.400 Smc/anno). "
            "Lo spread €/Smc che ogni fornitore applica sopra al PSV è il parametro decisivo: "
            "più è basso, più il tuo prezzo segue il mercato all&#x27;ingrosso senza margini "
            "nascosti. Tutti i valori sono aggiornati con gli ultimi dati ARERA e GME."
        ),
    }
    intro_text = intro_map.get((commodity, tariffa))
    if not intro_text:
        return html_text
    span = locate_block(html_text, 3)
    if span is None:
        return html_text
    block = html_text[span[0]:span[1]]
    block = re.sub(
        r'<p class="pvo-intro-p">.*?</p>',
        f'<p class="pvo-intro-p">{intro_text}</p>',
        block, count=1, flags=re.DOTALL,
    )
    return html_text[:span[0]] + block + html_text[span[1]:]


FORN_ACC_CSS = (
    '<style>'
    '.pvo-off-list{margin:16px 0 32px}'
    '.pvo-off-item{border:1px solid var(--pvo-stone-200);border-radius:12px;margin-bottom:10px;overflow:hidden;box-shadow:var(--pvo-shadow-card)}'
    '.pvo-off-sum{display:flex;align-items:center;justify-content:space-between;padding:16px 20px;cursor:pointer;list-style:none;background:var(--pvo-white);font-family:inherit}'
    '.pvo-off-sum::-webkit-details-marker{display:none}'
    '.pvo-off-sum-title{font-size:15px;font-weight:700;color:var(--pvo-navy)}'
    '.pvo-off-sum-meta{display:flex;align-items:center;gap:10px}'
    '.pvo-off-partner{font-size:10px;font-weight:800;padding:3px 9px;border-radius:9999px;background:#5a52ff;color:#fff;text-transform:uppercase;letter-spacing:.4px;white-space:nowrap}'
    '.pvo-off-nonpartner{font-size:10px;font-weight:700;padding:3px 9px;border-radius:9999px;background:#f6f5ff;color:#5a52ff;border:1px solid #ceccff;white-space:nowrap}'
    '.pvo-off-arrow{font-size:16px;color:var(--pvo-primary);transition:transform .2s;display:inline-block}'
    '.pvo-off-item[open] .pvo-off-arrow{transform:rotate(180deg)}'
    '.pvo-off-item[open] .pvo-off-sum{background:var(--pvo-primary-50)}'
    '.pvo-off-body{padding:16px 20px;background:var(--pvo-white);border-top:1px solid var(--pvo-stone-200)}'
    '.pvo-off-card-d{display:grid;grid-template-columns:160px 1fr 130px;gap:16px;align-items:start}'
    '.pvo-off-card-m{display:none}'
    '.pvo-off-col-logo{display:flex;flex-direction:column;align-items:center;gap:10px}'
    '.pvo-off-logo{width:120px;height:56px;display:flex;align-items:center;justify-content:center}'
    '.pvo-off-logo img{max-width:110px;max-height:48px;width:auto;height:auto;object-fit:contain}'
    '.pvo-off-label{font-size:12px;font-weight:700;color:var(--pvo-navy);text-align:center;line-height:1.3}'
    '.pvo-off-col-prices p{margin:0 0 5px;font-size:13px;color:var(--pvo-text);line-height:1.5}'
    '.pvo-off-col-prices p:last-child{margin-bottom:0}'
    '.pvo-off-adv{margin-top:10px;font-size:12px;color:var(--pvo-muted);line-height:1.5;background:var(--pvo-primary-50);border-radius:8px;padding:10px 12px}'
    '.pvo-off-col-stima{text-align:center;background:var(--pvo-primary-50);border-radius:10px;padding:14px 10px}'
    '.pvo-off-stima-lbl{font-size:11px;color:var(--pvo-muted);font-weight:700;text-transform:uppercase;letter-spacing:.05em;margin-bottom:4px}'
    '.pvo-off-stima-val{font-size:22px;font-weight:800;color:var(--pvo-primary);line-height:1}'
    '.pvo-off-stima-sub{font-size:11px;color:var(--pvo-muted);margin-top:4px}'
    '.pvo-off-cta-row{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px;padding-top:14px;border-top:1px solid var(--pvo-stone-200)}'
    '.pvo-off-cta{display:inline-flex;align-items:center;justify-content:center;padding:10px 20px;border-radius:9999px;font-weight:700;font-size:13px;text-decoration:none;transition:background .15s,color .15s}'
    '.pvo-off-cta--primary{background:var(--pvo-primary);color:#fff}'
    '.pvo-off-cta--primary:hover{background:#4840e0}'
    '.pvo-off-cta--secondary{background:transparent;color:var(--pvo-primary);border:1.5px solid var(--pvo-primary)}'
    '.pvo-off-cta--secondary:hover{background:var(--pvo-primary-50)}'
    '@media(max-width:680px){'
    '.pvo-off-card-d{display:none}'
    '.pvo-off-card-m{display:block}'
    '.pvo-off-mtop{display:flex;align-items:flex-start;justify-content:space-between;gap:12px;margin-bottom:12px}'
    '.pvo-off-mtop-l{display:flex;flex-direction:column;align-items:center;gap:6px;flex-shrink:0}'
    '.pvo-off-mtop-r{text-align:center;flex-shrink:0}'
    '.pvo-off-prices p{margin:0 0 5px;font-size:13px;color:var(--pvo-text);line-height:1.5}'
    '.pvo-off-cta-row{flex-direction:column}'
    '.pvo-off-cta{text-align:center}'
    '}'
    '</style>'
)


def build_fornitori_accordion_markup(data: dict, tariffa: str) -> str:
    """Accordion fornitori <details>/<summary> stile luce_variabile.

    Outside summary: fornitore name + pill Partner/Non partner + freccia.
    Inside body: desktop card (logo/nome_offerta | prezzo €/Smc + quota + vantaggi | stima)
      + mobile card + CTA row (Vedi offerta / Tutte le offerte).
    Default: tutti chiusi (nessun `open` attribute).
    """
    commodity = data["commodity"]
    commodity_label = {"luce": "luce", "gas": "gas", "luce-gas": "luce e gas"}[commodity]
    unit = "Smc" if commodity == "gas" else "kWh"
    consumo_annuo = (
        data.get("seed_consumi", {}).get("smc_annui", 960)
        if commodity == "gas"
        else data.get("seed_consumi", {}).get("kwh_annui", 2700)
    )
    consumo_mensile = consumo_annuo // 12

    if not data.get("accordion_fornitori"):
        return ""

    def _logo_block(entry: dict) -> str:
        logo_url = entry.get("logo_url", "")
        forn = entry["fornitore"]
        if logo_url:
            return (
                f'<img src="{html.escape(logo_url)}" alt="{html.escape(forn)}">'
            )
        return provider_placeholder_html(
            forn,
            entry.get("placeholder_bg", ""),
            entry.get("placeholder_fg", ""),
            entry.get("placeholder_text", ""),
        )

    items = []
    for entry in data["accordion_fornitori"]:
        forn = entry["fornitore"]
        offerta_nome = entry["offerta"]
        prezzo = entry.get("prezzo", "")
        url_offerta = entry.get("url_offerta", "")
        url_tutte = entry.get("url_tutte_offerte", "")
        is_partner = bool(entry.get("partner", False))
        prezzo_smc = entry.get("prezzo_smc", "")
        quota = entry.get("quota_fissa_anno", "")
        vantaggi = entry.get("vantaggi", "")

        pill_cls = "pvo-off-partner" if is_partner else "pvo-off-nonpartner"
        pill_label = "Partner" if is_partner else "Non partner"

        stima_val = prezzo or "—"
        stima_num = ""
        m = re.search(r"(\d+)[,.]?\d*", prezzo)
        if m:
            stima_num = f"~{m.group(1)}&euro;"

        logo_html = _logo_block(entry)

        prezzo_lines = []
        if prezzo_smc:
            prezzo_lines.append(
                f"<p><b>Prezzo gas:</b> {html.escape(prezzo_smc)} &euro;/{unit} "
                f"(prezzo bloccato materia gas)</p>"
            )
        if quota:
            prezzo_lines.append(
                f"<p><b>Quota fissa:</b> {html.escape(quota)} &euro;/anno</p>"
            )
        prezzo_lines.append(
            f"<p><b>Tipo contratto:</b> Prezzo fisso {commodity_label} 12 mesi</p>"
        )
        prezzo_block = "\n          ".join(prezzo_lines)

        adv_block = ""
        if vantaggi:
            adv_block = (
                f'\n          <div class="pvo-off-adv"><b>Vantaggi:</b> '
                f'{html.escape(vantaggi)}</div>'
            )

        prezzo_mobile = []
        if prezzo_smc:
            prezzo_mobile.append(
                f"<p><b>Prezzo gas:</b> {html.escape(prezzo_smc)} &euro;/{unit}</p>"
            )
        if quota:
            prezzo_mobile.append(
                f"<p><b>Quota fissa:</b> {html.escape(quota)} &euro;/anno</p>"
            )
        prezzo_mobile_block = "\n            ".join(prezzo_mobile)
        vantaggi_short = (vantaggi[:120] + "…") if len(vantaggi) > 120 else vantaggi
        adv_mobile = ""
        if vantaggi_short:
            adv_mobile = (
                f'\n            <div class="pvo-off-adv"><b>Vantaggi:</b> '
                f'{html.escape(vantaggi_short)}</div>'
            )

        cta_parts = []
        if url_offerta:
            cta_parts.append(
                f'<a class="pvo-off-cta pvo-off-cta--primary" '
                f'href="{html.escape(url_offerta)}" rel="noopener">'
                f'Scopri di pi&ugrave; sull&#x27;offerta</a>'
            )
        if url_tutte:
            cta_parts.append(
                f'<a class="pvo-off-cta pvo-off-cta--secondary" '
                f'href="{html.escape(url_tutte)}" rel="noopener">'
                f'Vedi tutte le offerte {html.escape(forn)}</a>'
            )
        cta_html = "\n        ".join(cta_parts)

        items.append(
            f'  <details class="pvo-off-item">\n'
            f'    <summary class="pvo-off-sum">\n'
            f'      <span class="pvo-off-sum-title">{html.escape(forn)}</span>\n'
            f'      <span class="pvo-off-sum-meta">'
            f'<span class="{pill_cls}">{pill_label}</span>'
            f'<span class="pvo-off-arrow" aria-hidden="true">&#9662;</span></span>\n'
            f'    </summary>\n'
            f'    <div class="pvo-off-body">\n'
            f'      <div class="pvo-off-card-d">\n'
            f'        <div class="pvo-off-col-logo">\n'
            f'          <div class="pvo-off-logo">{logo_html}</div>\n'
            f'          <div class="pvo-off-label">{html.escape(offerta_nome)}</div>\n'
            f'        </div>\n'
            f'        <div class="pvo-off-col-prices">\n'
            f'          {prezzo_block}{adv_block}\n'
            f'        </div>\n'
            f'        <div class="pvo-off-col-stima">\n'
            f'          <div class="pvo-off-stima-lbl">Stima mensile</div>\n'
            f'          <div class="pvo-off-stima-val">{stima_num or html.escape(stima_val)}</div>\n'
            f'          <div class="pvo-off-stima-sub">Solo {commodity_label} ({consumo_mensile} {unit})</div>\n'
            f'        </div>\n'
            f'      </div>\n'
            f'      <div class="pvo-off-card-m">\n'
            f'        <div class="pvo-off-mtop">\n'
            f'          <div class="pvo-off-mtop-l">\n'
            f'            <div class="pvo-off-logo">{logo_html}</div>\n'
            f'            <div class="pvo-off-label">{html.escape(offerta_nome)}</div>\n'
            f'          </div>\n'
            f'          <div class="pvo-off-mtop-r">\n'
            f'            <div class="pvo-off-stima-lbl">Stima mensile</div>\n'
            f'            <div class="pvo-off-stima-val">{stima_num or html.escape(stima_val)}</div>\n'
            f'            <div class="pvo-off-stima-sub">Solo {commodity_label}</div>\n'
            f'          </div>\n'
            f'        </div>\n'
            f'        <div class="pvo-off-prices">\n'
            f'            {prezzo_mobile_block}{adv_mobile}\n'
            f'        </div>\n'
            f'      </div>\n'
            f'      <div class="pvo-off-cta-row">\n'
            f'        {cta_html}\n'
            f'      </div>\n'
            f'    </div>\n'
            f'  </details>'
        )

    items_html = "\n".join(items)

    consumo_note = (
        " — profilo moderato, sotto la media ARERA di 1.400 Smc/anno"
        if commodity == "gas" else ""
    )
    intro_map = {
        "fisso": (
            f"Cinque fornitori del mercato libero che propongono {commodity_label} "
            f"a prezzo bloccato 12 mesi. Apri la card del fornitore per vedere "
            f"prezzo €/{unit}, quota fissa annua, vantaggi dell&#x27;offerta e la "
            f"stima mensile su {consumo_mensile} {unit}/mese{consumo_note}."
        ),
        "variabile": (
            f"Cinque fornitori con offerte {commodity_label} indicizzate al mercato. "
            f"Apri la card per vedere spread €/{unit}, quota fissa, vantaggi e stima "
            f"mensile calcolata su {consumo_mensile} {unit}/mese{consumo_note}."
        ),
    }
    intro_p = intro_map.get(tariffa, intro_map["fisso"])

    return (
        FORN_ACC_CSS + "\n"
        f'<h2 class="pvo-h2">Le principali offerte dei fornitori a prezzo {tariffa}</h2>\n'
        f'<p class="pvo-intro-p">{intro_p}</p>\n'
        f'<div class="pvo-off-list">\n{items_html}\n</div>'
    )


def replace_block_09_with_accordion(html_text: str, data: dict, tariffa: str) -> str:
    """Replace Block 09 (carousel marquee) with fornitori accordion."""
    span = locate_block(html_text, 9)
    if span is None:
        return html_text
    marker_end = _marker_end_offset(html_text, 9, span[0])
    if marker_end is None:
        return html_text
    new_block = (
        html_text[span[0]:marker_end]
        + "\n\n  "
        + build_fornitori_accordion_markup(data, tariffa)
        + "\n"
    )
    return html_text[: span[0]] + new_block + html_text[span[1]:]


def build_faq_text_markup(faq: list[dict], tariffa: str, commodity: str) -> str:
    """FAQ block as H2 + H3 + P (no accordion). Matches gold standard."""
    if not faq:
        return ""
    commodity_label = {"luce": "luce", "gas": "gas", "luce-gas": "luce e gas"}[commodity]
    items = []
    for q in faq:
        domanda = q.get("domanda", "")
        risposta = q.get("risposta_html", "")
        if not domanda:
            continue
        if not risposta or risposta.startswith("<p>TODO"):
            risposta = (
                f"<p>Per una risposta completa consulta le sezioni dedicate "
                f"di questa pagina: tabella offerte, confronto fisso vs {tariffa}, "
                f"e andamento prezzi aggiornato a ogni mese. Tutti i dati delle "
                f"tariffe sono verificati con ARERA e GME.</p>"
            )
        items.append(
            f'  <h3 class="pvo-h3">{html.escape(domanda)}</h3>\n'
            f'  {risposta}'
        )
    items_html = "\n\n".join(items)

    return (
        f'<h2 class="pvo-h2">Domande frequenti sulle offerte {commodity_label} a prezzo {tariffa}</h2>\n'
        f'{items_html}'
    )


def inject_faq_before_final_cta(html_text: str, faq: list[dict], tariffa: str, commodity: str) -> str:
    """Insert FAQ markup where Block 10 was (between Block 09 end and Final CTA)."""
    markup = build_faq_text_markup(faq, tariffa, commodity)
    if not markup:
        return html_text
    final_cta_match = re.search(
        r"<!--[\s═=]*\s*Final\s+CTA", html_text, flags=re.DOTALL,
    )
    if final_cta_match:
        insert_pos = final_cta_match.start()
        return html_text[:insert_pos] + "\n  " + markup + "\n\n  " + html_text[insert_pos:]
    testo_close = re.search(r"</div>\s*<script>", html_text, flags=re.DOTALL)
    if testo_close:
        insert_pos = testo_close.start()
        return html_text[:insert_pos] + "\n  " + markup + "\n\n" + html_text[insert_pos:]
    return html_text


ORARI_CARDS_DATA = {
    "luce": {
        "monoraria": {
            "icon": '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
            "title": "Tariffa monoraria",
            "description": "Stesso €/kWh 24 ore su 24, tutti i giorni. Nessuna fascia oraria.",
            "quando_conviene": "Conviene se non hai una routine fissa: lavori da casa, studenti con orari variabili, chi non programma il carico degli elettrodomestici.",
        },
        "bioraria": {
            "icon": '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6l1.4 1.4M17 17l1.4 1.4M5.6 18.4 7 17M17 7l1.4-1.4"/><circle cx="12" cy="12" r="4"/></svg>',
            "title": "Tariffa bioraria",
            "description": "Due fasce: F1 feriali 8-19 più cara, F23 sera e weekend più economica.",
            "quando_conviene": "Conviene se sei fuori casa tutto il giorno e sposti lavatrice, asciugatrice, lavastoviglie dopo le 19 o nel weekend.",
        },
        "multioraria": {
            "icon": '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 2v10l6 3"/><path d="m22 12-3-2M2 12l3-2"/></svg>',
            "title": "Tariffa multioraria",
            "description": "Tre fasce: F1 (8-19 feriali), F2 (7-8 e 19-23 feriali + sabato 7-23), F3 (notte e domenica).",
            "quando_conviene": "Conviene se controlli davvero i tuoi consumi per fascia e sposti il carico nelle fasce meno costose. Richiede un consumo monitorato.",
        },
    }
}


def build_orari_markup(commodity: str, tariffa: str) -> str:
    commodity_label = {"luce": "luce", "gas": "gas", "luce-gas": "luce"}[commodity]
    cards_data = ORARI_CARDS_DATA.get("luce", {})
    suffix_variabile = ""
    if tariffa == "variabile":
        suffix_variabile = " Sul prezzo variabile ogni fascia replica il PUN della fascia stessa: F3 resta la più economica perché il mercato all'ingrosso notturno costa meno."

    cards_html = []
    for key, card in cards_data.items():
        cards_html.append(
            f'  <div class="pvo-chart-card" style="margin:0;padding:20px 18px">\n'
            f'    <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;padding-bottom:10px;border-bottom:1px solid var(--pvo-stone-200)">\n'
            f'      <span style="width:36px;height:36px;background:var(--pvo-primary-50);border-radius:8px;display:inline-flex;align-items:center;justify-content:center;color:var(--pvo-primary);flex-shrink:0">{card["icon"]}</span>\n'
            f'      <h3 class="pvo-h3" style="margin:0;font-size:17px;line-height:1.25">{html.escape(card["title"])}</h3>\n'
            f'    </div>\n'
            f'    <p style="font-size:14px;color:var(--pvo-text);line-height:1.5;margin:0 0 12px">{html.escape(card["description"])}</p>\n'
            f'    <div style="font-size:12px;color:var(--pvo-subtle);text-transform:uppercase;letter-spacing:.06em;font-weight:700;margin:0 0 6px">Quando conviene</div>\n'
            f'    <p style="font-size:13px;color:var(--pvo-muted);line-height:1.5;margin:0">{html.escape(card["quando_conviene"])}</p>\n'
            f'  </div>'
        )
    cards_joined = "\n".join(cards_html)

    h2 = f"Offerte {commodity_label} {tariffa}: monoraria, bioraria, multioraria"
    intro = (
        f"La scelta della fascia oraria incide direttamente sulla bolletta {commodity_label}. "
        "Confronta le tre opzioni e individua quella che si adatta alla tua routine."
        f"{suffix_variabile}"
    )

    return (
        '<style>\n'
        '.pvo-orari-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;margin:16px 0 32px}\n'
        '@media(max-width:960px){.pvo-orari-grid{grid-template-columns:1fr}}\n'
        '</style>\n'
        f'<h2 class="pvo-h2">{html.escape(h2)}</h2>\n'
        f'  <p class="pvo-intro-p">{html.escape(intro)}</p>\n\n'
        '  <div class="pvo-orari-grid">\n'
        f'{cards_joined}\n'
        '  </div>'
    )


def replace_block_08_orari(html_text: str, commodity: str, tariffa: str) -> str:
    """Replace Block 08 (orari) with 3-card layout. Skipped for commodity=gas."""
    if commodity == "gas":
        return html_text
    span = locate_block(html_text, 8)
    if span is None:
        return html_text
    marker_end = _marker_end_offset(html_text, 8, span[0])
    if marker_end is None:
        return html_text
    new_block = (
        html_text[span[0]:marker_end]
        + "\n\n  "
        + build_orari_markup(commodity, tariffa)
        + "\n"
    )
    return html_text[: span[0]] + new_block + html_text[span[1]:]


def remove_block(html_text: str, block_num: int) -> str:
    span = locate_block(html_text, block_num)
    if span is None:
        return html_text
    return html_text[: span[0]] + html_text[span[1]:]


def replace_block_heading_paragraph(
    html_text: str, block_num: int, new_snippet: str
) -> str:
    """Replace first H2 + next <p class="pvo-intro-p"> inside block.

    Fallback: if block body is placeholder-only (e.g. `<h2>TO PASTE</h2>`
    without paragraph), replace body entirely with new_snippet after the
    marker comment.
    """
    span = locate_block(html_text, block_num)
    if span is None:
        return html_text
    block_html = html_text[span[0]:span[1]]

    full_re = re.compile(
        r'<h2 class="pvo-h2">.*?</h2>\s*<p class="pvo-intro-p">.*?</p>',
        re.DOTALL,
    )
    if full_re.search(block_html):
        new_block = full_re.sub(new_snippet, block_html, count=1)
        return html_text[: span[0]] + new_block + html_text[span[1]:]

    placeholder_re = re.compile(
        r'<h2 class="pvo-h2">\s*TO PASTE\s*</h2>', re.IGNORECASE,
    )
    if placeholder_re.search(block_html):
        new_block = placeholder_re.sub(new_snippet, block_html, count=1)
        return html_text[: span[0]] + new_block + html_text[span[1]:]

    marker_end = _marker_end_offset(html_text, block_num, span[0])
    if marker_end is not None:
        new_block = (
            html_text[span[0]:marker_end] + "\n\n" + new_snippet + "\n"
        )
        return html_text[: span[0]] + new_block + html_text[span[1]:]
    return html_text


def replace_tabella_rows(html_text: str, tabella: dict) -> str:
    span = locate_block(html_text, 3)
    if span is None:
        return html_text
    block = html_text[span[0]:span[1]]

    banner_re = re.compile(
        r'(<th colspan="3" class="pvo-tabella-banner">)[^<]*(</th>)'
    )
    block = banner_re.sub(
        lambda m: m.group(1) + html.escape(tabella["banner"]) + m.group(2),
        block, count=1,
    )

    def _row_tr(r: dict) -> str:
        return (
            f'        <tr>\n'
            f'          <td class="pvo-tabella-offerta">{html.escape(r["offerta"])}</td>\n'
            f'          <td class="pvo-tabella-fornitore">{html.escape(r["fornitore"])}</td>\n'
            f'          <td class="pvo-tabella-stima">{html.escape(r["stima_mensile"])}</td>\n'
            f'        </tr>'
        )

    rows_visibili = "\n".join(_row_tr(r) for r in tabella["visibili"])
    rows_accordion = "\n".join(_row_tr(r) for r in tabella["accordion"])

    tbody_re = re.compile(r"<tbody>(.*?)</tbody>", re.DOTALL)
    tbody_matches = list(tbody_re.finditer(block))
    if tbody_matches:
        new_parts = []
        last_end = 0
        for i, m in enumerate(tbody_matches):
            new_parts.append(block[last_end:m.start()])
            rows_html = rows_visibili if i == 0 else rows_accordion
            new_parts.append(f"<tbody>\n{rows_html}\n      </tbody>")
            last_end = m.end()
        new_parts.append(block[last_end:])
        block = "".join(new_parts)

    return html_text[: span[0]] + block + html_text[span[1]:]


CLUSTER_CSS = """
<style>
/* Block 04 — Cluster cards (accordion per card). Responsive grid. First card open, others closed. */
.pvo-cluster-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;margin:16px 0 32px;align-items:start}
@media(max-width:960px){.pvo-cluster-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:600px){.pvo-cluster-grid{grid-template-columns:1fr}}
.pvo-cluster-card{transition:box-shadow .15s ease}
.pvo-cluster-card[data-open="true"]{box-shadow:0 6px 20px rgba(90,82,255,.18)}
.pvo-cluster-head{display:flex;align-items:center;gap:10px;width:100%;padding:16px 18px;background:none;border:none;cursor:pointer;text-align:left;font-family:inherit;transition:background .15s}
.pvo-cluster-head:hover{background:var(--pvo-primary-50)}
.pvo-cluster-card[data-open="true"] .pvo-cluster-head{background:var(--pvo-primary-50);border-bottom:1px solid var(--pvo-stone-200)}
.pvo-cluster-head-icon{width:32px;height:32px;background:var(--pvo-primary-50);border-radius:8px;display:inline-flex;align-items:center;justify-content:center;color:var(--pvo-primary);flex-shrink:0}
.pvo-cluster-head .pvo-h3{margin:0;font-size:17px;line-height:1.25;flex:1}
.pvo-cluster-arrow{flex-shrink:0;font-size:14px;color:var(--pvo-primary);transition:transform .2s;width:16px;text-align:center}
.pvo-cluster-card[data-open="true"] .pvo-cluster-arrow{transform:rotate(180deg)}
.pvo-cluster-body{padding:14px 18px 18px}
.pvo-cluster-body[hidden]{display:none}
.pvo-cluster-desc{font-size:13px;color:var(--pvo-muted);line-height:1.5;margin:0 0 12px}
</style>
""".strip()


CLUSTER_ICON_SVG = {
    "leaf": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 20A7 7 0 0 1 4 13c0-4 4-7 11-10a12 12 0 0 1-4 16"/><path d="M2 22c4-2 6-4 8-8"/></svg>',
    "shield": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
    "home": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2h-4v-6h-6v6H5a2 2 0 0 1-2-2z"/></svg>',
    "briefcase": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/></svg>',
    "zap": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10"/></svg>',
    "monitor": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>',
    "users": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "lock": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>',
    "building": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="2" width="16" height="20" rx="2"/><line x1="9" y1="6" x2="9" y2="6"/><line x1="15" y1="6" x2="15" y2="6"/><line x1="9" y1="10" x2="9" y2="10"/><line x1="15" y1="10" x2="15" y2="10"/><line x1="9" y1="14" x2="9" y2="14"/><line x1="15" y1="14" x2="15" y2="14"/><line x1="10" y1="22" x2="10" y2="18"/><line x1="14" y1="22" x2="14" y2="18"/></svg>',
}


def build_cluster_markup(cluster: list[dict]) -> str:
    """Block 04 — cluster accordion-per-card. Prima card data-open=true, altre chiuse."""
    cards = []
    for idx, c in enumerate(cluster):
        is_first = idx == 0
        open_flag = "true" if is_first else "false"
        body_hidden = "" if is_first else " hidden"
        aria_exp = "true" if is_first else "false"
        icon_svg = CLUSTER_ICON_SVG.get(c.get("icona", ""), CLUSTER_ICON_SVG["zap"])
        rows_html = []
        for i, o in enumerate(c["offerte"]):
            border_top = "border-top:1px solid var(--pvo-stone-200);" if i > 0 else ""
            rows_html.append(
                f'      <li style="list-style:none;padding:12px 0;{border_top}">\n'
                f'        <div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px;margin-bottom:2px">\n'
                f'          <span style="font-size:13px;font-weight:700;color:var(--pvo-navy);line-height:1.25">{html.escape(o["nome"])}</span>\n'
                f'          <span style="font-size:13px;font-weight:800;color:var(--pvo-primary);white-space:nowrap">{html.escape(o["prezzo"])}</span>\n'
                f'        </div>\n'
                f'        <span style="font-size:11px;color:var(--pvo-muted);font-weight:500">{html.escape(o["fornitore"])}</span>\n'
                f'      </li>'
            )
        rows = "\n".join(rows_html)
        cards.append(
            f'  <div class="pvo-chart-card pvo-cluster-card" data-open="{open_flag}" '
            f'style="margin:0;padding:0;overflow:hidden">\n'
            f'    <button type="button" class="pvo-cluster-head" aria-expanded="{aria_exp}">\n'
            f'      <span class="pvo-cluster-head-icon">{icon_svg}</span>\n'
            f'      <h3 class="pvo-h3">{html.escape(c["titolo"])}</h3>\n'
            f'      <span class="pvo-cluster-arrow" aria-hidden="true">&#9662;</span>\n'
            f'    </button>\n'
            f'    <div class="pvo-cluster-body"{body_hidden}>\n'
            f'      <p class="pvo-cluster-desc">{html.escape(c["descrizione_breve"])}</p>\n'
            f'      <ul style="list-style:none;padding:0;margin:0">\n{rows}\n    </ul>\n'
            f'    </div>\n'
            f'  </div>'
        )
    return CLUSTER_CSS + '\n<div class="pvo-cluster-grid">\n' + "\n".join(cards) + "\n</div>"


def _marker_end_offset(html_text: str, block_num: int, start: int) -> int | None:
    marker_re = re.compile(
        rf"<!--[\s═=]*\s*Block\s+{block_num:02d}\s+—[^-]*?-->",
        re.DOTALL,
    )
    m = marker_re.search(html_text, start)
    if not m:
        return None
    return m.end()


def replace_block_04_cluster(
    html_text: str,
    data: dict,
    commodity: str,
    tariffa: str,
) -> str:
    """Replace Block 04 placeholder with:
    - H2 cluster "Offerte {commodity} a prezzo {tariffa}: stabilità e risparmio su misura per ogni esigenza"
    - Cluster cards 3×2
    - H2 accordion fornitori "Le principali offerte dei fornitori a prezzo {tariffa}"
    - Accordion fornitori markup

    Position: between Block 04 marker and Block 05 marker. This matches live
    order (cluster → accordion → compare fisso/variabile).
    """
    span = locate_block(html_text, 4)
    if span is None:
        return html_text
    marker_end = _marker_end_offset(html_text, 4, span[0])
    if marker_end is None:
        return html_text

    commodity_label = {"luce": "luce", "gas": "gas", "luce-gas": "luce e gas"}[commodity]
    h2_cluster = f"Offerte {commodity_label} a prezzo {tariffa}: stabilità e risparmio su misura per ogni esigenza"
    cluster_intros = {
        ("gas", "fisso"): (
            "I profili di consumo del gas pesano sulla bolletta molto più che per la "
            "luce: una villa con riscaldamento autonomo chiuderà l&#x27;anno a 1.800 Smc, "
            "un bilocale urbano a 400. Per questo abbiamo spacchettato le offerte fisse "
            "in sei categorie — dai <strong>consumi alti</strong> alle "
            "<strong>seconde case</strong>, dai <strong>PLACET</strong> standard ARERA "
            "fino al <strong>business</strong> — ognuna con tre tariffe pensate "
            "davvero per quel caso."
        ),
        ("gas", "variabile"): (
            "Ogni tariffa gas indicizzata al PSV parla a un pubblico diverso: "
            "consumatori alti che vogliono spread minuscoli, seconde case con "
            "quota fissa contenuta, partite IVA con fatturazione dedicata. Qui sotto "
            "trovi sei card verticali con 3 offerte ciascuna, filtrate per profilo."
        ),
        ("luce", "fisso"): (
            "Non tutte le offerte luce a prezzo fisso funzionano per tutti. "
            "Le abbiamo raggruppate per <strong>profilo di consumo</strong> così trovi subito il blocco "
            "che parla del tuo caso, con 3 offerte selezionate per ciascun profilo."
        ),
        ("luce", "variabile"): (
            "Non tutte le offerte luce a prezzo variabile funzionano per tutti. "
            "Le abbiamo raggruppate per <strong>profilo di consumo</strong> così trovi subito il blocco "
            "che parla del tuo caso, con 3 offerte selezionate per ciascun profilo."
        ),
    }
    intro_cluster = cluster_intros.get(
        (commodity, tariffa),
        f"Non tutte le offerte {commodity_label} a prezzo {tariffa} funzionano per tutti. "
        "Le abbiamo raggruppate per <strong>profilo di consumo</strong> così trovi subito il blocco "
        "che parla del tuo caso, con 3 offerte selezionate per ciascun profilo.",
    )

    cluster_section = (
        f'<h2 class="pvo-h2">{html.escape(h2_cluster)}</h2>\n'
        f'  <p class="pvo-intro-p">{intro_cluster}</p>\n\n  '
        + build_cluster_markup(data["cluster"])
    )

    accordion_section = build_fornitori_accordion_markup(data, tariffa)

    new_block = (
        html_text[span[0]:marker_end]
        + "\n\n  "
        + cluster_section
        + "\n\n  "
        + accordion_section
        + "\n"
    )
    return html_text[: span[0]] + new_block + html_text[span[1]:]


def build_fornitori_markup(fornitori: list[dict], commodity: str = "luce") -> str:
    """Produce marquee structure identical to template (track + duplicate cards).

    H2 + .pvo-provider-wrap + track. CSS animation on `.pvo-provider-track`
    requires an ORIGINAL + DUPLICATE set of cards so the scroll is seamless.
    `aria-hidden` on duplicates. Matches live papernest page structure.

    Sempre colored placeholder (no <img>) — stile luce_variabile. Fallback ai
    valori generici se il fornitore non è nel dizionario PROVIDER_PLACEHOLDERS.
    """
    commodity_label = {
        "luce": "energia in Italia",
        "gas": "gas in Italia",
        "luce-gas": "luce e gas in Italia",
    }[commodity]
    h2_text = f"I principali fornitori di {commodity_label}"
    def _card(f: dict, hidden: bool = False) -> str:
        hidden_attrs = ' aria-hidden="true"' if hidden else ""
        tabindex = ' tabindex="-1"' if hidden else ""
        url = f.get("url", "#")
        name = f.get("nome", "")
        logo_markup = (
            f'<div class="pvo-provider-logo-wrap">'
            f'{provider_placeholder_html(name)}'
            f'</div>'
        )
        return (
            f'      <div class="pvo-provider-card"{hidden_attrs}>\n'
            f'        <a href="{html.escape(url)}" class="pvo-provider-link" rel="noopener"{tabindex}>\n'
            f'          {logo_markup}\n'
            f'          <span class="pvo-provider-name">{html.escape(name)}</span>\n'
            f"        </a>\n"
            f"      </div>"
        )

    originals = "\n".join(_card(f, hidden=False) for f in fornitori)
    duplicates = "\n".join(_card(f, hidden=True) for f in fornitori)

    return (
        f'<h2 class="pvo-h2">{html.escape(h2_text)}</h2>\n'
        '  <div class="pvo-provider-wrap">\n'
        '    <div class="pvo-provider-track">\n\n'
        + originals + "\n\n"
        + duplicates + "\n\n"
        + "    </div>\n"
        + "  </div>"
    )


def replace_block_09_fornitori(html_text: str, fornitori: list[dict], commodity: str) -> str:
    span = locate_block(html_text, 9)
    if span is None:
        return html_text
    marker_end = _marker_end_offset(html_text, 9, span[0])
    if marker_end is None:
        return html_text
    new_block = (
        html_text[span[0]:marker_end] + "\n\n  "
        + build_fornitori_markup(fornitori, commodity) + "\n"
    )
    return html_text[: span[0]] + new_block + html_text[span[1]:]


def update_sentiment_h2(html_text: str, commodity: str, tariffa: str) -> str:
    h2_map = {
        ("luce", "fisso"): "Cosa pensano davvero gli utenti del prezzo fisso",
        ("luce", "variabile"): "Cosa pensano davvero gli utenti del prezzo variabile",
        ("gas", "fisso"): "Cosa pensano gli utenti del gas a prezzo fisso",
        ("gas", "variabile"): "Cosa pensano gli utenti del gas a prezzo variabile",
        ("luce-gas", "fisso"): "Cosa pensano gli utenti delle offerte dual a prezzo fisso",
    }
    new_h2 = h2_map.get((commodity, tariffa))
    if not new_h2:
        return html_text
    span = locate_block(html_text, 6)
    if span is None:
        return html_text
    block = html_text[span[0]:span[1]]
    block = re.sub(
        r'<h2 class="pvo-h2">.*?</h2>',
        f'<h2 class="pvo-h2">{html.escape(new_h2)}</h2>',
        block, count=1, flags=re.DOTALL,
    )
    return html_text[: span[0]] + block + html_text[span[1]:]


def inject_internal_links(html_text: str, links: list[dict], max_links: int = 12) -> str:
    """Wrap first occurrence of each anchor inside a <p class="pvo-intro-p">.
    Tolerant to inline tags (<strong>, nested <a>, etc.) — scans paragraph-by-paragraph.
    """
    injected = 0
    paragraph_re = re.compile(
        r'(<p[^>]*class="pvo-intro-p"[^>]*>)(.*?)(</p>)',
        flags=re.DOTALL,
    )

    def _find_free_anchor(segment: str, anchor: str) -> tuple[int, int] | None:
        lower_seg = segment.lower()
        lower_anchor = anchor.lower()
        start = 0
        while True:
            pos = lower_seg.find(lower_anchor, start)
            if pos < 0:
                return None
            before = segment[:pos]
            opens = before.count("<a ")
            closes = before.count("</a>")
            inside_a = opens > closes
            if not inside_a:
                left_ok = pos == 0 or not segment[pos - 1].isalnum()
                end = pos + len(anchor)
                right_ok = end >= len(segment) or not segment[end].isalnum()
                if left_ok and right_ok:
                    return pos, end
            start = pos + 1

    for link in links:
        if injected >= max_links:
            break
        anchor = link["anchor"]
        href = link["href"]
        if f'href="{href}"' in html_text:
            continue

        replaced = False
        parts: list[str] = []
        last_end = 0
        for m in paragraph_re.finditer(html_text):
            parts.append(html_text[last_end:m.start()])
            p_open, inner, p_close = m.group(1), m.group(2), m.group(3)
            if replaced:
                parts.append(p_open + inner + p_close)
                last_end = m.end()
                continue
            found = _find_free_anchor(inner, anchor)
            if not found:
                parts.append(p_open + inner + p_close)
                last_end = m.end()
                continue
            a_start, a_end = found
            wrapped = (
                inner[:a_start]
                + f'<a class="pvo-link" href="{href}">'
                + inner[a_start:a_end]
                + "</a>"
                + inner[a_end:]
            )
            parts.append(p_open + wrapped + p_close)
            last_end = m.end()
            replaced = True

        parts.append(html_text[last_end:])
        if replaced:
            html_text = "".join(parts)
            injected += 1
    return html_text


CLUSTER_ACCORDION_JS = """
      // ── Block 04 — cluster cards accordion (toggle per-card) ──
      var clusterCards = document.querySelectorAll('.pvo-cluster-card');
      clusterCards.forEach(function(card){
        var head = card.querySelector('.pvo-cluster-head');
        var body = card.querySelector('.pvo-cluster-body');
        if(!head || !body) return;
        head.addEventListener('click', function(){
          var open = card.getAttribute('data-open') === 'true';
          if(open){
            card.setAttribute('data-open','false');
            head.setAttribute('aria-expanded','false');
            body.setAttribute('hidden','');
          }else{
            card.setAttribute('data-open','true');
            head.setAttribute('aria-expanded','true');
            body.removeAttribute('hidden');
          }
        });
      });
"""


def inject_cluster_accordion_js(html_text: str) -> str:
    """Insert cluster-accordion JS inside the existing <script> block, before
    the `// ── Block 03 — tabella inline accordion ──` comment marker."""
    if "clusterCards" in html_text:
        return html_text
    marker = "      // ── Block 03 — tabella inline accordion ──"
    if marker not in html_text:
        return html_text
    return html_text.replace(marker, CLUSTER_ACCORDION_JS.lstrip("\n") + marker, 1)


def strip_blank_lines_in_script_style(html_text: str) -> str:
    """Remove blank lines inside <style> and <script> blocks (wpautop trap).

    wpautop converts blank lines inside these blocks into </p><p> which
    breaks CSS parsing and produces JS SyntaxError. See
    offerte-vert/CLAUDE.md § Lezioni apprese for root cause analysis.
    """
    def _clean(match: re.Match) -> str:
        tag_open, inner, tag_close = match.group(1), match.group(2), match.group(3)
        cleaned = "\n".join(line for line in inner.splitlines() if line.strip() != "")
        return f"{tag_open}{cleaned}{tag_close}"

    html_text = re.sub(
        r"(<style[^>]*>)(.*?)(</style>)",
        _clean, html_text, flags=re.DOTALL,
    )
    html_text = re.sub(
        r"(<script[^>]*>)(.*?)(</script>)",
        _clean, html_text, flags=re.DOTALL,
    )
    return html_text


def substitute_placeholders(html_text: str) -> str:
    mese_anno, today = today_italian()
    html_text = html_text.replace("$italy_mese_anno$", mese_anno)
    html_text = html_text.replace("$IT_today_date$", today)
    html_text = html_text.replace("$IT_Anno_Attuale$", str(date.today().year))
    return html_text


def transform_codice_testo(
    base: str,
    commodity: str,
    tariffa: str,
    data: dict,
    copy_library_path: Path,
    links: list[dict],
    seo: dict | None = None,
) -> dict:
    """Template base = pages/luce_testo.html (luce-fisso validated WP deploy).
    Strategy: fotocopia 1:1 + data swap + tariffa rewrites (skipping Block 05
    testo that explains both formule and should stay identical cross-tariffa).
    """
    out = base
    combo = f"{commodity}_{tariffa}"
    variant_info = {}

    if commodity == "gas":
        out = remove_block(out, 8)

    block_05_preserved = None
    if commodity != "gas":
        span5 = locate_block(out, 5)
        if span5:
            block_05_preserved = out[span5[0]:span5[1]]

    out = apply_commodity_rewrites(out, commodity)
    out = apply_tariffa_rewrites(out, tariffa)

    if commodity == "gas":
        out = replace_block_05_for_gas(out, tariffa)
    elif block_05_preserved is not None:
        span5_after = locate_block(out, 5)
        if span5_after:
            out = out[:span5_after[0]] + block_05_preserved + out[span5_after[1]:]

    out = replace_tabella_rows(out, data["tabella"])
    out = override_block_03_h2(out, commodity, tariffa)
    out = override_block_03_intro(out, commodity, tariffa)
    out = override_tabella_footnote(out, commodity)
    out = replace_block_04_cluster(out, data, commodity, tariffa)
    out = inject_comparativa_in_block_05(out, commodity)
    out = replace_block_08_orari(out, commodity, tariffa)
    out = replace_block_09_fornitori(out, data["fornitori"], commodity)
    out = update_sentiment_h2(out, commodity, tariffa)

    out = remove_block(out, 10)

    faq_list = []
    if seo and seo.get("faq_candidates"):
        faq_list = [
            {"domanda": f.get("domanda", ""), "risposta_html": ""}
            for f in seo["faq_candidates"]
        ]
    out = inject_faq_before_final_cta(out, faq_list, tariffa, commodity)

    out = inject_simulatore_shortcode(out)
    out = inject_internal_links(out, links)
    out = substitute_placeholders(out)
    out = inject_cluster_accordion_js(out)
    out = strip_blank_lines_in_script_style(out)

    return {"html": out, "variants": variant_info}


def build_mobile_podium(podio: list[dict]) -> str:
    """Rebuild mobile podium markup from data. Layout:
    - highlighted card (full-width top)
    - other 2 cards in 50/50 row below
    """
    highlighted = next((p for p in podio if p.get("highlighted")), podio[0])
    others = [p for p in podio if p is not highlighted]

    def _badge(partner: bool, size: str = "lg") -> str:
        if partner:
            base = (
                "position:absolute;top:{top};right:{right};display:inline-flex;"
                "align-items:center;height:{h};font-size:{fs};font-weight:800;"
                "padding:0 {px};border-radius:9999px;line-height:1;white-space:nowrap;"
                "background:#5a52ff;color:#fff;text-transform:uppercase;"
                "letter-spacing:0.3px;box-shadow:0 1px 4px rgba(90,82,255,0.3);z-index:2;"
            )
            label = "Partner"
        else:
            base = (
                "position:absolute;top:{top};right:{right};display:inline-flex;"
                "align-items:center;height:{h};font-size:{fs};font-weight:800;"
                "padding:0 {px};border-radius:9999px;line-height:1;white-space:nowrap;"
                "background:#f6f5ff;color:#5a52ff;border:1px solid #ceccff;"
                "letter-spacing:0.2px;box-shadow:0 1px 4px rgba(90,82,255,0.15);z-index:2;"
            )
            label = "Non partner di Papernest"
        if size == "lg":
            style = base.format(top="10px", right="10px", h="20px", fs="9px", px="9px")
        else:
            style = base.format(top="8px", right="8px", h="18px", fs="8px", px="8px")
        return f'<span style="{style}">{label}</span>'

    def _logo_markup(p: dict, lg: bool) -> str:
        url = p.get("logo_url", "")
        forn = p["fornitore"]
        if url:
            w, h, cls = ("120", "44", "pvo-podio-m-logo") if lg else ("100", "32", "pvo-podio-m-logo-sm")
            mh = "44px" if lg else "32px"
            mw = "60%" if lg else "78%"
            return (
                f'<img src="{html.escape(url)}" alt="{html.escape(forn)}" '
                f'class="{cls}" width="{w}" height="{h}" '
                f'style="max-height:{mh};max-width:{mw};width:auto;height:auto;">'
            )
        size = "18px" if lg else "15px"
        return (
            f'<span style="font-size:{size};font-weight:800;color:var(--pvo-primary);'
            f'display:block;margin-bottom:4px">{html.escape(forn)}</span>'
        )

    def _highlighted_card(p: dict) -> str:
        cta_href = p.get("cta_call", {}).get("url", "")
        cta_label = p.get("cta_call", {}).get("label", "")
        cta = ""
        if cta_href and cta_label:
            cta = f'\n      <a href="{html.escape(cta_href)}" class="pvo-podio-m-cta">📞 {html.escape(cta_label)}</a>'
        return (
            '    <article class="pvo-podio-m-card pvo-podio-m-card--highlight">\n'
            f'      {_badge(p["partner"], "lg")}\n'
            f'      {_logo_markup(p, lg=True)}\n'
            f'      <h3 class="pvo-podio-m-title">{html.escape(p["nome_offerta"])}</h3>\n'
            f'      <p class="pvo-podio-m-price">{html.escape(p["prezzo_mese"])} €/mese</p>'
            f'{cta}\n'
            '    </article>'
        )

    def _small_card(p: dict) -> str:
        return (
            '      <article class="pvo-podio-m-card">\n'
            f'        {_badge(p["partner"], "sm")}\n'
            f'        {_logo_markup(p, lg=False)}\n'
            f'        <h4 class="pvo-podio-m-title-sm">{html.escape(p["nome_offerta"])}</h4>\n'
            f'        <p class="pvo-podio-m-price-sm">{html.escape(p["prezzo_mese"])} €/mese</p>\n'
            '      </article>'
        )

    return (
        '<div class="pvo-podio-mobile">\n'
        f'{_highlighted_card(highlighted)}\n'
        '    <div class="pvo-podio-m-row">\n'
        f'{_small_card(others[0])}\n'
        f'{_small_card(others[1])}\n'
        '    </div>\n'
        '  </div>'
    )


def build_desktop_badge_row(podium: list[dict]) -> str:
    """Desktop badge row (overlay sibling di ppn-podium). Ordine visuale
    post-reorder: [non-highlighted_1 | highlighted (center) | non-highlighted_2].
    """
    highlighted = next((p for p in podium if p.get("highlighted")), podium[0])
    others = [p for p in podium if p is not highlighted]
    visual_order = [others[0], highlighted, others[1]] if len(others) >= 2 else podium

    def _cell(p: dict) -> str:
        if p.get("partner"):
            pill = (
                'style="display:inline-flex;align-items:center;height:22px;font-size:10px;'
                'font-weight:800;padding:0 10px;border-radius:9999px;line-height:1;white-space:nowrap;'
                'font-family:Avenir,Inter,sans-serif;background:#5a52ff;color:#fff;'
                'text-transform:uppercase;letter-spacing:0.4px;box-shadow:0 2px 6px rgba(90,82,255,0.35);'
                'pointer-events:auto;"'
            )
            label = "Partner di Papernest"
        else:
            pill = (
                'style="display:inline-flex;align-items:center;height:22px;font-size:10px;'
                'font-weight:800;padding:0 10px;border-radius:9999px;line-height:1;white-space:nowrap;'
                'font-family:Avenir,Inter,sans-serif;background:#f6f5ff;color:#5a52ff;'
                'border:1px solid #ceccff;letter-spacing:0.2px;box-shadow:0 1px 4px rgba(90,82,255,0.15);'
                'pointer-events:auto;"'
            )
            label = "Non partner di Papernest"
        return (
            '      <div style="flex:1;display:flex;justify-content:flex-end;padding-right:14px;">\n'
            f'        <span {pill}>{label}</span>\n'
            '      </div>'
        )

    return (
        '    <div class="pvo-badge-row" style="position:absolute;top:20px;left:0;right:0;'
        'display:flex;pointer-events:none;z-index:9999;padding:0 8px;box-sizing:border-box;">\n'
        + "\n".join(_cell(p) for p in visual_order)
        + "\n    </div>"
    )


def rewrite_intro_ppn_intro_links(html_text: str, commodity: str, tariffa: str) -> str:
    """Rewrite broken/hardcoded links inside <ppn-intro> for gas combos.

    Replace `<a href=".../pun/">PSV</a>` and related with better anchor
    `rincari del PSV` → guerra-bollette report. Also fix gas-gas/... URLs
    accidentally produced by luce→gas rewrites.
    """
    if commodity != "gas":
        return html_text
    guerra_url = "https://www.papernest.it/report/guerra-bollette-aumento-prezzi-luce-gas-marzo-2026/"
    arera_url_fixed = "https://www.papernest.it/luce-gas/mercato-energetico/arera/"
    mercato_url_fixed = "https://www.papernest.it/luce-gas/mercato-energetico/"

    intro_re = re.compile(r"(<ppn-intro[^>]*>)(.*?)(</ppn-intro>)", re.DOTALL)
    m = intro_re.search(html_text)
    if not m:
        return html_text
    open_tag, inner, close_tag = m.group(1), m.group(2), m.group(3)

    inner = re.sub(r"https?://www\.papernest\.it/gas-gas/", "https://www.papernest.it/luce-gas/", inner)

    inner = re.sub(
        r'rincari del\s*<a href="[^"]*"[^>]*>\s*PSV\s*</a>',
        f'<a href="{guerra_url}" style="color:#5a52ff;text-decoration:underline;text-underline-offset:2px;">rincari del PSV</a>',
        inner,
    )
    inner = re.sub(
        r'<a href="https?://www\.papernest\.it/luce-gas/mercato-energetico/pun/"[^>]*>PSV</a>',
        f'<a href="{mercato_url_fixed}" style="color:#5a52ff;text-decoration:underline;text-underline-offset:2px;">PSV</a>',
        inner,
    )

    return html_text[:m.start()] + open_tag + inner + close_tag + html_text[m.end():]


def transform_codice_intro(
    base: str,
    commodity: str,
    tariffa: str,
    data: dict,
) -> str:
    out = apply_commodity_rewrites(base, commodity)
    out = apply_tariffa_rewrites(out, tariffa)
    out = rewrite_intro_ppn_intro_links(out, commodity, tariffa)

    podium = data["podio"]
    podium_items = []
    for p in podium:
        item: dict = {
            "logo": p["logo_url"],
            "title": p["nome_offerta"],
            "subtitle": f"{p['prezzo_mese']} €/mese",
        }
        if p["highlighted"]:
            item["highlighted"] = True
            item["cta_call_label"] = p.get("cta_call", {}).get("label", "")
            item["cta_call_url"] = p.get("cta_call", {}).get("url", "")
            item["cta_app_label"] = p.get("cta_app", {}).get("label", "")
            item["cta_app_url"] = p.get("cta_app", {}).get("url", "")
            item["cta_call_is_callback"] = False
            item["cta_app_is_callback"] = True
        else:
            item["cta_app_label"] = ""
            item["cta_app_url"] = ""
            item["cta_call_label"] = ""
            item["cta_call_url"] = ""
        podium_items.append(item)
    encoded = html.escape(json.dumps(podium_items, ensure_ascii=False))
    out = re.sub(
        r'podium-items="[^"]*"',
        f'podium-items="{encoded}"',
        out, count=1,
    )

    mobile_markup = build_mobile_podium(podium)
    out = re.sub(
        r'<div class="pvo-podio-mobile">.*?</div>\s*\n\s*(?=<!--)',
        mobile_markup + "\n\n  ",
        out, count=1, flags=re.DOTALL,
    )

    desktop_badge_markup = build_desktop_badge_row(podium)
    out = re.sub(
        r'<div class="pvo-badge-row"[^>]*>.*?</div>\s*</div>',
        desktop_badge_markup + "\n  </div>",
        out, count=1, flags=re.DOTALL,
    )

    out = substitute_placeholders(out)
    out = strip_blank_lines_in_script_style(out)
    return out


def build_metadata(
    commodity: str,
    tariffa: str,
    data: dict,
    seo: dict | None,
    variants: dict,
    links: list[dict],
    input_hash: str,
) -> dict:
    mese, _ = today_italian()
    anno = date.today().year
    slug = f"offerte-{commodity}-prezzo-{tariffa}"
    url = f"/luce-gas/compara/offerte-{commodity}/prezzo-{tariffa}/"

    default_h1 = f"Migliori offerte {commodity} a prezzo {tariffa} di {mese}"
    default_title = f"Offerte {commodity} prezzo {tariffa} {mese} {anno}: le migliori | papernest"

    seo_faqs = (seo or {}).get("faq_candidates", [])
    faq_items = []
    for q in seo_faqs[:7]:
        faq_items.append({
            "domanda": q.get("domanda", ""),
            "risposta_html": "<p>TODO — user revisiona e compila risposta</p>",
            "categoria": q.get("categoria", "generale"),
        })
    while len(faq_items) < 7:
        faq_items.append({
            "domanda": f"TODO_QUESTION_{len(faq_items) + 1}",
            "risposta_html": "<p>TODO</p>",
            "categoria": "generale" if len(faq_items) < 4 else "nicchia",
        })

    meta = {
        "commodity": commodity,
        "tariffa": tariffa,
        "url": url,
        "slug": slug,
        "h1": (seo or {}).get("h1", default_h1),
        "title": (seo or {}).get("title", default_title),
        "meta_description": (seo or {}).get("meta_description", ""),
        "og_image": "",
        "faq": faq_items,
        "schema_jsonld": "",
        "input_hash": f"sha256:{input_hash}",
        "build_timestamp": date.today().isoformat(),
        "copy_variant_block_05": variants.get("block_05", ""),
        "copy_variant_block_08": variants.get("block_08", ""),
        "internal_links_used": [link["href"] for link in links],
    }
    return meta


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--validated", required=True, type=Path, help="01_validated.json")
    ap.add_argument("--seo", type=Path, default=None, help="02_seo.json")
    ap.add_argument("--links", required=True, type=Path, help="03_links.json")
    ap.add_argument(
        "--intro-template", type=Path,
        default=Path(__file__).parent.parent.parent.parent / "pages" / "01_intro.html",
    )
    ap.add_argument(
        "--testo-template", type=Path,
        default=Path(__file__).parent.parent.parent.parent / "pages" / "luce_testo.html",
    )
    ap.add_argument(
        "--copy-library", type=Path,
        default=Path(__file__).parent.parent / "references" / "copy-library.md",
    )
    ap.add_argument("--out-dir", required=True, type=Path, help=".tmp/{c}_{t}/")
    args = ap.parse_args()

    data = json.loads(args.validated.read_text(encoding="utf-8"))
    seo = json.loads(args.seo.read_text(encoding="utf-8")) if args.seo and args.seo.exists() else None
    links = json.loads(args.links.read_text(encoding="utf-8"))

    data = apply_variable_pricing(data)

    commodity = data["commodity"]
    tariffa = data["tariffa"]

    intro_base = args.intro_template.read_text(encoding="utf-8")
    testo_base = args.testo_template.read_text(encoding="utf-8")

    intro_html = transform_codice_intro(intro_base, commodity, tariffa, data)
    testo_result = transform_codice_testo(
        testo_base, commodity, tariffa, data, args.copy_library, links, seo=seo
    )

    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "03_codice_intro.html").write_text(intro_html, encoding="utf-8")
    (args.out_dir / "03_codice_testo.html").write_text(testo_result["html"], encoding="utf-8")

    input_hash = hashlib.sha256(
        json.dumps(data, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()
    metadata = build_metadata(
        commodity, tariffa, data, seo, testo_result["variants"], links, input_hash
    )
    (args.out_dir / "03_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(f"[assemble] OK -> {args.out_dir}")
    print(f"[assemble]   codice_intro: {len(intro_html):,} chars")
    print(f"[assemble]   codice_testo: {len(testo_result['html']):,} chars")
    print(f"[assemble]   variants: {testo_result['variants']}")
    print(f"[assemble]   internal_links injected (max): {len(links)}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        import traceback
        traceback.print_exc()
        sys.exit(2)
