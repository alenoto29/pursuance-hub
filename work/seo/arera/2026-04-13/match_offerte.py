#!/usr/bin/env python3
"""
Match offerte papernest.it vs ARERA snapshot 2026-04-13.

Input:
  - NRJ0_ Url offerte da aggiornare - Offerte.csv  (lista offerte papernest)
  - PO_Offerte_E_MLIBERO_20260413.xml               (luce mercato libero)
  - PO_Offerte_E_PLACET_20260413.csv                (luce PLACET)
  - PO_Offerte_G_MLIBERO_20260413.xml               (gas mercato libero)
  - PO_Offerte_G_PLACET_20260413.csv                (gas PLACET)

Output:
  - match_report.md  (report dettagliato)
"""
import csv
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import defaultdict

DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PAPERNEST = os.path.join(DIR, "NRJ0_ Url offerte da aggiornare - Offerte.csv")
XML_E_ML = os.path.join(DIR, "PO_Offerte_E_MLIBERO_20260413.xml")
CSV_E_PL = os.path.join(DIR, "PO_Offerte_E_PLACET_20260413.csv")
XML_G_ML = os.path.join(DIR, "PO_Offerte_G_MLIBERO_20260413.xml")
CSV_G_PL = os.path.join(DIR, "PO_Offerte_G_PLACET_20260413.csv")
OUT = os.path.join(DIR, "match_report.md")

UNITA_MISURA = {
    "01": "€/anno",
    "02": "€/mese",
    "03": "€/kWh",
    "04": "€/Smc",
    "05": "%",
    "06": "€/pdp",
    "07": "€/pdr",
}
FASCIA = {
    "01": "F1",
    "02": "F2",
    "03": "F3",
    "07": "F7",
    "08": "F8",
    "91": "F0 (monorario)",
}
MACROAREA = {
    "01": "Corrispettivo fisso commercializzazione",
    "02": "Sconto una tantum",
    "03": "Sconto periodico",
    "04": "Corrispettivo energia/gas (componente volumetrica)",
    "05": "Bonus/sconto volumetrico",
    "06": "Altro",
}
TIPO_OFFERTA = {"01": "fissa", "02": "variabile", "03": "FLAT"}
TIPO_CLIENTE = {"01": "domestico", "02": "microimpresa", "03": "condominio"}


# ---------------------------------------------------------------------------
# Normalization
# ---------------------------------------------------------------------------

def norm(s):
    if not s:
        return ""
    s = unicodedata.normalize("NFKD", str(s))
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def tokens(s):
    STOP = {"di", "la", "il", "e", "a", "per", "con", "del", "della", "gas",
            "luce", "energia", "casa", "offerta", "tariffa"}
    return [t for t in norm(s).split() if t and t not in STOP]


# ---------------------------------------------------------------------------
# ARERA parsers
# ---------------------------------------------------------------------------

def parse_xml_mlibero(path, category):
    """Parse E/G mlibero XML. Returns list of offer dicts with full components."""
    tree = ET.parse(path)
    root = tree.getroot()
    ns = root.tag.split("}")[0] + "}" if "{" in root.tag else ""
    def t(n): return f"{ns}{n}"

    offers = []
    for offerta in root.findall(t("offerta")):
        ids = offerta.find(t("IdentificativiOfferta"))
        det = offerta.find(t("DettaglioOfferta"))
        if ids is None or det is None:
            continue

        piva = (ids.findtext(t("PIVA_UTENTE"), "") or "").strip()
        cod = (ids.findtext(t("COD_OFFERTA"), "") or "").strip()
        nome = (det.findtext(t("NOME_OFFERTA"), "") or "").strip()
        tipo_off = TIPO_OFFERTA.get(
            (det.findtext(t("TIPO_OFFERTA"), "") or "").strip(), "")
        tipo_cli = TIPO_CLIENTE.get(
            (det.findtext(t("TIPO_CLIENTE"), "") or "").strip(), "")

        # Validità
        val = offerta.find(t("ValiditaOfferta"))
        data_inizio = data_fine = ""
        if val is not None:
            di = (val.findtext(t("DATA_INIZIO"), "") or "").split("_")[0]
            df = (val.findtext(t("DATA_FINE"), "") or "").split("_")[0]
            data_inizio, data_fine = di, df

        # Contatti (supplier hint from URL)
        url_sito = ""
        contatti = det.find(t("Contatti"))
        if contatti is not None:
            url_sito = (contatti.findtext(t("URL_SITO_VENDITORE"), "") or "").strip()

        # Componenti prezzo
        components = []
        for comp in offerta.findall(t("ComponenteImpresa")):
            macro = (comp.findtext(t("MACROAREA"), "") or "").strip()
            descr = (comp.findtext(t("DESCRIZIONE"), "") or "").strip()
            for ip in comp.findall(t("IntervalloPrezzi")):
                prezzo = (ip.findtext(t("PREZZO"), "") or "").strip()
                um = (ip.findtext(t("UNITA_MISURA"), "") or "").strip()
                fascia = (ip.findtext(t("FASCIA_COMPONENTE"), "") or "").strip()
                try:
                    prezzo_f = float(prezzo.replace(",", "."))
                except (ValueError, AttributeError):
                    prezzo_f = None
                components.append({
                    "macroarea": MACROAREA.get(macro, f"macro={macro}"),
                    "descrizione": descr,
                    "prezzo": prezzo_f,
                    "prezzo_raw": prezzo,
                    "um": UNITA_MISURA.get(um, um),
                    "fascia": FASCIA.get(fascia, fascia) if fascia else "—",
                })

        offers.append({
            "source": f"XML_{category}",
            "cod_offerta": cod,
            "piva": piva,
            "nome_offerta": nome,
            "nome_norm": norm(nome),
            "tipo_offerta": tipo_off,
            "tipo_cliente": tipo_cli,
            "mercato": category,
            "supplier_name": "",  # will fill from piva_map
            "url_sito": url_sito,
            "data_inizio": data_inizio,
            "data_fine": data_fine,
            "components": components,
        })
    return offers


def parse_csv_placet(path, category):
    """Parse E/G PLACET CSV. Returns offers + piva→denominazione map."""
    offers = []
    piva_map = {}
    is_gas = category.startswith("G")

    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        # PLACET CSVs use semicolon usually, check first line
        sample = f.read(2048)
        f.seek(0)
        delim = ";" if sample.count(";") > sample.count(",") else ","
        reader = csv.DictReader(f, delimiter=delim)
        for row in reader:
            denom = (row.get("denominazione") or "").strip()
            piva = (row.get("p_iva") or row.get("codice_fiscale") or "").strip()
            nome = (row.get("nome_offerta") or "").strip()
            cod = (row.get("cod_offerta") or "").strip()
            tipo_raw = (row.get("tipo_offerta") or "").strip().lower()
            tipo_cli = (row.get("tipo_cliente") or "").strip()
            regione = (row.get("regione") or "").strip()

            if piva and denom:
                piva_map[piva] = denom

            tipo_off = "fissa" if "fiss" in tipo_raw else ("variabile" if "var" in tipo_raw else tipo_raw)

            components = []

            def add_comp(label, macro_label, val_raw, um_label, fascia_label="—"):
                try:
                    pf = float(val_raw.replace(",", ".")) if val_raw else None
                except (ValueError, AttributeError):
                    pf = None
                if pf is None:
                    return
                components.append({
                    "macroarea": macro_label,
                    "descrizione": label,
                    "prezzo": pf,
                    "prezzo_raw": val_raw,
                    "um": um_label,
                    "fascia": fascia_label,
                })

            if is_gas:
                if tipo_off == "fissa":
                    add_comp("p_vol fisso (gas)", "Corrispettivo volumetrico",
                             row.get("p_vol") or "", "€/Smc")
                    add_comp("p_fix_f (quota fissa fissa)", "Corrispettivo fisso",
                             row.get("p_fix_f") or "", "€/anno")
                else:
                    add_comp("alpha (spread PSV)", "Spread indicizzato",
                             row.get("alpha") or "", "€/Smc")
                    add_comp("p_fix_v (quota fissa var)", "Corrispettivo fisso",
                             row.get("p_fix_v") or "", "€/anno")
            else:
                if tipo_off == "fissa":
                    for col, fkey in [("p_vol_f1", "F1"), ("p_vol_f2", "F2"),
                                       ("p_vol_f3", "F3"),
                                       ("p_vol_mono", "F0 (monorario)"),
                                       ("p_vol_bf1", "BF1"),
                                       ("p_vol_bf23", "BF23")]:
                        add_comp(f"p_vol {fkey} (luce fissa)",
                                 "Corrispettivo volumetrico",
                                 row.get(col) or "", "€/kWh", fkey)
                    add_comp("p_fix_f (quota fissa fissa)", "Corrispettivo fisso",
                             row.get("p_fix_f") or "", "€/anno")
                else:
                    add_comp("alpha (spread PUN)", "Spread indicizzato",
                             row.get("alpha") or "", "€/kWh")
                    add_comp("p_fix_v (quota fissa var)", "Corrispettivo fisso",
                             row.get("p_fix_v") or "", "€/anno")

            offers.append({
                "source": f"CSV_{category}",
                "cod_offerta": cod,
                "piva": piva,
                "nome_offerta": nome,
                "nome_norm": norm(nome),
                "tipo_offerta": tipo_off,
                "tipo_cliente": tipo_cli,
                "mercato": category,
                "supplier_name": denom,
                "url_sito": "",
                "data_inizio": "",
                "data_fine": "",
                "regione": regione,
                "components": components,
            })
    return offers, piva_map


# ---------------------------------------------------------------------------
# Matching
# ---------------------------------------------------------------------------

def score_match(query_name, query_supplier, offer):
    """Score an ARERA offer against a papernest query. Higher = better."""
    q_tok_full = set(tokens(query_name))
    o_tok = set(tokens(offer["nome_offerta"]))
    if not q_tok_full or not o_tok:
        return 0.0

    # Strip embedded supplier tokens from query: papernest often prefixes
    # "Hera Comm - Più Controllo", while ARERA stores only "PiuControllo".
    q_sup_tok = set(tokens(query_supplier))
    q_tok = q_tok_full - q_sup_tok
    if not q_tok:
        q_tok = q_tok_full

    # Jaccard on name tokens
    inter = q_tok & o_tok
    union = q_tok | o_tok
    name_score = len(inter) / len(union) if union else 0

    # Bonus if ALL query tokens present in offer
    if q_tok.issubset(o_tok):
        name_score += 0.3

    # Squashed substring check: handles "Piu Controllo" vs "PiuControllo".
    # Require ALL significant (len>=3) query tokens to be substrings of the
    # squashed offer name. Avoids false positives like "24" matching "2024".
    sig = [qt for qt in q_tok if len(qt) >= 3]
    o_squash_full = norm(offer["nome_offerta"]).replace(" ", "")
    if sig and all(qt in o_squash_full for qt in sig):
        name_score = max(name_score, 0.8)

    # Supplier bonus
    sup_score = 0
    q_sup_tok = set(tokens(query_supplier))
    o_sup_tok = set(tokens(offer.get("supplier_name", "")))
    if q_sup_tok and o_sup_tok:
        if q_sup_tok & o_sup_tok:
            sup_score = 0.2

    return name_score + sup_score


def find_matches(query_name, query_supplier, all_offers, min_score=0.4, max_results=5):
    scored = []
    for o in all_offers:
        s = score_match(query_name, query_supplier, o)
        if s >= min_score:
            scored.append((s, o))
    scored.sort(key=lambda x: -x[0])
    return scored[:max_results]


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def load_all_arera():
    print("Parsing ARERA snapshot 2026-04-13...")
    e_placet, piva_e = parse_csv_placet(CSV_E_PL, "E_PLACET")
    print(f"  E_PLACET: {len(e_placet)} offerte, {len(piva_e)} PIVA")
    g_placet, piva_g = parse_csv_placet(CSV_G_PL, "G_PLACET")
    print(f"  G_PLACET: {len(g_placet)} offerte, {len(piva_g)} PIVA")
    piva_map = {**piva_e, **piva_g}

    e_ml = parse_xml_mlibero(XML_E_ML, "E_MLIBERO")
    print(f"  E_MLIBERO: {len(e_ml)} offerte")
    g_ml = parse_xml_mlibero(XML_G_ML, "G_MLIBERO")
    print(f"  G_MLIBERO: {len(g_ml)} offerte")

    # enrich xml offers with supplier name from piva_map
    for o in e_ml + g_ml:
        if not o["supplier_name"]:
            o["supplier_name"] = piva_map.get(o["piva"], "")

    return e_placet + g_placet + e_ml + g_ml, piva_map


def load_csv_papernest():
    rows = []
    with open(CSV_PAPERNEST, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append({
                "url": (r.get("URL") or "").strip(),
                "fornitore": (r.get("nome fornitore") or "").strip(),
                "offerta": (r.get("nome offerte") or "").strip(),
                "prezzo_luce": (r.get("prezzo luce") or "").strip(),
                "prezzo_gas": (r.get("prezzo gas") or "").strip(),
            })
    return rows


def format_components(offer):
    lines = []
    for c in offer["components"]:
        prezzo = c["prezzo"]
        if prezzo is None:
            continue
        # Format price with reasonable precision
        if abs(prezzo) >= 10:
            p_str = f"{prezzo:.2f}"
        else:
            p_str = f"{prezzo:.4f}".rstrip("0").rstrip(".")
        fascia = c["fascia"]
        fascia_str = f" [{fascia}]" if fascia and fascia != "—" else ""
        descr = c["descrizione"] or c["macroarea"]
        lines.append(f"      - {p_str} {c['um']}{fascia_str} — {descr}")
    return "\n".join(lines) if lines else "      (nessun componente prezzo numerico)"


def main():
    all_offers, piva_map = load_all_arera()
    papernest_rows = load_csv_papernest()

    out = []
    out.append("# Match offerte papernest.it ↔ ARERA snapshot 2026-04-13\n")
    out.append(f"Totale righe CSV papernest: **{len(papernest_rows)}**")
    out.append(f"Totale offerte ARERA indicizzate: **{len(all_offers)}**\n")
    out.append("---\n")

    stats = {"matched": 0, "removed": 0, "empty": 0, "ambiguous": 0}
    removed_list = []

    current_url = None
    for i, row in enumerate(papernest_rows, start=1):
        if row["url"] != current_url:
            current_url = row["url"]
            out.append(f"\n## {row['fornitore']}")
            out.append(f"`{row['url']}`\n")

        offerta_name = row["offerta"] or "(senza nome offerta)"
        out.append(f"### {i}. {offerta_name}")
        out.append(f"- **Prezzo papernest (luce):** {row['prezzo_luce'] or '—'}")
        out.append(f"- **Prezzo papernest (gas):** {row['prezzo_gas'] or '—'}")

        if not row["offerta"]:
            out.append("- **Status:** ⚠️ Riga senza nome offerta — impossibile matchare")
            stats["empty"] += 1
            out.append("")
            continue

        # Papernest spesso usa "<Fornitore> - <Nome Offerta>" per offerte
        # rivendute. Provo entrambi: nome completo e parte dopo il dash.
        query_candidates = [row["offerta"]]
        if " - " in row["offerta"]:
            parts = [p.strip() for p in row["offerta"].split(" - ")]
            if len(parts) == 2 and parts[1]:
                query_candidates.append(parts[1])
                # override fornitore with the prefix for better supplier match
                effective_supplier = parts[0]
            else:
                effective_supplier = row["fornitore"]
        else:
            effective_supplier = row["fornitore"]

        matches = []
        seen_cod = set()
        for qname in query_candidates:
            for s, o in find_matches(qname, effective_supplier, all_offers):
                if o["cod_offerta"] not in seen_cod:
                    matches.append((s, o))
                    seen_cod.add(o["cod_offerta"])
        matches.sort(key=lambda x: -x[0])
        matches = matches[:5]

        if not matches:
            out.append("- **Status:** ❌ **RIMOSSA / NON TROVATA** in ARERA 2026-04-13")
            stats["removed"] += 1
            removed_list.append(f"{row['fornitore']} — {row['offerta']}")
            out.append("")
            continue

        top_score = matches[0][0]
        # filter matches very close to top
        strong = [m for m in matches if m[0] >= top_score - 0.15]

        if len(strong) > 1:
            stats["ambiguous"] += 1
            out.append(f"- **Status:** ✅ Trovate {len(strong)} corrispondenze candidate")
        else:
            stats["matched"] += 1
            out.append("- **Status:** ✅ Match trovato in ARERA")

        for idx, (score, o) in enumerate(strong, start=1):
            out.append(f"\n  **Match {idx}** (score {score:.2f}) — `{o['source']}`")
            out.append(f"  - Fornitore ARERA: **{o['supplier_name'] or o['piva'] or '—'}**")
            out.append(f"  - Nome offerta ARERA: **{o['nome_offerta']}**")
            out.append(f"  - COD_OFFERTA: `{o['cod_offerta']}`")
            out.append(f"  - Tipo: {o['tipo_offerta']} | Cliente: {o['tipo_cliente']} | Mercato: {o['mercato']}")
            if o.get("data_inizio") or o.get("data_fine"):
                out.append(f"  - Validità: {o.get('data_inizio','?')} → {o.get('data_fine','?')}")
            out.append("  - **Componenti prezzo ARERA:**")
            out.append(format_components(o))
        out.append("")

    # --- Summary ---
    out.append("\n---\n")
    out.append("## Riepilogo\n")
    out.append(f"- ✅ Match univoci: **{stats['matched']}**")
    out.append(f"- ✅ Match multipli/ambigui: **{stats['ambiguous']}**")
    out.append(f"- ❌ **Rimosse / non trovate**: **{stats['removed']}**")
    out.append(f"- ⚠️ Righe vuote (no nome offerta): **{stats['empty']}**")

    if removed_list:
        out.append("\n### Offerte rimosse o non trovate\n")
        for r in removed_list:
            out.append(f"- {r}")

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out))

    print(f"\nReport scritto in: {OUT}")
    print(f"Match univoci: {stats['matched']} | Ambigui: {stats['ambiguous']} | "
          f"Rimosse: {stats['removed']} | Vuote: {stats['empty']}")


if __name__ == "__main__":
    main()
