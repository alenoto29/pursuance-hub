"""build_charts.py — grapher per ventilatore-vs-ac (deterministico, no LLM).

Legge numbers.json["report_keys"] (SSOT), risolve i {placeholder} dichiarati in
brief_graph.md e renderizza i PNG branded via matplotlib + references/brand.py.
Zero numeri analitici hardcoded: ogni valore arriva da report_keys.

Output:
  charts/chart_01_curva_ore.png   (signature: €/stagione vs ore/giorno, 3 serie)
  charts/chart_02_costo_apparecchio.png (barre: €/stagione 8h per 5 apparecchi)
  grapher_log.json                (mappa chiave -> {value, formatted})
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
REPORT_WRITER = HERE.parent
sys.path.insert(0, str(REPORT_WRITER / "references"))
import brand  # noqa: E402

CHARTS_DIR = HERE / "charts"
NUMBERS = HERE / "numbers.json"

SWEEP_HOURS = [2, 4, 6, 8, 10, 12]
FAN_COLOR = brand.SUCCESS        # ventilatore: verde (economico)
ACINV_COLOR = brand.DESTRUCTIVE  # AC inverter: rosso
ACONOFF_COLOR = brand.PRIMARY_DARK  # AC vecchio on/off: viola scuro
APPLIANCE_5 = [
    ("Ventilatore\nda tavolo", "fan_table_heavy_season_eur", FAN_COLOR),
    ("Ventilatore\na piantana", "fan_stand_heavy_season_eur", FAN_COLOR),
    ("Ventilatore\na soffitto", "fan_ceil_heavy_season_eur", FAN_COLOR),
    ("AC split\ninverter", "ac_inv_heavy_season_eur", ACINV_COLOR),
    ("AC vecchio\non/off", "ac_onoff_heavy_season_eur", ACONOFF_COLOR),
]


def load_report_keys() -> dict:
    return json.loads(NUMBERS.read_text(encoding="utf-8"))["report_keys"]


def fmt_it(value) -> str:
    return ("%g" % value).replace(".", ",") + " €"


def logput(log, rk, key):
    log[key] = {"value": rk[key], "formatted": fmt_it(rk[key])}
    return rk[key]


def source_footer(fig, rk):
    pel = ("%g" % rk["p_el_eur_kwh"]).replace(".", ",")
    fig.text(0.01, 0.01, f"Fonte: elaborazione papernest · prezzo luce {pel} €/kWh · estate 2026",
             fontsize=8, color=brand.NAVY, ha="left")


def chart_01_curva_ore(rk, log):
    series = [
        ("Ventilatore a piantana", "fan_stand", FAN_COLOR),
        ("AC split inverter", "ac_inv", ACINV_COLOR),
        ("AC vecchio on/off", "ac_onoff", ACONOFF_COLOR),
    ]
    fig, ax = plt.subplots(figsize=(8, 5))
    for label, app, color in series:
        ys = [logput(log, rk, f"{app}_season_{h}h_eur") for h in SWEEP_HOURS]
        ax.plot(SWEEP_HOURS, ys, marker="o", linewidth=2.6, color=color, label=label)
        ax.annotate(fmt_it(ys[-1]), (SWEEP_HOURS[-1], ys[-1]), color=color,
                    fontsize=9, fontweight="bold", xytext=(6, 0), textcoords="offset points",
                    va="center")
    be = logput(log, rk, "breakeven_acinv_100eur_hours")
    ax.axvline(be, color=brand.NAVY, linestyle="--", linewidth=1)
    ax.annotate(f"soglia ~100 €/stagione: {('%g' % be).replace('.', ',')} h/giorno",
                (be, ax.get_ylim()[1] * 0.92), fontsize=8, color=brand.NAVY,
                xytext=(6, 0), textcoords="offset points")
    fan12 = log["fan_stand_season_12h_eur"]["formatted"]
    ac12 = log["ac_inv_season_12h_eur"]["formatted"]
    ax.set_title(f"Più ore accendi, più la forbice si apre\n(a 12h: AC inverter {ac12} contro {fan12} del ventilatore)")
    ax.set_xlabel("Ore di utilizzo al giorno")
    ax.set_ylabel("Costo a stagione (€)")
    ax.set_xticks(SWEEP_HOURS)
    ax.set_xlim(SWEEP_HOURS[0] - 0.5, SWEEP_HOURS[-1] + 1.5)
    ax.legend(loc="upper left")
    source_footer(fig, rk)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    out = CHARTS_DIR / "chart_01_curva_ore.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def chart_02_costo_apparecchio(rk, log):
    labels = [a[0] for a in APPLIANCE_5]
    values = [logput(log, rk, a[1]) for a in APPLIANCE_5]
    colors = [a[2] for a in APPLIANCE_5]
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(range(len(labels)), values, color=colors, width=0.62)
    for b, v in zip(bars, values):
        ax.annotate(fmt_it(v), (b.get_x() + b.get_width() / 2, b.get_height()),
                    ha="center", va="bottom", fontsize=9, color=brand.NAVY,
                    xytext=(0, 2), textcoords="offset points")
    save = logput(log, rk, "savings_fan_vs_acinv_heavy_eur")
    ax.set_title(f"Quanto costa a stagione: il ventilatore a piantana risparmia {fmt_it(save)} sull'AC inverter")
    ax.set_ylabel("Costo a stagione, uso intenso 8h (€)")
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels)
    ax.set_ylim(0, max(values) * 1.18)
    source_footer(fig, rk)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    out = CHARTS_DIR / "chart_02_costo_apparecchio.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def main():
    CHARTS_DIR.mkdir(exist_ok=True)
    brand.apply_style()
    rk = load_report_keys()
    log = {}
    p1 = chart_01_curva_ore(rk, log)
    p2 = chart_02_costo_apparecchio(rk, log)
    (HERE / "grapher_log.json").write_text(
        json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK — {p1.name} ({p1.stat().st_size} B)")
    print(f"OK — {p2.name} ({p2.stat().st_size} B)")
    print(f"OK — grapher_log.json ({len(log)} chiavi)")


if __name__ == "__main__":
    main()
