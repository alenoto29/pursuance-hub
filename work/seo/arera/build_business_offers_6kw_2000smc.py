#!/usr/bin/env python3
"""Report offerte business ARERA per profilo 6 kW + 2.000 Smc/anno.

Usa il parser condiviso di work/seo/costanti/lib e aggiunge solo filtri/reporting:
- business = microimpresa (Mercato Libero) + non domestico (PLACET)
- luce 6 kW = profilo 4.000 kWh/anno, coerente con work/seo/compara_podi/offerte-6kw
- gas = 2.000 Smc/anno
"""
from __future__ import annotations

import html
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "work" / "costanti"))

from lib.arera_parsers import load_snapshot  # noqa: E402


SNAPSHOT = ROOT / "work" / "arera" / "2026-06-17"
OUT = SNAPSHOT.parent / "offerte_business_6kw_2000smc_20260617.html"

PUN = 0.10717
PSV = 0.5018
LUCE_KWH_ANNO = 4000
GAS_SMC_ANNO = 2000
POTENZA_KW = 6

BUSINESS_TYPES = {"microimpresa", "non domestico"}
LUCE_SEGMENTS = {"LML", "EP"}
GAS_SEGMENTS = {"GML", "GP"}
EUR = "\u20ac"
NO_FASCIA = "\u2014"
FASCIA_PRIO = ["F1", "F0", "BF1", "unica", "-", NO_FASCIA, "F2", "F3", "BF23"]


def parse_xml_constraints(snapshot: Path) -> dict[tuple[str, str], dict[str, float | None]]:
    constraints: dict[tuple[str, str], dict[str, float | None]] = {}
    for source, pattern in [("LML", "PO_Offerte_E_MLIBERO_*.xml"), ("GML", "PO_Offerte_G_MLIBERO_*.xml")]:
        files = list(snapshot.glob(pattern))
        if not files:
            continue
        root = ET.parse(files[0]).getroot()
        ns = root.tag.split("}")[0] + "}" if "}" in root.tag else ""

        def tag(name: str) -> str:
            return f"{ns}{name}"

        def as_float(text: str | None) -> float | None:
            if text in (None, ""):
                return None
            try:
                return float(text.replace(",", "."))
            except ValueError:
                return None

        for offer in root.findall(tag("offerta")):
            ids = offer.find(tag("IdentificativiOfferta"))
            if ids is None:
                continue
            cod = (ids.findtext(tag("COD_OFFERTA"), "") or "").strip()
            chars = offer.find(tag("CaratteristicheOfferta"))
            if not cod or chars is None:
                continue
            constraints[(source, cod)] = {
                "consumo_min": as_float(chars.findtext(tag("CONSUMO_MIN"))),
                "consumo_max": as_float(chars.findtext(tag("CONSUMO_MAX"))),
                "potenza_min": as_float(chars.findtext(tag("POTENZA_MIN"))),
                "potenza_max": as_float(chars.findtext(tag("POTENZA_MAX"))),
            }
    return constraints


def in_range(value: float, low: float | None, high: float | None) -> bool:
    if low is None and high is None:
        return True
    if (low or 0) == 0 and (high or 0) == 0:
        return True
    if low is not None and value < low:
        return False
    if high is not None and value > high:
        return False
    return True


def pick_volumetric(offer: dict, is_luce: bool) -> tuple[float | None, str]:
    um = f"{EUR}/kWh" if is_luce else f"{EUR}/Smc"
    candidates = [c for c in offer["components"] if c.get("um") == um and c.get("prezzo") is not None]
    if not candidates:
        return None, ""
    fasce = {(c.get("fascia") or NO_FASCIA) for c in candidates}
    best = next((f for f in FASCIA_PRIO if f in fasce), None)
    if best is None:
        return None, ""
    return sum(c["prezzo"] for c in candidates if (c.get("fascia") or NO_FASCIA) == best), best


def quota_annua(offer: dict) -> float:
    total = 0.0
    for comp in offer["components"]:
        price = comp.get("prezzo")
        if price is None:
            continue
        if comp.get("um") == f"{EUR}/anno":
            total += price
        elif comp.get("um") == f"{EUR}/mese":
            total += price * 12
    return total


def estimate(offer: dict) -> dict | None:
    is_luce = offer["segmento"] in LUCE_SEGMENTS
    volume, fascia = pick_volumetric(offer, is_luce)
    if volume is None or volume <= 0:
        return None

    if offer["tipo_offerta"] == "variabile":
        index = PUN if is_luce else PSV
        unit_price = index + volume
        spread = volume
    else:
        unit_price = volume
        spread = None

    annual_consumption = LUCE_KWH_ANNO if is_luce else GAS_SMC_ANNO
    fixed = quota_annua(offer)
    annual = unit_price * annual_consumption + fixed
    return {
        "unit_price": unit_price,
        "spread": spread,
        "fixed": fixed,
        "annual": annual,
        "monthly": annual / 12,
        "fascia": fascia,
    }


def applies_to_profile(offer: dict, constraints: dict[tuple[str, str], dict[str, float | None]]) -> bool:
    meta = constraints.get((offer["segmento"], offer["cod_offerta"]))
    if not meta:
        return True
    if offer["segmento"] in LUCE_SEGMENTS:
        return (
            in_range(POTENZA_KW, meta.get("potenza_min"), meta.get("potenza_max"))
            and in_range(LUCE_KWH_ANNO, meta.get("consumo_min"), meta.get("consumo_max"))
        )
    return in_range(GAS_SMC_ANNO, meta.get("consumo_min"), meta.get("consumo_max"))


def build_rows() -> tuple[list[dict], dict[str, int]]:
    constraints = parse_xml_constraints(SNAPSHOT)
    offers = load_snapshot(SNAPSHOT)
    stats = {
        "raw": len(offers),
        "business_raw": 0,
        "profile_valid": 0,
        "estimated": 0,
        "deduped": 0,
    }
    rows: list[dict] = []
    for offer in offers:
        if offer.get("tipo_cliente") not in BUSINESS_TYPES:
            continue
        if offer["segmento"] not in LUCE_SEGMENTS | GAS_SEGMENTS:
            continue
        stats["business_raw"] += 1
        if not applies_to_profile(offer, constraints):
            continue
        stats["profile_valid"] += 1
        est = estimate(offer)
        if est is None:
            continue
        stats["estimated"] += 1
        rows.append({**offer, **est})

    dedup: dict[tuple, dict] = {}
    for row in rows:
        key = (
            row["segmento"],
            row["cod_offerta"],
            row["piva"],
            row["supplier_name"].strip().lower(),
            row["nome_offerta"].strip().lower(),
            round(row["unit_price"], 8),
            round(row["fixed"], 2),
        )
        current = dedup.get(key)
        if current is None or row["annual"] < current["annual"]:
            dedup[key] = row
    rows = sorted(dedup.values(), key=lambda r: r["annual"])
    stats["deduped"] = len(rows)
    return rows, stats


def eur(value: float) -> str:
    s = f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{s} {EUR}"


def dec(value: float | None, digits: int = 6) -> str:
    if value is None:
        return "-"
    return f"{value:.{digits}f}".replace(".", ",")


def esc(value: object) -> str:
    return html.escape(str(value or ""))


def render_table(rows: list[dict], title: str, anchor: str) -> str:
    out = [f'<section id="{anchor}">', f"<h2>{esc(title)} <span>{len(rows)} offerte</span></h2>"]
    out.append(
        "<table><thead><tr>"
        "<th>#</th><th>Fornitore</th><th>Offerta</th><th>Fonte</th><th>Tipo</th><th>Cliente</th>"
        "<th>Fascia</th><th>Prezzo stimato</th><th>Spread</th><th>Quota annua</th>"
        "<th>Stima annua</th><th>Stima mese</th>"
        "</tr></thead><tbody>"
    )
    for idx, row in enumerate(rows, 1):
        unit = f"{EUR}/kWh" if row["segmento"] in LUCE_SEGMENTS else f"{EUR}/Smc"
        out.append(
            "<tr>"
            f"<td>{idx}</td>"
            f"<td>{esc(row['supplier_name'])}</td>"
            f"<td><strong>{esc(row['nome_offerta'])}</strong><small>{esc(row['cod_offerta'])}</small></td>"
            f"<td>{esc(row['segmento'])}</td>"
            f"<td>{esc(row['tipo_offerta'])}</td>"
            f"<td>{esc(row['tipo_cliente'])}</td>"
            f"<td>{esc(row['fascia'])}</td>"
            f"<td class=\"num\">{dec(row['unit_price'])} {unit}</td>"
            f"<td class=\"num\">{dec(row['spread'])}</td>"
            f"<td class=\"num\">{eur(row['fixed'])}</td>"
            f"<td class=\"num strong\">{eur(row['annual'])}</td>"
            f"<td class=\"num\">{eur(row['monthly'])}</td>"
            "</tr>"
        )
    out.append("</tbody></table></section>")
    return "\n".join(out)


def render_html(rows: list[dict], stats: dict[str, int]) -> str:
    luce = [r for r in rows if r["segmento"] in LUCE_SEGMENTS]
    gas = [r for r in rows if r["segmento"] in GAS_SEGMENTS]
    luce_ml = [r for r in luce if r["segmento"] == "LML"]
    luce_placet = [r for r in luce if r["segmento"] == "EP"]
    gas_ml = [r for r in gas if r["segmento"] == "GML"]
    gas_placet = [r for r in gas if r["segmento"] == "GP"]

    return f"""<!doctype html>
<html lang="it">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Offerte business ARERA - 6 kW + 2.000 Smc</title>
  <style>
    body {{ font-family: Inter, Arial, sans-serif; margin: 0; color: #24262d; background: #f6f7f9; }}
    header {{ background: #17324d; color: white; padding: 28px 32px; }}
    main {{ max-width: 1320px; margin: 0 auto; padding: 24px 20px 48px; }}
    h1 {{ margin: 0 0 8px; font-size: 30px; letter-spacing: 0; }}
    h2 {{ margin: 34px 0 12px; font-size: 20px; display: flex; justify-content: space-between; gap: 16px; align-items: baseline; }}
    h2 span {{ color: #607086; font-size: 13px; font-weight: 600; }}
    p {{ line-height: 1.55; }}
    nav {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 18px; }}
    nav a {{ color: white; border: 1px solid rgba(255,255,255,.45); text-decoration: none; padding: 7px 10px; border-radius: 6px; font-size: 13px; }}
    .cards {{ display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 12px; margin: 18px 0 20px; }}
    .card {{ background: white; border: 1px solid #dfe4ea; border-radius: 8px; padding: 14px; }}
    .card b {{ display: block; font-size: 22px; margin-bottom: 4px; }}
    .card span {{ color: #5a6675; font-size: 12px; }}
    .note {{ background: #fff; border-left: 4px solid #2c7a7b; padding: 14px 16px; margin: 18px 0; }}
    section {{ background: white; border: 1px solid #dfe4ea; border-radius: 8px; padding: 14px; margin-top: 18px; overflow: auto; }}
    table {{ border-collapse: collapse; width: 100%; font-size: 12px; min-width: 1180px; }}
    th, td {{ border-bottom: 1px solid #e6eaf0; padding: 8px 9px; vertical-align: top; text-align: left; }}
    th {{ background: #eef3f8; color: #24364a; position: sticky; top: 0; z-index: 1; }}
    td.num {{ text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }}
    td.strong {{ font-weight: 700; color: #17324d; }}
    small {{ display: block; color: #738095; margin-top: 4px; font-size: 10px; }}
    @media (max-width: 900px) {{ .cards {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} header {{ padding: 22px 18px; }} }}
  </style>
</head>
<body>
  <header>
    <h1>Offerte business ARERA per stima 6 kW + 2.000 Smc</h1>
    <p>Snapshot ARERA: <strong>2026-06-17</strong>. Business = <strong>microimpresa</strong> nel mercato libero + <strong>non domestico</strong> nelle PLACET.</p>
    <nav>
      <a href="#luce">Luce totale</a>
      <a href="#gas">Gas totale</a>
      <a href="#luce-ml">Luce mercato libero</a>
      <a href="#luce-placet">Luce PLACET</a>
      <a href="#gas-ml">Gas mercato libero</a>
      <a href="#gas-placet">Gas PLACET</a>
    </nav>
  </header>
  <main>
    <div class="cards">
      <div class="card"><b>{stats["raw"]}</b><span>offerte lette nello snapshot</span></div>
      <div class="card"><b>{stats["business_raw"]}</b><span>offerte business candidate</span></div>
      <div class="card"><b>{stats["profile_valid"]}</b><span>compatibili con profilo</span></div>
      <div class="card"><b>{stats["estimated"]}</b><span>con prezzo stimabile</span></div>
      <div class="card"><b>{stats["deduped"]}</b><span>righe dopo deduplica</span></div>
    </div>
    <div class="note">
      <strong>Metodo stima.</strong>
      Luce 6 kW: {LUCE_KWH_ANNO:,} kWh/anno, cioe il profilo gia usato nel repo per offerte 6 kW.
      Gas: {GAS_SMC_ANNO:,} Smc/anno. Variabili: prezzo = indice + spread, con PUN {PUN:.5f} {EUR}/kWh e PSV {PSV:.4f} {EUR}/Smc.
      La stima include componenti materia energia/gas e quote fisse venditore presenti negli export ARERA; non include imposte, IVA, trasporto e oneri regolati.
      Dove lo XML espone limiti di potenza o consumo, sono incluse solo le offerte compatibili con 6 kW / 4.000 kWh o 2.000 Smc.
    </div>
    {render_table(luce, "Luce business - tutte ordinate per stima annua", "luce")}
    {render_table(gas, "Gas business - tutte ordinate per stima annua", "gas")}
    {render_table(luce_ml, "Luce business mercato libero", "luce-ml")}
    {render_table(luce_placet, "Luce business PLACET", "luce-placet")}
    {render_table(gas_ml, "Gas business mercato libero", "gas-ml")}
    {render_table(gas_placet, "Gas business PLACET", "gas-placet")}
  </main>
</body>
</html>
"""


def main() -> None:
    rows, stats = build_rows()
    OUT.write_text(render_html(rows, stats), encoding="utf-8")
    print(f"HTML -> {OUT}")
    print(stats)
    print(f"luce={sum(1 for r in rows if r['segmento'] in LUCE_SEGMENTS)} gas={sum(1 for r in rows if r['segmento'] in GAS_SEGMENTS)}")


if __name__ == "__main__":
    main()
