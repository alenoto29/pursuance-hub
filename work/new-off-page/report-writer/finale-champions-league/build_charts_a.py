"""Generate Angolo A Champions charts.

Data rule: all plotted values are read from numbers.json. This script only
formats and visualizes those values.
"""
from __future__ import annotations

import csv
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_DIR = HERE / "charts"
NUMBERS = HERE / "numbers.json"
MPL_CONFIG = HERE / ".tmp" / "matplotlib"
MPL_CONFIG.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(MPL_CONFIG))
XDG_CACHE = HERE / ".tmp" / "cache"
XDG_CACHE.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("XDG_CACHE_HOME", str(XDG_CACHE))

REFERENCES = HERE.parent / "references"
sys.path.insert(0, str(REFERENCES))
import brand  # noqa: E402


CHART_FILES = {
    "match_flat_vs_f2": OUT_DIR / "tv_cost_flat_vs_f2.png",
    "season_8_profiles": OUT_DIR / "season_8_profiles.png",
    "eu_finale_tv55": OUT_DIR / "eu_finale_tv55.png",
    "season_8_vs_13": OUT_DIR / "season_8_vs_13.png",
}


def load_numbers() -> dict:
    return json.loads(NUMBERS.read_text(encoding="utf-8"))


def profile_label(tv: dict) -> str:
    labels = {
        "tv43_a": '43" A',
        "tv55_c": '55" C',
        "tv65_f_soundbar": '65" F + soundbar',
    }
    return labels.get(tv["id"], tv["name"])


def write_sidecar(png_path: Path, title: str, rows: list[dict]) -> None:
    json_path = png_path.with_suffix(".json")
    csv_path = png_path.with_suffix(".csv")

    json_path.write_text(
        json.dumps({"title": title, "rows": rows}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    fieldnames: list[str] = []
    for row in rows:
        for key in row:
            if key not in fieldnames:
                fieldnames.append(key)

    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def add_value_labels(ax, bars, fmt="{:.3f} €", horizontal=False) -> None:
    for bar in bars:
        if horizontal:
            value = bar.get_width()
            ax.text(
                value,
                bar.get_y() + bar.get_height() / 2,
                fmt.format(value),
                ha="left",
                va="center",
                fontsize=8,
                color=brand.NAVY,
            )
        else:
            value = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                value,
                fmt.format(value),
                ha="center",
                va="bottom",
                fontsize=8,
                color=brand.NAVY,
            )


def render_match_flat_vs_f2(numbers: dict) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    brand.apply_style()
    tvs = numbers["angle_a_tv"]
    labels = [profile_label(tv) for tv in tvs]
    flat = [tv["full_viewing"]["eur_flat"] for tv in tvs]
    f2 = [tv["full_viewing"]["eur_f2"] for tv in tvs]

    x = list(range(len(labels)))
    width = 0.36
    fig, ax = plt.subplots(figsize=(8.8, 4.8))
    bars_flat = ax.bar([i - width / 2 for i in x], flat, width, label="Tariffa flat", color=brand.PRIMARY)
    bars_f2 = ax.bar([i + width / 2 for i in x], f2, width, label="F2 sera", color=brand.SECONDARY)

    add_value_labels(ax, bars_flat)
    add_value_labels(ax, bars_f2)

    ax.set_title("€/partita Champions per TV: flat vs F2 sera", loc="left", pad=12)
    ax.set_ylabel("€ per serata da 3 ore")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.legend(loc="upper left")
    ax.margins(y=0.18)
    fig.text(
        0.99,
        0.01,
        "Fonte: elaborazione papernest su numbers.json (ARERA + PUN F2)",
        ha="right",
        va="bottom",
        fontsize=8,
        color=brand.NAVY,
        alpha=0.7,
    )

    out = CHART_FILES["match_flat_vs_f2"]
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)

    rows = []
    for tv, v_flat, v_f2 in zip(tvs, flat, f2):
        rows.append({"profile": profile_label(tv), "series": "Tariffa flat", "eur": v_flat})
        rows.append({"profile": profile_label(tv), "series": "F2 sera", "eur": v_f2})
    write_sidecar(out, "€/partita Champions per TV: flat vs F2 sera", rows)
    return out


def render_season_8_profiles(numbers: dict) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    brand.apply_style()
    tvs = numbers["angle_a_tv"]
    labels = [profile_label(tv) for tv in tvs]
    values = [tv["season_8"]["eur_flat"] for tv in tvs]
    colors = [brand.SECONDARY, brand.PRIMARY, brand.DESTRUCTIVE]

    fig, ax = plt.subplots(figsize=(8.8, 4.6))
    bars = ax.barh(labels, values, color=colors[: len(labels)])
    add_value_labels(ax, bars, fmt="{:.2f} €", horizontal=True)
    ax.set_title("€/stagione Champions: 8 partite per profilo TV", loc="left", pad=12)
    ax.set_xlabel("€ a stagione (tariffa flat)")
    ax.invert_yaxis()
    ax.margins(x=0.18)
    fig.text(
        0.99,
        0.01,
        "Fonte: elaborazione papernest su numbers.json (8 serate da 3 ore)",
        ha="right",
        va="bottom",
        fontsize=8,
        color=brand.NAVY,
        alpha=0.7,
    )

    out = CHART_FILES["season_8_profiles"]
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)

    write_sidecar(
        out,
        "€/stagione Champions: 8 partite per profilo TV",
        [{"profile": profile_label(tv), "eur_flat": tv["season_8"]["eur_flat"]} for tv in tvs],
    )
    return out


def render_eu_finale(numbers: dict) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    brand.apply_style()
    tv55 = next(tv for tv in numbers["angle_a_tv"] if tv["id"] == "tv55_c")
    items = sorted(tv55["eu_finale"].items(), key=lambda item: item[1])
    labels = [country for country, _ in items]
    values = [value for _, value in items]
    colors = [brand.PRIMARY if country == "Italia" else brand.GRID for country in labels]

    fig, ax = plt.subplots(figsize=(8.8, 4.6))
    bars = ax.bar(labels, values, color=colors)
    add_value_labels(ax, bars, fmt="{:.3f} €")
    ax.set_title("La stessa finale costa di più in Italia", loc="left", pad=12)
    ax.set_ylabel("€ per finale su TV 55\" C")
    ax.margins(y=0.18)
    fig.text(
        0.99,
        0.01,
        "Fonte: elaborazione papernest su numbers.json (Eurostat H2 2024)",
        ha="right",
        va="bottom",
        fontsize=8,
        color=brand.NAVY,
        alpha=0.7,
    )

    out = CHART_FILES["eu_finale_tv55"]
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)

    write_sidecar(
        out,
        "Confronto EU €/finale per paese",
        [{"country": country, "eur_finale": value, "highlight": country == "Italia"} for country, value in items],
    )
    return out


def render_season_8_vs_13(numbers: dict) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    brand.apply_style()
    tvs = numbers["angle_a_tv"]
    labels = [profile_label(tv) for tv in tvs]
    season8 = [tv["season_8"]["eur_flat"] for tv in tvs]
    season13 = [tv["season_13"]["eur_flat"] for tv in tvs]

    x = list(range(len(labels)))
    width = 0.36
    fig, ax = plt.subplots(figsize=(8.8, 4.8))
    bars_8 = ax.bar([i - width / 2 for i in x], season8, width, label="8 partite", color=brand.PRIMARY)
    bars_13 = ax.bar([i + width / 2 for i in x], season13, width, label="13 partite", color=brand.DESTRUCTIVE)
    add_value_labels(ax, bars_8, fmt="{:.2f} €")
    add_value_labels(ax, bars_13, fmt="{:.2f} €")
    ax.set_title("Costo stagione Champions: 8 vs 13 partite", loc="left", pad=12)
    ax.set_ylabel("€ a stagione (tariffa flat)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.legend(loc="upper left")
    ax.margins(y=0.18)
    fig.text(
        0.99,
        0.01,
        "Fonte: elaborazione papernest su numbers.json",
        ha="right",
        va="bottom",
        fontsize=8,
        color=brand.NAVY,
        alpha=0.7,
    )

    out = CHART_FILES["season_8_vs_13"]
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)

    rows = []
    for tv, v8, v13 in zip(tvs, season8, season13):
        rows.append({"profile": profile_label(tv), "matches": tv["season_8"]["matches"], "eur_flat": v8})
        rows.append({"profile": profile_label(tv), "matches": tv["season_13"]["matches"], "eur_flat": v13})
    write_sidecar(out, "Costo stagione Champions: 8 vs 13 partite", rows)
    return out


def generate_charts() -> dict[str, Path]:
    numbers = load_numbers()
    return {
        "match_flat_vs_f2": render_match_flat_vs_f2(numbers),
        "season_8_profiles": render_season_8_profiles(numbers),
        "eu_finale_tv55": render_eu_finale(numbers),
        "season_8_vs_13": render_season_8_vs_13(numbers),
    }


def main() -> None:
    charts = generate_charts()
    for name, path in charts.items():
        print(f"{name}: {path}")


if __name__ == "__main__":
    main()
