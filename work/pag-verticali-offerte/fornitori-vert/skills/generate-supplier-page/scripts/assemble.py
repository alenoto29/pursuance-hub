#!/usr/bin/env python3
"""B3 — assemble.py.

Main builder. Orchestrate components + master + offerte + reviews + seo_frame
→ produce 3 output files:
  - codice_intro.html  (WP campo intro)
  - codice_testo.html  (WP campo testo)
  - metadata.json      (h1/title/meta/faq/schema_jsonld pointer)

WP hygiene non-negotiable:
  - Zero blank lines inside <style>/<script> (wpautop trap)
  - Zero `tel:` links
  - Single outbound domain (= protagonista fornitore)
  - Simulator shortcode `$IT_NRJ0_simulatore_bolletta_fullwidth$` exactly once
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPONENTS = ROOT.parent.parent / "components"
WORDING_LIB = ROOT / "references" / "wording_variants.json"
WORDING_STATE = ROOT / "state" / "wording_assignments.json"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wording_picker import WordingPicker  # noqa: E402

ITALY_MESI = {
    1: "gennaio", 2: "febbraio", 3: "marzo", 4: "aprile",
    5: "maggio", 6: "giugno", 7: "luglio", 8: "agosto",
    9: "settembre", 10: "ottobre", 11: "novembre", 12: "dicembre",
}

AXIS_LABEL_MAP = {
    "luce": "luce",
    "gas": "gas",
    "prezzo-fisso": "prezzo fisso",
    "prezzo-variabile": "prezzo variabile",
}

INDEX_LABEL_MAP = {"luce": "PUN", "gas": "PSV", "prezzo-fisso": "PUN o PSV", "prezzo-variabile": "PUN o PSV"}
PRICE_UNIT_MAP = {"luce": "€/kWh", "gas": "€/Smc"}
UNIT_CONSUMO_MAP = {"luce": "kWh", "gas": "Smc"}
POD_LABEL_MAP = {"luce": "POD", "gas": "PDR"}
POD_LEN_MAP = {"luce": "14", "gas": "14"}
INDEX_SLUG_MAP = {"luce": "pun", "gas": "psv"}
CONSUMO_RIF_FULL = {
    "luce": "2.700 kWh/anno (famiglia 4 persone)",
    "gas": "1.400 Smc/anno (famiglia 4 persone)",
}
CONSUMO_RIF = {"luce": "2.700 kWh/anno", "gas": "1.400 Smc/anno"}
POTENZA_DEFAULT = "3 kW"

# Axis text inflection for ppn-cta text-title
AXIS_TEXT_TITLE = {
    "luce": "luce",
    "gas": "gas",
    "prezzo-fisso": "a prezzo fisso",
    "prezzo-variabile": "a prezzo variabile",
}

# Stock ppn-cta-block-double pair (call-opened + call-closed). User-mandated markup.
# Note: --first-cta-text-color + --cta-custom-text-color CSS vars + first-cta-custom-color-text
# attribute = belt+suspenders to force white text on the teal custom-color button (shadow DOM
# closed: only attributes/CSS vars pass through, the consuming variant we hit will work).
_CTA_STYLE = (
    '--primary-color: #5A52FF; --cta-txt-color: white; --cta-hover-color: #5A52FF; '
    '--cta-bg-color: #00C5AF; --first-cta-text-color: #FFFFFF; --cta-custom-text-color: #FFFFFF;'
)
PPN_CTA_DOUBLE_TPL = (
    f'<ppn-cta-block-double class="show-call-opened" style="{_CTA_STYLE}" type="default" picture-url="" first-cta-active-mode="call" '
    'text-title="Chiama Papernest e attiva la migliore offerta {AXIS_TEXT} del momento per risparmiare in bolletta!" '
    'compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="$IT_CTA_Stars$" info-hover-text="$IT_CTA_Info_Hover_Text$" '
    'first-cta-text="02 94 75 68 03" first-cta-href="tel:0294756803" first-cta-icon="phone" first-cta-color="custom" first-cta-custom-color="#00C5AF" first-cta-custom-color-hover="#5A52FF" first-cta-custom-color-text="#FFFFFF" first-cta-text-color="#FFFFFF" '
    'second-cta-text="Fatti Richiamare" second-cta-color="primary" second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" second-cta-app-icon="computer" second-cta-is-wcb="true" second-cta-app-is-wcb="true" '
    'info-direction="reverse" active-mode="call">$IT_CTA_Testo$</ppn-cta-block-double>\n'
    f'<ppn-cta-block-double class="show-call-closed" style="{_CTA_STYLE}" type="default" picture-url="" '
    'text-title="Chiama Papernest e attiva la migliore offerta {AXIS_TEXT} del momento per risparmiare in bolletta!" '
    'compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="$IT_CTA_Stars$" info-hover-text="$IT_CTA_Info_Hover_Text$" '
    'first-cta-icon="computer" first-cta-color="custom" first-cta-custom-color="#00C5AF" first-cta-custom-color-hover="#5A52FF" first-cta-custom-color-text="#FFFFFF" first-cta-text-color="#FFFFFF" '
    'second-cta-text="Fatti Richiamare" second-cta-color="primary" second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" second-cta-app-icon="computer" second-cta-is-wcb="true" second-cta-app-is-wcb="true" '
    'info-direction="reverse" active-mode="app">$IT_CTA_Testo$</ppn-cta-block-double>'
)


def render_ppn_cta(axis):
    return PPN_CTA_DOUBLE_TPL.replace("{AXIS_TEXT}", AXIS_TEXT_TITLE.get(axis, "luce"))


def _today_italian_my():
    now = datetime.utcnow()
    return f"{ITALY_MESI[now.month]} {now.year}"


def load(name):
    return (COMPONENTS / name).read_text(encoding="utf-8")


def substitute(text, vars_dict):
    """Replace {{KEY}} in text using vars_dict. Unmatched placeholders left untouched."""
    def repl(m):
        key = m.group(1).strip()
        if key in vars_dict:
            return str(vars_dict[key])
        return m.group(0)
    return re.sub(r"\{\{([A-Z0-9_]+)\}\}", repl, text)


def filter_offerte(offerte_data, axis):
    rows = offerte_data.get("offerte", [])
    # Mercato libero only: drop PLACET (regulated tier, incomplete data, off-topic)
    rows = [o for o in rows if "PLACET" not in (o.get("categoria") or "").upper()]
    # Consumer pages: exclude business and condominium offers when source exposes customer type.
    rows = [o for o in rows if not o.get("tipo_cliente") or o.get("tipo_cliente") == "domestico"]
    rows = [o for o in rows if (o.get("F1") or "—") not in ("—", "", None)]
    if axis in ("luce", "gas"):
        return [o for o in rows if (o.get("commodity") or "").lower() == axis]
    if axis == "prezzo-fisso":
        return [o for o in rows if (o.get("tipo") or "").lower() == "fisso"]
    if axis == "prezzo-variabile":
        return [o for o in rows if (o.get("tipo") or "").lower() in {"variabile", "variabile_indicizzato"}]
    return []


# Stima formula constants (xlsx /Users/alessandro.noto/Downloads/calcolo stima .xlsx)
# Updated 2026-05-07 to match papernest authoritative sheet.
PUN_AVG_EUR_KWH = 0.098         # current PUN average (luce variabile baseline)
PSV_AVG_EUR_SMC = 0.450         # current PSV average (gas variabile baseline)
LUCE_PERDITE_RETE = 1.102        # 10.2% materia loss factor
LUCE_TIT_FIXED = 1.92            # ARERA TIT t1 fixed €/mese
LUCE_TIT_POWER = 1.96            # ARERA TIT t2 €/kW/mese
LUCE_TIT_ENERGY = 0.0119         # ARERA TIT t3 €/kWh
LUCE_ONERI_CENT_KWH = 0.1638 + 2.8657  # ASOS+ARIM in cent/kWh
LUCE_ACCISE_KWH = 0.0227         # accisa per kWh oltre 150 esenti residente
LUCE_KWH_ESENTI = 150            # kWh/mese esenti per residente
LUCE_KW_DEFAULT = 3              # potenza standard
LUCE_KWH_M = 225                 # 2.700 kWh/anno
GAS_SMC_M = 117                  # ~1.400 Smc/anno (papernest standard)
GAS_QUOTA_TRASP_FIXED = 5.52     # ARERA fixed €/mese
GAS_QUOTA_TRASP_VAR = 0.1807     # €/Smc
GAS_ONERI_VAR = 0.0405           # €/Smc


def _f(v, default=None):
    try:
        if v is None or v == "—":
            return default
        return float(str(v).replace(",", "."))
    except (ValueError, TypeError):
        return default


def _gas_imposte_smc_m(smc):
    """Accise gas a scaglioni (monthly equivalent of yearly tiers /12).
    Yearly: 120/480/1560 → /12 = 10/40/130 Smc/mese."""
    if smc <= 10:
        return smc * 0.044
    if smc <= 40:
        return 10 * 0.044 + (smc - 10) * 0.175
    if smc <= 130:
        return 10 * 0.044 + 30 * 0.175 + (smc - 40) * 0.170
    return 10 * 0.044 + 30 * 0.175 + 90 * 0.170 + (smc - 130) * 0.155


def _sconto_monthly_eur(o):
    """Convert una-tantum sconto (UM=01 €) to monthly equivalent (/12).
    Returns 0 if no sconto applicable to monthly bill."""
    sconti = o.get("sconti") or []
    total = 0.0
    for s in sconti:
        for p in s.get("prezzi", []):
            prezzo = _f(p.get("prezzo"))
            if prezzo is None:
                continue
            um = p.get("unita_misura")
            if um == "01":
                total += prezzo / 12  # spread over year
            elif um == "02":
                total += prezzo / 12  # €/anno → monthly
    return total


def _stima_mensile_eur(o, axis):
    """Stima mensile bolletta per consumo standard papernest.
    Formula full ARERA da xlsx. Comprende materia + trasporto + oneri +
    imposte + sconto + IVA. Per variabili: f1 = spread (su PUN/PSV)."""
    f1 = _f(o.get("F1"))
    ccv = _f(o.get("CCV"), default=0.0)
    if f1 is None:
        return None
    tipo = (o.get("tipo") or "").lower()
    is_var = tipo in {"variabile", "variabile_indicizzato"}
    sconto_m = _sconto_monthly_eur(o)
    if axis == "luce":
        kwh = LUCE_KWH_M
        kw = LUCE_KW_DEFAULT
        prezzo_eff = (PUN_AVG_EUR_KWH + f1) if is_var else f1
        quota_fissa = ccv / 12
        materia = quota_fissa + prezzo_eff * kwh * LUCE_PERDITE_RETE
        trasporto = LUCE_TIT_FIXED + LUCE_TIT_POWER * kw + kwh * LUCE_TIT_ENERGY
        oneri = kwh * LUCE_ONERI_CENT_KWH / 100
        imposte = max(0, kwh - LUCE_KWH_ESENTI) * LUCE_ACCISE_KWH
        sub = materia + trasporto + oneri + imposte - sconto_m
        iva = sub * 0.10
        return round(sub + iva, 2)
    if axis == "gas":
        smc = GAS_SMC_M
        prezzo_eff = (PSV_AVG_EUR_SMC + f1) if is_var else f1
        quota_fissa = ccv / 12
        materia = quota_fissa + prezzo_eff * smc
        trasporto = GAS_QUOTA_TRASP_FIXED + GAS_QUOTA_TRASP_VAR * smc
        oneri = GAS_ONERI_VAR * smc
        imposte = _gas_imposte_smc_m(smc)
        cons_part = (prezzo_eff * smc) + GAS_QUOTA_TRASP_VAR * smc + oneri + imposte
        iva_fisso = (quota_fissa + GAS_QUOTA_TRASP_FIXED - sconto_m) * 0.22
        iva_cons_10 = (min(smc, 40) / smc) * cons_part * 0.10
        iva_cons_22 = (max(0, smc - 40) / smc) * cons_part * 0.22
        iva = iva_fisso + iva_cons_10 + iva_cons_22
        sub = materia + trasporto + oneri + imposte - sconto_m
        return round(sub + iva, 2)
    # tariffa-axis fallback: use luce formula
    return _stima_mensile_eur({**o, "tipo": tipo or "fisso"}, "luce")


def pick_top(offerte, axis):
    """Commodity-axis (luce/gas): best fisso + best variabile.
    Tariffa-axis (prezzo-fisso/prezzo-variabile): top 2 cheapest from filtered pool
    (both same tipo); fed into the same `top_fisso`/`top_var` slots so the
    downstream renderer is uniform."""
    scored = [
        (o, _stima_mensile_eur(o, axis if axis in ("luce", "gas") else o.get("commodity", "luce")))
        for o in offerte
    ]
    if axis in ("luce", "gas"):
        fissi = sorted([(o, p) for o, p in scored if (o.get("tipo") or "").lower() == "fisso" and p is not None], key=lambda x: x[1])
        vari = sorted([(o, p) for o, p in scored if (o.get("tipo") or "").lower() in {"variabile", "variabile_indicizzato"} and p is not None], key=lambda x: x[1])
        top_fisso = fissi[0][0] if fissi else None
        top_var = vari[0][0] if vari else None
        top_fisso_price = fissi[0][1] if fissi else None
        top_var_price = vari[0][1] if vari else None
    else:
        srt = sorted([(o, p) for o, p in scored if p is not None], key=lambda x: x[1])
        top_fisso = srt[0][0] if srt else None
        top_var = srt[1][0] if len(srt) > 1 else None
        top_fisso_price = srt[0][1] if srt else None
        top_var_price = srt[1][1] if len(srt) > 1 else None
    excluded_ids = {id(top_fisso), id(top_var)}
    remaining = [o for o in offerte if id(o) not in excluded_ids]
    return {"top_fisso": top_fisso, "top_var": top_var, "top_fisso_price": top_fisso_price, "top_var_price": top_var_price}, remaining


def render_offer_card(o, axis, master, idx, is_open=False):
    sub = load("_offer_card.html")
    tipo_norm = (o.get("tipo") or "").lower()
    is_var = tipo_norm in {"variabile", "variabile_indicizzato"}
    tipo_label = "Variabile" if is_var else "Fisso"
    tipo_var_flag = " var" if is_var else ""
    tipo_data = "variabile" if is_var else "fisso"
    durata = o.get("durata_mesi") or "—"
    durata_label = f"{durata}m" if str(durata).isdigit() else str(durata)
    nome = (o.get("nome") or "").title()
    price_axis = axis if axis in ("luce", "gas") else o.get("commodity", "luce")
    unit_label = PRICE_UNIT_MAP.get(price_axis, "€/kWh")
    index_label = INDEX_LABEL_MAP.get(price_axis, "PUN")
    sub_text = "Tariffa fissa" if tipo_label == "Fisso" else f"Indicizzata {index_label}"
    price = _stima_mensile_eur(o, price_axis)
    price_str = f"{price:.2f}".replace(".", ",") if price else "—"
    f1 = o.get("F1") or "—"
    ccv = o.get("CCV") or "—"
    cod = o.get("cod_offerta") or "—"
    specs_rows = (
        f"<tr><th>Prezzo {unit_label}</th><td>{f1} {unit_label} ({tipo_label.lower()} {durata_label})</td></tr>"
        f"<tr><th>CCV (quota fissa)</th><td>{ccv} €/anno</td></tr>"
        f"<tr><th>Durata blocco</th><td>{durata_label}</td></tr>"
        f"<tr><th>Codice offerta ARERA</th><td style=\"font-size:11px;color:var(--pvf-subtle)\">{cod}</td></tr>"
        f"<tr><th>Mercato</th><td>Libero · Domestico</td></tr>"
    )
    cond = (
        f"corrispettivo della materia prima in {unit_label} bloccato per {durata_label}."
        if tipo_label == "Fisso"
        else f"corrispettivo legato al {index_label} mensile più lo spread previsto dall'offerta."
    )
    domain = master["sito_web"].replace("https://", "").replace("http://", "").replace("www.", "")
    hub_offerte_url = master["url_papernest_brand_hub"].rstrip("/") + "/offerte/"
    sconti = o.get("sconti") or []
    sconto_block = render_sconto_block(sconti)
    is_partner = bool(master.get("partner_papernest"))
    if is_partner:
        partner_note = " — siamo intermediario autorizzato e ti aiutiamo gratis nell'attivazione"
        non_partner_label = f"papernest è partner autorizzato di {master['nome_brand']}"
    else:
        partner_note = " — il nostro consulente ti aiuta a confrontare e scegliere l'offerta migliore"
        non_partner_label = f"papernest non è partner di {master['nome_brand']}"
    vars_card = {
        "TIPO_DATA": tipo_data,
        "TIPO_VAR_FLAG": tipo_var_flag,
        "TIPO_LABEL": tipo_label,
        "DURATA_LABEL": durata_label,
        "OFFERTA_NOME": nome,
        "OFFERTA_SUB": sub_text,
        "OFFERTA_PRICE": price_str,
        "CONSUMO_RIF": CONSUMO_RIF.get(price_axis, "consumo medio"),
        "SPECS_ROWS": specs_rows,
        "SCONTO_BLOCK": sconto_block,
        "CONDIZIONI_TXT": cond,
        "URL_OFFERTA_UFFICIALE": master["url_offerte_ufficiale"],
        "FORNITORE_DOMAIN": domain,
        "HUB_OFFERTE_URL": hub_offerte_url,
        "FORNITORE_BRAND": master["nome_brand"],
        "PARTNER_NOTE": partner_note,
    }
    out = substitute(sub, vars_card)
    # Override the non-partner sentence (partner-aware)
    out = out.replace(f"papernest non è partner di {master['nome_brand']}", non_partner_label)
    return out


SCONTO_TIPO_NARRATIVE = {
    "01": "Sconto applicato direttamente sul prezzo €/kWh o €/Smc dell'offerta. Riduce il costo della componente materia in bolletta.",
    "02": "Sconto applicato sul totale fattura. Riduce l'importo finale della bolletta dopo IVA.",
    "03": "Credito una tantum erogato in bolletta. Si applica una sola volta come bonus di benvenuto o promozionale.",
}


def render_sconto_block(sconti):
    """Render sconti list as HTML block with narrative context. Empty string if no sconti."""
    if not sconti:
        return ""
    rows = []
    tipologie_seen = set()
    for s in sconti:
        nome = s.get("nome") or "Sconto"
        descr = s.get("descrizione") or ""
        prezzi = s.get("prezzi") or []
        amounts = []
        for p in prezzi:
            pz = _f(p.get("prezzo"))
            um = p.get("unita_label") or p.get("unita_misura") or ""
            tip = p.get("tipologia") or ""
            if tip:
                tipologie_seen.add(tip)
            if pz is not None:
                pz_str = f"{pz:.2f}".replace(".", ",")
                amounts.append(f"{pz_str} {um}".strip())
        amount_str = " · ".join(amounts) if amounts else "—"
        if nome and descr and nome.strip().lower() != descr.strip().lower():
            label = f"<strong>{nome}</strong> — {descr}"
        else:
            label = f"<strong>{nome}</strong>"
        rows.append(f"<li>{label}: <span class='pvf-sconto-amt'>{amount_str}</span></li>")
    # Narrative: pick first matching tipologia, or fallback generic.
    narrative = ""
    for tip in ("01", "02", "03"):
        if tip in tipologie_seen:
            narrative = SCONTO_TIPO_NARRATIVE[tip]
            break
    if not narrative:
        narrative = "Bonus o sconto promozionale legato all'offerta. Applicabile alle condizioni indicate dal fornitore."
    return (
        '<div class="pvf-sconto"><h4>Sconto applicato</h4>'
        f'<p class="pvf-sconto-narr">{narrative}</p>'
        '<ul>'
        + "".join(rows)
        + "</ul></div>"
    )


def render_review_card(rev):
    sub = load("_review_card.html")
    plat = (rev.get("platform") or "").lower()
    plat_class = {"reddit": "reddit", "youtube": "yt", "x": "x", "facebook": "fb"}.get(plat, "reddit")
    plat_label = {"reddit": "Reddit", "youtube": "YouTube", "x": "X (Twitter)", "facebook": "Facebook"}.get(plat, plat.title())
    author = rev.get("author") or ""
    url = rev.get("url") or "#"
    if not url or url == "None":
        url = "#"
    return substitute(sub, {
        "PLATFORM_CLASS": plat_class,
        "PLATFORM_LABEL": plat_label,
        "AUTHOR_LINE": author,
        "VERBATIM": (rev.get("verbatim") or "").replace('"', "'"),
        "REVIEW_URL": url,
    })


def build_intro(master, offerte_filtered, top, axis, seo, italy_my, picker):
    """Intro: paragrafo descrittivo (cosa contiene pagina) + 2 bullet top pick
    (plain easy) + accordion 'Come calcoliamo le stime'. NO H1 (WP inietta).
    Tail: $IT_NRJ0_no_foto_menu_mobile$."""
    brand = master["nome_brand"]
    axis_label = AXIS_LABEL_MAP[axis]
    brand_hub_path = master["url_papernest_brand_hub"]
    brand_hub = "https://www.papernest.it" + brand_hub_path
    index_label = INDEX_LABEL_MAP.get(axis, "PUN")
    unit = UNIT_CONSUMO_MAP.get(axis, "kWh")
    tf = top.get("top_fisso") or {}
    tv = top.get("top_var") or {}
    tf_price = top.get("top_fisso_price")
    tv_price = top.get("top_var_price")
    tf_price_str = f"{tf_price:.2f}".replace(".", ",") if tf_price else "—"
    tv_price_str = f"{tv_price:.2f}".replace(".", ",") if tv_price else "—"
    tf_nome = (tf.get("nome") or "—").title()
    tv_nome = (tv.get("nome") or "—").title()
    tf_durata = tf.get("durata_mesi") or "12"
    tv_durata = tv.get("durata_mesi") or "12"

    if axis in ("luce", "gas"):
        brand_link = f"<a href=\"{brand_hub}\" rel=\"noopener\">{brand}</a>"
        comparator_link = "<a href=\"https://www.papernest.it/luce-gas/risultati-preventivo/\">comparatore</a>"
        para1 = picker.pick("intro_paragraph", placeholders={
            "AXIS": axis_label,
            "BRAND": brand,
            "BRAND_LEGAL": master["nome_legale"],
            "BRAND_LINK": brand_link,
            "COMPARATOR_LINK": comparator_link,
            "ITALY_MY": italy_my,
            "UNIT": unit,
        })
        top_label_1 = "fisso"
        top_label_2 = "variabile"
        tf_blurb = f"prezzo bloccato {tf_durata} mesi"
        tv_blurb = f"indicizzato {index_label}, durata {tv_durata} mesi"
    else:
        tipo_word = "fisso" if axis == "prezzo-fisso" else "variabile"
        contro_word = "variabile" if axis == "prezzo-fisso" else "fisso"
        para1 = (
            f"Su questa pagina trovi tutte le offerte di "
            f"<a href=\"{brand_hub}\" rel=\"noopener\">{brand}</a> a prezzo {tipo_word} (luce + gas) attive sul mercato libero, "
            f"confrontate offerta per offerta con prezzo, durata, codice ARERA e link al sito ufficiale del fornitore. "
            f"Sotto trovi i due top pick del mese, la dashboard completa, la spiegazione di come funziona il prezzo {tipo_word}, "
            f"la timeline cambio fornitore, voltura/subentro/allaccio, i numeri verde e i commenti reali. "
            f"Per capire quando conviene il prezzo {contro_word} leggi la guida "
            f"<a href=\"https://www.papernest.it/luce-gas/guida/meglio-prezzo-fisso-indicizzato/\">prezzo fisso o indicizzato</a>."
        )
        top_label_1 = "1ª scelta"
        top_label_2 = "2ª scelta"
        tf_blurb = f"durata {tf_durata} mesi"
        tv_blurb = f"durata {tv_durata} mesi"

    intro = substitute(load("01_intro.html"), {
        "INTRO_PARA_1": para1,
        "TOP_LABEL_1": top_label_1,
        "TOP_LABEL_2": top_label_2,
        "TOPPICK_FISSO_NOME": tf_nome,
        "TOPPICK_FISSO_PRICE": tf_price_str,
        "TOPPICK_FISSO_BLURB": tf_blurb,
        "TOPPICK_VAR_NOME": tv_nome,
        "TOPPICK_VAR_PRICE": tv_price_str,
        "TOPPICK_VAR_BLURB": tv_blurb,
        "ARERA_DATE": "$IT_today_date$",
        "CTA_INTRO": render_ppn_cta(axis),
    })
    return intro


def build_dashboard(master, offerte_remaining, axis, picker, italy_my):
    total_rem = len(offerte_remaining)
    n_fisso_rem = sum(1 for o in offerte_remaining if (o.get("tipo") or "").lower() == "fisso")
    n_var_rem = total_rem - n_fisso_rem
    cards = [render_offer_card(o, axis, master, i, is_open=False) for i, o in enumerate(offerte_remaining)]
    h2 = picker.pick("h2_dashboard", placeholders={
        "AXIS": AXIS_LABEL_MAP[axis],
        "BRAND": master["nome_brand"],
        "ITALY_MY": italy_my,
    })
    return substitute(load("03_dashboard_accordion.html"), {
        "FORNITORE_BRAND": master["nome_brand"],
        "AXIS_LABEL": AXIS_LABEL_MAP[axis],
        "TOTAL_OFFERTE_REMAINING": str(total_rem),
        "N_FISSO_REMAINING": str(n_fisso_rem),
        "N_VAR_REMAINING": str(n_var_rem),
        "PRICE_UNIT_LABEL": PRICE_UNIT_MAP.get(axis, "€/kWh o €/Smc"),
        "CONSUMO_RIF_FULL": CONSUMO_RIF_FULL.get(axis, "consumo medio annuale"),
        "OFFER_CARDS_LOOP": "\n".join(cards),
        "H2_DASHBOARD": h2,
    })


def build_fv(master, offerte_filtered, top, axis, picker):
    n_fisso = sum(1 for o in offerte_filtered if (o.get("tipo") or "").lower() == "fisso")
    n_var = len(offerte_filtered) - n_fisso
    h2 = picker.pick("h2_fv", placeholders={
        "AXIS": AXIS_LABEL_MAP[axis],
        "BRAND": master["nome_brand"],
        "INDEX": INDEX_LABEL_MAP.get(axis, "PUN"),
    })
    return substitute(load("04_fisso_variabile.html"), {
        "FORNITORE_BRAND": master["nome_brand"],
        "AXIS_LABEL": AXIS_LABEL_MAP[axis],
        "PRICE_UNIT_LABEL": PRICE_UNIT_MAP.get(axis, "€/kWh o €/Smc"),
        "INDEX_LABEL": INDEX_LABEL_MAP.get(axis, "PUN"),
        "INDEX_SLUG": INDEX_SLUG_MAP.get(axis, "pun"),
        "N_FISSO": str(n_fisso),
        "N_VAR": str(n_var),
        "H2_FV": h2,
    })


def _slug_hub(master):
    """Last URL segment of brand_hub_path: 'a2a', 'eni-plenitude', etc.
    Used for URL build like /fornitori-energia-elettrica/{slug_hub}/voltura/."""
    return master["url_papernest_brand_hub"].strip("/").rsplit("/", 1)[-1]


def build_timeline(master, axis, picker):
    distrib = "E-Distribuzione" if axis == "luce" else ("Italgas" if axis == "gas" else "distributore locale")
    app_name = master.get("app_name") or ("MyA2A" if master["slug"] == "a2a" else f"My{master['nome_brand']}")
    domain = master["sito_web"].replace("https://", "").replace("http://", "").replace("www.", "")
    h2 = picker.pick("h2_timeline", placeholders={
        "BRAND": master["nome_brand"],
        "AXIS": AXIS_LABEL_MAP[axis],
    })
    intro = picker.pick("intro_paragraph_timeline", placeholders={
        "BRAND": master["nome_brand"],
        "AXIS": AXIS_LABEL_MAP[axis],
    })
    return substitute(load("05_timeline_cambio.html"), {
        "FORNITORE_BRAND": master["nome_brand"],
        "FORNITORE_SLUG_HUB": _slug_hub(master),
        "AXIS_LABEL": AXIS_LABEL_MAP[axis],
        "N_FISSO": "—",
        "N_VAR": "—",
        "FORNITORE_DOMAIN": domain,
        "POD_LABEL": POD_LABEL_MAP.get(axis, "POD o PDR"),
        "POD_LEN": POD_LEN_MAP.get(axis, "14"),
        "NUMERO_VERDE_NUOVI": master.get("numero_verde_nuovi", "—"),
        "APP_NAME": app_name,
        "DISTRIBUTORE_ESEMPIO": distrib,
        "H2_TIMELINE": h2,
        "INTRO_TIMELINE": intro,
    })


def build_vsa(master, axis, picker):
    h2 = picker.pick("h2_vsa", placeholders={
        "AXIS": AXIS_LABEL_MAP[axis],
        "BRAND": master["nome_brand"],
    })
    intro = picker.pick("intro_paragraph_vsa", placeholders={
        "AXIS": AXIS_LABEL_MAP[axis],
        "BRAND": master["nome_brand"],
    })
    return substitute(load("06_vsa.html"), {
        "FORNITORE_BRAND": master["nome_brand"],
        "FORNITORE_SLUG_HUB": _slug_hub(master),
        "AXIS_LABEL": AXIS_LABEL_MAP[axis],
        "POD_LABEL": POD_LABEL_MAP.get(axis, "POD"),
        "POTENZA_DEFAULT": POTENZA_DEFAULT,
        "H2_VSA": h2,
        "INTRO_VSA": intro,
    })


def build_nv(master, axis, picker):
    distrib = "E-Distribuzione" if axis == "luce" else ("Italgas" if axis == "gas" else "distributore locale")
    h2 = picker.pick("h2_numero_verde", placeholders={
        "BRAND": master["nome_brand"],
    })
    intro = picker.pick("intro_paragraph_numero_verde", placeholders={
        "BRAND": master["nome_brand"],
        "BRAND_LEGAL": master["nome_legale"],
    })
    return substitute(load("07_numero_verde.html"), {
        "FORNITORE_BRAND": master["nome_brand"],
        "FORNITORE_LEGALE": master["nome_legale"],
        "AXIS_LABEL": AXIS_LABEL_MAP[axis],
        "NUMERO_VERDE_CLIENTI": master.get("numero_verde_clienti", "—"),
        "NUMERO_VERDE_NUOVI": master.get("numero_verde_nuovi", "—"),
        "NUMERO_VERDE_BUSINESS": master.get("numero_verde_business", "—"),
        "NUMERO_GUASTI": master.get("numero_guasti", "—"),
        "ORARI_CLIENTI": master.get("orari_clienti", "Lun-Ven 8-22 · Sab 8-18"),
        "ORARI_NUOVI": master.get("orari_nuovi", "Lun-Ven 8-21 · Sab 9-18"),
        "ORARI_BUSINESS": master.get("orari_business", "Lun-Ven 9-19"),
        "PEC_FORNITORE": master.get("pec", "—"),
        "DISTRIBUTORE_ESEMPIO": distrib,
        "H2_NV": h2,
        "INTRO_NV": intro,
    })


def build_carousel(master, reviews, axis, picker):
    cards = [render_review_card(r) for r in reviews.get("reviews", [])]
    h2 = picker.pick("h2_carousel", placeholders={
        "BRAND": master["nome_brand"],
    })
    intro = picker.pick("intro_paragraph_carousel", placeholders={
        "BRAND": master["nome_brand"],
        "BRAND_LEGAL": master["nome_legale"],
    })
    return substitute(load("08_carousel_commenti.html"), {
        "FORNITORE_BRAND": master["nome_brand"],
        "FORNITORE_LEGALE": master["nome_legale"],
        "REVIEW_CARDS_LOOP": "\n".join(cards) if cards else "<!-- no reviews -->",
        "REVIEW_COUNT": str(len(cards)),
        "CTA_END": render_ppn_cta(axis),
        "H2_CAROUSEL": h2,
        "INTRO_CAROUSEL": intro,
    })


def main():
    ap = argparse.ArgumentParser(description="B3 assemble — main builder")
    ap.add_argument("--fornitore", required=True)
    ap.add_argument("--axis", required=True, choices=["luce", "gas", "prezzo-fisso", "prezzo-variabile"],
                    help="luce/gas active. prezzo-fisso/prezzo-variabile dormant (kept for future use).")
    ap.add_argument("--master", required=True)
    ap.add_argument("--offerte", required=True)
    ap.add_argument("--reviews", required=True)
    ap.add_argument("--seo", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--italy-mese-anno", default=None, help="es. 'maggio 2026'. Default = now.")
    args = ap.parse_args()

    italy_my = args.italy_mese_anno or _today_italian_my()
    master = json.loads(Path(args.master).read_text())[args.fornitore]
    offerte_data = json.loads(Path(args.offerte).read_text())
    reviews = json.loads(Path(args.reviews).read_text())
    seo = json.loads(Path(args.seo).read_text())

    offerte_filtered = filter_offerte(offerte_data, args.axis)
    if not offerte_filtered:
        print(f"ERROR: no offerte found for {args.fornitore}/{args.axis}", file=sys.stderr)
        sys.exit(1)
    top, remaining = pick_top(offerte_filtered, args.axis)

    picker = WordingPicker(WORDING_LIB, WORDING_STATE, args.fornitore, args.axis)

    intro_html = build_intro(master, offerte_filtered, top, args.axis, seo, italy_my, picker)
    dashboard_html = build_dashboard(master, remaining if remaining else offerte_filtered, args.axis, picker, italy_my)
    fv_html = build_fv(master, offerte_filtered, top, args.axis, picker)
    timeline_html = build_timeline(master, args.axis, picker)
    vsa_html = build_vsa(master, args.axis, picker)
    nv_html = build_nv(master, args.axis, picker)
    carousel_html = build_carousel(master, reviews, args.axis, picker)

    master_styles = load("00_master_styles.html")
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
        "url": f"https://www.papernest.it/luce-gas/fornitori-energia-elettrica/{master.get('page_slug', args.fornitore)}/offerte/{args.axis}/",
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
            "total_offerte_axis": len(offerte_filtered),
            "n_fisso": sum(1 for o in offerte_filtered if (o.get("tipo") or "").lower() == "fisso"),
            "n_variabile": len(offerte_filtered) - sum(1 for o in offerte_filtered if (o.get("tipo") or "").lower() == "fisso"),
            "top_fisso": (top.get("top_fisso") or {}).get("nome"),
            "top_variabile": (top.get("top_var") or {}).get("nome"),
        },
    }
    (out / "metadata.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False))
    print(f"Assembled {args.fornitore}/{args.axis} → {out}")
    print(f"  - codice_intro.html ({len(codice_intro)} chars)")
    print(f"  - codice_testo.html ({len(codice_testo)} chars)")
    print(f"  - metadata.json")


if __name__ == "__main__":
    main()
