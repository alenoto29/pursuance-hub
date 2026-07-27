"""Pipeline dati deterministica per il comparatore Verivox-style (add-verivox-comparator).

Legge: ultimo snapshot ARERA non vuoto, O&R xlsx (Energy + HL_Energy overview +
How to calculate the monthly bi), commenti social xlsx, curated/{ratings,providers,
radar_scores}.json. Scrive tools/.tmp/comparator_data.json.

Nessun numero e' generato fuori da questo script (regola dura implementation-guide.md).
Vedi openspec/changes/add-verivox-comparator/implementation-guide.md per path e formule.

Uso: python3 tools/build_comparator_data.py [--date YYYY-MM-DD]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent.parent          # work/seo/landing-risparmio
REPO_ROOT = ROOT.parent.parent.parent                    # pursuance-hub
COSTANTI_ROOT = REPO_ROOT / "work" / "seo" / "costanti"
ARERA_ROOT = REPO_ROOT / "work" / "seo" / "arera"
XOY_ROOT = REPO_ROOT / "work" / "seo" / "x or Y"
OR_XLSX = ROOT / "Italy O&R __ Ops offers overview.xlsx"
SOCIAL_XLSX = XOY_ROOT / "commenti social fornitori (2).xlsx"
CURATED_DIR = ROOT / "curated"
TMP_DIR = Path(__file__).resolve().parent / ".tmp"

sys.path.insert(0, str(COSTANTI_ROOT))
from lib import arera_parsers  # noqa: E402
from lib.text_match import norm, tokens  # noqa: E402

# ---------------------------------------------------------------------------
# Config costanti (fonte: work/seo/compara_podi/build_best_offers.py, allineate
# compara giu 2026 — vedi implementation-guide.md § Formule)
# ---------------------------------------------------------------------------
PUN = 0.1195
PSV = 0.5018

# Fonte: O&R xlsx sheet "How to calculate the monthly bi", righe 2-4 e 21
CONSUMO_RIFERIMENTO = {
    "luce": {"kwh_month": 270.0, "kw_meter": 80.0},
    "gas": {"smc_month": 63.0},
}
BENCHMARK = {
    "luce": {"unit": 0.1147, "fixed_month": 6.0},
    "gas": {"unit": 0.4475, "fixed_month": 7.0},
}

# Fonte: work/seo/landing-risparmio/cta-simulatore.html righe 390-392, copiati identici
CONSUMO_COEFF = {
    "CB": {
        "luce": {"monolocale": 1200, "appartamento": 2200, "casa": 3000, "villa": 4500},
        "gas": {"monolocale": 400, "appartamento": 800, "casa": 1200, "villa": 1800},
    },
    "PM": {"1": 0.7, "2-3": 1.0, "4+": 1.3, "5+": 1.6},
    "UB": {
        "cottura": {"l": 0, "g": 100}, "acqua_calda": {"l": 200, "g": 250},
        "riscaldamento": {"l": 400, "g": 500}, "condizionatore": {"l": 500, "g": 0},
        "asciugatrice": {"l": 350, "g": 0}, "piano_induzione": {"l": 600, "g": -80},
        "auto_elettrica": {"l": 2200, "g": 0}, "pompa_calore": {"l": 1200, "g": -200},
        "forno_pizza": {"l": 150, "g": 50}, "lavatrice": {"l": 250, "g": 0},
        "lavastoviglie": {"l": 300, "g": 0},
    },
}

# Partner ufficiali (fonte O&R HL_Energy overview, Type=Direct + Exp.go live=Live)
# vedi build_partners() per la verifica dinamica: questa lista e' solo il default
# atteso dalla guida, usata per il log di verifica.
EXPECTED_PARTNERS = {"iren", "engie", "magis", "illumia"}

# Provider registry: slug canonico -> nomi noti (ARERA supplier_name / O&R Provider /
# sheet commenti social / slug pagina recensioni). Costruito da task 1.4 (curation
# one-shot su ratings.json + sheet social + O&R). "aliases" usati per il match
# case/format-insensitive tramite norm().
PROVIDER_REGISTRY = {
    "iren": {"name": "Iren", "aliases": ["iren"], "social_sheet": "IREN", "rating_slug": "iren"},
    "engie": {"name": "Engie", "aliases": ["engie"], "social_sheet": "ENGIE", "rating_slug": "engie"},
    "magis-energia": {"name": "Magis Energia", "aliases": ["magis", "magis energia", "magis agsm"], "social_sheet": "MAGIS  AGSM", "rating_slug": "magis-energia"},
    "illumia": {"name": "Illumia", "aliases": ["illumia"], "social_sheet": "ILLUMIA", "rating_slug": "illumia"},
    "eni-plenitude": {"name": "Eni Plenitude", "aliases": ["eni plenitude", "plenitude", "eni gas e luce"], "social_sheet": "PLENITUDE", "rating_slug": "eni-plenitude"},
    "enel": {"name": "Enel Energia", "aliases": ["enel energia", "enel"], "social_sheet": "ENEL", "rating_slug": "enel"},
    "a2a": {"name": "A2A Energia", "aliases": ["a2a energia", "a2a"], "social_sheet": "A2A", "rating_slug": "a2a"},
    "hera": {"name": "Hera Comm", "aliases": ["hera comm", "hera"], "social_sheet": "HERA", "rating_slug": "hera"},
    "estra": {"name": "Estra", "aliases": ["estra"], "social_sheet": "ESTRA", "rating_slug": "estra"},
    "acea": {"name": "Acea Energia", "aliases": ["acea energia", "acea"], "social_sheet": "ACEA", "rating_slug": "acea"},
    "edison": {"name": "Edison Energia", "aliases": ["edison energia", "edison"], "social_sheet": "EDISON", "rating_slug": "edison"},
    "eon": {"name": "E.ON", "aliases": ["e.on", "eon energia", "eon"], "social_sheet": "E.ON", "rating_slug": "eon"},
    "nen": {"name": "NeN", "aliases": ["nen"], "social_sheet": "NeN", "rating_slug": "nen"},
    "octopus-energy": {"name": "Octopus Energy", "aliases": ["octopus energy", "octopus"], "social_sheet": "OCTOPUS", "rating_slug": "octopus-energy"},
    "pulsee": {"name": "Pulsee", "aliases": ["pulsee"], "social_sheet": "Pulsee", "rating_slug": "pulsee"},
    "sorgenia": {"name": "Sorgenia", "aliases": ["sorgenia"], "social_sheet": "SORGENIA", "rating_slug": "sorgenia"},
    "dolomiti": {"name": "Dolomiti Energia", "aliases": ["dolomiti energia", "dolomiti"], "social_sheet": "DOLOMITI", "rating_slug": None},
    "duferco": {"name": "Duferco Energia", "aliases": ["duferco energia", "duferco"], "social_sheet": "Duferco", "rating_slug": "duferco"},
    "poste-energia": {"name": "Poste Energia", "aliases": ["poste energia"], "social_sheet": "Poste energia", "rating_slug": None},
    "alperia": {"name": "Alperia", "aliases": ["alperia"], "social_sheet": "Alperia", "rating_slug": None},
    "toscana-energia": {"name": "Toscana Energia", "aliases": ["toscana energia"], "social_sheet": "Toscana Energia", "rating_slug": None},
    "simecom": {"name": "Simecom", "aliases": ["simecom", "simecon"], "social_sheet": "Simecon", "rating_slug": "simecom"},
    "argos": {"name": "Argos", "aliases": ["argos"], "social_sheet": "Argos", "rating_slug": None},
    "camer-gas-e-power": {"name": "Camer Gas e Power", "aliases": ["camer gas e power", "camer"], "social_sheet": None, "rating_slug": "camer-gas-e-power"},
    "green-network": {"name": "Green Network", "aliases": ["green network"], "social_sheet": None, "rating_slug": "green-network"},
    "enostra": {"name": "Ènostra", "aliases": ["enostra", "ènostra"], "social_sheet": None, "rating_slug": "enostra"},
    "onda-piu": {"name": "Onda Più", "aliases": ["onda piu", "onda piu'"], "social_sheet": None, "rating_slug": "onda-piu"},
    "wekiwi": {"name": "Wekiwi", "aliases": ["wekiwi"], "social_sheet": None, "rating_slug": "wekiwi"},
}

BRAND_COLORS = {"engie": "#00b0f0", "iren": "#008c45", "magis-energia": "#c8102e", "illumia": "#f2a900"}
DEFAULT_COLOR = "#5a52ff"

RUN_LOG: list[str] = []


def log(msg: str) -> None:
    RUN_LOG.append(msg)
    print(msg)


# ---------------------------------------------------------------------------
# Snapshot ARERA: auto-detect ultimo non vuoto
# ---------------------------------------------------------------------------
def detect_snapshot() -> Path:
    candidates = sorted(
        (d for d in ARERA_ROOT.iterdir() if d.is_dir() and re.match(r"^\d{4}-\d{2}-\d{2}$", d.name)),
        key=lambda d: d.name,
        reverse=True,
    )
    for d in candidates:
        if list(d.glob("*_E_MLIBERO_*.xml")) and list(d.glob("*_G_MLIBERO_*.xml")):
            snap_date = datetime.strptime(d.name, "%Y-%m-%d").date()
            if date.today() - snap_date > timedelta(days=30):
                log(f"WARN: snapshot {d.name} ha piu' di 30 giorni (stale)")
            return d
        log(f"WARN: snapshot {d.name} vuoto/incompleto (mancano MLIBERO), salto")
    raise FileNotFoundError("Nessuno snapshot ARERA valido trovato in " + str(ARERA_ROOT))


# ---------------------------------------------------------------------------
# ARERA: condizioni contrattuali aggiuntive (load_snapshot non le estrae)
# ---------------------------------------------------------------------------
DOMESTICO_RESIDENTE_MAP = {"01": "residente", "02": "non_residente", "03": "non_specificato"}
TIPOLOGIA_FASCE_MAP = {"01": "monoraria", "02": "bioraria", "03": "multioraria"}


def parse_conditions(path: Path) -> dict[str, dict]:
    tree = ET.parse(str(path))
    root = tree.getroot()
    ns = root.tag.split("}")[0] + "}" if "{" in root.tag else ""

    def tag(n: str) -> str:
        return f"{ns}{n}"

    out: dict[str, dict] = {}
    for offerta in root.findall(tag("offerta")):
        ids = offerta.find(tag("IdentificativiOfferta"))
        det = offerta.find(tag("DettaglioOfferta"))
        if ids is None or det is None:
            continue
        cod = (ids.findtext(tag("COD_OFFERTA"), "") or "").strip()
        if not cod:
            continue

        tipo_cliente = (det.findtext(tag("TIPO_CLIENTE"), "") or "").strip()
        dom_res_raw = (det.findtext(tag("DOMESTICO_RESIDENTE"), "") or "").strip()

        attivazione = sorted({
            (m.findtext(tag("MODALITA"), "") or "").strip()
            for m in det.findall(tag("ModalitaAttivazione"))
        } - {""})

        contatti = det.find(tag("Contatti"))
        url_offerta = ""
        if contatti is not None:
            url_offerta = (contatti.findtext(tag("URL_OFFERTA"), "") or "").strip()

        pagamento = sorted({
            (m.findtext(tag("MODALITA_PAGAMENTO"), "") or "").strip()
            for m in offerta.findall(tag("MetodoPagamento"))
        } - {""})

        tipo_prezzo = offerta.find(tag("TipoPrezzo"))
        fasce_code = (tipo_prezzo.findtext(tag("TIPOLOGIA_FASCE"), "") or "").strip() if tipo_prezzo is not None else ""

        rif_prezzo = offerta.find(tag("RiferimentiPrezzoEnergia"))
        idx_prezzo = (rif_prezzo.findtext(tag("IDX_PREZZO_ENERGIA"), "") or "").strip() if rif_prezzo is not None else ""

        caratteristiche = offerta.find(tag("CaratteristicheOfferta"))
        consumo_min = consumo_max = None
        if caratteristiche is not None:
            cmin = caratteristiche.findtext(tag("CONSUMO_MIN"), "")
            cmax = caratteristiche.findtext(tag("CONSUMO_MAX"), "")
            consumo_min = int(cmin) if cmin and cmin.strip().lstrip("-").isdigit() else None
            consumo_max = int(cmax) if cmax and cmax.strip().lstrip("-").isdigit() else None

        condizioni = []
        for cc in offerta.findall(tag("CondizioniContrattuali")):
            descr = (cc.findtext(tag("DESCRIZIONE"), "") or "").strip()
            if descr:
                condizioni.append(descr)

        durata_raw = (det.findtext(tag("DURATA"), "") or "").strip()
        out[cod] = {
            "tipo_cliente": tipo_cliente,
            "domestico_residente": DOMESTICO_RESIDENTE_MAP.get(dom_res_raw),
            "durata_mesi": None if durata_raw in ("", "-1") else durata_raw,
            "durata_indeterminata": durata_raw == "-1",
            "garanzie": (det.findtext(tag("GARANZIE"), "") or "").strip() or None,
            "fasce": TIPOLOGIA_FASCE_MAP.get(fasce_code),
            "idx_prezzo_energia": idx_prezzo or None,
            "url_offerta": url_offerta or None,
            "attivazione": attivazione,
            "pagamento": pagamento,
            "condizioni": condizioni,
            "consumo_min": consumo_min,
            "consumo_max": consumo_max,
        }
    return out


# ---------------------------------------------------------------------------
# O&R xlsx
# ---------------------------------------------------------------------------
SPREAD_RE = re.compile(r"(PUN|PSV)\s*\+\s*([\d.,]+)")


def parse_or_energy(path: Path) -> list[dict]:
    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb["Energy"]
    rows = list(ws.iter_rows(values_only=True))
    out = []
    for r in rows[5:]:
        vertical, b2c, provider, avail, name = r[1], r[2], r[3], r[4], r[5]
        ccv, price_raw = r[10], r[11]
        if vertical not in ("Electricity", "Gas") or b2c != "B2C" or avail != "Yes":
            continue
        if not provider or not name or ccv is None or price_raw is None:
            continue
        if re.search(r"\((only (in bundle|for pertinenze)|bundle )", str(name), re.I):
            continue  # non standalone: acquistabile solo in bundle o per pertinenze (garage ecc.), esclusa dal comparatore
        commodity = "luce" if vertical == "Electricity" else "gas"
        if isinstance(price_raw, (int, float)):
            pricing_type, unit_price, spread, idx = "fisso", float(price_raw), None, None
        else:
            m = SPREAD_RE.search(str(price_raw))
            if not m:
                log(f"WARN: prezzo O&R non parsabile per {provider} / {name}: {price_raw!r}, offerta scartata")
                continue
            idx = m.group(1)
            spread = float(m.group(2).replace(",", "."))
            pricing_type, unit_price = "variabile", None
        out.append({
            "provider_raw": str(provider).strip(),
            "commodity": commodity,
            "name": str(name).strip(),
            "pricing_type": pricing_type,
            "unit_price": unit_price,
            "spread": spread,
            "idx": idx,
            "ccv_month": float(ccv),
        })
    return out


def parse_or_partners(path: Path) -> dict[str, dict]:
    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb["HL_Energy overview"]
    rows = list(ws.iter_rows(values_only=True))
    out = {}
    for r in rows[2:]:
        provider = r[2]
        if not provider:
            continue
        tipo, golive = r[3], r[4]
        out[str(provider).strip()] = {"type": tipo, "go_live": golive, "is_partner": tipo == "Direct" and golive == "Live"}
    return out


def parse_or_methodology(path: Path) -> dict:
    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb["How to calculate the monthly bi"]
    rows = list(ws.iter_rows(values_only=True))

    def val(i: int) -> float:
        return float(rows[i][3])

    luce_totale = val(16)
    gas_totale = val(29)
    if abs(luce_totale - 234.26) > 0.5:
        raise SystemExit(f"BLOCK: validazione metodologia luce fallita: {luce_totale} vs 234.26 atteso (tolleranza 0.5)")
    if abs(gas_totale - 74.44) > 0.5:
        raise SystemExit(f"BLOCK: validazione metodologia gas fallita: {gas_totale} vs 74.44 atteso (tolleranza 0.5)")
    log(f"OK: validazione metodologia bolletta — luce {luce_totale:.2f} (atteso 234.26), gas {gas_totale:.2f} (atteso 74.44)")

    ref_kwh_month = val(1)
    ref_kw = val(2)
    ref_smc_month = val(3)

    # Componenti parametrizzate (per unita' di riferimento -> tariffa unitaria)
    # Luce: righe 8 trasporto (9 fixed_fee/mese fisso, 10 power_charge/mese
    # proporzionale a potenza impegnata 3kW standard, 11 energy_fee/mese
    # proporzionale a consumo), 12 oneri sistema (proporzionale a consumo),
    # 13 imposte (esenzione primi 150 kWh/mese residenti, poi per kWh eccedente),
    # 15 iva 10% su (materia+trasporto+oneri+imposte-sconti).
    trasporto_fixed_fee = val(9)          # €/mese, fisso
    trasporto_power_charge = val(10)      # €/mese al kW standard (3kW) -> €/mese/kW
    trasporto_power_charge_per_kw = trasporto_power_charge / 3.0
    trasporto_energy_fee_per_kwh = val(11) / ref_kwh_month
    oneri_sistema_luce_per_kwh = val(12) / ref_kwh_month
    imposte_luce_per_kwh_eccedente = 0.0227  # da Notes riga 13, dichiarato esplicito

    # Gas: riga 22 trasporto (23 fixed_fee/mese fisso, 24 distribution_fee proporzionale
    # a consumo), 25 oneri sistema (proporzionale a consumo), 26 imposte a scaglioni
    # annui (convertiti da Notes: 0.044/0.175/0.170/0.186 €/Smc per scaglione annuo).
    gas_fixed_fee = val(23)
    gas_distribution_fee_per_smc = val(24) / ref_smc_month
    gas_oneri_sistema_per_smc = val(25) / ref_smc_month
    gas_imposte_scaglioni = [
        {"fino_smc_anno": 120, "eur_smc": 0.044},
        {"fino_smc_anno": 480, "eur_smc": 0.175},
        {"fino_smc_anno": 1560, "eur_smc": 0.170},
        {"fino_smc_anno": None, "eur_smc": 0.186},
    ]

    return {
        "consumo_riferimento": {"luce_kwh_month": ref_kwh_month, "luce_kw": ref_kw, "gas_smc_month": ref_smc_month},
        "validazione_totali": {"luce": luce_totale, "gas": gas_totale},
        "luce": {
            "trasporto_fixed_fee_month": trasporto_fixed_fee,
            "trasporto_power_charge_per_kw_month": trasporto_power_charge_per_kw,
            "trasporto_energy_fee_per_kwh": trasporto_energy_fee_per_kwh,
            "oneri_sistema_per_kwh": oneri_sistema_luce_per_kwh,
            "imposte_esenzione_kwh_month": 150.0,
            "imposte_per_kwh_eccedente": imposte_luce_per_kwh_eccedente,
            "iva_pct": 0.10,
            "potenza_standard_kw": 3.0,
        },
        "gas": {
            "fixed_fee_month": gas_fixed_fee,
            "distribution_fee_per_smc": gas_distribution_fee_per_smc,
            "oneri_sistema_per_smc": gas_oneri_sistema_per_smc,
            "imposte_scaglioni_annui": gas_imposte_scaglioni,
            "iva_pct_consumo_fino_480smc_anno": 0.10,
            "iva_pct_oltre_o_fissi": 0.22,
        },
    }


# ---------------------------------------------------------------------------
# Commenti social xlsx
# ---------------------------------------------------------------------------
SCHEMA_A = {"text": "TEXT", "author": "AUTHOR", "platform": "PLATFORM", "source_url": "SOURCE_URL"}
SCHEMA_B = {"text": "commento", "author": "autore", "platform": "social", "source_url": "link_commento"}
SOCIAL_CAP = 6


def parse_social_comments(path: Path) -> dict[str, list[dict]]:
    wb = load_workbook(path, read_only=True, data_only=True)
    out: dict[str, list[dict]] = {}
    for sheet_name in wb.sheetnames:
        if sheet_name == "OVERVIEW":
            continue
        ws = wb[sheet_name]
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            continue
        header = [str(h).strip() if h else "" for h in rows[0]]
        header_lower = [h.lower() for h in header]

        schema = None
        if "text" in header_lower:
            schema = SCHEMA_A
        elif "commento" in header_lower:
            schema = SCHEMA_B
        if schema is None:
            log(f"WARN: sheet commenti '{sheet_name}' schema non riconosciuto (header={header}), saltato")
            continue

        def col_idx(field: str) -> int | None:
            key = schema[field].lower()
            return header_lower.index(key) if key in header_lower else None

        idx_text = col_idx("text")
        idx_author = col_idx("author")
        idx_platform = col_idx("platform")
        idx_source = col_idx("source_url")

        comments = []
        for row in rows[1:]:
            if idx_text is None or idx_source is None:
                continue
            text = row[idx_text] if idx_text < len(row) else None
            source_url = row[idx_source] if idx_source < len(row) else None
            if not text or not source_url:
                continue
            author = row[idx_author] if idx_author is not None and idx_author < len(row) else None
            platform = row[idx_platform] if idx_platform is not None and idx_platform < len(row) else None
            comments.append({
                "text": str(text).strip(),
                "author": str(author).strip() if author else None,
                "platform": str(platform).strip().lower() if platform else None,
                "source_url": str(source_url).strip(),
            })
            if len(comments) >= SOCIAL_CAP:
                break
        out[sheet_name] = comments
    return out


# ---------------------------------------------------------------------------
# Curated files
# ---------------------------------------------------------------------------
def load_partner_terms() -> dict:
    """Condizioni curate per offerte partner senza terms ARERA (task 1.2/1.3).

    Ogni entry MUST avere source_url (build fail altrimenti) — nessuna condizione
    non verificabile in pagina. Warning se collected_at > 90gg.
    """
    data = json.loads((CURATED_DIR / "partner_terms.json").read_text(encoding="utf-8"))
    offers = data.get("offers", {})
    for offer_id, entry in offers.items():
        if not entry.get("source_url"):
            sys.exit(f"ERROR: partner_terms.json entry '{offer_id}' senza source_url — condizione non verificabile, build bloccata")
        collected = entry.get("collected_at")
        if collected:
            age = (date.today() - date.fromisoformat(collected)).days
            if age > 90:
                log(f"WARN: partner_terms.json entry '{offer_id}' raccolta {age} giorni fa (>90), da rinfrescare")
    return offers


def load_curated() -> tuple[dict, dict, dict]:
    ratings = json.loads((CURATED_DIR / "ratings.json").read_text(encoding="utf-8"))
    providers = json.loads((CURATED_DIR / "providers.json").read_text(encoding="utf-8"))
    radar = json.loads((CURATED_DIR / "radar_scores.json").read_text(encoding="utf-8"))
    for label, data in (("ratings.json", ratings), ("providers.json", providers), ("radar_scores.json", radar)):
        collected = data.get("collected_at")
        if collected:
            age = (date.today() - date.fromisoformat(collected)).days
            if age > 90:
                log(f"WARN: {label} raccolto {age} giorni fa (>90), da rinfrescare")
    return ratings, providers, radar


# ---------------------------------------------------------------------------
# Selezione offerte + stima
# ---------------------------------------------------------------------------
def estimate_annual(commodity: str, pricing_type: str, unit_price: float | None, spread: float | None, ccv_month: float) -> float:
    consumo = CONSUMO_RIFERIMENTO["luce"]["kwh_month"] * 12 if commodity == "luce" else CONSUMO_RIFERIMENTO["gas"]["smc_month"] * 12
    if pricing_type == "fisso":
        return unit_price * consumo + ccv_month * 12
    idx_price = PUN if commodity == "luce" else PSV
    return (idx_price + spread) * consumo + ccv_month * 12


_ALIAS_TOKENS: dict[str, list[tuple[str, set[str]]]] = {
    slug: [(a, set(tokens(a))) for a in info["aliases"]]
    for slug, info in PROVIDER_REGISTRY.items()
}
_NAME_MATCH_CACHE: dict[str, str | None] = {}


def slug_for_provider_name(raw_name: str) -> str | None:
    """Match ARERA/O&R supplier_name a slug canonico via subset di token.

    norm()+tokens() rimuovono punteggiatura/stopword ('energia', 'gas', ...).
    Un alias matcha se TUTTI i suoi token sono un sottoinsieme dei token del
    nome sorgente (gestisce suffissi legali 'S.p.A.', 'S.r.l.', denominazioni
    estese tipo 'Iren Mercato SpA' -> alias 'iren'). Alias piu' lungo vince
    in caso di piu' match (es. 'magis energia' preferito a match parziali).
    """
    if raw_name in _NAME_MATCH_CACHE:
        return _NAME_MATCH_CACHE[raw_name]
    name_tokens = set(tokens(raw_name))
    name_squashed = norm(raw_name).replace(" ", "")
    best: tuple[int, str] | None = None
    for slug, alias_list in _ALIAS_TOKENS.items():
        for alias, atoks in alias_list:
            if atoks and atoks.issubset(name_tokens):
                score = sum(len(t) for t in atoks)
                if best is None or score > best[0]:
                    best = (score, slug)
    if best is None:
        # Fallback: nomi ARERA senza spazi (es. 'dolomitienergia', 'camergasepower')
        # non producono i token attesi -> confronto su stringa squashata.
        for slug, info in PROVIDER_REGISTRY.items():
            for alias in info["aliases"]:
                alias_squashed = norm(alias).replace(" ", "")
                if len(alias_squashed) >= 5 and alias_squashed in name_squashed:
                    score = len(alias_squashed)
                    if best is None or score > best[0]:
                        best = (score, slug)
    result = best[1] if best else None
    _NAME_MATCH_CACHE[raw_name] = result
    return result


def arera_offer_volumetric_price(components: list[dict]) -> float | None:
    """Prezzo materia (fisso o spread variabile): media dei componenti €/kWh|€/Smc.

    Non filtra per MACROAREA: offerte variabili spesso archiviano lo spread
    sotto '06 Altro' invece che '04 Corrispettivo energia/gas', a seconda del
    fornitore. Esclude 'Sconto' (macroaree 02/03, sono bonus non prezzo base).
    """
    vals = [
        c["prezzo"] for c in components
        if c["um"] in ("€/kWh", "€/Smc") and "sconto" not in c["macroarea"].lower()
    ]
    return sum(vals) / len(vals) if vals else None


def arera_offer_ccv_month(components: list[dict]) -> float | None:
    for c in components:
        if c["macroarea"] == "Corrispettivo fisso commercializzazione":
            if c["um"] == "€/anno":
                return c["prezzo"] / 12
            if c["um"] == "€/mese":
                return c["prezzo"]
    return None


def build_arera_offers(all_offers: list[dict], conditions: dict[str, dict]) -> list[dict]:
    out = []
    for o in all_offers:
        if o["source"] not in ("E_MLIBERO", "G_MLIBERO"):
            continue  # PLACET usato solo per piva_map + benchmark (gia' da O&R), non da catalogo
        if o["tipo_cliente"] != "domestico":
            continue
        cond = conditions.get(o["cod_offerta"], {})
        if cond.get("domestico_residente") == "non_residente":
            continue
        if o["tipo_offerta"] not in ("fissa", "variabile"):
            continue
        slug = slug_for_provider_name(o["supplier_name"])
        if slug is None:
            continue
        price = arera_offer_volumetric_price(o["components"])
        if price is None:
            continue
        unit_price = price if o["tipo_offerta"] == "fissa" else None
        spread = price if o["tipo_offerta"] == "variabile" else None
        ccv = arera_offer_ccv_month(o["components"]) or 0.0
        pricing_type = "fisso" if o["tipo_offerta"] == "fissa" else "variabile"
        out.append({
            "provider_slug": slug,
            "commodity": "luce" if o["commodity"] == "NRJ" else "gas",
            "pricing_type": pricing_type,
            "name": o["nome_offerta"],
            "unit_price": unit_price,
            "spread": spread,
            "ccv_month": ccv,
            "fasce": cond.get("fasce"),
            "cod_offerta": o["cod_offerta"],
            "price_source": "arera",
            "terms": {
                "durata": cond.get("durata_mesi"),
                "durata_indeterminata": cond.get("durata_indeterminata"),
                "garanzia_prezzo": cond.get("garanzie"),
                "attivazione": cond.get("attivazione") or [],
                "pagamento": cond.get("pagamento") or [],
                "condizioni": cond.get("condizioni") or [],
                "url_offerta": cond.get("url_offerta"),
            },
        })
    return out


def build_partner_offers(or_rows: list[dict], conditions_by_name: dict[tuple, dict]) -> list[dict]:
    out = []
    for row in or_rows:
        slug = slug_for_provider_name(row["provider_raw"])
        if slug is None:
            log(f"WARN: provider O&R '{row['provider_raw']}' non in registry, offerta '{row['name']}' scartata")
            continue
        key = (slug, row["commodity"], norm(row["name"]))
        cond = conditions_by_name.get(key, {})
        if cond:
            arera_price = cond.get("_arera_unit_price")
            our_price = row["unit_price"] if row["pricing_type"] == "fisso" else row["spread"]
            if arera_price is not None and our_price is not None and abs(arera_price - our_price) > 0.001:
                log(f"WARN: divergenza prezzo partner {slug}/{row['name']}: O&R={our_price} ARERA={arera_price}, uso O&R (fonte di verita' Ops)")
        out.append({
            "provider_slug": slug,
            "commodity": row["commodity"],
            "pricing_type": row["pricing_type"],
            "name": row["name"],
            "unit_price": row["unit_price"],
            "spread": row["spread"],
            "ccv_month": row["ccv_month"],
            "fasce": cond.get("fasce"),
            "cod_offerta": None,
            "price_source": "onr",
            "terms": {
                "durata": cond.get("durata_mesi"),
                "durata_indeterminata": cond.get("durata_indeterminata"),
                "garanzia_prezzo": cond.get("garanzie"),
                "attivazione": cond.get("attivazione") or [],
                "pagamento": cond.get("pagamento") or [],
                "condizioni": cond.get("condizioni") or [],
                "url_offerta": cond.get("url_offerta"),
            },
        })
    return out


def select_cheapest(offers: list[dict]) -> list[dict]:
    """1 offerta per (provider_slug, commodity, pricing_type): stima annua minima."""
    buckets: dict[tuple, list[dict]] = defaultdict(list)
    for o in offers:
        buckets[(o["provider_slug"], o["commodity"], o["pricing_type"])].append(o)
    selected = []
    for key, group in buckets.items():
        best = min(group, key=lambda o: estimate_annual(o["commodity"], o["pricing_type"], o["unit_price"], o["spread"], o["ccv_month"]))
        selected.append(best)
    return selected


# ---------------------------------------------------------------------------
# Radar: derivazione punteggi mancanti
# ---------------------------------------------------------------------------
RADAR_AXES = ("notorieta", "servizio_clienti", "prof_luce", "prof_gas", "ranking")
RADAR_CAP = 92


def xoy_by_slug(xoy_scores: dict) -> dict[str, dict]:
    """Re-key radar_scores.json['providers'] (nomi) su slug canonico PROVIDER_REGISTRY."""
    by_name = {info["name"]: slug for slug, info in PROVIDER_REGISTRY.items()}
    out = {}
    for name, vals in xoy_scores.items():
        slug = by_name.get(name)
        if slug:
            out[slug] = vals
    return out


def curated_ranges(xoy_slugged: dict) -> dict[str, tuple[float, float]]:
    """Min/max per asse sui soli valori curati xoy, usati per riscalare i derivati."""
    ranges = {}
    for axis in RADAR_AXES:
        vals = [v[axis] for v in xoy_slugged.values() if axis in v]
        ranges[axis] = (min(vals), max(vals)) if vals else (0, RADAR_CAP)
    return ranges


def derive_radar(slug: str, xoy_slugged: dict, ranges: dict, ratings: dict, arera_offer_count: dict, or_brand_awareness: dict) -> dict:
    if slug in xoy_slugged:
        return {**xoy_slugged[slug], "source": "xoy"}
    rating_entry = ratings.get(slug)
    rating_val = rating_entry["value"] if rating_entry else None
    notorieta_raw = or_brand_awareness.get(slug)
    n_offers = arera_offer_count.get(slug, 0)
    prof_raw = min(100, n_offers * 15)
    ranking_norm_raw = round((rating_val / 10) * 100) if rating_val is not None else 50

    def rescale(raw: float, axis: str) -> int:
        lo, hi = ranges[axis]
        val = lo + (raw / 100) * (hi - lo)
        return min(RADAR_CAP, round(val))

    return {
        "notorieta": rescale(notorieta_raw if notorieta_raw is not None else 50, "notorieta"),
        "servizio_clienti": rescale(ranking_norm_raw, "servizio_clienti"),
        "prof_luce": rescale(prof_raw, "prof_luce"),
        "prof_gas": rescale(prof_raw, "prof_gas"),
        "ranking": rescale(ranking_norm_raw, "ranking"),
        "source": "derived",
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=None, help="Snapshot ARERA YYYY-MM-DD (default: auto-detect ultimo non vuoto)")
    args = ap.parse_args()

    snapshot_dir = ARERA_ROOT / args.date if args.date else detect_snapshot()
    log(f"Snapshot ARERA: {snapshot_dir.name}")

    rebrand_map = arera_parsers.load_rebrand_map()
    all_offers = arera_parsers.load_snapshot(snapshot_dir, rebrand_map)

    e_mlibero = next(snapshot_dir.glob("*_E_MLIBERO_*.xml"))
    g_mlibero = next(snapshot_dir.glob("*_G_MLIBERO_*.xml"))
    conditions = {**parse_conditions(e_mlibero), **parse_conditions(g_mlibero)}

    or_rows = parse_or_energy(OR_XLSX)
    or_partners = parse_or_partners(OR_XLSX)
    methodology = parse_or_methodology(OR_XLSX)

    active_partners = {slug_for_provider_name(name) for name, info in or_partners.items() if info["is_partner"]}
    active_partners.discard(None)
    log(f"Partner attivi (Direct+Live, O&R HL_Energy overview): {sorted(active_partners)}")
    if "illumia" in active_partners:
        has_energy_offers = any(slug_for_provider_name(r["provider_raw"]) == "illumia" for r in or_rows)
        log(f"NOTA: Illumia e' Live nel foglio O&R 2026-07-03 (era esclusa a marzo); offerte disponibili in sheet Energy: {has_energy_offers}")

    social_comments = parse_social_comments(SOCIAL_XLSX)
    ratings_data, providers_data, radar_data = load_curated()

    # Costruisco index cod_offerta -> componenti ARERA per confronto divergenza partner
    conditions_by_name: dict[tuple, dict] = {}
    for o in all_offers:
        if o["source"] not in ("E_MLIBERO", "G_MLIBERO"):
            continue
        slug = slug_for_provider_name(o["supplier_name"])
        if slug not in active_partners:
            continue
        commodity = "luce" if o["commodity"] == "NRJ" else "gas"
        key = (slug, commodity, norm(o["nome_offerta"]))
        cond = dict(conditions.get(o["cod_offerta"], {}))
        cond["_arera_unit_price"] = arera_offer_volumetric_price(o["components"])
        conditions_by_name[key] = cond

    arera_catalog = build_arera_offers(all_offers, conditions)
    partner_catalog = build_partner_offers(or_rows, conditions_by_name)

    # Per i 4 partner: SOLO il catalogo O&R (fonte di verita' Ops). Per gli altri: ARERA.
    non_partner_arera = [o for o in arera_catalog if o["provider_slug"] not in active_partners]
    all_catalog = non_partner_arera + partner_catalog

    # Fornitori inclusi = ARERA-present AND (rating O social sheet)
    arera_offer_count: dict[str, int] = defaultdict(int)
    for o in all_catalog:
        arera_offer_count[o["provider_slug"]] += 1

    included_slugs = set()
    for slug, info in PROVIDER_REGISTRY.items():
        if arera_offer_count.get(slug, 0) == 0:
            log(f"WARN: fornitore '{slug}' nessuna offerta ARERA trovata (nome non presente nello snapshot o non matchato), escluso")
            continue
        has_rating = info["rating_slug"] and info["rating_slug"] in ratings_data["providers"]
        has_social = info["social_sheet"] and info["social_sheet"] in social_comments and len(social_comments[info["social_sheet"]]) > 0
        if has_rating or has_social:
            included_slugs.add(slug)
        else:
            log(f"WARN: fornitore '{slug}' presente in ARERA ma senza recensioni/rating/commenti, escluso dal dataset")

    catalog_filtered = [o for o in all_catalog if o["provider_slug"] in included_slugs]
    selected = select_cheapest(catalog_filtered)
    log(f"Offerte selezionate: {len(selected)} (fornitori inclusi: {len(included_slugs)})")

    # Brand awareness da O&R Energy sheet non presente come colonna diretta per
    # fornitore (solo per-offerta 'Brand awareness' col9, usato come proxy medio)
    wb = load_workbook(OR_XLSX, read_only=True, data_only=True)
    ws = wb["Energy"]
    brand_awareness_raw: dict[str, list[float]] = defaultdict(list)
    for r in list(ws.iter_rows(values_only=True))[5:]:
        provider, ba = r[3], r[9]
        if provider and isinstance(ba, (int, float)):
            slug = slug_for_provider_name(str(provider))
            if slug:
                brand_awareness_raw[slug].append(float(ba))
    or_brand_awareness = {s: round((sum(v) / len(v)) * 20) for s, v in brand_awareness_raw.items()}  # scala 1-5 -> 0-100

    xoy_slugged = xoy_by_slug(radar_data["providers"])
    radar_ranges = curated_ranges(xoy_slugged)

    # ---- assembla providers ----
    providers_out = []
    for slug in sorted(included_slugs):
        info = PROVIDER_REGISTRY[slug]
        provider_out = {
            "slug": slug,
            "name": info["name"],
            "partner": slug in active_partners,
            "brand_color": BRAND_COLORS.get(slug, DEFAULT_COLOR),
        }
        if info["rating_slug"] and info["rating_slug"] in ratings_data["providers"]:
            r = ratings_data["providers"][info["rating_slug"]]
            rating_obj = {
                "value": r["value"], "scale": r["value_scale"], "source_url": r["source_url"], "collected_at": r["collected_at"],
            }
            if r.get("count") is not None:
                rating_obj["count"] = r["count"]
            if r.get("clusters"):
                rating_obj["clusters"] = r["clusters"]
            provider_out["rating"] = rating_obj
        if info["social_sheet"] and info["social_sheet"] in social_comments:
            comments = social_comments[info["social_sheet"]]
            if comments:
                provider_out["comments"] = comments
        if slug in providers_data.get("providers", {}):
            p = providers_data["providers"][slug]
            provider_out["facts"] = {k: v for k, v in p.items() if k != "source"} | {"source": p.get("source")}
        provider_out["radar"] = derive_radar(slug, xoy_slugged, radar_ranges, ratings_data["providers"], arera_offer_count, or_brand_awareness)
        providers_out.append(provider_out)

    for p in providers_out:
        for axis in RADAR_AXES:
            v = p["radar"][axis]
            if v >= 100:
                sys.exit(f"ERROR: radar '{axis}' del fornitore '{p['slug']}' e' {v} (>=100) — guardia anti-saturazione violata")

    offers_out = []
    for o in selected:
        offer_id = f"{o['provider_slug']}-{o['commodity']}-{o['pricing_type']}"
        offers_out.append({
            "id": offer_id,
            "provider_slug": o["provider_slug"],
            "commodity": o["commodity"],
            "pricing_type": o["pricing_type"],
            "name": o["name"],
            "unit_price": o["unit_price"],
            "spread": o["spread"],
            "ccv_month": round(o["ccv_month"], 4),
            "fasce": o["fasce"],
            "green": None,
            "terms": {k: v for k, v in o["terms"].items() if v not in (None, [], "")},
            "cta_url": f"https://www.papernest.it/luce-gas/fornitori-energia-elettrica/{PROVIDER_REGISTRY[o['provider_slug']]['rating_slug'] or o['provider_slug']}/offerte/",
            "price_source": o["price_source"],
        })

    # Merge condizioni curate per offerte partner senza terms ARERA (task 1.3)
    partner_terms = load_partner_terms()
    for offer_out in offers_out:
        if not offer_out["terms"] and offer_out["id"] in partner_terms:
            entry = partner_terms[offer_out["id"]]
            merged = {k: v for k, v in entry.items() if k not in ("source_url", "collected_at") and v not in (None, [], "")}
            merged["source_url"] = entry["source_url"]
            merged["collected_at"] = entry["collected_at"]
            merged["generic"] = entry.get("generic", False)
            offer_out["terms"] = merged

    config = {
        "pun": PUN, "psv": PSV,
        "benchmark": BENCHMARK,
        "regulated": methodology,
        "consumo_coeff": CONSUMO_COEFF,
        "snapshot_date": snapshot_dir.name,
        "generated_at": snapshot_dir.name,  # deterministico: data snapshot, non now() (nota implementation-guide.md)
    }

    out = {"config": config, "providers": providers_out, "offers": offers_out, "_run_log": RUN_LOG}

    TMP_DIR.mkdir(exist_ok=True)
    out_path = TMP_DIR / "comparator_data.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    log(f"Scritto {out_path} — {len(providers_out)} fornitori, {len(offers_out)} offerte")


if __name__ == "__main__":
    main()
