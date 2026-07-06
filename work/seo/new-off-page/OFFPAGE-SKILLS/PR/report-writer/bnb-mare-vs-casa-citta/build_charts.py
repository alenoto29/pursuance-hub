"""Render branded charts for bnb-mare-vs-casa-citta."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "references"))
import brand  # noqa: E402


N = json.loads((HERE / "numbers.json").read_text(encoding="utf-8"))
RK = N["report_keys"]
OUT = HERE / "charts"
OUT.mkdir(exist_ok=True)


def fmt_eur(v: float) -> str:
    s = f"{v:,.0f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{s} €"


def fmt_pct(v: float) -> str:
    return f"{v:.1f}".replace(".", ",") + "%"


def log_entry(value, kind="eur"):
    if kind == "pct":
        formatted = fmt_pct(value)
    elif kind == "kwh":
        formatted = f"{value:,.0f}".replace(",", ".") + " kWh"
    else:
        formatted = fmt_eur(value)
    return {"value": value, "formatted": formatted}


def footer(fig):
    fig.text(
        0.02,
        0.02,
        "Fonti: ARERA, ISTAT, Eurostat; modello Papernest. Retrieval: 2026-06-05",
        fontsize=8,
        color=brand.NAVY,
    )


def chart_01(log):
    keys = ["city_base_total_bill_eur_year", "bnb_base_total_bill_eur_year"]
    labels = ["Casa citta base", "BnB mare base"]
    values = [RK[k] for k in keys]
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(labels, values, color=[brand.GRID, brand.PRIMARY], width=0.55)
    ax.set_title(f"Nel profilo base, il BnB al mare costa {fmt_eur(RK['headline_number'])} in più all'anno")
    ax.set_ylabel("Bolletta annua")
    ax.set_ylim(0, max(values) * 1.25)
    for bar, value in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 35, fmt_eur(value), ha="center", fontweight="bold")
    footer(fig)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    out = OUT / "chart_01_delta_annuo.png"
    fig.savefig(out, dpi=180)
    plt.close(fig)
    for k in keys + ["headline_number"]:
        log[k] = log_entry(RK[k])


def chart_02(log):
    keys = [
        "bnb_conservative_delta_vs_city_base_eur",
        "bnb_vs_city_base_delta_eur_year",
        "bnb_high_use_delta_vs_city_base_eur",
    ]
    labels = ["Prudente", "Base", "Alta occupazione"]
    values = [RK[k] for k in keys]
    colors = [brand.SUCCESS if v < 0 else brand.PRIMARY if i == 1 else brand.DESTRUCTIVE for i, v in enumerate(values)]
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(labels, values, color=colors, width=0.58)
    ax.axhline(0, color=brand.NAVY, linewidth=1)
    ax.set_title(f"Il delta cambia da {fmt_eur(RK[keys[0]])} a {fmt_eur(RK[keys[2]])}")
    ax.set_ylabel("Delta vs casa citta base")
    for bar, value in zip(bars, values):
        va = "bottom" if value >= 0 else "top"
        offset = 30 if value >= 0 else -35
        ax.text(bar.get_x() + bar.get_width() / 2, value + offset, fmt_eur(value), ha="center", va=va, fontweight="bold")
    footer(fig)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    out = OUT / "chart_02_sensitivity_delta.png"
    fig.savefig(out, dpi=180)
    plt.close(fig)
    for k in keys:
        log[k] = log_entry(RK[k])


def chart_03(log):
    total = RK["bnb_base_total_bill_eur_year"]
    cooling = RK["bnb_base_cooling_bill_eur"]
    fixed = RK["bnb_base_fixed_eur_year"]
    other = total - cooling - fixed
    labels = ["Altri consumi", "Raffrescamento", "Quota fissa"]
    values = [other, cooling, fixed]
    fig, ax = plt.subplots(figsize=(8, 5))
    wedges, _ = ax.pie(
        values,
        labels=labels,
        colors=[brand.SECONDARY, brand.PRIMARY, brand.GRID],
        startangle=90,
        wedgeprops={"linewidth": 1, "edgecolor": "white"},
    )
    ax.set_title(f"Nel BnB base, il raffrescamento pesa {fmt_pct(RK['bnb_base_cooling_share_pct'])} della bolletta")
    ax.legend(wedges, [f"{l}: {fmt_eur(v)}" for l, v in zip(labels, values)], loc="lower center", bbox_to_anchor=(0.5, -0.08), ncol=1)
    footer(fig)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    out = OUT / "chart_03_bnb_decomposition.png"
    fig.savefig(out, dpi=180)
    plt.close(fig)
    for k in ["bnb_base_total_bill_eur_year", "bnb_base_cooling_bill_eur", "bnb_base_fixed_eur_year", "bnb_base_cooling_share_pct"]:
        log[k] = log_entry(RK[k], "pct" if k.endswith("_pct") else "eur")


def main():
    brand.apply_style()
    log = {}
    chart_01(log)
    chart_02(log)
    chart_03(log)
    (HERE / "grapher_log.json").write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("OK — charts generated")


if __name__ == "__main__":
    main()
