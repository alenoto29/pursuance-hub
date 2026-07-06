#!/usr/bin/env python3
"""Enrich offerte_extracted.json with sconto data from ARERA XML.

Match by COD_OFFERTA. Adds `sconti: [{nome, descrizione, prezzo, unita_misura, tipologia}]`
to each offer (empty list if no sconto). Run after extract_offers.py, before assemble.

ARERA UNITA_MISURA codes (as observed in 2026-05-04 snap):
  01 = € (una tantum / fisso)
  02 = €/anno
  03 = €/kWh (luce)
  04 = €/Smc (gas)
  05 = %

ARERA TIPOLOGIA codes:
  01 = Sconto sul prezzo
  02 = Sconto sul totale bolletta
  03 = Bonus una tantum
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import lxml.etree as ET

NS = {"a": "http://www.acquirenteunico.it/schemas/SII_AU/OffertaRetail/01"}

UM_LABEL = {"01": "€", "02": "€/anno", "03": "€/kWh", "04": "€/Smc", "05": "%"}
TIPO_LABEL = {"01": "sconto sul prezzo", "02": "sconto sul totale", "03": "bonus una tantum"}


def _t(el, path):
    e = el.find(path, NS)
    return (e.text or "").strip() if e is not None and e.text else None


def parse_xml_sconti(xml_path):
    """Return {cod_offerta: [sconto_dict, ...]}"""
    tree = ET.parse(str(xml_path))
    root = tree.getroot()
    out = {}
    for off in root.findall("a:offerta", NS):
        cod = _t(off, ".//a:COD_OFFERTA")
        if not cod:
            continue
        sconti = []
        for s in off.findall(".//a:Sconto", NS):
            nome = _t(s, "a:NOME")
            descr = _t(s, "a:DESCRIZIONE")
            prezzi = []
            for ps in s.findall("a:PrezziSconto", NS):
                tipologia = _t(ps, "a:TIPOLOGIA")
                prezzo = _t(ps, "a:PREZZO")
                unita = _t(ps, "a:UNITA_MISURA")
                if prezzo:
                    prezzi.append({
                        "tipologia": tipologia,
                        "tipologia_label": TIPO_LABEL.get(tipologia, tipologia),
                        "prezzo": prezzo,
                        "unita_misura": unita,
                        "unita_label": UM_LABEL.get(unita, unita),
                    })
            if prezzi or nome:
                sconti.append({"nome": nome, "descrizione": descr, "prezzi": prezzi})
        if sconti:
            out[cod] = sconti
    return out


def main():
    ap = argparse.ArgumentParser(description="Enrich offerte JSON with ARERA sconti")
    ap.add_argument("--offerte", required=True, help="offerte_extracted.json (in/out)")
    ap.add_argument("--xml-luce", required=True, help="PO_Offerte_E_MLIBERO_*.xml")
    ap.add_argument("--xml-gas", required=True, help="PO_Offerte_G_MLIBERO_*.xml")
    args = ap.parse_args()

    sconti_luce = parse_xml_sconti(args.xml_luce)
    sconti_gas = parse_xml_sconti(args.xml_gas)
    sconti_all = {**sconti_luce, **sconti_gas}
    print(f"Sconti map: {len(sconti_luce)} luce + {len(sconti_gas)} gas = {len(sconti_all)} unique cod")

    data = json.loads(Path(args.offerte).read_text())
    enriched = 0
    for o in data.get("offerte", []):
        cod = o.get("cod_offerta")
        o["sconti"] = sconti_all.get(cod, []) if cod else []
        if o["sconti"]:
            enriched += 1

    Path(args.offerte).write_text(json.dumps(data, indent=2, ensure_ascii=False))
    print(f"Offers enriched with sconto: {enriched}/{len(data.get('offerte', []))}")
    print(f"Wrote → {args.offerte}")


if __name__ == "__main__":
    main()
