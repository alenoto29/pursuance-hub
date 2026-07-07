#!/usr/bin/env python3
"""Ranking filtrati per fornitore con 'mother page' su papernest.it.
Stessa metodologia di build_best_offers.py. Usato per popolare tabelle lunghe
e proporre ranking delle altre pagine compara."""
from __future__ import annotations
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "work" / "seo" / "costanti"))
from lib.arera_parsers import load_snapshot  # noqa

PUN, PSV = 0.1195, 0.5018
CONS = {"luce": 200, "gas": 80}
CEIL = {"luce": 0.7, "gas": 2.0}
PRIO = ["F1", "F0", "BF1", "unica", "—", "F2", "F3", "BF23"]

# fornitori con pagina dedicata su papernest.it (compara/ + fornitori-energia-elettrica/)
MOTHER = {
    "iren": "Iren", "enel": "Enel", "eni": "Eni", "plenitude": "Eni Plenitude",
    "edison": "Edison", "a2a": "A2A", "sorgenia": "Sorgenia", "hera": "Hera",
    "engie": "Engie", "dolomiti": "Dolomiti Energia", "estra": "Estra",
    "acea": "Acea", "wekiwi": "Wekiwi", "octopus": "Octopus", "eon": "E.ON",
    "e.on": "E.ON", "pulsee": "Pulsee", "axpo": "Axpo", "alperia": "Alperia",
    "illumia": "Illumia", "nen": "NeN", "duferco": "Duferco", "tate": "Tate",
    "windtre": "WindTre",
}


def mother_match(supplier: str):
    s = supplier.lower()
    for slug, label in MOTHER.items():
        if slug in s:
            return label
    # alias particolari
    if "plenitude" in s or s.startswith("eni "):
        return "Eni Plenitude"
    if "yada" in s:        # NeN e' brand Yada/A2A
        return "NeN"
    return None


def vol(o, luce):
    um = "€/kWh" if luce else "€/Smc"
    c = [x for x in o["components"] if x.get("um") == um and x.get("prezzo") is not None]
    if not c:
        return None
    fasce = {(x.get("fascia") or "—") for x in c}
    best = next((f for f in PRIO if f in fasce), None)
    return sum(x["prezzo"] for x in c if (x.get("fascia") or "—") == best)


def quota(o):
    return sum((x["prezzo"] or 0) for x in o["components"]
               if x.get("um") in ("€/anno", "€/mese")) if o else 0


def build():
    offs = [o for o in load_snapshot(str(ROOT / "work" / "seo" / "arera" / "2026-06-01"))
            if o.get("tipo_cliente") == "domestico"]
    out = {}
    for seg, luce in [("LML", True), ("EP", True), ("GML", False), ("GP", False)]:
        for tipo in ("fissa", "variabile"):
            comm = "luce" if luce else "gas"
            rows = []
            for o in offs:
                if o["segmento"] != seg or o["tipo_offerta"] != tipo:
                    continue
                lbl = mother_match(o["supplier_name"])
                if not lbl:
                    continue
                v = vol(o, luce)
                if v is None or v <= 0 or v > CEIL[comm]:
                    continue
                p = (PUN if luce else PSV) + v if tipo == "variabile" else v
                q = sum((x["prezzo"] or 0) for x in o["components"] if x.get("um") == "€/anno")
                rows.append((p * CONS[comm] + q / 12, v, q, lbl, o["supplier_name"], o["nome_offerta"]))
            rows.sort()
            seen, dd = set(), []
            for r in rows:
                k = (r[3], r[5].strip().lower())
                if k in seen:
                    continue
                seen.add(k)
                dd.append(r)
            out[(seg, tipo)] = dd
    return out


if __name__ == "__main__":
    out = build()
    LABELS = {("LML", "fissa"): "LUCE ML FISSA", ("LML", "variabile"): "LUCE ML VARIABILE",
              ("EP", "fissa"): "LUCE PLACET FISSA", ("EP", "variabile"): "LUCE PLACET VARIABILE",
              ("GML", "fissa"): "GAS ML FISSA", ("GML", "variabile"): "GAS ML VARIABILE",
              ("GP", "fissa"): "GAS PLACET FISSA", ("GP", "variabile"): "GAS PLACET VARIABILE"}
    for k in [("LML", "fissa"), ("LML", "variabile"), ("GML", "fissa"), ("GML", "variabile"),
              ("EP", "fissa"), ("EP", "variabile"), ("GP", "fissa"), ("GP", "variabile")]:
        print(f"\n### {LABELS[k]} (solo fornitori con mother page)")
        for i, r in enumerate(out[k][:12], 1):
            sp = f" spread={r[1]:.4f}" if k[1] == "variabile" else f" prezzo={r[1]:.4f}"
            print(f"  {i:2}. {r[0]:6.2f}€ | {r[3]:16} | {r[5][:34]:34} |{sp} q={r[2]:.0f}")
