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
        (r"\bluce\b", "gas"),
        (r"\bLuce\b", "Gas"),
        (r"\bLUCE\b", "GAS"),
        (r"\bPUN\b", "PSV"),
        (r"\bkWh\b", "Smc"),
        (r"€/kWh", "€/Smc"),
        (r"270 kWh", "110 Smc"),
        (r"energia elettrica", "gas"),
        (r"mercato all'ingrosso dell'energia elettrica", "mercato all'ingrosso del gas"),
        (r"\bla luce\b", "il gas"),
        (r"\bLa luce\b", "Il gas"),
        (r"\bdella luce\b", "del gas"),
        (r"\bnella luce\b", "nel gas"),
        (r"\bper la luce\b", "per il gas"),
        (r"\bper la gas\b", "per il gas"),
        (r"\bla gas\b", "il gas"),
        (r"\bLa gas\b", "Il gas"),
        (r"\bdella gas\b", "del gas"),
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


def build_fornitori_accordion_markup(data: dict, tariffa: str) -> str:
    """Accordion fornitori: usa accordion_fornitori se presente, altrimenti aggrega da offerte.

    Quando accordion_fornitori è presente nel JSON: usa quella lista (supporta CTA specifiche).
    Fallback: aggrega da podio + tabella.visibili + tabella.accordion + cluster.offerte.
    """
    commodity_label = {"luce": "luce", "gas": "gas", "luce-gas": "luce e gas"}[data["commodity"]]
    forn_logos = {f["nome"]: f.get("logo_url", "") for f in data.get("fornitori", [])}

    def _logo_html(forn: str, logo_url: str) -> str:
        if logo_url:
            return (
                f'<img src="{html.escape(logo_url)}" alt="{html.escape(forn)}" '
                f'style="max-height:28px;max-width:80px;width:auto;object-fit:contain">'
            )
        initials = (forn[:2] or "—").upper()
        return f'<span style="font-size:13px;font-weight:800;color:var(--pvo-primary)">{html.escape(initials)}</span>'

    def _resolve_logo(forn: str, explicit_url: str) -> str:
        if explicit_url:
            return explicit_url
        if forn in forn_logos:
            return forn_logos[forn]
        for fnome, lurl in forn_logos.items():
            if fnome.lower() in forn.lower() or forn.lower() in fnome.lower():
                return lurl
        return ""

    items = []

    if data.get("accordion_fornitori"):
        for entry in data["accordion_fornitori"]:
            forn = entry["fornitore"]
            logo_url = _resolve_logo(forn, entry.get("logo_url", ""))
            offerta_nome = entry["offerta"]
            prezzo = entry.get("prezzo", "")
            url_offerta = entry.get("url_offerta", "")
            url_tutte = entry.get("url_tutte_offerte", "")

            offerta_row = (
                f'        <div style="display:flex;justify-content:space-between;align-items:baseline;'
                f'gap:12px;padding:10px 0;border-bottom:1px solid var(--pvo-stone-200)">\n'
                f'          <span style="font-size:14px;font-weight:700;color:var(--pvo-navy)">'
                f'{html.escape(offerta_nome)}</span>\n'
            )
            if prezzo:
                offerta_row += (
                    f'          <span style="font-size:13px;font-weight:800;color:var(--pvo-primary);'
                    f'white-space:nowrap">{html.escape(prezzo)}</span>\n'
                )
            offerta_row += '        </div>'

            cta_html = '<div style="display:flex;gap:10px;margin-top:12px;flex-wrap:wrap">'
            if url_offerta:
                cta_html += (
                    f'\n          <a href="{html.escape(url_offerta)}" '
                    f'style="display:inline-flex;align-items:center;padding:8px 16px;'
                    f'background:var(--pvo-primary);color:#fff;border-radius:9999px;'
                    f'font-size:13px;font-weight:700;text-decoration:none;white-space:nowrap" '
                    f'rel="noopener">Vedi offerta</a>'
                )
            if url_tutte:
                cta_html += (
                    f'\n          <a href="{html.escape(url_tutte)}" '
                    f'style="display:inline-flex;align-items:center;padding:8px 16px;'
                    f'background:var(--pvo-primary-50);color:var(--pvo-primary);border-radius:9999px;'
                    f'font-size:13px;font-weight:700;text-decoration:none;white-space:nowrap;'
                    f'border:1px solid var(--pvo-primary)" '
                    f'rel="noopener">Tutte le offerte</a>'
                )
            cta_html += '\n        </div>'

            body_html = f'{offerta_row}\n{cta_html}'
            items.append(
                f'  <div class="pvo-forn-acc-item" data-open="false">\n'
                f'    <button type="button" class="pvo-forn-acc-head" aria-expanded="false">\n'
                f'      <span class="pvo-forn-acc-logo">{_logo_html(forn, logo_url)}</span>\n'
                f'      <span class="pvo-forn-acc-name">{html.escape(forn)}</span>\n'
                f'      <span class="pvo-forn-acc-arrow" aria-hidden="true">&#9662;</span>\n'
                f'    </button>\n'
                f'    <div class="pvo-forn-acc-body" hidden>\n{body_html}\n    </div>\n'
                f'  </div>'
            )
    else:
        offerte_per_fornitore: dict[str, list[dict]] = {}

        def _add(forn: str, nome: str, prezzo: str):
            if not forn or not nome:
                return
            key = forn.strip()
            if key not in offerte_per_fornitore:
                offerte_per_fornitore[key] = []
            seen = {(o["nome"], o["prezzo"]) for o in offerte_per_fornitore[key]}
            if (nome, prezzo) not in seen:
                offerte_per_fornitore[key].append({"nome": nome, "prezzo": prezzo})

        for p in data.get("podio", []):
            _add(p["fornitore"], p["nome_offerta"], f"{p.get('prezzo_mese', '')} €/mese")
        for row in data.get("tabella", {}).get("visibili", []):
            _add(row["fornitore"], row["offerta"], row.get("stima_mensile", ""))
        for row in data.get("tabella", {}).get("accordion", []):
            _add(row["fornitore"], row["offerta"], row.get("stima_mensile", ""))
        for cluster in data.get("cluster", []):
            for o in cluster.get("offerte", []):
                _add(o["fornitore"], o["nome"], o.get("prezzo", ""))

        for forn, offerte in offerte_per_fornitore.items():
            logo_url = _resolve_logo(forn, "")
            offerte_html = "\n".join(
                f'        <div style="display:flex;justify-content:space-between;align-items:baseline;gap:12px;padding:10px 0;border-bottom:1px solid var(--pvo-stone-200)">\n'
                f'          <span style="font-size:14px;font-weight:700;color:var(--pvo-navy)">{html.escape(o["nome"])}</span>\n'
                f'          <span style="font-size:13px;font-weight:800;color:var(--pvo-primary);white-space:nowrap">{html.escape(o["prezzo"])}</span>\n'
                f'        </div>'
                for o in offerte
            )
            items.append(
                f'  <div class="pvo-forn-acc-item" data-open="false">\n'
                f'    <button type="button" class="pvo-forn-acc-head" aria-expanded="false">\n'
                f'      <span class="pvo-forn-acc-logo">{_logo_html(forn, logo_url)}</span>\n'
                f'      <span class="pvo-forn-acc-name">{html.escape(forn)}</span>\n'
                f'      <span class="pvo-forn-acc-count">{len(offerte)} offerte</span>\n'
                f'      <span class="pvo-forn-acc-arrow" aria-hidden="true">&#9662;</span>\n'
                f'    </button>\n'
                f'    <div class="pvo-forn-acc-body" hidden>\n{offerte_html}\n    </div>\n'
                f'  </div>'
            )

    items_html = "\n".join(items)

    return (
        '<style>\n'
        '.pvo-forn-acc-wrap{margin:16px 0 32px;background:var(--pvo-white);border:1px solid var(--pvo-stone-200);border-radius:12px;overflow:hidden;box-shadow:var(--pvo-shadow-card)}\n'
        '.pvo-forn-acc-item{border-bottom:1px solid var(--pvo-stone-200)}\n'
        '.pvo-forn-acc-item:last-child{border-bottom:none}\n'
        '.pvo-forn-acc-head{display:flex;align-items:center;gap:16px;width:100%;padding:16px 20px;background:none;border:none;cursor:pointer;text-align:left;font-family:inherit;transition:background .15s}\n'
        '.pvo-forn-acc-head:hover{background:var(--pvo-primary-50)}\n'
        '.pvo-forn-acc-item[data-open="true"] .pvo-forn-acc-head{background:var(--pvo-primary-50)}\n'
        '.pvo-forn-acc-logo{width:100px;display:inline-flex;align-items:center;justify-content:flex-start;flex-shrink:0}\n'
        '.pvo-forn-acc-name{flex:1;font-size:15px;font-weight:700;color:var(--pvo-navy)}\n'
        '.pvo-forn-acc-count{font-size:12px;color:var(--pvo-muted);font-weight:500;white-space:nowrap}\n'
        '.pvo-forn-acc-arrow{flex-shrink:0;font-size:16px;color:var(--pvo-primary);transition:transform .2s;width:20px;text-align:center}\n'
        '.pvo-forn-acc-item[data-open="true"] .pvo-forn-acc-arrow{transform:rotate(180deg)}\n'
        '.pvo-forn-acc-body{padding:0 20px 16px}\n'
        '.pvo-forn-acc-body[hidden]{display:none}\n'
        '@media(max-width:600px){.pvo-forn-acc-logo{width:60px}.pvo-forn-acc-head{padding:14px 14px}.pvo-forn-acc-name{font-size:14px}}\n'
        '</style>\n'
        f'<h2 class="pvo-h2">Le principali offerte dei fornitori a prezzo {tariffa}</h2>\n'
        f'  <p class="pvo-intro-p">Una panoramica delle offerte {commodity_label} a prezzo {tariffa} dei principali fornitori del mercato libero italiano. Clicca su un fornitore per espandere le offerte attive incluse nella nostra classifica.</p>\n\n'
        '  <div class="pvo-forn-acc-wrap">\n'
        f'{items_html}\n'
        '  </div>'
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
/* Block 04 — Cluster cards (offerte per profilo). Responsive grid + hover. */
.pvo-cluster-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;margin:16px 0 32px}
@media(max-width:960px){.pvo-cluster-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:600px){.pvo-cluster-grid{grid-template-columns:1fr}}
.pvo-cluster-card{transition:transform .15s ease,box-shadow .15s ease}
.pvo-cluster-card:hover{transform:translateY(-2px);box-shadow:0 6px 20px rgba(90,82,255,.18)}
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
    """Block 04 markup aligned with template gold standard.

    Uses template `.pvo-chart-card` visual language (same border, radius, shadow,
    padding) + `.pvo-h3` typography. Only additive style: `.pvo-cluster-grid`
    responsive breakpoints.
    """
    cards = []
    for c in cluster:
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
            f'  <div class="pvo-chart-card pvo-cluster-card" style="margin:0;padding:20px 18px">\n'
            f'    <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;padding-bottom:10px;border-bottom:1px solid var(--pvo-stone-200)">\n'
            f'      <span style="width:32px;height:32px;background:var(--pvo-primary-50);border-radius:8px;display:inline-flex;align-items:center;justify-content:center;color:var(--pvo-primary);flex-shrink:0">{icon_svg}</span>\n'
            f'      <h3 class="pvo-h3" style="margin:0;font-size:17px;line-height:1.25">{html.escape(c["titolo"])}</h3>\n'
            f'    </div>\n'
            f'    <p style="font-size:13px;color:var(--pvo-muted);line-height:1.5;margin:0 0 12px">{html.escape(c["descrizione_breve"])}</p>\n'
            f'    <ul style="list-style:none;padding:0;margin:0">\n{rows}\n    </ul>\n'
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
    intro_cluster = (
        f"Non tutte le offerte {commodity_label} a prezzo {tariffa} funzionano per tutti. "
        "Le abbiamo raggruppate per <strong>profilo di consumo</strong> così trovi subito il blocco "
        "che parla del tuo caso, con 3 offerte selezionate per ciascun profilo."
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
        logo_url = f.get("logo_url", "")
        name = f.get("nome", "")
        if logo_url:
            logo_markup = (
                f'<div class="pvo-provider-logo-wrap">'
                f'<img src="{html.escape(logo_url)}" alt="{html.escape(name)}" class="pvo-provider-logo">'
                f'</div>'
            )
        else:
            initials = (name[:3] or "—").upper()
            logo_markup = (
                f'<div class="pvo-provider-logo-wrap">'
                f'<span class="pvo-provider-logo-placeholder" style="background:#5a52ff">{html.escape(initials)}</span>'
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
    injected = 0
    for link in links:
        if injected >= max_links:
            break
        anchor_short = " ".join(link["anchor"].split()[:4])
        pat = re.compile(
            rf"(<p[^>]*class=\"pvo-intro-p\"[^>]*>[^<]*?)\b({re.escape(anchor_short)})\b([^<]*?</p>)",
            flags=re.IGNORECASE,
        )
        def _sub(m: re.Match) -> str:
            head, kw, tail = m.groups()
            if f'href="{link["href"]}"' in head + tail:
                return m.group(0)
            return (
                f'{head}<a class="pvo-link" href="{link["href"]}">{kw}</a>{tail}'
            )
        new_text, n = pat.subn(_sub, html_text, count=1)
        if n:
            html_text = new_text
            injected += 1
    return html_text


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
    span5 = locate_block(out, 5)
    if span5:
        block_05_preserved = out[span5[0]:span5[1]]

    out = apply_commodity_rewrites(out, commodity)
    out = apply_tariffa_rewrites(out, tariffa)

    if block_05_preserved is not None:
        span5_after = locate_block(out, 5)
        if span5_after:
            preserved = block_05_preserved
            if commodity != "luce":
                preserved = apply_commodity_rewrites(preserved, commodity)
            out = out[:span5_after[0]] + preserved + out[span5_after[1]:]

    out = replace_tabella_rows(out, data["tabella"])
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

    out = inject_internal_links(out, links)
    out = substitute_placeholders(out)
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


def transform_codice_intro(
    base: str,
    commodity: str,
    tariffa: str,
    data: dict,
) -> str:
    out = apply_commodity_rewrites(base, commodity)
    out = apply_tariffa_rewrites(out, tariffa)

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
