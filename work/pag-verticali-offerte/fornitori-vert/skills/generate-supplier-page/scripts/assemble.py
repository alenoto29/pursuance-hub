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
    """Template A: best fisso + best variabile (lowest stima). Template B: top 3 podio."""
    if axis in ("luce", "gas"):
        scored = [(o, _stima_mensile_eur(o, axis)) for o in offerte]
        fissi = sorted([(o, p) for o, p in scored if (o.get("tipo") or "").lower() == "fisso" and p is not None], key=lambda x: x[1])
        vari = sorted([(o, p) for o, p in scored if (o.get("tipo") or "").lower() in {"variabile", "variabile_indicizzato"} and p is not None], key=lambda x: x[1])
        top_fisso = fissi[0][0] if fissi else None
        top_var = vari[0][0] if vari else None
        top_fisso_price = fissi[0][1] if fissi else None
        top_var_price = vari[0][1] if vari else None
        excluded_ids = {id(top_fisso), id(top_var)}
        remaining = [o for o in offerte if id(o) not in excluded_ids]
        return {"top_fisso": top_fisso, "top_var": top_var, "top_fisso_price": top_fisso_price, "top_var_price": top_var_price}, remaining
    # template B
    axis_meta = "fisso" if axis == "prezzo-fisso" else "variabile"
    scored = sorted([(o, _stima_mensile_eur(o, "luce")) for o in offerte if (o.get("tipo") or "").lower() == axis_meta], key=lambda x: (x[1] or 9999))
    top3 = [s[0] for s in scored[:3]]
    remaining = [s[0] for s in scored[3:]]
    return {"podio": top3}, remaining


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
    vars_card = {
        "OPEN_FLAG": " open" if is_open else "",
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
    total_remaining = max(0, total - 2)
    # toppick bullets
    tf = top.get("top_fisso") or {}
    tv = top.get("top_var") or {}
    tf_price = top.get("top_fisso_price")
    tv_price = top.get("top_var_price")
    tf_price_str = f"{tf_price:.2f}".replace(".", ",") if tf_price else "—"
    tv_price_str = f"{tv_price:.2f}".replace(".", ",") if tv_price else "—"
    tf_durata = tf.get("durata_mesi") or "12"
    tv_durata = tv.get("durata_mesi") or "12"
    tf_desc = (
        f"Tariffa <strong>monoraria fissa {tf_durata} mesi</strong> a {tf.get('F1','—')} {PRICE_UNIT_MAP.get(axis,'€/kWh')}, "
        f"CCV {tf.get('CCV','—')} €/anno. Ideale se vuoi protezione contro shock geopolitici sul {INDEX_LABEL_MAP.get(axis,'PUN')}."
    )
    tv_desc = (
        f"Indicizzata {INDEX_LABEL_MAP.get(axis,'PUN')} con spread {tv.get('F1','—')} {PRICE_UNIT_MAP.get(axis,'€/kWh')}, "
        f"CCV {tv.get('CCV','—')} €/anno, durata {tv_durata} mesi. Conviene se ti aspetti che il prezzo all'ingrosso scenda."
    )
    toppick = substitute(load("02_toppick_bullets.html"), {
        "FORNITORE_BRAND": master["nome_brand"],
        "TOPPICK_FISSO_NOME": (tf.get("nome") or "—").title(),
        "TOPPICK_FISSO_PRICE": tf_price_str,
        "TOPPICK_FISSO_DESC": tf_desc,
        "TOPPICK_FISSO_URL": master["url_offerte_ufficiale"],
        "TOPPICK_VAR_NOME": (tv.get("nome") or "—").title(),
        "TOPPICK_VAR_PRICE": tv_price_str,
        "TOPPICK_VAR_DESC": tv_desc,
        "TOTAL_OFFERTE_REMAINING": str(total_remaining),
        "AXIS_LABEL": AXIS_LABEL_MAP[axis],
    })
    cta_intro = (
        '<div class="pvf-cta">\n'
        '<div><h3>Vuoi consigli su misura?</h3><p>Un esperto papernest ti richiama gratis e ti aiuta a scegliere l\'offerta giusta.</p></div>\n'
        '<button>Ricontatto gratis →</button>\n'
        '</div>'
    )
    intro = substitute(load("01_intro.html"), {
        "H1": h1,
        "ITALY_MESE_ANNO": italy_my,
        "BRAND_HUB_URL": master["url_papernest_brand_hub"],
        "FORNITORE_BRAND": master["nome_brand"],
        "TOTAL_OFFERTE": str(total),
        "AXIS_LABEL": AXIS_LABEL_MAP[axis],
        "N_FISSO": str(n_fisso),
        "N_VAR": str(n_var),
        "ARERA_DATE": "4 maggio 2026",
        "TOPPICK_BULLETS": toppick,
        "CTA_INTRO": cta_intro,
    })
    return intro


def build_dashboard(master, offerte_remaining, axis):
    n_fisso_rem = sum(1 for o in offerte_remaining if (o.get("tipo") or "").lower() == "fisso")
    n_var_rem = len(offerte_remaining) - n_fisso_rem
    total_rem = len(offerte_remaining)
    # render top 4 cards (rest hidden teaser)
    cards = []
    for i, o in enumerate(offerte_remaining[:4]):
        cards.append(render_offer_card(o, axis, master, i, is_open=(i == 1)))
    n_hidden = max(0, total_rem - 4)
    return substitute(load("03_dashboard_accordion.html"), {
        "FORNITORE_BRAND": master["nome_brand"],
        "AXIS_LABEL": AXIS_LABEL_MAP[axis],
        "TOTAL_OFFERTE_REMAINING": str(total_rem),
        "PRICE_UNIT_LABEL": PRICE_UNIT_MAP.get(axis, "€/kWh"),
        "CONSUMO_RIF_FULL": CONSUMO_RIF_FULL.get(axis, "consumo medio annuale"),
        "N_FISSO_REMAINING": str(n_fisso_rem),
        "N_VAR_REMAINING": str(n_var_rem),
        "OFFER_CARDS_LOOP": "\n".join(cards),
        "N_HIDDEN": str(n_hidden),
    })


def build_fv(master, offerte_filtered, top, axis):
    n_fisso = sum(1 for o in offerte_filtered if (o.get("tipo") or "").lower() == "fisso")
    n_var = len(offerte_filtered) - n_fisso
    tf = top.get("top_fisso") or {}
    tv = top.get("top_var") or {}
    tf_price = top.get("top_fisso_price")
    tv_price = top.get("top_var_price")
    tf_price_str = f"{tf_price:.2f}".replace(".", ",") if tf_price else "—"
    tv_price_str = f"{tv_price:.2f}".replace(".", ",") if tv_price else "—"
    consumo_anno = 2700 if axis == "luce" else 1400
    consumo_mese = consumo_anno / 12
    es_consumo_label = f"{int(consumo_mese)} {UNIT_CONSUMO_MAP.get(axis,'kWh')}/mese"
    f1_fisso = tf.get("F1") or "0,134"
    ccv_fisso = float(tf.get("CCV") or 102) / 12
    f1_var = tv.get("F1") or "0,025"
    ccv_var = float(tv.get("CCV") or 114) / 12
    es_form_fisso = f"{int(consumo_mese)} × {f1_fisso} + {ccv_fisso:.1f}".replace(".", ",")
    pun_med = "0,098"
    pun_high = "0,140"
    es_form_var = f"{int(consumo_mese)} × ({pun_med} + {f1_var}) + {ccv_var:.1f}".replace(".", ",")
    es_form_var_high = f"{int(consumo_mese)} × ({pun_high} + {f1_var}) + {ccv_var:.1f}".replace(".", ",")
    es_var_high_price = round(consumo_mese * (float(pun_high.replace(",", ".")) + float(str(f1_var).replace(",", "."))) + ccv_var, 2)
    es_var_high_price_str = f"{es_var_high_price:.2f}".replace(".", ",")
    fv_intro = (
        f"La differenza più importante tra le offerte {master['nome_brand']} non è il prezzo nominale, "
        f"ma <strong>come quel prezzo viene calcolato in bolletta</strong>. "
        f"{master['nome_brand']} propone due strutture tariffarie completamente diverse: "
        f"prezzo fisso ({PRICE_UNIT_MAP.get(axis, '€/kWh')} bloccato) e prezzo variabile "
        f"({PRICE_UNIT_MAP.get(axis, '€/kWh')} = {INDEX_LABEL_MAP.get(axis, 'PUN')} + spread fisso). "
        "Capire quale conviene dipende da tre fattori: la tua tolleranza al rischio, l'orizzonte temporale del contratto e le aspettative sul mercato all'ingrosso italiano."
    )
    cta_fv = (
        '<div class="pvf-cta">\n'
        '<div><h3>Confronta gratis tutti i fornitori luce</h3><p>Inserisci consumi e ti mostriamo le offerte più convenienti.</p></div>\n'
        '<button>Confronta ora →</button>\n'
        '</div>'
    )
    return substitute(load("04_fisso_variabile.html"), {
        "FORNITORE_BRAND": master["nome_brand"],
        "AXIS_LABEL": AXIS_LABEL_MAP[axis],
        "PRICE_UNIT_LABEL": PRICE_UNIT_MAP.get(axis, "€/kWh"),
        "INDEX_LABEL": INDEX_LABEL_MAP.get(axis, "PUN"),
        "INDEX_SLUG": INDEX_SLUG_MAP.get(axis, "pun"),
        "INDEX_HIGH": pun_high,
        "UNIT_CONSUMO": UNIT_CONSUMO_MAP.get(axis, "kWh"),
        "N_FISSO": str(n_fisso),
        "N_VAR": str(n_var),
        "TOPPICK_FISSO_NOME": (tf.get("nome") or "—").title(),
        "TOPPICK_VAR_NOME": (tv.get("nome") or "—").title(),
        "TOPPICK_FISSO_PRICE": tf_price_str,
        "TOPPICK_VAR_PRICE": tv_price_str,
        "ESEMPIO_CONSUMO_MESE": es_consumo_label,
        "ESEMPIO_FORMULA_FISSO": es_form_fisso,
        "ESEMPIO_FORMULA_VAR": es_form_var,
        "ESEMPIO_FORMULA_VAR_HIGH": es_form_var_high,
        "ESEMPIO_VAR_HIGH_PRICE": es_var_high_price_str,
        "FV_INTRO_VARIANT": fv_intro,
        "CTA_FV": cta_fv,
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


def build_carousel(master, reviews):
    cards = [render_review_card(r) for r in reviews.get("reviews", [])]
    cta_end = (
        '<div class="pvf-cta">\n'
        '<div><h3>Hai dubbi sull\'offerta giusta?</h3><p>Parla con un consulente papernest e attiva la luce in 5 minuti.</p></div>\n'
        '<button>Chiamami subito →</button>\n'
        '</div>'
    )
    return substitute(load("08_carousel_commenti.html"), {
        "FORNITORE_BRAND": master["nome_brand"],
        "FORNITORE_LEGALE": master["nome_legale"],
        "REVIEW_CARDS_LOOP": "\n".join(cards) if cards else "<!-- no reviews -->",
        "REVIEW_COUNT": str(len(cards)),
        "CTA_END": cta_end,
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
    carousel_html = build_carousel(master, reviews)

    master_styles = load("00_master_styles.html")
    codice_intro = master_styles + "\n" + intro_html
    codice_testo = "\n".join([dashboard_html, fv_html, timeline_html, vsa_html, nv_html, carousel_html])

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
