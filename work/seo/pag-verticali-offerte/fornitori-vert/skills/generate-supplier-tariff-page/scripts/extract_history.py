#!/usr/bin/env python3
"""Extract historical offerta prices from ARERA XML snapshots.

Walks all PO_Offerte_{E,G}_MLIBERO_*.xml under work/seo/arera/, filters by
PIVA_UTENTE matching the requested fornitore, and outputs per cod_offerta
a time series of (date, price_F1, fascia, tipo).

Output: {fornitore}/input/historical_prices.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from datetime import datetime

import lxml.etree as ET

NS = {"a": "http://www.acquirenteunico.it/schemas/SII_AU/OffertaRetail/01"}

TIPO_LABEL = {"01": "fisso", "02": "variabile", "03": "altro"}
UM_LABEL = {"01": "€", "02": "€/anno", "03": "€/kWh", "04": "€/Smc", "05": "%"}

DATE_RE = re.compile(r"_MLIBERO_(\d{8})\.xml$")


def _t(el, path):
    e = el.find(path, NS)
    return (e.text or "").strip() if e is not None and e.text else None


def parse_snap_xml(xml_path: Path, target_piva: str):
    """Return list of {cod, nome, tipo, commodity, fascia, prezzo, um, date}"""
    fname = xml_path.name
    m = DATE_RE.search(fname)
    if not m:
        return []
    date_iso = f"{m.group(1)[:4]}-{m.group(1)[4:6]}-{m.group(1)[6:8]}"
    commodity = "luce" if "_E_" in fname else "gas" if "_G_" in fname else None
    if commodity is None:
        return []

    try:
        root = ET.parse(str(xml_path)).getroot()
    except Exception as e:
        print(f"WARN: parse fail {xml_path}: {e}", file=sys.stderr)
        return []

    out = []
    for off in root.findall("a:offerta", NS):
        piva = _t(off, ".//a:PIVA_UTENTE")
        if piva != target_piva:
            continue
        cod = _t(off, ".//a:COD_OFFERTA")
        nome = _t(off, ".//a:NOME_OFFERTA")
        tipo_code = _t(off, ".//a:DettaglioOfferta/a:TIPO_OFFERTA")
        tipo = TIPO_LABEL.get(tipo_code, "?")
        # Find materia prima component (MACROAREA=06 luce, 04 gas)
        for ci in off.findall(".//a:ComponenteImpresa", NS):
            ma = _t(ci, "a:MACROAREA")
            if ma not in ("06", "04"):
                continue
            # Collect all IntervalloPrezzi
            for ip in ci.findall("a:IntervalloPrezzi", NS):
                fascia = _t(ip, "a:FASCIA_COMPONENTE") or "01"
                prezzo_raw = _t(ip, "a:PREZZO")
                um = _t(ip, "a:UNITA_MISURA")
                try:
                    prezzo = float(prezzo_raw) if prezzo_raw else None
                except ValueError:
                    prezzo = None
                # For LUCE: keep F1 (fascia "02") OR mono (fascia "01") if no F1
                # For GAS: keep MONO (fascia "01")
                # Convention: ARERA fascia codes — 01=mono, 02=F1, 03=F2, 04=F3
                out.append({
                    "cod": cod,
                    "nome": nome,
                    "tipo": tipo,
                    "commodity": commodity,
                    "fascia": fascia,
                    "prezzo": prezzo,
                    "um": um,
                    "date": date_iso,
                })
    return out


def pick_canonical_price(rows):
    """From multiple fascia rows for the same (cod, date, commodity),
    pick the single representative price.
    LUCE: prefer fascia 02 (F1), else 01 (mono), else first.
    GAS: prefer fascia 01 (mono), else first.
    """
    by_key = {}
    for r in rows:
        key = (r["cod"], r["date"], r["commodity"])
        by_key.setdefault(key, []).append(r)
    out = []
    for key, items in by_key.items():
        commodity = key[2]
        if commodity == "luce":
            pick = next((r for r in items if r["fascia"] == "02"), None)
            if pick is None:
                pick = next((r for r in items if r["fascia"] == "01"), None)
        else:
            pick = next((r for r in items if r["fascia"] == "01"), None)
        if pick is None and items:
            pick = items[0]
        if pick:
            out.append(pick)
    return out


def _norm_name(name):
    """Normalize offerta name for grouping: lowercase, strip, collapse whitespace."""
    if not name:
        return ""
    return " ".join(name.strip().lower().split())


def aggregate_by_name(rows):
    """Group rows by (nome_offerta, commodity, tipo) since cod_offerta changes
    per ARERA re-registration. Average prices when multiple cod_offerta exist
    for same name on same date (rare)."""
    grouped = {}
    for r in rows:
        if not r.get("nome"):
            continue
        key = (_norm_name(r["nome"]), r["commodity"], r["tipo"])
        if key not in grouped:
            grouped[key] = {
                "nome": r["nome"].strip(),
                "tipo": r["tipo"],
                "commodity": r["commodity"],
                "um": r["um"],
                "cod_offerta_examples": set(),
                "_by_date": {},
            }
        if r["cod"]:
            grouped[key]["cod_offerta_examples"].add(r["cod"])
        d = r["date"]
        if d not in grouped[key]["_by_date"]:
            grouped[key]["_by_date"][d] = []
        if r["prezzo"] is not None:
            grouped[key]["_by_date"][d].append(r["prezzo"])

    # Finalize: average per-date if multiple, drop _by_date scratch
    out = {}
    for key, info in grouped.items():
        nome_norm = key[0]
        prices = []
        for date, vals in sorted(info["_by_date"].items()):
            if not vals:
                continue
            avg = sum(vals) / len(vals)
            prices.append({"date": date, "price": round(avg, 6)})
        info.pop("_by_date")
        info["cod_offerta_examples"] = sorted(info["cod_offerta_examples"])[:3]
        info["prices"] = prices
        out_key = f"{nome_norm}__{key[1]}__{key[2]}"
        out[out_key] = info
    return out


def main():
    ap = argparse.ArgumentParser(description="Extract historical offerta prices from ARERA XML snaps")
    ap.add_argument("--fornitore", required=True, help="slug (must exist in master)")
    ap.add_argument("--master", required=True, help="path to fornitori-master.json")
    ap.add_argument("--arera-root", required=True, help="path to work/seo/arera/")
    ap.add_argument("--out", required=True, help="output JSON path")
    args = ap.parse_args()

    master = json.loads(Path(args.master).read_text())
    forn = master.get(args.fornitore)
    if not forn:
        print(f"ERR: fornitore '{args.fornitore}' not in master", file=sys.stderr)
        sys.exit(1)
    piva = forn.get("piva")
    if not piva:
        print(f"ERR: master[{args.fornitore}].piva missing — add it first", file=sys.stderr)
        sys.exit(1)

    arera_root = Path(args.arera_root)
    xmls = sorted(arera_root.rglob("PO_Offerte_E_MLIBERO_*.xml")) + sorted(arera_root.rglob("PO_Offerte_G_MLIBERO_*.xml"))
    print(f"Scanning {len(xmls)} XML snapshots for PIVA={piva}", file=sys.stderr)

    all_rows = []
    for xml in xmls:
        rows = parse_snap_xml(xml, piva)
        all_rows.extend(rows)
        if rows:
            print(f"  {xml.name}: {len(rows)} rows", file=sys.stderr)

    canonical = pick_canonical_price(all_rows)
    grouped = aggregate_by_name(canonical)

    # Date range
    all_dates = sorted({p["date"] for g in grouped.values() for p in g["prices"]})
    date_range = [all_dates[0], all_dates[-1]] if all_dates else [None, None]

    output = {
        "fornitore_slug": args.fornitore,
        "piva": piva,
        "snap_count": len(all_dates),
        "date_range": date_range,
        "snap_dates": all_dates,
        "offerte_history": grouped,
    }

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(output, indent=2, ensure_ascii=False))
    print(f"OK: {len(grouped)} offerte × {len(all_dates)} snaps -> {out_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
