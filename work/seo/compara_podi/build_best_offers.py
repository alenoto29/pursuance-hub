#!/usr/bin/env python3
"""Top 20 offerte per stima mensile, 8 bucket (luce/gas x ML/PLACET x fissa/variabile).

Riusa i parser deterministici di work/seo/costanti/lib (unica fonte di verita ARERA).
Stima mensile = metodologia pagine compara_podi:
  Luce: prezzo_kWh * 200 + quota_fissa_annua/12
  Gas:  prezzo_Smc * 80  + quota_fissa_annua/12
  Variabili: prezzo = INDICE + spread  (PUN per luce, PSV per gas)

Output: HTML unico con 8 tabelle ordinabili.
"""
from __future__ import annotations
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]          # pursuance-hub/
sys.path.insert(0, str(ROOT / "work" / "seo" / "costanti"))
from lib.arera_parsers import load_snapshot          # noqa: E402

SNAPSHOT = ROOT / "work" / "seo" / "arera" / "2026-06-01"

# --- assunzioni (wholesale GME, maggio 2026) -------------------------------
PUN = 0.10717   # EUR/kWh  (F1 maggio 2026, GME)
PSV = 0.5018    # EUR/Smc  (media mensile maggio 2026, GME)
CONSUMO_LUCE = 200   # kWh/mese  (domestico residente)
CONSUMO_GAS  = 80    # Smc/mese  (domestico residente)
CEIL_LUCE = 0.7      # EUR/kWh  skip se prezzo/spread oltre (civetta PLACET) - config R3
CEIL_GAS  = 2.0      # EUR/Smc  skip se prezzo/spread oltre (civetta PLACET) - config R3

BUCKETS = [
    ("LML", "fissa",     "Luce Mercato Libero - FISSA"),
    ("LML", "variabile", "Luce Mercato Libero - VARIABILE"),
    ("EP",  "fissa",     "Luce PLACET - FISSA"),
    ("EP",  "variabile", "Luce PLACET - VARIABILE"),
    ("GML", "fissa",     "Gas Mercato Libero - FISSA"),
    ("GML", "variabile", "Gas Mercato Libero - VARIABILE"),
    ("GP",  "fissa",     "Gas PLACET - FISSA"),
    ("GP",  "variabile", "Gas PLACET - VARIABILE"),
]
LUCE_SEG = {"LML", "EP"}

FASCIA_PRIO = ["F1", "F0", "BF1", "unica", "—", "F2", "F3", "BF23"]


def pick_volumetric(o, is_luce):
    """Prezzo volumetrico totale (EUR/kWh luce, EUR/Smc gas) per la fascia migliore.

    ARERA puo' spezzare la componente volumetrica su piu' righe stessa fascia
    (es. prezzo energia + corrispettivo capacity): vanno SOMMATE, non scelta una.
    """
    um = "€/kWh" if is_luce else "€/Smc"
    cands = [c for c in o["components"] if c.get("um") == um and c.get("prezzo") is not None]
    if not cands:
        return None
    # fascia migliore disponibile
    fasce = {(c.get("fascia") or "—") for c in cands}
    best = next((f for f in FASCIA_PRIO if f in fasce), None)
    if best is None:
        return None
    return sum(c["prezzo"] for c in cands if (c.get("fascia") or "—") == best)


def pick_quota_annua(o):
    """Corrispettivo fisso commercializzazione in EUR/anno (€/mese -> *12)."""
    tot = 0.0
    for c in o["components"]:
        um = c.get("um")
        p = c.get("prezzo")
        if p is None:
            continue
        if um == "€/anno":
            tot += p
        elif um == "€/mese":
            tot += p * 12
    return tot


def stima_mensile(o):
    seg = o["segmento"]
    is_luce = seg in LUCE_SEG
    vol = pick_volumetric(o, is_luce)
    if vol is None:
        return None
    ceil = CEIL_LUCE if is_luce else CEIL_GAS
    if vol <= 0:                 # placeholder zero (Gotcha fisse)
        return None
    if vol > ceil:               # civetta PLACET (R3)
        return None
    if o["tipo_offerta"] == "variabile":
        index = PUN if is_luce else PSV
        prezzo = index + vol
    else:
        prezzo = vol
    consumo = CONSUMO_LUCE if is_luce else CONSUMO_GAS
    quota = pick_quota_annua(o)
    return {
        "stima": prezzo * consumo + quota / 12.0,
        "prezzo_unit": prezzo,
        "spread": vol if o["tipo_offerta"] == "variabile" else None,
        "quota_annua": quota,
    }


def main():
    offers = load_snapshot(str(SNAPSHOT))
    offers = [o for o in offers if o.get("tipo_cliente") == "domestico"]

    tables = {}
    for seg, tipo, _ in BUCKETS:
        rows = []
        for o in offers:
            if o["segmento"] != seg or o["tipo_offerta"] != tipo:
                continue
            s = stima_mensile(o)
            if s is None:
                continue
            rows.append({**s, "fornitore": o["supplier_name"], "nome": o["nome_offerta"]})
        rows.sort(key=lambda r: r["stima"])
        # dedup: stessa offerta listata su piu' zone/PIVA -> tieni la piu' economica
        seen, dedup = set(), []
        for r in rows:
            k = (r["fornitore"].strip().lower(), r["nome"].strip().lower())
            if k in seen:
                continue
            seen.add(k)
            dedup.append(r)
        tables[(seg, tipo)] = dedup

    render_html(tables)
    # console summary
    for seg, tipo, label in BUCKETS:
        rows = tables[(seg, tipo)]
        print(f"{label}: {len(rows)} offerte (top stima {rows[0]['stima']:.2f} EUR)" if rows else f"{label}: 0")


def render_html(tables):
    is_luce = lambda seg: seg in LUCE_SEG
    parts = ["""<!DOCTYPE html><html lang="it"><head><meta charset="utf-8">
<title>Best offers ARERA 2026-06-01</title>
<style>
body{font-family:Inter,Arial,sans-serif;color:#2a2a2a;max-width:1100px;margin:0 auto;padding:24px}
h1{font-size:24px}h2{font-size:18px;margin-top:36px;border-bottom:2px solid #5861e0;padding-bottom:6px}
.meta{background:#f5f6ff;border:1px solid #d8dbff;border-radius:8px;padding:14px 18px;font-size:13px;line-height:1.6}
table{border-collapse:collapse;width:100%;margin-top:10px;font-size:13px}
th,td{border:1px solid #e2e2e2;padding:6px 9px;text-align:left}
th{background:#5861e0;color:#fff;font-weight:600}
tr:nth-child(even){background:#fafafe}
td.n{text-align:right;font-variant-numeric:tabular-nums}
.r1{background:#fff8e1!important}.r2{background:#f3f4ff!important}.r3{background:#fdf0e6!important}
.medal{font-weight:700}
nav a{margin-right:12px;font-size:12px}
</style></head><body>
<h1>Migliori offerte ARERA &mdash; snapshot 2026-06-01</h1>
<div class="meta">
<b>Stima mensile</b> = prezzo unitario &times; consumo tipo + quota fissa annua / 12.<br>
<b>Consumo tipo</b>: luce 200 kWh/mese &middot; gas 80 Smc/mese (domestico residente).<br>
<b>Variabili</b>: prezzo = indice + spread &rarr; <b>PUN 0,10717 &euro;/kWh</b> (luce) &middot; <b>PSV 0,5018 &euro;/Smc</b> (gas) &mdash; valori wholesale GME maggio 2026.<br>
<b>Filtri</b>: solo clienti domestici &middot; escluse offerte civetta (prezzo luce &gt; 0,7 &euro;/kWh o gas &gt; 2,0 &euro;/Smc) e prezzi placeholder a zero.<br>
<b>Nota</b>: per le variabili il <i>ranking</i> e' esatto (indice costante per tutte); il valore &euro; assoluto dipende dall'indice scelto.
</div>
<nav>"""]
    for seg, tipo, label in BUCKETS:
        anchor = f"{seg}-{tipo}"
        parts.append(f'<a href="#{anchor}">{label}</a>')
    parts.append("</nav>")

    for seg, tipo, label in BUCKETS:
        rows = tables[(seg, tipo)][:20]
        anchor = f"{seg}-{tipo}"
        unit = "&euro;/kWh" if is_luce(seg) else "&euro;/Smc"
        parts.append(f'<h2 id="{anchor}">{label} &mdash; top 20</h2>')
        if not rows:
            parts.append("<p>Nessuna offerta valida.</p>")
            continue
        spread_col = "<th>Spread</th>" if tipo == "variabile" else ""
        parts.append("<table><thead><tr><th>#</th><th>Fornitore</th><th>Offerta</th>"
                     f"<th>Prezzo ({unit})</th>{spread_col}<th>Quota &euro;/anno</th>"
                     "<th>Stima mensile</th></tr></thead><tbody>")
        for i, r in enumerate(rows, 1):
            cls = f' class="r{i}"' if i <= 3 else ""
            medal = {1: "&#129351;", 2: "&#129352;", 3: "&#129353;"}.get(i, "")
            sp = f'<td class="n">{r["spread"]:.5f}</td>' if tipo == "variabile" else ""
            parts.append(
                f'<tr{cls}><td class="medal">{medal} {i}</td>'
                f'<td>{esc(r["fornitore"])}</td><td>{esc(r["nome"])}</td>'
                f'<td class="n">{r["prezzo_unit"]:.5f}</td>{sp}'
                f'<td class="n">{r["quota_annua"]:.0f}</td>'
                f'<td class="n"><b>{r["stima"]:.2f} &euro;</b></td></tr>')
        parts.append("</tbody></table>")
    parts.append("</body></html>")

    out = Path(__file__).resolve().parent / "best_offers_20260601.html"
    out.write_text("\n".join(parts), encoding="utf-8")
    print(f"\nHTML -> {out}")


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


if __name__ == "__main__":
    main()
