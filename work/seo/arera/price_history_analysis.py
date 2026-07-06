#!/usr/bin/env python3
"""
ARERA Price History Analyzer
Analizza tutti gli snapshot ARERA e identifica offerte con stesso nome+fornitore
ma prezzi/scadenza diversi tra snapshot.

Output:
  price_history_report.html           — timeline completa per ogni offerta cambiata
  price_history_by_fornitore.html     — stessa analisi clusterizzata per fornitore
"""

import csv
import glob
import html as html_mod
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SNAPSHOT_DATES = [
    "2026-03-23", "2026-03-31", "2026-04-07", "2026-04-13",
    "2026-04-15", "2026-04-22", "2026-04-27", "2026-05-04",
    "2026-05-18", "2026-06-01", "2026-06-17", "2026-06-22",
]

# Overrides for snapshot dirs with non-standard naming
SNAPSHOT_DIR_OVERRIDES = {
}

REPORT_START = SNAPSHOT_DATES[0]
REPORT_END = SNAPSHOT_DATES[-1]
REPORT_SNAPSHOT_COUNT = len(SNAPSHOT_DATES)
REPORT_SUFFIX = f"{REPORT_START.replace('-', '')}_{REPORT_END.replace('-', '')}"

CATEGORIES = ["E_MLIBERO", "E_PLACET", "G_MLIBERO", "G_PLACET"]
CAT_LABELS = {
    "E_MLIBERO": "Luce ML",
    "E_PLACET":  "Luce PLACET",
    "G_MLIBERO": "Gas ML",
    "G_PLACET":  "Gas PLACET",
}

TIPO_OFFERTA_XML = {"01": "fissa", "02": "variabile"}
TIPO_CLIENTE_XML = {"01": "domestico", "02": "non domestico", "03": "condominio"}
FASCIA_MAP = {"01": "F1", "02": "F2", "03": "F3", "91": "F91", "07": "F7", "08": "F8"}

PRICE_FIELDS = ["F1", "F2", "F3", "MONO", "ALPHA", "PREZZO", "CCV"]
ALL_TRACKED = PRICE_FIELDS + ["data_fine", "durata"]

# Fornitori target (dal brief utente)
FORNITORI_TARGET = [
    "Wekiwi", "Iren", "Enel", "Eni Plenitude", "Acea", "A2A", "Sorgenia",
    "Edison", "Omnia Energia", "Optima", "4G Energia", "Hera", "Bluenergy",
    "Poste Energia", "Pulsee", "Jen Energia", "ASM Energia", "Acinque",
    "Argos", "Vivi Energia", "Nuovenergie", "Gelsia", "Audax Renewables",
    "Gas Way", "Met Energia", "Abenergie", "Agesp", "Tea Energia",
    "Astea Energia", "Egea", "Atena Vercelli", "Camer Gas e Power",
    "Ecom", "Ajo Energia", "Gaxa", "Italia Gas Luce", "NWG Energia",
    "Alperia", "CVA Energie", "AGSM AIM Energia", "Gritti Energia",
    "Sinergy Luce Gas", "S4 Energia", "E.ON", "Illumia", "Octopus Energy",
    "NeN", "Enercom",
]

# Overrides: keyword in raw fornitore → target name
FORNITORE_OVERRIDES = {
    "yada":         "NeN",
    "nen":          "NeN",
    "plenitude":    "Eni Plenitude",
    "e.on":         "E.ON",
    "eon energia":  "E.ON",
    "olimpia":      "Sinergy Luce Gas",
    "alleanza":     "Wekiwi",  # tentativo — verificare
    "a2a energia":  "A2A",
    "postep":       "Poste Energia",
    "poste energia": "Poste Energia",
    "octopus":      "Octopus Energy",
    "agsm":         "AGSM AIM Energia",
    "aim valore":   "AGSM AIM Energia",
    "cva":          "CVA Energie",
    "nwg":          "NWG Energia",
    "abenergie":    "Abenergie",
    "audax":        "Audax Renewables",
    "jen energia":  "Jen Energia",
    "met energia":  "Met Energia",
    "4g energia":   "4G Energia",
    "4genergia":    "4G Energia",
    "bluenergy":    "Bluenergy",
    "vivi energia": "Vivi Energia",
    "nuovenergie":  "Nuovenergie",
    "gelsia":       "Gelsia",
    "astea energia": "Astea Energia",  # must be before "tea energia" (longer = higher priority)
    "astea":        "Astea Energia",
    "tea energia":  "Tea Energia",
    "alperia":      "Alperia",
    "gritti":       "Gritti Energia",
    "s4 energia":   "S4 Energia",
    "illumia":      "Illumia",
    "enercom":      "Enercom",
    "agesp":        "Agesp",
    "acinque":      "Acinque",
    "omnia energia": "Omnia Energia",
    "italia gas":   "Italia Gas Luce",
    "camer":        "Camer Gas e Power",
    "gaxa":         "Gaxa",
    "ajo":          "Ajo Energia",
    "ecom":         "Ecom",
    "egea":         "Egea",
    "atena":        "Atena Vercelli",
    "argos energia": "Argos",
    "augusta ratio":    "Gas Way",   # Gas Way brand = Augusta Ratio S.p.A. in ARERA
    "gas way":          "Gas Way",
    "gasway.it":        "Gas Way",
    "camergasepower":   "Camer Gas e Power",
    "jenenergia":       "Jen Energia",
    "abenergie.it":     "Abenergie",
    "abenergie":        "Abenergie",
    "egea.it":          "Egea",
    "s4energia":        "S4 Energia",
    "pulsee":           "Pulsee",
    "asm energia":      "ASM Energia",
}

# Precompute normalized target names
def _norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", s.lower())

TARGET_NORM = {_norm(t): t for t in FORNITORI_TARGET}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def e(text):
    return html_mod.escape(str(text)) if text is not None else ""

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

def round6(v):
    return round(v, 6) if v is not None else None

def fmt_price(v):
    if v is None:
        return "—"
    return f"{v:.5f}"

def fmt_date(s):
    if not s:
        return "—"
    return s.split("_")[0] if "_" in s else s

def norm_offer_key(nome, fornitore):
    n = re.sub(r"\s+", " ", str(nome).strip().upper())
    f = re.sub(r"\s+", " ", str(fornitore).strip().upper())
    return (n, f)

def match_target_fornitore(raw_fornitore):
    """Map raw fornitore string to target name, or None."""
    raw = str(raw_fornitore).lower().strip()
    # Check overrides first (longest match)
    for kw, target in sorted(FORNITORE_OVERRIDES.items(), key=lambda x: -len(x[0])):
        if kw in raw:
            return target
    # Then check normalized target names
    raw_norm = _norm(raw)
    for tnorm, target in TARGET_NORM.items():
        if tnorm and tnorm in raw_norm:
            return target
    # Substring checks for simple short names
    for target in FORNITORI_TARGET:
        target_simple = re.sub(r"\s+energia$|\s+luce$|\s+gas$", "", target, flags=re.I)
        if _norm(target_simple) in raw_norm:
            return target
    return None

# ---------------------------------------------------------------------------
# Parsers
# ---------------------------------------------------------------------------

def snap_dir_for(snap):
    """Return actual directory path for a snapshot date string."""
    dirname = SNAPSHOT_DIR_OVERRIDES.get(snap, snap)
    return os.path.join(BASE_DIR, dirname)


def build_piva_map():
    """Build PIVA→denominazione map from all CSV PLACET files."""
    piva_map = {}
    for snap in SNAPSHOT_DATES:
        snap_dir = snap_dir_for(snap)
        for cat in ["E_PLACET", "G_PLACET"]:
            date_str = snap.replace("-", "")
            fpath = os.path.join(snap_dir, f"PO_Offerte_{cat}_{date_str}.csv")
            if not os.path.exists(fpath):
                continue
            try:
                with open(fpath, encoding="latin-1") as fh:
                    reader = csv.DictReader(fh)
                    for row in reader:
                        piva = (row.get("p_iva") or row.get("codice_fiscale") or "").strip()
                        den = (row.get("denominazione") or "").strip()
                        if piva and den:
                            piva_map[piva] = den
            except Exception:
                pass
    return piva_map


def parse_xml(fpath, snap_date, category, piva_map):
    """Parse XML MLIBERO file → list of offer dicts."""
    try:
        tree = ET.parse(fpath)
    except Exception as ex:
        print(f"  ERROR parsing {fpath}: {ex}", file=sys.stderr)
        return []
    root = tree.getroot()
    ns = (root.tag.split("}")[0] + "}") if "{" in root.tag else ""

    def tag(name):
        return f"{ns}{name}"

    is_gas = category.startswith("G_")
    offers = []

    for offerta in root.findall(tag("offerta")):
        ids_el = offerta.find(tag("IdentificativiOfferta"))
        if ids_el is None:
            continue
        piva = (ids_el.findtext(tag("PIVA_UTENTE")) or "").strip()
        cod  = (ids_el.findtext(tag("COD_OFFERTA")) or "").strip()

        det = offerta.find(tag("DettaglioOfferta"))
        if det is None:
            continue

        nome        = (det.findtext(tag("NOME_OFFERTA")) or "").strip()
        tipo_code   = (det.findtext(tag("TIPO_OFFERTA")) or "").strip()
        cliente_code= (det.findtext(tag("TIPO_CLIENTE")) or "").strip()
        durata      = (det.findtext(tag("DURATA")) or "").strip()
        tipo_offerta= TIPO_OFFERTA_XML.get(tipo_code, tipo_code)
        tipo_cliente= TIPO_CLIENTE_XML.get(cliente_code, cliente_code)

        # Fornitore name
        supplier = piva_map.get(piva, "")
        if not supplier:
            contatti = det.find(tag("Contatti"))
            if contatti is not None:
                url = (contatti.findtext(tag("URL_SITO_VENDITORE")) or "").strip()
                if url:
                    domain = re.sub(r"https?://(www\.)?", "", url).split("/")[0]
                    supplier = domain
        if not supplier:
            supplier = piva

        # Scadenza
        val_el = offerta.find(tag("ValiditaOfferta"))
        data_fine = ""
        if val_el is not None:
            data_fine = fmt_date(val_el.findtext(tag("DATA_FINE")) or "")

        # Prices
        energy = defaultdict(float)
        ccv = None

        for comp in offerta.findall(tag("ComponenteImpresa")):
            macroarea = (comp.findtext(tag("MACROAREA")) or "").strip()
            for ip in comp.findall(tag("IntervalloPrezzi")):
                fascia = (ip.findtext(tag("FASCIA_COMPONENTE")) or "").strip()
                prezzo = to_float(ip.findtext(tag("PREZZO")))
                um     = (ip.findtext(tag("UNITA_MISURA")) or "").strip()
                if prezzo is None:
                    continue
                # CCV: costi fissi (€/anno or €/mese), MACROAREA=01
                if um in ("01", "02") and macroarea == "01":
                    ccv = (ccv or 0.0) + prezzo
                # Prezzo energia: €/kWh (03) or €/Sm3/GJ (04)
                elif um in ("03", "04"):
                    if fascia:
                        field = FASCIA_MAP.get(fascia, f"F{fascia}")
                    else:
                        field = "MONO" if not is_gas else "MONO"
                    energy[field] = round6(energy[field] + prezzo)

        prices = {k: round6(v) for k, v in energy.items()}
        if ccv is not None:
            prices["CCV"] = round6(ccv)

        offers.append({
            "snap_date":   snap_date,
            "category":    category,
            "cod_offerta": cod,
            "nome":        nome,
            "supplier":    supplier,
            "tipo_offerta": tipo_offerta,
            "tipo_cliente": tipo_cliente,
            "prices":      prices,
            "data_fine":   data_fine,
            "durata":      durata,
            "source":      "xml",
        })

    return offers


def parse_csv_placet(fpath, snap_date, category):
    """Parse CSV PLACET file → list of offer dicts."""
    is_gas = category.startswith("G_")
    offers = []
    try:
        with open(fpath, encoding="latin-1") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                nome      = (row.get("nome_offerta") or "").strip()
                supplier  = (row.get("denominazione") or "").strip()
                cod       = (row.get("cod_offerta") or "").strip()
                tipo_off  = (row.get("tipo_offerta") or "").strip()
                tipo_cli  = (row.get("tipo_cliente") or "").strip()
                data_fine = fmt_date((row.get("data_fine") or "").strip())

                prices = {}
                tipo_norm = tipo_off.lower()
                is_fixed = "fiss" in tipo_norm

                if is_gas:
                    if is_fixed:
                        v = to_float(row.get("p_vol"))
                        if v is not None:
                            prices["PREZZO"] = round6(v)
                        ccv_v = to_float(row.get("p_fix_f"))
                    else:
                        alpha_v = to_float(row.get("alpha"))
                        if alpha_v is not None:
                            prices["ALPHA"] = round6(alpha_v)
                        ccv_v = to_float(row.get("p_fix_v"))
                else:
                    if is_fixed:
                        for field, col in [
                            ("F1", "p_vol_f1"), ("F2", "p_vol_f2"),
                            ("F3", "p_vol_f3"), ("MONO", "p_vol_mono"),
                        ]:
                            v = to_float(row.get(col))
                            if v is not None:
                                prices[field] = round6(v)
                        ccv_v = to_float(row.get("p_fix_f"))
                    else:
                        alpha_v = to_float(row.get("alpha"))
                        if alpha_v is not None:
                            prices["ALPHA"] = round6(alpha_v)
                        ccv_v = to_float(row.get("p_fix_v"))

                if ccv_v is not None:
                    prices["CCV"] = round6(ccv_v)

                offers.append({
                    "snap_date":    snap_date,
                    "category":     category,
                    "cod_offerta":  cod,
                    "nome":         nome,
                    "supplier":     supplier,
                    "tipo_offerta": tipo_off,
                    "tipo_cliente": tipo_cli,
                    "prices":       prices,
                    "data_fine":    data_fine,
                    "durata":       "",
                    "source":       "csv",
                })
    except Exception as ex:
        print(f"  ERROR parsing {fpath}: {ex}", file=sys.stderr)
    return offers

# ---------------------------------------------------------------------------
# Load all snapshots
# ---------------------------------------------------------------------------

def load_all_offers(piva_map):
    all_offers = []
    for snap in SNAPSHOT_DATES:
        snap_dir = snap_dir_for(snap)
        date_str = snap.replace("-", "")
        print(f"  Loading {snap}...", file=sys.stderr)
        for cat in CATEGORIES:
            if cat.endswith("MLIBERO"):
                fpath = os.path.join(snap_dir, f"PO_Offerte_{cat}_{date_str}.xml")
                if os.path.exists(fpath):
                    offers = parse_xml(fpath, snap, cat, piva_map)
                    all_offers.extend(offers)
            else:
                fpath = os.path.join(snap_dir, f"PO_Offerte_{cat}_{date_str}.csv")
                if os.path.exists(fpath):
                    offers = parse_csv_placet(fpath, snap, cat)
                    all_offers.extend(offers)
    return all_offers

# ---------------------------------------------------------------------------
# Build timelines
# ---------------------------------------------------------------------------

def build_timelines(all_offers):
    """
    Group offers by (nome_norm, supplier_norm).
    For each group, build sorted list of snapshots where offer appeared.
    Returns dict: key → list of offer dicts (sorted by snap_date).
    """
    groups = defaultdict(list)
    for o in all_offers:
        key = norm_offer_key(o["nome"], o["supplier"])
        groups[key].append(o)

    # Sort each group by snap_date and remove duplicate dates
    # (same offer can appear in multiple categories — keep separate by category)
    timelines = {}
    for key, offers in groups.items():
        # Sub-group by category
        by_cat = defaultdict(list)
        for o in offers:
            by_cat[o["category"]].append(o)
        for cat, cat_offers in by_cat.items():
            # Sort by snap_date, deduplicate (keep first per date)
            seen = {}
            for o in sorted(cat_offers, key=lambda x: x["snap_date"]):
                if o["snap_date"] not in seen:
                    seen[o["snap_date"]] = o
            timeline = list(seen.values())
            tkey = (key[0], key[1], cat)
            timelines[tkey] = timeline

    return timelines

def detect_changes(timeline):
    """
    Given list of offer snapshots (sorted by date), detect which fields changed.
    Returns (changed: bool, changes_per_snap: list of dicts with delta info).
    """
    if len(timeline) < 2:
        return False, []

    changed = False
    records = []

    for i, snap in enumerate(timeline):
        rec = {
            "snap_date":   snap["snap_date"],
            "prices":      snap["prices"],
            "data_fine":   snap["data_fine"],
            "durata":      snap["durata"],
            "cod_offerta": snap["cod_offerta"],
            "changed_fields": [],
        }
        if i > 0:
            prev = timeline[i - 1]
            # Check price fields
            all_fields = set(snap["prices"].keys()) | set(prev["prices"].keys())
            for f in sorted(all_fields):
                v_curr = snap["prices"].get(f)
                v_prev = prev["prices"].get(f)
                if v_curr != v_prev:
                    rec["changed_fields"].append(f)
                    changed = True
            # Check data_fine
            if snap["data_fine"] != prev["data_fine"]:
                rec["changed_fields"].append("data_fine")
                changed = True
            # Check durata
            if snap["durata"] != prev["durata"] and snap["durata"] and prev["durata"]:
                rec["changed_fields"].append("durata")
                changed = True
        records.append(rec)

    return changed, records

# ---------------------------------------------------------------------------
# HTML generation helpers
# ---------------------------------------------------------------------------

CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
       font-size: 13px; background: #f5f5f5; color: #222; }
.header { background: #1a1a2e; color: white; padding: 20px 30px; }
.header h1 { font-size: 22px; font-weight: 700; }
.header p  { font-size: 12px; color: #aaa; margin-top: 4px; }
.stats { display: flex; gap: 20px; padding: 16px 30px; background: #fff;
         border-bottom: 1px solid #e0e0e0; flex-wrap: wrap; }
.stat { background: #f0f4ff; border: 1px solid #c7d2fe; border-radius: 8px;
        padding: 10px 16px; }
.stat .n { font-size: 24px; font-weight: 700; color: #3730a3; }
.stat .l { font-size: 11px; color: #6b7280; margin-top: 2px; }
.filters { padding: 12px 30px; background: #fff; border-bottom: 1px solid #e5e5e5;
           display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }
input[type=text] { border: 1px solid #ccc; border-radius: 6px; padding: 6px 10px;
                   font-size: 13px; width: 280px; }
select { border: 1px solid #ccc; border-radius: 6px; padding: 6px 10px;
         font-size: 13px; background: white; }
.toc { padding: 12px 30px; background: #fffbeb; border-bottom: 1px solid #fcd34d; }
.toc a { color: #92400e; text-decoration: none; font-size: 12px; margin-right: 8px; }
.content { padding: 20px 30px; }
.section-header { background: #1a1a2e; color: white; padding: 10px 16px;
                  border-radius: 8px 8px 0 0; font-weight: 600; font-size: 14px;
                  margin-top: 24px; cursor: pointer; display: flex;
                  justify-content: space-between; align-items: center; }
.section-header .badge { background: #6366f1; color: white; border-radius: 12px;
                          padding: 2px 8px; font-size: 11px; }
.section-body { background: #fff; border: 1px solid #ddd; border-top: none;
                border-radius: 0 0 8px 8px; padding: 0; margin-bottom: 4px; }
.offer-card { border-bottom: 1px solid #f0f0f0; padding: 12px 16px; }
.offer-card:last-child { border-bottom: none; }
.offer-meta { display: flex; gap: 12px; align-items: baseline; flex-wrap: wrap;
              margin-bottom: 8px; }
.offer-name { font-weight: 600; font-size: 13px; color: #111; }
.badge-cat  { background: #dbeafe; color: #1e40af; border-radius: 4px;
              padding: 2px 7px; font-size: 11px; }
.badge-tipo { background: #dcfce7; color: #166534; border-radius: 4px;
              padding: 2px 7px; font-size: 11px; }
.badge-tipo.variabile { background: #fef9c3; color: #713f12; }
.badge-tipo.sconosciuto { background: #f3f4f6; color: #6b7280; }
.badge-cli  { background: #f3e8ff; color: #6b21a8; border-radius: 4px;
              padding: 2px 7px; font-size: 11px; }
table { width: 100%; border-collapse: collapse; font-size: 12px; }
th { background: #f8fafc; text-align: left; padding: 6px 8px;
     border-bottom: 2px solid #e2e8f0; color: #64748b; font-weight: 600;
     white-space: nowrap; }
td { padding: 5px 8px; border-bottom: 1px solid #f1f5f9; white-space: nowrap; }
td.changed { background: #fef3c7; font-weight: 700; color: #92400e; }
td.new      { background: #dcfce7; font-weight: 700; color: #166534; }
td.removed  { background: #fee2e2; font-weight: 700; color: #991b1b; }
.date-col { color: #6b7280; font-size: 11px; }
.hidden { display: none !important; }
.fornitore-badge { background: #e0e7ff; color: #3730a3; border-radius: 4px;
                   padding: 2px 7px; font-size: 11px; margin-right: 4px; }
"""

JS = """
function filterOffers() {
  const q = document.getElementById('search').value.toLowerCase();
  const cat = document.getElementById('filter-cat').value;
  const tipo = document.getElementById('filter-tipo').value;
  const supEl = document.getElementById('filter-supplier');
  const sup = supEl ? supEl.value : '';
  const cards = document.querySelectorAll('.offer-card');
  const sections = document.querySelectorAll('.offer-section');

  cards.forEach(card => {
    const text = card.dataset.search || '';
    const cardCat = card.dataset.cat || '';
    const cardTipo = card.dataset.tipo || '';
    const cardSup = card.dataset.supplier || '';
    const m = (!q || text.includes(q)) &&
              (!cat  || cardCat === cat) &&
              (!tipo || cardTipo === tipo) &&
              (!sup  || cardSup === sup);
    card.classList.toggle('hidden', !m);
  });

  sections.forEach(sec => {
    const visCards = sec.querySelectorAll('.offer-card:not(.hidden)');
    sec.classList.toggle('hidden', visCards.length === 0);
    const badge = sec.querySelector('.badge');
    if (badge) badge.textContent = visCards.length + ' offerte';
    // Auto-open if filtering by supplier and section has matches
    if (sup && visCards.length > 0) {
      const body = sec.querySelector('.section-body');
      if (body) body.classList.remove('hidden');
      const ic = sec.querySelector('.toggle-icon');
      if (ic) ic.textContent = '▼';
    }
  });
}

function toggleSection(el) {
  const body = el.nextElementSibling;
  body.classList.toggle('hidden');
  el.querySelector('.toggle-icon').textContent =
    body.classList.contains('hidden') ? '▶' : '▼';
}

function expandAll() {
  document.querySelectorAll('.section-body').forEach(b => b.classList.remove('hidden'));
  document.querySelectorAll('.toggle-icon').forEach(i => i.textContent = '▼');
}

function collapseAll() {
  document.querySelectorAll('.section-body').forEach(b => b.classList.add('hidden'));
  document.querySelectorAll('.toggle-icon').forEach(i => i.textContent = '▶');
}
"""

def price_table_html(records, snap_dates_present):
    """Render timeline table for one offer."""
    # Collect all price fields used
    all_price_fields = []
    for f in ["F1", "F2", "F3", "MONO", "CCV"]:
        if any(f in r["prices"] for r in records):
            all_price_fields.append(f)

    has_data_fine = any(r["data_fine"] for r in records)
    has_durata = any(r["durata"] for r in records)

    cols = ["Data snap"] + all_price_fields
    if has_data_fine:
        cols.append("Scadenza offerta")
    if has_durata:
        cols.append("Durata (mesi)")
    cols.append("COD_OFFERTA")

    header = "<tr>" + "".join(f"<th>{c}</th>" for c in cols) + "</tr>"

    rows = []
    for i, rec in enumerate(records):
        changed_set = set(rec["changed_fields"])
        cells = [f'<td class="date-col">{e(rec["snap_date"])}</td>']
        for f in all_price_fields:
            v = rec["prices"].get(f)
            css = ""
            if i > 0:
                prev_v = records[i-1]["prices"].get(f)
                if v is None and prev_v is not None:
                    css = "removed"
                elif v is not None and prev_v is None:
                    css = "new"
                elif v != prev_v:
                    css = "changed"
            cells.append(f'<td class="{css}">{fmt_price(v)}</td>')
        if has_data_fine:
            css = "changed" if "data_fine" in changed_set else ""
            cells.append(f'<td class="{css}">{e(rec["data_fine"] or "—")}</td>')
        if has_durata:
            css = "changed" if "durata" in changed_set else ""
            cells.append(f'<td class="{css}">{e(rec["durata"] or "—")}</td>')
        cells.append(f'<td style="color:#999;font-size:10px">{e(rec["cod_offerta"])}</td>')
        rows.append("<tr>" + "".join(cells) + "</tr>")

    return f"""<table>{header}{"".join(rows)}</table>"""


def render_offer_card(nome, supplier, cat, timeline, records):
    """Render single offer card HTML."""
    tipo = timeline[0]["tipo_offerta"]
    cliente = timeline[0]["tipo_cliente"]
    cat_label = CAT_LABELS.get(cat, cat)
    tipo_css = tipo if tipo in ("fissa", "variabile") else "sconosciuto"
    table = price_table_html(records, [r["snap_date"] for r in records])
    search_str = f"{nome} {supplier} {cat} {tipo}".lower()
    sup_slug = _norm(supplier)
    return (
        f'<div class="offer-card" data-search="{e(search_str)}" '
        f'data-cat="{e(cat)}" data-tipo="{e(tipo)}" data-supplier="{e(sup_slug)}">'
        f'<div class="offer-meta">'
        f'<span class="offer-name">{e(nome)}</span>'
        f'<span class="badge-cat">{e(cat_label)}</span>'
        f'<span class="badge-tipo {tipo_css}">{e(tipo)}</span>'
        f'<span class="badge-cli">{e(cliente)}</span>'
        f'</div>'
        f'{table}'
        f'</div>'
    )

# ---------------------------------------------------------------------------
# Report 1: Tutte le offerte cambiate, per fornitore (alfabetico)
# ---------------------------------------------------------------------------

def build_report1(changed_data):
    """
    changed_data: list of (nome, supplier, cat, timeline, records)
    Group by supplier, sort alphabetically.
    """
    by_supplier = defaultdict(list)
    for item in changed_data:
        nome, supplier, cat, timeline, records = item
        by_supplier[supplier].append(item)

    total_offers = len(changed_data)
    total_fornitori = len(by_supplier)
    total_luce = sum(1 for it in changed_data if it[2].startswith("E_"))
    total_gas  = sum(1 for it in changed_data if it[2].startswith("G_"))

    # Supplier dropdown options (sorted alphabetically)
    supplier_opts = "".join(
        f'<option value="{e(_norm(s))}">{e(s)} ({len(v)})</option>'
        for s, v in sorted(by_supplier.items())
    )

    sections = []
    for supplier in sorted(by_supplier.keys()):
        items = sorted(by_supplier[supplier], key=lambda x: (x[2], x[0]))
        cards = "".join(render_offer_card(*it) for it in items)
        sid = _norm(supplier)
        sections.append(
            f'<div class="offer-section" id="{sid}">'
            f'<div class="section-header" onclick="toggleSection(this)">'
            f'<span>{e(supplier)}</span>'
            f'<span><span class="badge">{len(items)} offerte</span>'
            f' <span class="toggle-icon">▼</span></span>'
            f'</div>'
            f'<div class="section-body">{cards}</div>'
            f'</div>'
        )

    return f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<title>ARERA Price History — Offerte Cambiate</title>
<style>{CSS}</style>
</head>
<body>
<div class="header">
  <h1>ARERA Price History — Offerte Cambiate ({REPORT_START} → {REPORT_END})</h1>
  <p>Offerte con stesso nome+fornitore ma prezzi o scadenza diversi tra snapshot. {REPORT_SNAPSHOT_COUNT} snapshot analizzati.</p>
</div>
<div class="stats">
  <div class="stat"><div class="n">{total_offers}</div><div class="l">Offerte cambiate</div></div>
  <div class="stat"><div class="n">{total_fornitori}</div><div class="l">Fornitori</div></div>
  <div class="stat"><div class="n">{total_luce}</div><div class="l">Luce (E)</div></div>
  <div class="stat"><div class="n">{total_gas}</div><div class="l">Gas (G)</div></div>
</div>
<div class="filters">
  <input type="text" id="search" placeholder="Filtra per nome offerta..." oninput="filterOffers()">
  <select id="filter-supplier" onchange="filterOffers()">
    <option value="">Tutti i fornitori ({total_fornitori})</option>
    {supplier_opts}
  </select>
  <select id="filter-cat" onchange="filterOffers()">
    <option value="">Tutte le categorie</option>
    <option value="E_MLIBERO">Luce ML</option>
    <option value="E_PLACET">Luce PLACET</option>
    <option value="G_MLIBERO">Gas ML</option>
    <option value="G_PLACET">Gas PLACET</option>
  </select>
  <select id="filter-tipo" onchange="filterOffers()">
    <option value="">Tutti i tipi</option>
    <option value="fissa">Fissa</option>
    <option value="variabile">Variabile</option>
  </select>
  <button onclick="expandAll()" style="border:1px solid #ccc;border-radius:6px;padding:6px 12px;background:#fff;cursor:pointer;font-size:12px;">Apri tutto</button>
  <button onclick="collapseAll()" style="border:1px solid #ccc;border-radius:6px;padding:6px 12px;background:#fff;cursor:pointer;font-size:12px;">Chiudi tutto</button>
</div>
<div class="content">{"".join(sections)}</div>
<script>{JS}</script>
</body>
</html>"""

# ---------------------------------------------------------------------------
# Report 2: Per fornitori target
# ---------------------------------------------------------------------------

def build_report2(changed_data):
    """
    Group changed offers by fornitori target list.
    """
    # Map each changed offer to target fornitore
    target_map = defaultdict(list)
    for item in changed_data:
        nome, supplier, cat, timeline, records = item
        target = match_target_fornitore(supplier)
        if target:
            target_map[target].append(item)

    total_matched = sum(len(v) for v in target_map.values())
    total_fornitori = len(target_map)

    sections = []
    for target in FORNITORI_TARGET:
        items = target_map.get(target)
        if not items:
            continue
        items_sorted = sorted(items, key=lambda x: (x[2], x[0]))
        cards = "".join(render_offer_card(*it) for it in items_sorted)
        sid = _norm(target)

        # Stats per fornitore
        n_luce = sum(1 for it in items if it[2].startswith("E_"))
        n_gas  = sum(1 for it in items if it[2].startswith("G_"))
        n_fisse= sum(1 for it in items if it[3][0]["tipo_offerta"] == "fissa")
        n_var  = sum(1 for it in items if it[3][0]["tipo_offerta"] == "variabile")

        sections.append(
            f'<div class="offer-section" id="{sid}">'
            f'<div class="section-header" onclick="toggleSection(this)">'
            f'<span>{e(target)}</span>'
            f'<span>'
            f'<span class="badge">{len(items)} offerte</span>'
            f' &nbsp; <span style="font-size:11px;color:#aaa">'
            f'Luce {n_luce} | Gas {n_gas} | Fisse {n_fisse} | Var {n_var}</span>'
            f' <span class="toggle-icon">▶</span>'
            f'</span>'
            f'</div>'
            f'<div class="section-body hidden">{cards}</div>'
            f'</div>'
        )

    # Fornitori target senza offerte cambiate
    missing = [t for t in FORNITORI_TARGET if t not in target_map]
    if missing:
        missing_html = ", ".join(e(t) for t in missing)
        sections.append(
            f'<div style="padding:16px;background:#f0fdf4;border:1px solid #86efac;'
            f'border-radius:8px;margin-top:20px;font-size:12px;">'
            f'<strong>Fornitori senza offerte cambiate:</strong> {missing_html}'
            f'</div>'
        )

    return f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<title>ARERA Price History — Per Fornitore</title>
<style>{CSS}</style>
</head>
<body>
<div class="header">
  <h1>ARERA Price History — Offerte Cambiate per Fornitore ({REPORT_START} → {REPORT_END})</h1>
  <p>Offerte cambiate clusterizzate per 48 fornitori target. Solo offerte in lista incluse.</p>
</div>
<div class="stats">
  <div class="stat"><div class="n">{total_matched}</div><div class="l">Offerte target cambiate</div></div>
  <div class="stat"><div class="n">{total_fornitori}</div><div class="l">Fornitori con cambiamenti</div></div>
  <div class="stat"><div class="n">{len(missing)}</div><div class="l">Fornitori senza cambiamenti</div></div>
</div>
<div class="filters">
  <input type="text" id="search" placeholder="Filtra per nome offerta..." oninput="filterOffers()">
  <select id="filter-cat" onchange="filterOffers()">
    <option value="">Tutte le categorie</option>
    <option value="E_MLIBERO">Luce ML</option>
    <option value="E_PLACET">Luce PLACET</option>
    <option value="G_MLIBERO">Gas ML</option>
    <option value="G_PLACET">Gas PLACET</option>
  </select>
  <select id="filter-tipo" onchange="filterOffers()">
    <option value="">Tutti i tipi</option>
    <option value="fissa">Fissa</option>
    <option value="variabile">Variabile</option>
  </select>
  <button onclick="expandAll()" style="border:1px solid #ccc;border-radius:6px;padding:6px 12px;background:#fff;cursor:pointer;font-size:12px;">Apri tutto</button>
  <button onclick="collapseAll()" style="border:1px solid #ccc;border-radius:6px;padding:6px 12px;background:#fff;cursor:pointer;font-size:12px;">Chiudi tutto</button>
</div>
<div class="content">{"".join(sections)}</div>
<script>{JS}</script>
</body>
</html>"""

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print("[1/4] Building PIVA→fornitore map...", file=sys.stderr)
    piva_map = build_piva_map()
    print(f"      {len(piva_map)} PIVAs mapped", file=sys.stderr)

    print("[2/4] Loading all snapshots...", file=sys.stderr)
    all_offers = load_all_offers(piva_map)
    print(f"      {len(all_offers)} total offer-snapshots loaded", file=sys.stderr)

    print("[3/4] Building timelines + detecting changes...", file=sys.stderr)
    timelines = build_timelines(all_offers)
    print(f"      {len(timelines)} unique (nome, fornitore, cat) groups", file=sys.stderr)

    changed_data = []
    for (nome, supplier, cat), timeline in timelines.items():
        changed, records = detect_changes(timeline)
        if changed:
            changed_data.append((nome, supplier, cat, timeline, records))

    changed_data.sort(key=lambda x: (x[1].upper(), x[2], x[0]))
    print(f"      {len(changed_data)} offerte con cambiamenti rilevati", file=sys.stderr)

    print("[4/4] Generating HTML reports...", file=sys.stderr)

    out1 = os.path.join(BASE_DIR, f"price_history_report_{REPORT_SUFFIX}.html")
    with open(out1, "w", encoding="utf-8") as fh:
        fh.write(build_report1(changed_data))
    print(f"      Report 1: {out1}", file=sys.stderr)

    out2 = os.path.join(BASE_DIR, f"price_history_by_fornitore_{REPORT_SUFFIX}.html")
    with open(out2, "w", encoding="utf-8") as fh:
        fh.write(build_report2(changed_data))
    print(f"      Report 2: {out2}", file=sys.stderr)

    print("\nDone.", file=sys.stderr)
    print(f"  {len(changed_data)} offerte cambiate su {len(timelines)} totali")
    print(f"  Report 1: {out1}")
    print(f"  Report 2: {out2}")


if __name__ == "__main__":
    main()
