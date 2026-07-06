"""Build Angolo B charts and report_angolo_b.docx.

All analytical values come from numbers.json. The script may derive chart-ready
ratios from numbers.json values, but it does not introduce external figures.
"""
from __future__ import annotations

import csv
import json
import os
import re
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
NUMBERS_PATH = HERE / "numbers.json"
DRAFT_PATH = HERE / "draft1.md"
MODEL_PATH = HERE / "modello_analisi.md"
CHART_DIR = HERE / "charts"
OUT = HERE / "report_angolo_b.docx"

os.environ.setdefault("MPLCONFIGDIR", str(HERE / ".tmp" / "matplotlib"))
(HERE / ".tmp" / "matplotlib").mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(HERE.parent / "references"))
import brand  # noqa: E402


DEVICE_SHORT = {
    "tablet_10": 'Tablet 10"',
    "laptop_ultra": "Ultrabook 13\"",
    "laptop_std": "Laptop 15\"",
    "laptop_gaming": "Gaming 15\"",
}

DEVICE_COLORS = {
    "tablet_10": "#00bc7d",
    "laptop_ultra": "#0c68d3",
    "laptop_std": "#8a85ff",
    "laptop_gaming": "#ff2056",
}


def load_numbers() -> dict:
    data = json.loads(NUMBERS_PATH.read_text(encoding="utf-8"))
    for key in ("constants", "angle_b_devices", "angle_b_comparisons"):
        if key not in data:
            raise KeyError(f"numbers.json missing required key: {key}")
    return data


def fmt_it(value, decimals=1):
    text = f"{float(value):,.{decimals}f}"
    return text.replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_eur(value, decimals=0):
    return f"€{fmt_it(value, decimals)}"


def fmt_kwh(value, decimals=3):
    return f"{fmt_it(value, decimals)} kWh"


def csv_json_sidecar(stem: Path, rows: list[dict], meta: dict):
    stem.with_suffix(".json").write_text(
        json.dumps({"meta": meta, "rows": rows}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    keys = list(rows[0].keys()) if rows else []
    with stem.with_suffix(".csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


def chart_season_kwh(devices: list[dict], comparisons: dict) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    brand.apply_style()
    rows = []
    for device in devices:
        rows.append(
            {
                "device_id": device["id"],
                "device": DEVICE_SHORT[device["id"]],
                "w": device["w"],
                "kwh_season8": device["season_8"]["kwh"],
                "eur_flat_season8": device["season_8"]["eur_flat"],
                "multiplier_vs_tablet": round(
                    device["season_8"]["kwh"] / devices[0]["season_8"]["kwh"], 1
                ),
            }
        )

    labels = [row["device"] for row in rows]
    values = [row["kwh_season8"] for row in rows]
    colors = [DEVICE_COLORS[row["device_id"]] for row in rows]

    fig, ax = plt.subplots(figsize=(8.8, 5.0))
    bars = ax.barh(labels, values, color=colors, height=0.58)
    ax.invert_yaxis()
    ax.set_xlabel("kWh per stagione (8 partite x 3h)")
    ax.set_title("Consumo per stagione: dal tablet al laptop gaming", loc="left", pad=14)
    ax.set_xlim(0, max(values) * 1.28)

    for bar, value in zip(bars, values):
        ax.text(
            value + max(values) * 0.025,
            bar.get_y() + bar.get_height() / 2,
            fmt_kwh(value, 3),
            va="center",
            ha="left",
            fontsize=10,
            color=brand.NAVY,
            fontweight="bold" if value == max(values) else "normal",
        )

    multiplier = comparisons["gaming_vs_tablet"]["multiplier"]
    ax.annotate(
        f"x{fmt_it(multiplier, 1)}",
        xy=(values[-1], len(values) - 1),
        xytext=(values[-1] * 0.58, 0.15),
        arrowprops={"arrowstyle": "->", "color": brand.PRIMARY_DARK, "lw": 2},
        color=brand.PRIMARY_DARK,
        fontsize=15,
        fontweight="bold",
        ha="center",
    )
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

    CHART_DIR.mkdir(parents=True, exist_ok=True)
    out = CHART_DIR / "kwh_stagione_device.png"
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    csv_json_sidecar(out.with_suffix(""), rows, {"source": "numbers.json angle_b_devices"})
    return out


def chart_equivalences(devices: list[dict]) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    brand.apply_style()
    tablet = next(d for d in devices if d["id"] == "tablet_10")
    gaming = next(d for d in devices if d["id"] == "laptop_gaming")
    apps = list(tablet["appliance_equiv_season8"].keys())
    rows = [
        {
            "appliance": app,
            "tablet": tablet["appliance_equiv_season8"][app],
            "gaming": gaming["appliance_equiv_season8"][app],
        }
        for app in apps
    ]

    labels = [app.split(" (")[0] for app in apps]
    y = list(range(len(labels)))
    tablet_values = [row["tablet"] for row in rows]
    gaming_values = [row["gaming"] for row in rows]

    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    for yi, tv, gm in zip(y, tablet_values, gaming_values):
        ax.plot([tv, gm], [yi, yi], color=brand.GRID, linewidth=2)
    ax.scatter(tablet_values, y, color=DEVICE_COLORS["tablet_10"], s=65, label='Tablet 10"', zorder=3)
    ax.scatter(gaming_values, y, color=DEVICE_COLORS["laptop_gaming"], s=85, label='Gaming 15"', zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_xscale("log")
    ax.set_xlabel("Equivalenze per stagione (scala log)")
    ax.set_title("Laptop gaming vs tablet: equivalenze domestiche", loc="left", pad=28)
    ax.set_xlim(0.04, 520)
    ax.legend(loc="upper right", bbox_to_anchor=(1.0, 1.16), ncol=2)

    for yi, tv, gm in zip(y, tablet_values, gaming_values):
        ax.text(tv * 1.10, yi - 0.10, fmt_it(tv, 1), fontsize=9, color=DEVICE_COLORS["tablet_10"])
        gaming_label_y = yi - 0.18 if yi == max(y) else yi + 0.18
        ax.text(
            gm * 1.10,
            gaming_label_y,
            fmt_it(gm, 1),
            fontsize=9,
            color=DEVICE_COLORS["laptop_gaming"],
            fontweight="bold",
        )

    lav = next(row for row in rows if row["appliance"].startswith("Lavatrice"))
    ax.text(
        0.0,
        1.04,
        f"Lavatrice 60 gradi: gaming {fmt_it(lav['gaming'], 1)} cicli vs tablet {fmt_it(lav['tablet'], 1)}",
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=10,
        color=brand.PRIMARY_DARK,
        fontweight="bold",
    )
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

    CHART_DIR.mkdir(parents=True, exist_ok=True)
    out = CHART_DIR / "equivalenze_gaming_tablet.png"
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    csv_json_sidecar(out.with_suffix(""), rows, {"source": "numbers.json appliance_equiv_season8"})
    return out


def chart_match_cost(devices: list[dict]) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    brand.apply_style()
    rows = [
        {
            "device_id": device["id"],
            "device": DEVICE_SHORT[device["id"]],
            "w": device["w"],
            "kwh_match": device["full_viewing"]["kwh"],
            "eur_flat": device["full_viewing"]["eur_flat"],
            "eur_f2": device["full_viewing"]["eur_f2"],
        }
        for device in devices
    ]

    x = np.arange(len(rows))
    width = 0.35
    flat = [row["eur_flat"] for row in rows]
    f2 = [row["eur_f2"] for row in rows]

    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    ax.bar(x - width / 2, flat, width, label="Flat", color=brand.SECONDARY)
    ax.bar(x + width / 2, f2, width, label="F2 sera", color=brand.PRIMARY)
    ax.set_xticks(x)
    ax.set_xticklabels([row["device"] for row in rows])
    ax.set_ylabel("€ per serata tipo (3h)")
    ax.set_title("Costo per match: tariffa flat vs F2 sera", loc="left", pad=14)
    ax.legend()
    ax.set_ylim(0, max(f2) * 1.25)

    for xi, value in zip(x - width / 2, flat):
        ax.text(xi, value + max(f2) * 0.025, f"€{fmt_it(value, 4)}", ha="center", va="bottom", fontsize=8, rotation=90)
    for xi, value in zip(x + width / 2, f2):
        ax.text(xi, value + max(f2) * 0.025, f"€{fmt_it(value, 4)}", ha="center", va="bottom", fontsize=8, rotation=90)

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

    CHART_DIR.mkdir(parents=True, exist_ok=True)
    out = CHART_DIR / "costo_match_flat_f2.png"
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    csv_json_sidecar(out.with_suffix(""), rows, {"source": "numbers.json full_viewing"})
    return out


def chart_national_switch(comparisons: dict) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    brand.apply_style()
    sw = comparisons["national_switch_gaming_to_tablet"]
    rows = [
        {"metric": "delta_kwh_season", "value": sw["delta_kwh_season"], "unit": "kWh"},
        {"metric": "delta_gwh_season", "value": sw["delta_kwh_season"] / 1_000_000, "unit": "GWh"},
        {"metric": "delta_eur_season", "value": sw["delta_eur_season"], "unit": "EUR"},
        {"metric": "households", "value": sw["households_m"], "unit": "mln HH"},
    ]

    fig, axes = plt.subplots(1, 2, figsize=(8.8, 4.5))
    axes[0].barh(["Energia"], [sw["delta_kwh_season"] / 1_000_000], color=brand.SECONDARY, height=0.45)
    axes[0].set_xlabel("GWh risparmiati / stagione")
    axes[0].set_title("Energia", loc="left")
    axes[0].set_xlim(0, (sw["delta_kwh_season"] / 1_000_000) * 1.35)
    axes[0].text(
        sw["delta_kwh_season"] / 1_000_000 * 1.03,
        0,
        f"{fmt_it(sw['delta_kwh_season'] / 1_000_000, 1)} GWh",
        va="center",
        fontweight="bold",
        color=brand.NAVY,
    )

    axes[1].barh(["Bollette"], [sw["delta_eur_season"] / 1000], color=brand.DESTRUCTIVE, height=0.45)
    axes[1].set_xlabel("migliaia di € / stagione")
    axes[1].set_title("Risparmio economico", loc="left")
    axes[1].set_xlim(0, (sw["delta_eur_season"] / 1000) * 1.35)
    axes[1].text(
        sw["delta_eur_season"] / 1000 * 1.03,
        0,
        fmt_eur(sw["delta_eur_season"], 0),
        va="center",
        fontweight="bold",
        color=brand.DESTRUCTIVE,
    )

    fig.suptitle("Se 1M HH passano da gaming laptop a tablet", x=0.02, ha="left", fontweight="bold", color=brand.NAVY)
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

    CHART_DIR.mkdir(parents=True, exist_ok=True)
    out = CHART_DIR / "risparmio_nazionale_switch.png"
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    csv_json_sidecar(out.with_suffix(""), rows, {"source": "numbers.json angle_b_comparisons.national_switch_gaming_to_tablet"})
    return out


def render_charts(data: dict) -> list[Path]:
    devices = data["angle_b_devices"]
    comparisons = data["angle_b_comparisons"]
    return [
        chart_season_kwh(devices, comparisons),
        chart_equivalences(devices),
        chart_match_cost(devices),
        chart_national_switch(comparisons),
    ]


def extract_between(text: str, start_marker: str, end_marker: str | None) -> str:
    start = text.index(start_marker)
    if end_marker:
        end = text.index(end_marker, start)
        return text[start:end].strip()
    return text[start:].strip()


def extract_narrative() -> str:
    return extract_between(DRAFT_PATH.read_text(encoding="utf-8"), "## ANGOLO B", "## Conclusione")


def extract_methodology() -> str:
    text = MODEL_PATH.read_text(encoding="utf-8")
    intro = extract_between(text, "# Modello di analisi", "## Le analisi — Angolo A")
    angle_b = extract_between(text, "## Le analisi — Angolo B", "## Tabelle dei risultati")
    return f"{intro}\n\n{angle_b}".strip()


def strip_md(text: str) -> str:
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"\*(.*?)\*", r"\1", text)
    text = text.replace("`", "")
    return text.strip()


def split_md_runs(text: str):
    """Yield (chunk, bold, italic) from simple Markdown inline emphasis."""
    pattern = re.compile(r"(\*\*.*?\*\*|\*.*?\*)")
    pos = 0
    for match in pattern.finditer(text):
        if match.start() > pos:
            yield text[pos : match.start()], False, False
        token = match.group(0)
        if token.startswith("**"):
            yield token[2:-2], True, False
        else:
            yield token[1:-1], False, True
        pos = match.end()
    if pos < len(text):
        yield text[pos:], False, False


def set_cell_shading(cell, color: str):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), color.replace("#", ""))
    tc_pr.append(shd)


def set_cell_margins(cell, top=80, bottom=80, start=120, end=120):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in (("top", top), ("bottom", bottom), ("start", start), ("end", end)):
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def add_md_paragraph(doc, text: str, style=None, italic=False, left_indent=False):
    from docx.shared import Inches, Pt

    paragraph = doc.add_paragraph(style=style)
    if left_indent:
        paragraph.paragraph_format.left_indent = Inches(0.25)
    for chunk, bold, chunk_italic in split_md_runs(text):
        run = paragraph.add_run(chunk)
        run.bold = bold
        run.italic = italic or chunk_italic
        run.font.size = Pt(10.5)
    return paragraph


def parse_table(lines: list[str]):
    rows = []
    for line in lines:
        cells = [strip_md(cell.strip()) for cell in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", cell.replace(" ", "")) for cell in cells):
            continue
        rows.append(cells)
    return rows


def add_table(doc, rows: list[list[str]]):
    from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
    from docx.shared import Pt

    if not rows:
        return
    table = doc.add_table(rows=1, cols=len(rows[0]))
    table.style = "Table Grid"
    table.autofit = True
    for idx, value in enumerate(rows[0]):
        cell = table.rows[0].cells[idx]
        cell.text = value
        set_cell_shading(cell, brand.GRID)
        set_cell_margins(cell)
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.bold = True
                run.font.size = Pt(8.5)
    for row in rows[1:]:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            cells[idx].text = value
            cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cells[idx])
            for paragraph in cells[idx].paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(8.2 if len(rows[0]) > 4 else 9)
    doc.add_paragraph()


def add_markdown(doc, markdown: str, heading_offset=0):
    lines = markdown.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line:
            i += 1
            continue
        if line.startswith("|"):
            table_lines = []
            while i < len(lines) and lines[i].startswith("|"):
                table_lines.append(lines[i])
                i += 1
            add_table(doc, parse_table(table_lines))
            continue
        if line.startswith("### "):
            doc.add_heading(strip_md(line[4:]), level=min(3, 2 + heading_offset))
        elif line.startswith("## "):
            doc.add_heading(strip_md(line[3:]), level=min(2, 1 + heading_offset))
        elif line.startswith("# "):
            doc.add_heading(strip_md(line[2:]), level=min(2, 1 + heading_offset))
        elif line.startswith("> "):
            add_md_paragraph(doc, strip_md(line[2:]), italic=True, left_indent=True)
        elif line.startswith("- "):
            add_md_paragraph(doc, strip_md(line[2:]), style="List Bullet")
        elif re.match(r"^\d+\.\s+", line):
            add_md_paragraph(doc, strip_md(re.sub(r"^\d+\.\s+", "", line)), style="List Number")
        else:
            paragraph_lines = [line]
            i += 1
            while i < len(lines):
                nxt = lines[i].rstrip()
                if not nxt or nxt.startswith(("#", "|", "> ", "- ")) or re.match(r"^\d+\.\s+", nxt):
                    break
                paragraph_lines.append(nxt)
                i += 1
            add_md_paragraph(doc, " ".join(paragraph_lines))
            continue
        i += 1


def configure_doc(doc):
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Inches, Pt, RGBColor

    section = doc.sections[0]
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)
    section.header_distance = Inches(0.45)
    section.footer_distance = Inches(0.45)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.10

    for name, size, color, before, after in [
        ("Heading 1", 16, brand.PRIMARY_DARK, 16, 8),
        ("Heading 2", 13, brand.PRIMARY_DARK, 12, 6),
        ("Heading 3", 12, brand.NAVY, 8, 4),
    ]:
        style = styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string(color.replace("#", ""))
        style.font.bold = True
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)

    header = section.header.paragraphs[0]
    header.text = "papernest · Finale Champions League · Angolo B"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for run in header.runs:
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor.from_string(brand.NAVY.replace("#", ""))


def add_title_block(doc, data: dict):
    from docx.shared import Pt, RGBColor

    comps = data["angle_b_comparisons"]
    gaming = next(d for d in data["angle_b_devices"] if d["id"] == "laptop_gaming")
    tablet = next(d for d in data["angle_b_devices"] if d["id"] == "tablet_10")

    title = doc.add_paragraph()
    run = title.add_run("Tablet, ultrabook o laptop gaming: chi paga di meno per la Champions?")
    run.bold = True
    run.font.size = Pt(23)
    run.font.color.rgb = RGBColor.from_string(brand.NAVY.replace("#", ""))

    sub = doc.add_paragraph()
    sr = sub.add_run(
        f"Angolo B · modello appliance bottom-up · gaming vs tablet x{fmt_it(comps['gaming_vs_tablet']['multiplier'], 1)}"
    )
    sr.font.size = Pt(12)
    sr.font.color.rgb = RGBColor.from_string(brand.PRIMARY.replace("#", ""))

    meta = doc.add_paragraph()
    mr = meta.add_run("Fonti numeriche: numbers.json · narrativa: draft1.md · metodologia: modello_analisi.md")
    mr.italic = True
    mr.font.size = Pt(8.5)

    rows = [
        ["Tablet stagione 8", fmt_kwh(tablet["season_8"]["kwh"], 3), fmt_eur(tablet["season_8"]["eur_flat"], 4)],
        ["Gaming stagione 8", fmt_kwh(gaming["season_8"]["kwh"], 3), fmt_eur(gaming["season_8"]["eur_flat"], 4)],
        ["Gaming vs tablet", f"x{fmt_it(comps['gaming_vs_tablet']['multiplier'], 1)}", f"Delta {fmt_eur(comps['gaming_vs_tablet']['delta_eur_season8'], 4)}"],
        ["Switch 1M HH", f"{fmt_it(comps['national_switch_gaming_to_tablet']['delta_kwh_season'], 0)} kWh", fmt_eur(comps["national_switch_gaming_to_tablet"]["delta_eur_season"], 0)],
    ]
    add_table(doc, [["KPI", "Energia", "Costo / delta"]] + rows)


def add_charts_section(doc, chart_paths: list[Path]):
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Inches, Pt

    captions = {
        "kwh_stagione_device.png": "Figura 1 — Consumo stagionale dei dispositivi portatili.",
        "equivalenze_gaming_tablet.png": "Figura 2 — Equivalenze domestiche: laptop gaming vs tablet.",
        "costo_match_flat_f2.png": "Figura 3 — Costo per serata tipo, tariffa flat vs F2 sera.",
        "risparmio_nazionale_switch.png": "Figura 4 — Risparmio nazionale se 1M HH passano da gaming laptop a tablet.",
    }
    doc.add_heading("Grafici", level=1)
    for path in chart_paths:
        if not path.exists():
            raise FileNotFoundError(path)
        doc.add_picture(str(path), width=Inches(6.35))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = cap.add_run(captions.get(path.name, path.name))
        run.italic = True
        run.font.size = Pt(8.5)


def build_docx(data: dict, chart_paths: list[Path]) -> Path:
    from docx import Document

    doc = Document()
    configure_doc(doc)
    add_title_block(doc, data)

    add_markdown(doc, extract_narrative())
    add_charts_section(doc, chart_paths)

    doc.add_page_break()
    doc.add_heading("Appendice metodologica", level=1)
    add_markdown(doc, extract_methodology(), heading_offset=1)

    doc.save(OUT)
    return OUT


def main():
    data = load_numbers()
    charts = render_charts(data)
    out = build_docx(data, charts)
    print("charts:")
    for chart in charts:
        print(f"  - {chart}")
    print(f"OK -> {out}")


if __name__ == "__main__":
    main()
