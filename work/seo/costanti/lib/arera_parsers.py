"""ARERA Portale Offerte parsers (PLACET CSV + MLIBERO XML).

Estratto da work/seo/arera/2026-04-13/match_offerte.py. Unica fonte di verità per
il parsing ARERA nel workflow `work/seo/costanti`.

Output unificato per offerta:
    {
        "source":        "E_PLACET" | "G_PLACET" | "E_MLIBERO" | "G_MLIBERO",
        "commodity":     "NRJ" | "GAS",
        "segmento":      "EP" | "GP" | "LML" | "GML",
        "cod_offerta":   str,
        "piva":          str,
        "nome_offerta":  str,
        "supplier_name": str,          # denominazione fornitore
        "tipo_offerta":  "fissa" | "variabile" | "FLAT",
        "tipo_cliente":  "domestico" | "microimpresa" | "condominio",
        "components": [
            {
                "macroarea":   str,
                "descrizione": str,
                "prezzo":      float,
                "prezzo_raw":  str,
                "um":          str,    # €/kWh, €/Smc, €/anno, …
                "fascia":      str,    # F1 | F2 | F3 | F0 | BF1 | BF23 | —
            }, ...
        ],
    }
"""
from __future__ import annotations

import csv
import xml.etree.ElementTree as ET
from pathlib import Path

import re
from urllib.parse import urlparse

from .text_match import norm

UNITA_MISURA = {
    "01": "€/anno", "02": "€/mese", "03": "€/kWh", "04": "€/Smc",
    "05": "%", "06": "€/pdp", "07": "€/pdr",
}
FASCIA = {
    "01": "F1", "02": "F2", "03": "F3",
    "07": "F7", "08": "F8", "91": "F0",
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

SEGMENTO_MAP = {
    "E_PLACET": "EP",
    "G_PLACET": "GP",
    "E_MLIBERO": "LML",
    "G_MLIBERO": "GML",
}


def _commodity(source: str) -> str:
    return "GAS" if source.startswith("G") else "NRJ"


_URL_STRIP_TLDS = (".it", ".com", ".eu", ".net", ".org", ".gas", ".energy", ".energia")
_URL_BAD_RESULTS = {"it", "com", "eu", "net", "org", "www", "company", "home",
                    "site", "web", "energia", "gas", "luce", "index", "page"}


def supplier_name_from_url(url: str) -> str:
    """Derive a supplier display name from a website URL.

    Returns empty string if the result is:
    - empty or shorter than 3 characters
    - in the generic-tokens blacklist (it, com, company, ...)

    Examples:
        https://www.3energia.it           -> "3energia"
        https://casa.a2aenergia.eu/foo    -> "a2aenergia"
        https://www.enel.it/              -> "enel"
        https://offerte.acegasapsamga.it  -> "acegasapsamga"
        https://www.be.com                -> ""    (too short)
        https://www.it                    -> ""    (generic)
    """
    if not url:
        return ""
    try:
        host = urlparse(url).hostname or url
    except Exception:
        host = url
    host = host.lower()
    # Strip any path/query early (handles trailing slash, e.g. "www.x.it/" → "www.x.it").
    # MUST run before TLD strip, otherwise ".it/" never matches ".it" and the host
    # falls through to the leftover-dot branch returning the TLD (Gotcha #1 regression).
    host = host.split("/", 1)[0]
    # Strip common subdomains
    for prefix in ("www.", "offerte.", "casa.", "business.", "clienti.", "my.", "area."):
        if host.startswith(prefix):
            host = host[len(prefix):]
            break
    # Strip common TLDs
    for tld in _URL_STRIP_TLDS:
        if host.endswith(tld):
            host = host[:-len(tld)]
            break
    if "." in host:
        # Leftover dot = un-stripped gTLD (".company") or a subdomain prefix
        # (it.met.com, lp.energit.it). The brand is the rightmost chunk that is
        # not a generic token — scan right-to-left for the first real label.
        chosen = ""
        for chunk in reversed([p for p in host.split(".") if p]):
            cleaned = re.sub(r"[^a-z0-9]", "", chunk)
            if len(cleaned) >= 3 and cleaned not in _URL_BAD_RESULTS:
                chosen = chunk
                break
        host = chosen
    host = re.sub(r"[^a-z0-9]", "", host)

    if len(host) < 3:
        return ""
    if host in _URL_BAD_RESULTS:
        return ""
    return host


def parse_xml_mlibero(path: str | Path, source: str) -> list[dict]:
    """Parse an ARERA MLIBERO XML file. `source` is e.g. "E_MLIBERO"."""
    tree = ET.parse(str(path))
    root = tree.getroot()
    ns = root.tag.split("}")[0] + "}" if "{" in root.tag else ""

    def tag(n: str) -> str:
        return f"{ns}{n}"

    commodity = _commodity(source)
    segmento = SEGMENTO_MAP[source]
    offers: list[dict] = []

    for offerta in root.findall(tag("offerta")):
        ids = offerta.find(tag("IdentificativiOfferta"))
        det = offerta.find(tag("DettaglioOfferta"))
        if ids is None or det is None:
            continue

        piva = (ids.findtext(tag("PIVA_UTENTE"), "") or "").strip()
        cod = (ids.findtext(tag("COD_OFFERTA"), "") or "").strip()
        nome = (det.findtext(tag("NOME_OFFERTA"), "") or "").strip()
        tipo_off = TIPO_OFFERTA.get((det.findtext(tag("TIPO_OFFERTA"), "") or "").strip(), "")
        tipo_cli = TIPO_CLIENTE.get((det.findtext(tag("TIPO_CLIENTE"), "") or "").strip(), "")

        # URL venditore (fallback per derivare supplier_name)
        url_sito = ""
        contatti = det.find(tag("Contatti"))
        if contatti is not None:
            url_sito = (contatti.findtext(tag("URL_SITO_VENDITORE"), "") or "").strip()

        components: list[dict] = []
        for comp in offerta.findall(tag("ComponenteImpresa")):
            macro = (comp.findtext(tag("MACROAREA"), "") or "").strip()
            descr = (comp.findtext(tag("DESCRIZIONE"), "") or "").strip()
            for ip in comp.findall(tag("IntervalloPrezzi")):
                prezzo = (ip.findtext(tag("PREZZO"), "") or "").strip()
                um = (ip.findtext(tag("UNITA_MISURA"), "") or "").strip()
                fascia = (ip.findtext(tag("FASCIA_COMPONENTE"), "") or "").strip()
                try:
                    prezzo_f = float(prezzo.replace(",", "."))
                except (ValueError, AttributeError):
                    prezzo_f = None
                if prezzo_f is None:
                    continue
                components.append({
                    "macroarea": MACROAREA.get(macro, f"macro={macro}"),
                    "descrizione": descr,
                    "prezzo": prezzo_f,
                    "prezzo_raw": prezzo,
                    "um": UNITA_MISURA.get(um, um),
                    "fascia": FASCIA.get(fascia, fascia) if fascia else "—",
                })

        offers.append({
            "source": source,
            "commodity": commodity,
            "segmento": segmento,
            "cod_offerta": cod,
            "piva": piva,
            "nome_offerta": nome,
            "nome_norm": norm(nome),
            "supplier_name": "",  # filled later from piva_map / url
            "url_sito": url_sito,
            "tipo_offerta": tipo_off,
            "tipo_cliente": tipo_cli,
            "components": components,
        })
    return offers


def parse_csv_placet(path: str | Path, source: str) -> tuple[list[dict], dict[str, str]]:
    """Parse an ARERA PLACET CSV. Returns (offers, piva_to_denominazione)."""
    offers: list[dict] = []
    piva_map: dict[str, str] = {}
    is_gas = source.startswith("G")
    commodity = _commodity(source)
    segmento = SEGMENTO_MAP[source]

    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        sample = f.read(4096)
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

            if piva and denom:
                piva_map[piva] = denom

            tipo_off = "fissa" if "fiss" in tipo_raw else ("variabile" if "var" in tipo_raw else tipo_raw)

            components: list[dict] = []

            def add_comp(label: str, macro: str, raw: str, um: str, fascia: str = "—") -> None:
                try:
                    pf = float(raw.replace(",", ".")) if raw else None
                except (ValueError, AttributeError):
                    pf = None
                if pf is None:
                    return
                components.append({
                    "macroarea": macro,
                    "descrizione": label,
                    "prezzo": pf,
                    "prezzo_raw": raw,
                    "um": um,
                    "fascia": fascia,
                })

            if is_gas:
                if tipo_off == "fissa":
                    add_comp("p_vol fisso", "Corrispettivo volumetrico",
                             row.get("p_vol") or "", "€/Smc", "unica")
                    add_comp("p_fix_f", "Corrispettivo fisso",
                             row.get("p_fix_f") or "", "€/anno")
                else:
                    add_comp("alpha (spread PSV)", "Spread indicizzato",
                             row.get("alpha") or "", "€/Smc", "unica")
                    add_comp("p_fix_v", "Corrispettivo fisso",
                             row.get("p_fix_v") or "", "€/anno")
            else:
                if tipo_off == "fissa":
                    for col, fkey in [
                        ("p_vol_f1", "F1"), ("p_vol_f2", "F2"), ("p_vol_f3", "F3"),
                        ("p_vol_mono", "F0"),
                        ("p_vol_bf1", "BF1"), ("p_vol_bf23", "BF23"),
                    ]:
                        add_comp(f"p_vol {fkey}", "Corrispettivo volumetrico",
                                 row.get(col) or "", "€/kWh", fkey)
                    add_comp("p_fix_f", "Corrispettivo fisso",
                             row.get("p_fix_f") or "", "€/anno")
                else:
                    add_comp("alpha (spread PUN)", "Spread indicizzato",
                             row.get("alpha") or "", "€/kWh", "unica")
                    add_comp("p_fix_v", "Corrispettivo fisso",
                             row.get("p_fix_v") or "", "€/anno")

            if not components:
                continue

            offers.append({
                "source": source,
                "commodity": commodity,
                "segmento": segmento,
                "cod_offerta": cod,
                "piva": piva,
                "nome_offerta": nome,
                "nome_norm": norm(nome),
                "supplier_name": denom,
                "url_sito": "",
                "tipo_offerta": tipo_off,
                "tipo_cliente": tipo_cli,
                "components": components,
            })
    return offers, piva_map


def load_rebrand_map(map_path: str | Path | None = None) -> dict[str, str]:
    """Load fornitore rebrand alias map from `lib/rebrand_map.yaml`.

    Returns dict {denominazione_storica_lower: denominazione_canonical}.
    Returns empty dict if file missing or `aliases` section empty.

    Vedi ADR `vault/decisions/2026-05-19_costanti-rebrand-map-alias.md`.
    """
    if map_path is None:
        map_path = Path(__file__).resolve().parent / "rebrand_map.yaml"
    p = Path(map_path)
    if not p.exists():
        return {}
    aliases: dict[str, str] = {}
    in_aliases = False
    for raw in p.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        stripped = line.lstrip()
        # Detect aliases section start
        if stripped.startswith("aliases:"):
            tail = stripped.split(":", 1)[1].strip()
            if tail in ("{}", ""):
                in_aliases = tail != "{}"
            else:
                in_aliases = True
            continue
        if not in_aliases:
            continue
        # Parse "key": "value"
        if ":" in stripped:
            k, _, v = stripped.partition(":")
            k = k.strip().strip('"').strip("'").lower()
            v = v.strip().strip('"').strip("'")
            if k and v:
                aliases[k] = v
    return aliases


def apply_rebrand_alias(supplier_name: str, alias_map: dict[str, str]) -> str:
    """Return canonical supplier name if `supplier_name` (case-insensitive)
    is in alias_map; otherwise return original unchanged.
    """
    if not supplier_name or not alias_map:
        return supplier_name
    key = supplier_name.strip().lower()
    return alias_map.get(key, supplier_name)


def load_snapshot(snapshot_dir: str | Path, rebrand_map: dict[str, str] | None = None) -> list[dict]:
    """Load all 4 ARERA files from a snapshot directory and return a flat list.

    `PO_Offerte_D_MLIBERO_*.xml` (Dual luce+gas) intenzionalmente **NON** parsato
    (Gotcha #7, ADR `2026-05-19_costanti-flat-skip-dual-ignore.md`).

    Se `rebrand_map` fornito (non None), applica alias fornitore PRIMA del return
    (Gotcha #9, ADR `2026-05-19_costanti-rebrand-map-alias.md`).
    """
    d = Path(snapshot_dir)
    files = {
        "E_PLACET": None, "G_PLACET": None,
        "E_MLIBERO": None, "G_MLIBERO": None,
    }
    for p in d.iterdir():
        name = p.name
        # NOTA: order matters — D_MLIBERO non parsato (Gotcha #7).
        # E_MLIBERO/G_MLIBERO check su prefisso esatto _E_/_G_ per evitare
        # match accidentale con altri pattern.
        if "_E_PLACET" in name and name.endswith(".csv"):
            files["E_PLACET"] = p
        elif "_G_PLACET" in name and name.endswith(".csv"):
            files["G_PLACET"] = p
        elif "_E_MLIBERO" in name and name.endswith(".xml"):
            files["E_MLIBERO"] = p
        elif "_G_MLIBERO" in name and name.endswith(".xml"):
            files["G_MLIBERO"] = p
        # PO_Offerte_D_MLIBERO_*.xml → matcha NESSUNO dei sopra (D non in E/G).

    missing = [k for k, v in files.items() if v is None]
    if missing:
        raise FileNotFoundError(f"Snapshot {d} incompleto, mancano: {missing}")

    e_placet, piva_e = parse_csv_placet(files["E_PLACET"], "E_PLACET")
    g_placet, piva_g = parse_csv_placet(files["G_PLACET"], "G_PLACET")
    piva_map = {**piva_e, **piva_g}

    e_ml = parse_xml_mlibero(files["E_MLIBERO"], "E_MLIBERO")
    g_ml = parse_xml_mlibero(files["G_MLIBERO"], "G_MLIBERO")

    # Enrich MLIBERO offers with supplier name:
    # 1. try piva_map (from PLACET CSVs)
    # 2. fallback: derive from URL_SITO_VENDITORE
    # 3. last resort: leave empty (will be skipped in step 2)
    for o in e_ml + g_ml:
        if o["supplier_name"]:
            continue
        from_piva = piva_map.get(o["piva"], "")
        if from_piva:
            o["supplier_name"] = from_piva
            continue
        from_url = supplier_name_from_url(o.get("url_sito", ""))
        if from_url and not from_url.isdigit():
            o["supplier_name"] = from_url

    all_offers = e_placet + g_placet + e_ml + g_ml

    # Apply rebrand alias (Gotcha #9)
    if rebrand_map:
        for o in all_offers:
            o["supplier_name_original"] = o["supplier_name"]
            o["supplier_name"] = apply_rebrand_alias(o["supplier_name"], rebrand_map)

    return all_offers
