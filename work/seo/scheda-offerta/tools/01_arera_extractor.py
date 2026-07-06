#!/usr/bin/env python3
"""
Tool 01: ARERA Extractor
Estrae le offerte Plenitude Fixa Time dal CSV ARERA (febbraio 2026) e dall'XML ARERA
(marzo 2026, sorgente primaria). Salva il risultato in .tmp/arera_fixa_time.json.

Priorità dati: XML (più recente) > CSV (fallback).

Eseguire da: work/seo/scheda-offerta/ (root repo)
Comando: python3 tools/01_arera_extractor.py
"""

import csv
import json
import os
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

# Data sources (input esterni al repo: home-relative, portabile tra macchine)
ARERA_CSV = str(Path.home() / "Desktop" / "offerte_luce_mercato_libero_pulito_20260203.csv")
ARERA_XML = str(Path.home() / "Downloads" / "PO_Offerte_E_MLIBERO_20260303.xml")
OUTPUT_PATH = ".tmp/arera_fixa_time.json"

# ENI Plenitude PIVA (codice fiscale operatore)
PLENITUDE_PIVA = "12300020158"

# XML namespace
XML_NS = "http://www.acquirenteunico.it/schemas/SII_AU/OffertaRetail/01"

# Fascia code → field name mapping
FASCIA_MAP = {"01": "F1", "02": "F2", "03": "F3", "91": "F91"}


# ---------------------------------------------------------------------------
# Utilities (shared between CSV and XML parsers)
# ---------------------------------------------------------------------------

def to_float(value):
    """Convert string to float, handling comma decimals. Returns None if empty."""
    if value is None:
        return None
    raw = str(value).strip()
    if not raw:
        return None
    try:
        return float(raw.replace(",", "."))
    except ValueError:
        return None


def detect_tariff_type(offer_id, name):
    """Detect if offer is fixed (fissa) or variable (variabile) price."""
    upper_name = (name or "").upper()
    if "ESF" in (offer_id or ""):
        return "fissa"
    if "ESV" in (offer_id or ""):
        return "variabile"
    fixed_kw = ["FISSA", "FIX", "BLOCC", "PREZZO FISSO", "FIXED"]
    variable_kw = ["VAR", "INDEX", "PUN", "FLEX", "DINAM", "VARIAB"]
    if any(k in upper_name for k in fixed_kw):
        return "fissa"
    if any(k in upper_name for k in variable_kw):
        return "variabile"
    return "variabile"


def is_biorario_from_prices(prices):
    """Return True if prices dict has a non-zero F91 different from F1."""
    f1 = prices.get("F1")
    f91 = prices.get("F91")
    if f91 is not None and f91 > 0:
        if f1 is None or abs(f91 - f1) > 0.0001:
            return True
    return False


# ---------------------------------------------------------------------------
# XML ARERA parser (primary, more recent data)
# ---------------------------------------------------------------------------

def xml_tag(tag):
    """Return a namespaced tag string."""
    return f"{{{XML_NS}}}{tag}"


def parse_xml_arera(xml_path):
    """
    Parse PO_Offerte_E_MLIBERO_YYYYMMDD.xml and extract Plenitude Fixa Time offers.

    Filter criteria:
      - PIVA_UTENTE == PLENITUDE_PIVA  (ENI Plenitude)
      - NOME_OFFERTA contains "Fixa" AND "Time" (case-insensitive)

    Returns list of record dicts in the same format as parse_csv_arera().
    """
    if not os.path.exists(xml_path):
        return []

    try:
        tree = ET.parse(xml_path)
    except ET.ParseError as e:
        print(f"  ERRORE XML parse: {e}")
        return []

    root = tree.getroot()
    results = []

    for offerta in root.findall(xml_tag("offerta")):
        # --- Identity ---
        ids = offerta.find(xml_tag("IdentificativiOfferta"))
        if ids is None:
            continue
        piva = ids.findtext(xml_tag("PIVA_UTENTE"), "") or ""
        cod_offerta = ids.findtext(xml_tag("COD_OFFERTA"), "") or ""

        if piva.strip() != PLENITUDE_PIVA:
            continue

        # --- Detail ---
        det = offerta.find(xml_tag("DettaglioOfferta"))
        if det is None:
            continue
        nome = (det.findtext(xml_tag("NOME_OFFERTA"), "") or "").strip()

        if "fixa" not in nome.lower() or "time" not in nome.lower():
            continue

        url_sito = (det.findtext(xml_tag("Contatti/" + xml_tag("URL_SITO_VENDITORE").replace('{' + XML_NS + '}', '')), "") or "")
        # Direct path approach for nested elements
        contatti = det.find(xml_tag("Contatti"))
        if contatti is not None:
            url_sito = contatti.findtext(xml_tag("URL_SITO_VENDITORE"), "") or ""
            url_offerta = contatti.findtext(xml_tag("URL_OFFERTA"), "") or ""
        else:
            url_sito = ""
            url_offerta = ""

        durata = det.findtext(xml_tag("DURATA"), "") or ""

        # --- Validity ---
        validita = offerta.find(xml_tag("ValiditaOfferta"))
        data_inizio = ""
        data_fine = ""
        if validita is not None:
            raw_inizio = validita.findtext(xml_tag("DATA_INIZIO"), "") or ""
            raw_fine = validita.findtext(xml_tag("DATA_FINE"), "") or ""
            # Format: "19/02/2026_16:08:01" → keep DD/MM/YYYY
            data_inizio = raw_inizio.split("_")[0] if "_" in raw_inizio else raw_inizio
            data_fine = raw_fine.split("_")[0] if "_" in raw_fine else raw_fine

        # --- Prices from ComponenteImpresa ---
        prices = {}
        comp = offerta.find(xml_tag("ComponenteImpresa"))
        if comp is not None:
            for ip in comp.findall(xml_tag("IntervalloPrezzi")):
                fascia_code = (ip.findtext(xml_tag("FASCIA_COMPONENTE"), "") or "").strip()
                prezzo_str = (ip.findtext(xml_tag("PREZZO"), "") or "").strip()
                field_name = FASCIA_MAP.get(fascia_code)
                if field_name and prezzo_str:
                    prices[field_name] = to_float(prezzo_str)

        biorario = is_biorario_from_prices(prices)
        tipo_tariffa = detect_tariff_type(cod_offerta, nome)

        # Determine variant label (Base vs Smart)
        nome_lower = nome.lower()
        if "smart" in nome_lower:
            variante = "smart"
        else:
            variante = "base"

        record = {
            "id_offerta": cod_offerta,
            "nome_offerta": nome,
            "variante": variante,
            "tipo_tariffa": tipo_tariffa,
            "biorario": biorario,
            "struttura_fascia": "bioraria (F1/F91)" if biorario else "monoraria (F1)",
            "F1": prices.get("F1"),
            "F2": prices.get("F2"),
            "F3": prices.get("F3"),
            "F7": None,
            "F8": None,
            "F91": prices.get("F91"),
            "prezzo_fisso_annuo": None,  # Not in XML; see CSV fallback
            "data_inizio": data_inizio,
            "data_fine": data_fine,
            "provider": "eniplenitude.com",
            "sito_provider": url_sito or "https://eniplenitude.com/",
            "url_offerta": url_offerta,
            "fonte": f"ARERA_Portale_Offerte_{os.path.basename(xml_path).replace('.xml', '')}",
        }
        results.append(record)

    return results


# ---------------------------------------------------------------------------
# CSV ARERA parser (fallback / enrichment for costi_fissi)
# ---------------------------------------------------------------------------

def is_plenitude_fixa_time(row):
    """Return True if the CSV row belongs to Plenitude Fixa Time."""
    provider = (row.get("provider") or "").lower()
    nome = (row.get("nome_offerta") or "").lower()
    sito = (row.get("sito_provider") or "").lower()
    is_plenitude = (
        "plenitude" in provider
        or "plenitude" in sito
        or "eniplenitude" in provider
        or "eniplenitude" in sito
    )
    is_fixa_time = "fixa time" in nome or "fixatime" in nome.replace(" ", "")
    return is_plenitude and is_fixa_time


def is_biorario(row):
    """Return True if CSV offer has F91 band (biorario)."""
    f91 = to_float(row.get("F91"))
    f1 = to_float(row.get("F1"))
    if f91 is not None and f91 > 0:
        if f1 is None or abs(f91 - f1) > 0.0001:
            return True
    return False


def parse_csv_arera(csv_path):
    """Parse the ARERA CSV and extract Plenitude Fixa Time offers."""
    if not os.path.exists(csv_path):
        return []

    results = []
    with open(csv_path, newline="", encoding="utf-8", errors="ignore") as f:
        reader = csv.DictReader(f)
        for raw in reader:
            if not is_plenitude_fixa_time(raw):
                continue
            offer_id = (raw.get("id_offerta") or "").strip()
            nome = (raw.get("nome_offerta") or "").strip()
            f1 = to_float(raw.get("F1"))
            f91 = to_float(raw.get("F91"))
            costi_fissi = to_float(raw.get("prezzo_fisso_annuo"))
            biorario = is_biorario(raw)
            nome_lower = nome.lower()
            variante = "smart" if "smart" in nome_lower else "base"

            results.append({
                "id_offerta": offer_id,
                "nome_offerta": nome,
                "variante": variante,
                "tipo_tariffa": detect_tariff_type(offer_id, nome),
                "biorario": biorario,
                "struttura_fascia": "bioraria (F1/F91)" if biorario else "monoraria (F1)",
                "F1": f1,
                "F2": to_float(raw.get("F2")),
                "F3": to_float(raw.get("F3")),
                "F7": to_float(raw.get("F7")),
                "F8": to_float(raw.get("F8")),
                "F91": f91,
                "prezzo_fisso_annuo": costi_fissi,
                "data_inizio": (raw.get("data_inizio") or "").strip(),
                "data_fine": (raw.get("data_fine") or "").strip(),
                "provider": (raw.get("provider") or "").strip(),
                "sito_provider": (raw.get("sito_provider") or "").strip(),
                "url_offerta": (raw.get("url_offerta") or "").strip(),
                "fonte": "ARERA_Portale_Offerte_20260203",
            })
    return results


# ---------------------------------------------------------------------------
# Merge: XML (primary) + CSV (enrichment for costi_fissi)
# ---------------------------------------------------------------------------

def merge_records(xml_records, csv_records):
    """
    Use XML records as primary. Enrich with CSV data (costi_fissi) by matching
    nome_offerta + biorario. Add CSV-only records only if no XML match exists.
    """
    if not xml_records:
        # No XML data — use CSV only
        return csv_records

    # Build a lookup from CSV: (variante, biorario) → record
    csv_lookup = {}
    for r in csv_records:
        key = (r.get("variante", "base"), r["biorario"])
        csv_lookup[key] = r

    result = []
    seen_keys = set()

    for rec in xml_records:
        key = (rec.get("variante", "base"), rec["biorario"])
        seen_keys.add(key)

        # Enrich with CSV costi_fissi if available
        csv_match = csv_lookup.get(key)
        if csv_match and rec.get("prezzo_fisso_annuo") is None:
            rec["prezzo_fisso_annuo"] = csv_match.get("prezzo_fisso_annuo")

        result.append(rec)

    # Add CSV records with no XML equivalent (rare but safe)
    for r in csv_records:
        key = (r.get("variante", "base"), r["biorario"])
        if key not in seen_keys:
            r["fonte"] += " [CSV_ONLY]"
            result.append(r)

    return result


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def run():
    os.makedirs(".tmp", exist_ok=True)

    print("=" * 55)
    print("Tool 01: ARERA Extractor — Plenitude Fixa Time")
    print(f"Eseguito: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("=" * 55)

    # --- Parse XML (primary) ---
    print(f"\n[1/2] Parsing XML ARERA (sorgente primaria)...")
    print(f"      {ARERA_XML}")
    xml_records = parse_xml_arera(ARERA_XML)
    if xml_records:
        print(f"      OK: {len(xml_records)} offerta/e trovata/e nel XML")
    else:
        if os.path.exists(ARERA_XML):
            print("      ATTENZIONE: Nessuna offerta Plenitude Fixa Time nel XML. Uso CSV.")
        else:
            print(f"      File non trovato: {ARERA_XML}. Uso CSV come fallback.")

    # --- Parse CSV (fallback / enrichment) ---
    print(f"\n[2/2] Parsing CSV ARERA (enrichment/fallback)...")
    print(f"      {ARERA_CSV}")
    csv_records = parse_csv_arera(ARERA_CSV)
    if csv_records:
        print(f"      OK: {len(csv_records)} offerta/e trovata/e nel CSV")
    else:
        if not os.path.exists(ARERA_CSV):
            print(f"      File non trovato: {ARERA_CSV}")
        else:
            print("      Nessuna offerta trovata nel CSV.")

    # --- Merge ---
    results = merge_records(xml_records, csv_records)

    if not results:
        print("\nERRORE: Nessuna offerta Plenitude Fixa Time trovata in nessuna sorgente.")
        sys.exit(1)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n{'='*55}")
    print(f"Estratte {len(results)} offerta/e Plenitude Fixa Time:")
    for r in results:
        biorario_label = "bioraria" if r["biorario"] else "monoraria"
        variante_label = r.get("variante", "base")
        f1_str = f"F1={r['F1']:.4f}" if r["F1"] is not None else "F1=N/A"
        f91_str = f", F91={r['F91']:.4f}" if r["F91"] is not None else ""
        costi_str = f", fissi={r['prezzo_fisso_annuo']} EUR/anno" if r["prezzo_fisso_annuo"] else ""
        fonte_label = "XML" if "XML" in r.get("fonte", "") or "20260303" in r.get("fonte", "") else "CSV"
        print(f"  [{fonte_label}] {r['nome_offerta']} ({variante_label}, {biorario_label})")
        print(f"         {f1_str}{f91_str}{costi_str}")
    print(f"\nOutput: {OUTPUT_PATH}")
    print("=" * 55)


if __name__ == "__main__":
    run()
