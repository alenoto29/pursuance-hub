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

INDEX_LABEL_MAP = {"luce": "PUN", "gas": "PSV"}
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
PPN_CTA_DOUBLE_TPL = (
    '<ppn-cta-block-double class="show-call-opened" style="--primary-color: #5A52FF; --cta-txt-color: white; --cta-hover-color: #5A52FF; --cta-bg-color: #00C5AF;" type="default" picture-url="" first-cta-active-mode="call" '
    'text-title="Chiama Papernest e attiva la migliore offerta {AXIS_TEXT} del momento per risparmiare in bolletta!" '
    'compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="$IT_CTA_Stars$" info-hover-text="$IT_CTA_Info_Hover_Text$" '
    'first-cta-text="02 94 75 68 03" first-cta-href="tel:0294756803" first-cta-icon="phone" first-cta-color="custom" first-cta-custom-color="#00C5AF" first-cta-custom-color-hover="#5A52FF" '
    'second-cta-text="Fatti Richiamare" second-cta-color="primary" second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" second-cta-app-icon="computer" second-cta-is-wcb="true" second-cta-app-is-wcb="true" '
    'info-direction="reverse" active-mode="call">$IT_CTA_Testo$</ppn-cta-block-double>\n'
    '<ppn-cta-block-double class="show-call-closed" style="--primary-color: #5A52FF; --cta-txt-color: white; --cta-hover-color: #5A52FF; --cta-bg-color: #00C5AF;" type="default" picture-url="" '
    'text-title="Chiama Papernest e attiva la migliore offerta {AXIS_TEXT} del momento per risparmiare in bolletta!" '
    'compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="$IT_CTA_Stars$" info-hover-text="$IT_CTA_Info_Hover_Text$" '
    'first-cta-icon="computer" first-cta-color="custom" first-cta-custom-color="#00C5AF" first-cta-custom-color-hover="#5A52FF" '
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
    if axis in ("luce", "gas"):
        return [o for o in rows if (o.get("commodity") or "").lower() == axis]
    if axis == "prezzo-fisso":
        return [o for o in rows if (o.get("tipo") or "").lower() == "fisso"]
    if axis == "prezzo-variabile":
        return [o for o in rows if (o.get("tipo") or "").lower() in {"variabile", "variabile_indicizzato"}]
    return []


def _stima_mensile_eur(o, axis):
    """Quick price estimate per mese basato su consumo riferimento."""
    f1 = o.get("F1")
    ccv = o.get("CCV")
    try:
        f1f = float(str(f1).replace(",", ".")) if f1 and f1 != "—" else None
        ccvf = float(str(ccv).replace(",", ".")) if ccv and ccv != "—" else 100.0
    except (ValueError, TypeError):
        return None
    if f1f is None:
        return None
    consumo_anno = 2700 if axis == "luce" else 1400
    consumo_mese = consumo_anno / 12
    energia = consumo_mese * f1f
    quota_fissa = ccvf / 12
    return round(energia + quota_fissa, 2)


def pick_top(offerte, axis):
    """Commodity-axis (luce/gas): best fisso + best variabile.
    Tariffa-axis (prezzo-fisso/prezzo-variabile): top 2 cheapest from filtered pool
    (both same tipo); fed into the same `top_fisso`/`top_var` slots so the
    downstream renderer is uniform."""
    price_axis = axis if axis in ("luce", "gas") else "luce"
    scored = [(o, _stima_mensile_eur(o, price_axis)) for o in offerte]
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
    tipo_label = "Variabile" if tipo_norm in {"variabile", "variabile_indicizzato"} else "Fisso"
    tipo_var_flag = " var" if tipo_norm in {"variabile", "variabile_indicizzato"} else ""
    durata = o.get("durata_mesi") or "—"
    durata_label = f"{durata}m" if str(durata).isdigit() else str(durata)
    nome = (o.get("nome") or "").title()
    sub_text = "Tariffa fissa" if tipo_label == "Fisso" else f"Indicizzata {INDEX_LABEL_MAP[axis if axis in INDEX_LABEL_MAP else 'luce']}"
    price = _stima_mensile_eur(o, axis if axis in ("luce", "gas") else "luce")
    price_str = f"{price:.2f}".replace(".", ",") if price else "—"
    f1 = o.get("F1") or "—"
    ccv = o.get("CCV") or "—"
    cod = o.get("cod_offerta") or "—"
    specs_rows = (
        f"<tr><th>Prezzo {PRICE_UNIT_MAP.get(axis, '€/kWh')}</th><td>{f1} {PRICE_UNIT_MAP.get(axis, '€/kWh')} ({tipo_label.lower()} {durata_label})</td></tr>"
        f"<tr><th>CCV (quota fissa)</th><td>{ccv} €/anno</td></tr>"
        f"<tr><th>Durata blocco</th><td>{durata_label}</td></tr>"
        f"<tr><th>Codice offerta ARERA</th><td style=\"font-size:11px;color:var(--pvf-subtle)\">{cod}</td></tr>"
        f"<tr><th>Mercato</th><td>Libero · Domestico</td></tr>"
    )
    cond = (
        f"prezzo {PRICE_UNIT_MAP.get(axis, '€/kWh')} bloccato {durata_label}, no indicizzazione."
        if tipo_label == "Fisso"
        else f"prezzo legato a {INDEX_LABEL_MAP.get(axis, 'PUN')} mensile + spread fisso. Indicizzazione automatica."
    )
    domain = master["sito_web"].replace("https://", "").replace("http://", "").replace("www.", "")
    hub_offerte_url = master["url_papernest_brand_hub"].rstrip("/") + "/offerte/"
    vars_card = {
        "TIPO_VAR_FLAG": tipo_var_flag,
        "TIPO_LABEL": tipo_label,
        "DURATA_LABEL": durata_label,
        "OFFERTA_NOME": nome,
        "OFFERTA_SUB": sub_text,
        "OFFERTA_PRICE": price_str,
        "CONSUMO_RIF": CONSUMO_RIF.get(axis, "consumo medio"),
        "SPECS_ROWS": specs_rows,
        "CONDIZIONI_TXT": cond,
        "URL_OFFERTA_UFFICIALE": master["url_offerte_ufficiale"],
        "FORNITORE_DOMAIN": domain,
        "HUB_OFFERTE_URL": hub_offerte_url,
    }
    return substitute(sub, vars_card)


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


def build_intro(master, offerte_filtered, top, axis, seo, italy_my):
    h1 = seo["h1"].replace("{ITALY_MESE_ANNO}", italy_my)
    n_fisso = sum(1 for o in offerte_filtered if (o.get("tipo") or "").lower() == "fisso")
    n_var = len(offerte_filtered) - n_fisso
    total = len(offerte_filtered)
    brand = master["nome_brand"]
    axis_label = AXIS_LABEL_MAP[axis]
    consumo_rif = CONSUMO_RIF_FULL.get(axis, "consumo medio annuale")
    price_unit = PRICE_UNIT_MAP.get(axis, "€/kWh")
    index_label = INDEX_LABEL_MAP.get(axis, "PUN")
    index_slug = INDEX_SLUG_MAP.get(axis, "pun")
    brand_hub = master["url_papernest_brand_hub"]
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
    tf_f1 = str(tf.get("F1", "—"))
    tv_f1 = str(tv.get("F1", "—"))
    tf_ccv = str(tf.get("CCV", "—"))

    if axis in ("luce", "gas"):
        para1 = (
            f"A {italy_my}, <a href=\"{brand_hub}\" rel=\"noopener\">{brand}</a> ha {total} offerte {axis_label} "
            f"sul mercato libero: {n_fisso} a prezzo fisso e {n_var} a prezzo variabile. "
            f"I prezzi che leggi qui sotto vengono dal portale ARERA, stimati per un consumo medio di {consumo_rif}."
        )
        para2 = (
            f"Tra tutte, due si distinguono. Il <strong>top pick fisso</strong> è <strong>{tf_nome}</strong> a circa "
            f"<strong>{tf_price_str} € al mese</strong>: prezzo bloccato {tf_durata} mesi a {tf_f1} {price_unit}, "
            f"CCV {tf_ccv} €/anno. Se preferisci inseguire il "
            f"<a href=\"https://www.papernest.it/luce-gas/mercato-energetico/{index_slug}/\">{index_label}</a>, il "
            f"<strong>top pick variabile</strong> è <strong>{tv_nome}</strong> a circa "
            f"<strong>{tv_price_str} € al mese</strong>: indicizzata con spread {tv_f1} {price_unit}, "
            f"durata {tv_durata} mesi."
        )
    else:
        # tariffa-axis
        tipo_word = "fisso" if axis == "prezzo-fisso" else "variabile"
        contro_anchor = "prezzo-variabile" if axis == "prezzo-fisso" else "prezzo-fisso"
        contro_word = "variabile" if axis == "prezzo-fisso" else "fisso"
        para1 = (
            f"A {italy_my}, <a href=\"{brand_hub}\" rel=\"noopener\">{brand}</a> ha {total} offerte a prezzo {tipo_word} "
            f"sul mercato libero (luce + gas). I prezzi qui sotto vengono dal portale ARERA, stimati per un consumo medio di "
            f"{CONSUMO_RIF_FULL['luce']} per la luce e {CONSUMO_RIF_FULL['gas']} per il gas."
        )
        para2 = (
            f"Tra tutte, le due più convenienti per consumi medi sono <strong>{tf_nome}</strong> a circa "
            f"<strong>{tf_price_str} € al mese</strong> ({tf_f1} {price_unit}, durata {tf_durata} mesi) e "
            f"<strong>{tv_nome}</strong> a circa <strong>{tv_price_str} € al mese</strong> ({tv_f1} {price_unit}, "
            f"durata {tv_durata} mesi). Se ti interessa l'altra metà del mercato, vedi le offerte a "
            f"<a href=\"https://www.papernest.it/luce-gas/compara/offerte-luce/{contro_anchor}/\">prezzo {contro_word}</a>."
        )

    intro = substitute(load("01_intro.html"), {
        "H1": h1,
        "INTRO_PARA_1": para1,
        "INTRO_PARA_2": para2,
        "ARERA_DATE": "4 maggio 2026",
        "CTA_INTRO": render_ppn_cta(axis),
    })
    return intro


def build_dashboard(master, offerte_remaining, axis):
    total_rem = len(offerte_remaining)
    cards = [render_offer_card(o, axis, master, i, is_open=False) for i, o in enumerate(offerte_remaining)]
    return substitute(load("03_dashboard_accordion.html"), {
        "FORNITORE_BRAND": master["nome_brand"],
        "AXIS_LABEL": AXIS_LABEL_MAP[axis],
        "TOTAL_OFFERTE_REMAINING": str(total_rem),
        "PRICE_UNIT_LABEL": PRICE_UNIT_MAP.get(axis, "€/kWh"),
        "CONSUMO_RIF_FULL": CONSUMO_RIF_FULL.get(axis, "consumo medio annuale"),
        "OFFER_CARDS_LOOP": "\n".join(cards),
    })


def build_fv(master, offerte_filtered, top, axis):
    n_fisso = sum(1 for o in offerte_filtered if (o.get("tipo") or "").lower() == "fisso")
    n_var = len(offerte_filtered) - n_fisso
    return substitute(load("04_fisso_variabile.html"), {
        "FORNITORE_BRAND": master["nome_brand"],
        "AXIS_LABEL": AXIS_LABEL_MAP[axis],
        "PRICE_UNIT_LABEL": PRICE_UNIT_MAP.get(axis, "€/kWh"),
        "INDEX_LABEL": INDEX_LABEL_MAP.get(axis, "PUN"),
        "INDEX_SLUG": INDEX_SLUG_MAP.get(axis, "pun"),
        "N_FISSO": str(n_fisso),
        "N_VAR": str(n_var),
    })


def build_timeline(master, axis):
    distrib = "E-Distribuzione" if axis == "luce" else "Italgas"
    app_name = "MyA2A" if master["slug"] == "a2a" else f"My{master['nome_brand']}"
    domain = master["sito_web"].replace("https://", "").replace("http://", "").replace("www.", "")
    return substitute(load("05_timeline_cambio.html"), {
        "FORNITORE_BRAND": master["nome_brand"],
        "AXIS_LABEL": AXIS_LABEL_MAP[axis],
        "N_FISSO": "—",
        "N_VAR": "—",
        "FORNITORE_DOMAIN": domain,
        "POD_LABEL": POD_LABEL_MAP.get(axis, "POD"),
        "POD_LEN": POD_LEN_MAP.get(axis, "14"),
        "NUMERO_VERDE_NUOVI": master.get("numero_verde_nuovi", "—"),
        "APP_NAME": app_name,
        "DISTRIBUTORE_ESEMPIO": distrib,
    })


def build_vsa(master, axis):
    return substitute(load("06_vsa.html"), {
        "FORNITORE_BRAND": master["nome_brand"],
        "AXIS_LABEL": AXIS_LABEL_MAP[axis],
        "POD_LABEL": POD_LABEL_MAP.get(axis, "POD"),
        "POTENZA_DEFAULT": POTENZA_DEFAULT,
    })


def build_nv(master, axis):
    distrib = "E-Distribuzione" if axis == "luce" else "Italgas"
    return substitute(load("07_numero_verde.html"), {
        "FORNITORE_BRAND": master["nome_brand"],
        "FORNITORE_LEGALE": master["nome_legale"],
        "AXIS_LABEL": AXIS_LABEL_MAP[axis],
        "NUMERO_VERDE_CLIENTI": master.get("numero_verde_clienti", "—"),
        "NUMERO_VERDE_NUOVI": master.get("numero_verde_nuovi", "—"),
        "NUMERO_VERDE_BUSINESS": master.get("numero_verde_business", "—"),
        "NUMERO_GUASTI": master.get("numero_guasti", "—"),
        "PEC_FORNITORE": master.get("pec", "—"),
        "DISTRIBUTORE_ESEMPIO": distrib,
    })


def build_carousel(master, reviews, axis):
    cards = [render_review_card(r) for r in reviews.get("reviews", [])]
    return substitute(load("08_carousel_commenti.html"), {
        "FORNITORE_BRAND": master["nome_brand"],
        "FORNITORE_LEGALE": master["nome_legale"],
        "REVIEW_CARDS_LOOP": "\n".join(cards) if cards else "<!-- no reviews -->",
        "REVIEW_COUNT": str(len(cards)),
        "CTA_END": render_ppn_cta(axis),
    })


def main():
    ap = argparse.ArgumentParser(description="B3 assemble — main builder")
    ap.add_argument("--fornitore", required=True)
    ap.add_argument("--axis", required=True, choices=["luce", "gas", "prezzo-fisso", "prezzo-variabile"])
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

    intro_html = build_intro(master, offerte_filtered, top, args.axis, seo, italy_my)
    dashboard_html = build_dashboard(master, remaining, args.axis)
    fv_html = build_fv(master, offerte_filtered, top, args.axis)
    timeline_html = build_timeline(master, args.axis)
    vsa_html = build_vsa(master, args.axis)
    nv_html = build_nv(master, args.axis)
    carousel_html = build_carousel(master, reviews, args.axis)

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
