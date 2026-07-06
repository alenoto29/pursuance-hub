"""build_charts.py — grapher per condizionatori-spagna (deterministico, no LLM).

Legge numbers.json["report_keys"] (SSOT), risolve i {placeholder} dichiarati in
brief_graph.md e renderizza i PNG branded via matplotlib + references/brand.py.
Zero numeri analitici hardcoded: ogni valore arriva da report_keys.

Output:
  charts/chart_01_grouped_bar.png    (signature: A+++ vs G per le 3 abitazioni)
  charts/chart_02_paradox_ranking.png (ranking orizzontale 6 combo per costo)
  grapher_log.json                    (mappa chiave -> {value, formatted}, gemello di writer_log.json)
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
SOURCE_FOOTER = "Fonte: PVPC ES 2026 · papernest"

# G bars: grigio neutro (brief: "A+++ in colore primario, G in grigio")
G_COLOR = "#9aa0ad"
APPP_COLOR = brand.PRIMARY


def load_report_keys() -> dict:
    data = json.loads(NUMBERS.read_text(encoding="utf-8"))
    return data["report_keys"]


def fmt_it(key: str, value) -> str:
    """Formattazione italiana (virgola decimale). Ratio -> '×', euro -> ' €'."""
    num = ("%g" % value).replace(".", ",")
    if "ratio" in key:
        return f"{num}×"
    return f"{num} €"


def add_source_footer(fig) -> None:
    fig.text(0.01, 0.01, SOURCE_FOOTER, fontsize=8, color=brand.NAVY, ha="left")


def chart_01_grouped_bar(rk: dict, log: dict) -> Path:
    homes = ["Monolocale\n45 m²", "Appartamento\n90 m²", "Villa\n140 m²"]
    appp_keys = ["mono_appp_season_eur", "apt_appp_season_eur", "villa_appp_season_eur"]
    g_keys = ["mono_g_season_eur", "apt_g_season_eur", "villa_g_season_eur"]
    appp = [rk[k] for k in appp_keys]
    g = [rk[k] for k in g_keys]

    for k in appp_keys + g_keys + ["villa_savings_eur_season", "villa_g_vs_appp_ratio"]:
        log[k] = {"value": rk[k], "formatted": fmt_it(k, rk[k])}

    x = range(len(homes))
    width = 0.38
    fig, ax = plt.subplots(figsize=(8, 5))
    bars_appp = ax.bar([i - width / 2 for i in x], appp, width, label="Classe A+++", color=APPP_COLOR)
    bars_g = ax.bar([i + width / 2 for i in x], g, width, label="Classe G", color=G_COLOR)

    for bars in (bars_appp, bars_g):
        for b in bars:
            ax.annotate(
                ("%g" % b.get_height()).replace(".", ",") + " €",
                (b.get_x() + b.get_width() / 2, b.get_height()),
                ha="center", va="bottom", fontsize=9, color=brand.NAVY,
                xytext=(0, 2), textcoords="offset points",
            )

    # annotazione ratio sulla coppia villa (ultima)
    ratio_lbl = log["villa_g_vs_appp_ratio"]["formatted"]
    ax.annotate(
        ratio_lbl,
        (2 + width / 2, g[2]),
        ha="center", va="bottom", fontsize=13, fontweight="bold", color=brand.DESTRUCTIVE,
        xytext=(0, 18), textcoords="offset points",
    )

    saving = log["villa_savings_eur_season"]["formatted"]
    ax.set_title(f"Classe G o A+++? Per una villa, la differenza è {saving} a estate")
    ax.set_ylabel("Costo stagionale (€)")
    ax.set_xticks(list(x))
    ax.set_xticklabels(homes)
    ax.set_ylim(0, max(g) * 1.18)
    ax.legend()
    add_source_footer(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))

    out = CHARTS_DIR / "chart_01_grouped_bar.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def chart_02_paradox_ranking(rk: dict, log: dict) -> Path:
    # 6 combo (label, chiave, classe)
    combos = [
        ("Villa G · 140 m²", "villa_g_season_eur", "G"),
        ("Appartamento G · 90 m²", "apt_g_season_eur", "G"),
        ("Villa A+++ · 140 m²", "villa_appp_season_eur", "A+++"),
        ("Monolocale G · 45 m²", "mono_g_season_eur", "G"),
        ("Appartamento A+++ · 90 m²", "apt_appp_season_eur", "A+++"),
        ("Monolocale A+++ · 45 m²", "mono_appp_season_eur", "A+++"),
    ]
    # ordina per costo decrescente (brief: "6 combo ordinate per costo decrescente")
    combos.sort(key=lambda c: rk[c[1]], reverse=True)

    for _, key, _ in combos:
        log[key] = {"value": rk[key], "formatted": fmt_it(key, rk[key])}

    labels = [c[0] for c in combos]
    values = [rk[c[1]] for c in combos]
    colors = [APPP_COLOR if c[2] == "A+++" else G_COLOR for c in combos]

    fig, ax = plt.subplots(figsize=(8, 5))
    # barh: il primo elemento in alto -> reverse l'asse y
    y = range(len(labels))
    ax.barh(list(y), values, color=colors)
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels)
    ax.invert_yaxis()  # costo più alto in cima
    ax.set_xlabel("Costo stagionale (€)")
    ax.set_xlim(0, max(values) * 1.15)

    for i, v in enumerate(values):
        ax.annotate(
            ("%g" % v).replace(".", ",") + " €",
            (v, i), ha="left", va="center", fontsize=9, color=brand.NAVY,
            xytext=(4, 0), textcoords="offset points",
        )

    ax.set_title("L'appartamento G da 90 m² supera in costo la villa A+++ da 140 m²")
    # legenda manuale per classe (colore = classe, non dimensione)
    from matplotlib.patches import Patch
    ax.legend(
        handles=[Patch(color=APPP_COLOR, label="Classe A+++"), Patch(color=G_COLOR, label="Classe G")],
        loc="lower right",
    )
    add_source_footer(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))

    out = CHARTS_DIR / "chart_02_paradox_ranking.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def main() -> None:
    CHARTS_DIR.mkdir(exist_ok=True)
    brand.apply_style()
    rk = load_report_keys()

    log: dict = {}
    p1 = chart_01_grouped_bar(rk, log)
    p2 = chart_02_paradox_ranking(rk, log)

    (HERE / "grapher_log.json").write_text(
        json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(f"OK — {p1.name} ({p1.stat().st_size} B)")
    print(f"OK — {p2.name} ({p2.stat().st_size} B)")
    print(f"OK — grapher_log.json ({len(log)} chiavi)")


if __name__ == "__main__":
    main()
