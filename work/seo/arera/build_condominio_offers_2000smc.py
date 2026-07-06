#!/usr/bin/env python3
"""Report offerte condominio ARERA per profilo 2.000 Smc/anno."""
from __future__ import annotations

import html
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "work" / "arera"))

import build_business_offers_6kw_2000smc as base  # noqa: E402


OUT = base.SNAPSHOT.parent / "offerte_condominio_2000smc_20260617.html"


def esc(value: object) -> str:
    return html.escape(str(value or ""))


def build_rows() -> tuple[list[dict], dict[str, int]]:
    constraints = base.parse_xml_constraints(base.SNAPSHOT)
    offers = base.load_snapshot(base.SNAPSHOT)
    stats = {
        "raw": len(offers),
        "condominio_raw": 0,
        "profile_valid": 0,
        "estimated": 0,
        "deduped": 0,
    }
    rows: list[dict] = []
    for offer in offers:
        if offer.get("tipo_cliente") != "condominio":
            continue
        stats["condominio_raw"] += 1
        if not base.applies_to_profile(offer, constraints):
            continue
        stats["profile_valid"] += 1
        est = base.estimate(offer)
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


def render_table(rows: list[dict], title: str, anchor: str) -> str:
    out = [f'<section id="{anchor}">', f"<h2>{esc(title)} <span>{len(rows)} offerte</span></h2>"]
    out.append(
        "<table><thead><tr>"
        "<th>#</th><th>Fornitore</th><th>Offerta</th><th>Fonte</th><th>Tipo</th>"
        "<th>Fascia</th><th>Prezzo stimato</th><th>Spread</th><th>Quota annua</th>"
        "<th>Stima annua</th><th>Stima mese</th>"
        "</tr></thead><tbody>"
    )
    for idx, row in enumerate(rows, 1):
        unit = f"{base.EUR}/kWh" if row["segmento"] in base.LUCE_SEGMENTS else f"{base.EUR}/Smc"
        out.append(
            "<tr>"
            f"<td>{idx}</td>"
            f"<td>{esc(row['supplier_name'])}</td>"
            f"<td><strong>{esc(row['nome_offerta'])}</strong><small>{esc(row['cod_offerta'])}</small></td>"
            f"<td>{esc(row['segmento'])}</td>"
            f"<td>{esc(row['tipo_offerta'])}</td>"
            f"<td>{esc(row['fascia'])}</td>"
            f"<td class=\"num\">{base.dec(row['unit_price'])} {unit}</td>"
            f"<td class=\"num\">{base.dec(row['spread'])}</td>"
            f"<td class=\"num\">{base.eur(row['fixed'])}</td>"
            f"<td class=\"num strong\">{base.eur(row['annual'])}</td>"
            f"<td class=\"num\">{base.eur(row['monthly'])}</td>"
            "</tr>"
        )
    out.append("</tbody></table></section>")
    return "\n".join(out)


def render_html(rows: list[dict], stats: dict[str, int]) -> str:
    gas_ml = [r for r in rows if r["segmento"] == "GML"]
    gas_placet = [r for r in rows if r["segmento"] == "GP"]
    luce = [r for r in rows if r["segmento"] in base.LUCE_SEGMENTS]
    return f"""<!doctype html>
<html lang="it">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Offerte condominio ARERA - 2.000 Smc</title>
  <style>
    body {{ font-family: Inter, Arial, sans-serif; margin: 0; color: #24262d; background: #f6f7f9; }}
    header {{ background: #243b2f; color: white; padding: 28px 32px; }}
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
    .note {{ background: #fff; border-left: 4px solid #2f855a; padding: 14px 16px; margin: 18px 0; }}
    section {{ background: white; border: 1px solid #dfe4ea; border-radius: 8px; padding: 14px; margin-top: 18px; overflow: auto; }}
    table {{ border-collapse: collapse; width: 100%; font-size: 12px; min-width: 1080px; }}
    th, td {{ border-bottom: 1px solid #e6eaf0; padding: 8px 9px; vertical-align: top; text-align: left; }}
    th {{ background: #eef3f0; color: #24364a; position: sticky; top: 0; z-index: 1; }}
    td.num {{ text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }}
    td.strong {{ font-weight: 700; color: #243b2f; }}
    small {{ display: block; color: #738095; margin-top: 4px; font-size: 10px; }}
    @media (max-width: 900px) {{ .cards {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} header {{ padding: 22px 18px; }} }}
  </style>
</head>
<body>
  <header>
    <h1>Offerte condominio ARERA per stima 2.000 Smc</h1>
    <p>Snapshot ARERA: <strong>2026-06-17</strong>. Include solo offerte con tipo cliente <strong>condominio</strong>.</p>
    <nav>
      <a href="#tutte">Tutte</a>
      <a href="#gas-ml">Gas mercato libero</a>
      <a href="#gas-placet">Gas PLACET</a>
      <a href="#luce">Luce</a>
    </nav>
  </header>
  <main>
    <div class="cards">
      <div class="card"><b>{stats["raw"]}</b><span>offerte lette nello snapshot</span></div>
      <div class="card"><b>{stats["condominio_raw"]}</b><span>offerte condominio candidate</span></div>
      <div class="card"><b>{stats["profile_valid"]}</b><span>compatibili con profilo</span></div>
      <div class="card"><b>{stats["estimated"]}</b><span>con prezzo stimabile</span></div>
      <div class="card"><b>{stats["deduped"]}</b><span>righe dopo deduplica</span></div>
    </div>
    <div class="note">
      <strong>Metodo stima.</strong>
      Gas: {base.GAS_SMC_ANNO:,} Smc/anno. Variabili: prezzo = PSV + spread, con PSV {base.PSV:.4f} {base.EUR}/Smc.
      La stima include componenti materia gas e quote fisse venditore presenti negli export ARERA; non include imposte, IVA, trasporto e oneri regolati.
      Nello snapshot attuale le offerte condominio sono gas; la sezione luce resta nel file per evidenziare eventuali future offerte luce condominio.
    </div>
    {render_table(rows, "Condominio - tutte ordinate per stima annua", "tutte")}
    {render_table(gas_ml, "Condominio gas mercato libero", "gas-ml")}
    {render_table(gas_placet, "Condominio gas PLACET", "gas-placet")}
    {render_table(luce, "Condominio luce", "luce")}
  </main>
</body>
</html>
"""


def main() -> None:
    rows, stats = build_rows()
    OUT.write_text(render_html(rows, stats), encoding="utf-8")
    print(f"HTML -> {OUT}")
    print(stats)
    print(f"gas_ml={sum(1 for r in rows if r['segmento'] == 'GML')} gas_placet={sum(1 for r in rows if r['segmento'] == 'GP')}")


if __name__ == "__main__":
    main()
