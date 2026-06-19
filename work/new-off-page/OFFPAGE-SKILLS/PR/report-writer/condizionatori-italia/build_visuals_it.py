"""Stage 4 visuals for condizionatori-spagna (report-visual-draft).

Renders, ONLY from numbers.json (no new numbers):
  - charts/scenario_tables.png : two side-by-side styled tables (heating-report look)
        left = sistemas ineficientes (G), right = sistemas eficientes (A+++)
        first column = AC temperature, cells = €/temporada (tab #1 col J = sweep eur_stagione)
  - charts/class_diff.png : grouped bar "Costo per stagione: apparecchio G vs A+++ (stesso freddo)"
        season_eur at 26 °C per dwelling (= Dashboard A53:C56)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
NUMBERS = json.loads((BASE_DIR / "numbers.json").read_text(encoding="utf-8"))
CHARTS = BASE_DIR / "charts"
CHARTS.mkdir(exist_ok=True)

sys.path.insert(0, str(BASE_DIR.parent / "references"))
import brand  # references/brand.py

PRIMARY = brand.PRIMARY      # #5a52ff  (column header blue)
TEAL = "#34c5b0"             # group-band teal (heating look)
ORANGE = "#f2a93b"           # first-column highlight (heating look)
NAVY = brand.NAVY
WHITE = "#ffffff"
ROW_ALT = "#fbfbfd"

ES_NAME = {"Monolocale": "Monolocale", "Appartamento": "Appartamento", "Villa": "Villa"}
SETPOINTS = [26, 25, 24, 23, 22, 21, 20]


def eur(v: float) -> str:
    return f"{v:.2f}".replace(".", ",") + " €"


def combo(dwelling: str, cls: str):
    for c in NUMBERS["combos"]:
        if c["dwelling"] == dwelling and c["class"] == cls:
            return c
    raise KeyError((dwelling, cls))


def sweep_by_temp(c) -> dict:
    return {s["setpoint_c"]: s["eur_stagione"] for s in c["sweep"]}


def _draw_table(ax, title: str, dwellings: list[str], cls: str) -> None:
    """One styled table on `ax`. Cols: Temp + one per dwelling. Rows: setpoints.
    Full-width teal group band drawn as a patch above the table (avoids cell clip)."""
    from matplotlib.patches import Rectangle

    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    headers = ["Temp. (°C)"] + [f"{ES_NAME[d]} {combo(d, cls)['m2']} m²" for d in dwellings]
    per_dw = {d: sweep_by_temp(combo(d, cls)) for d in dwellings}
    rows = [[f"{sp} °C"] + [eur(per_dw[d][sp]) for d in dwellings] for sp in SETPOINTS]

    ncols = len(headers)
    table_data = [headers] + rows
    tbl = ax.table(cellText=table_data, cellLoc="center",
                   colWidths=[0.22] + [0.78 / (ncols - 1)] * (ncols - 1),
                   bbox=[0, 0, 1, 0.86])
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(9.5)

    for (r, c_idx), cell in tbl.get_celld().items():
        cell.set_edgecolor("#d9dce3")
        cell.set_linewidth(0.6)
        if r == 0:  # blue column header
            cell.set_facecolor(PRIMARY)
            cell.set_edgecolor(PRIMARY)
            cell.get_text().set_color(WHITE)
            cell.get_text().set_fontweight("bold")
        else:  # data
            if c_idx == 0:
                cell.set_facecolor(ORANGE)
                cell.get_text().set_color(NAVY)
                cell.get_text().set_fontweight("bold")
            else:
                cell.set_facecolor(WHITE if r % 2 == 1 else ROW_ALT)
                cell.get_text().set_color(NAVY)

    # full-width teal group band above the table
    ax.add_patch(Rectangle((0, 0.86), 1, 0.14, facecolor=TEAL, edgecolor=TEAL,
                           transform=ax.transAxes, clip_on=False))
    ax.text(0.02, 0.93, title, transform=ax.transAxes, ha="left", va="center",
            color=WHITE, fontweight="bold", fontsize=12)


def render_scenario_tables() -> Path:
    dwellings = ["Monolocale", "Appartamento", "Villa"]
    fig, axes = plt.subplots(1, 2, figsize=(16.0, 4.8))
    fig.suptitle("Costo per stagione secondo la temperatura del condizionatore",
                 fontsize=16, fontweight="bold", color=NAVY, x=0.5, y=1.02)
    _draw_table(axes[0], "SISTEMI INEFFICIENTI (G)", dwellings, "G")
    _draw_table(axes[1], "SISTEMI EFFICIENTI (A+++)", dwellings, "A+++")
    fig.text(0.995, -0.02, "papernest · materia energia ARERA 0,158 €/kWh (senza imposte) · II trim 2026",
             ha="right", va="bottom", fontsize=8.5, color=PRIMARY, fontweight="bold", alpha=0.9)
    out = CHARTS / "scenario_tables.png"
    fig.savefig(out, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out


def render_class_diff() -> Path:
    brand.apply_style()
    dwellings = ["Monolocale", "Appartamento", "Villa"]
    cats = [f"{ES_NAME[d]}\n{combo(d, 'G')['m2']} m²" for d in dwellings]
    g = [combo(d, "G")["season_eur"] for d in dwellings]
    a = [combo(d, "A+++")["season_eur"] for d in dwellings]

    fig, ax = plt.subplots(figsize=(8.6, 4.8))
    x = range(len(cats))
    w = 0.38
    b1 = ax.bar([i - w / 2 for i in x], g, width=w, label="Apparecchio G", color=PRIMARY)
    b2 = ax.bar([i + w / 2 for i in x], a, width=w, label="Apparecchio A+++", color=brand.SECONDARY)
    for bars in (b1, b2):
        for rect in bars:
            ax.annotate(eur(rect.get_height()),
                        (rect.get_x() + rect.get_width() / 2, rect.get_height()),
                        ha="center", va="bottom", fontsize=9, color=NAVY, fontweight="bold",
                        xytext=(0, 2), textcoords="offset points")
    ax.set_title("Costo per stagione: apparecchio G vs A+++ (stesso freddo)", loc="left", pad=12)
    ax.set_ylabel("€ / stagione")
    ax.set_xticks(list(x))
    ax.set_xticklabels(cats)
    ax.set_ylim(0, max(g) * 1.18)
    ax.legend(loc="upper left")
    fig.text(0.99, 0.005, "Fonte: papernest · materia energia ARERA 0,158 €/kWh, setpoint 26 °C",
             ha="right", va="bottom", fontsize=8, color=NAVY, alpha=0.7)
    out = CHARTS / "class_diff.png"
    fig.tight_layout()
    fig.savefig(out, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out


if __name__ == "__main__":
    print(render_scenario_tables())
    print(render_class_diff())
