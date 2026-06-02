"""Build report_angolo_a.docx for Finale Champions League — Angolo A.

Narrative is copied from draft1.md, Angolo A. Methodology appendix is copied from
modello_analisi.md, Angolo A. Charts are generated from numbers.json.
"""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from build_charts_a import generate_charts

HERE = Path(__file__).resolve().parent
OUT = HERE / "report_angolo_a.docx"
DRAFT = HERE / "draft1.md"
MODEL = HERE / "modello_analisi.md"

NAVY = RGBColor(0x21, 0x24, 0x30)
PRIMARY = RGBColor(0x5A, 0x52, 0xFF)
MUTED = RGBColor(0x55, 0x55, 0x55)
LIGHT_FILL = "F2F4F7"
GRID = "DADCE0"


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def extract_between(text: str, start_marker: str, end_marker: str | None = None) -> str:
    start = text.index(start_marker)
    if end_marker is None:
        return text[start:].strip()
    end = text.index(end_marker, start + len(start_marker))
    return text[start:end].strip()


def clean_inline(text: str) -> str:
    text = text.strip()
    text = text.replace("**", "")
    text = text.replace("`", "")
    if len(text) >= 2 and text.startswith("*") and text.endswith("*"):
        text = text[1:-1]
    return text.strip()


def set_run_font(run, size=None, color=None, bold=None, italic=None) -> None:
    run.font.name = "Calibri"
    run._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    if size is not None:
        run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_markdown_runs(paragraph, text: str, size=11, color=NAVY, italic=False) -> None:
    text = text.strip()
    pos = 0
    for match in re.finditer(r"\*\*(.+?)\*\*", text):
        if match.start() > pos:
            run = paragraph.add_run(text[pos : match.start()])
            set_run_font(run, size=size, color=color, italic=italic)
        run = paragraph.add_run(match.group(1))
        set_run_font(run, size=size, color=color, bold=True, italic=italic)
        pos = match.end()
    if pos < len(text):
        run = paragraph.add_run(text[pos:])
        set_run_font(run, size=size, color=color, italic=italic)


def paragraph_border_bottom(paragraph, color="DADCE0", size="8") -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    p_bdr = p_pr.find(qn("w:pBdr"))
    if p_bdr is None:
        p_bdr = OxmlElement("w:pBdr")
        p_pr.append(p_bdr)
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), size)
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), color)
    p_bdr.append(bottom)


def set_cell_shading(cell, color: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), color)


def set_cell_margins(cell, top=80, bottom=80, start=120, end=120) -> None:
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


def set_table_borders(table, color=GRID) -> None:
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = f"w:{edge}"
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def style_doc(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    normal.font.color.rgb = NAVY
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.1

    for style_name, size, color, before, after in (
        ("Title", 24, NAVY, 0, 6),
        ("Heading 1", 16, PRIMARY, 16, 8),
        ("Heading 2", 13, PRIMARY, 12, 6),
        ("Heading 3", 12, NAVY, 8, 4),
    ):
        style = doc.styles[style_name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        style.font.size = Pt(size)
        style.font.color.rgb = color
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)


def add_title_block(doc: Document, source_title: str) -> None:
    p = doc.add_paragraph()
    p.style = doc.styles["Title"]
    run = p.add_run(source_title)
    set_run_font(run, size=24, color=NAVY, bold=True)

    subtitle = doc.add_paragraph()
    run = subtitle.add_run("Angolo A — Il conto in bolletta per ogni tipo di telespettatore")
    set_run_font(run, size=13, color=PRIMARY, bold=True)
    subtitle.paragraph_format.space_after = Pt(4)

    meta = doc.add_paragraph()
    run = meta.add_run("Report papernest · Modello appliance bottom-up · Grafici e appendice metodologica")
    set_run_font(run, size=9, color=MUTED, italic=True)
    meta.paragraph_format.space_after = Pt(12)
    paragraph_border_bottom(meta, color="DADCE0", size="8")


def parse_markdown_table(lines: list[str], start_idx: int) -> tuple[list[list[str]], int]:
    table_lines = []
    i = start_idx
    while i < len(lines) and lines[i].strip().startswith("|"):
        table_lines.append(lines[i].strip())
        i += 1

    rows = []
    for line in table_lines:
        cells = [clean_inline(c) for c in line.strip("|").split("|")]
        if all(re.fullmatch(r"\s*:?-{3,}:?\s*", c) for c in cells):
            continue
        rows.append(cells)
    return rows, i


def add_table(doc: Document, rows: list[list[str]]) -> None:
    if not rows:
        return
    n_cols = max(len(row) for row in rows)
    table = doc.add_table(rows=len(rows), cols=n_cols)
    table.allow_autofit = False
    table.style = "Table Grid"
    set_table_borders(table)
    width = Inches(6.5 / max(n_cols, 1))

    for r_idx, row in enumerate(rows):
        for c_idx in range(n_cols):
            cell = table.cell(r_idx, c_idx)
            cell.width = width
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell)
            text = row[c_idx] if c_idx < len(row) else ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if r_idx == 0 or len(text) <= 14 else WD_ALIGN_PARAGRAPH.LEFT
            add_markdown_runs(p, text, size=8 if n_cols >= 6 else 9, color=NAVY)
            if r_idx == 0:
                set_cell_shading(cell, LIGHT_FILL)
                for run in p.runs:
                    run.bold = True

    doc.add_paragraph()


def add_callout(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.right_indent = Inches(0.15)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    add_markdown_runs(p, clean_inline(text), size=10, color=PRIMARY, italic=True)


def add_chart(doc: Document, path: Path, caption: str) -> None:
    if not path.exists():
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(path), width=Inches(6.2))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = cap.add_run(caption)
    set_run_font(r, size=8, color=MUTED, italic=True)


def render_markdown_section(doc: Document, section_text: str, charts_by_heading: dict[str, list[tuple[Path, str]]] | None = None) -> None:
    charts_by_heading = charts_by_heading or {}
    lines = section_text.splitlines()
    i = 0
    current_heading = None

    def flush_charts() -> None:
        if current_heading:
            for path, caption in charts_by_heading.get(current_heading, []):
                add_chart(doc, path, caption)

    while i < len(lines):
        raw = lines[i]
        line = raw.strip()
        if not line or line == "---":
            i += 1
            continue
        if line.startswith("#"):
            flush_charts()
            level = len(line) - len(line.lstrip("#"))
            title = clean_inline(line[level:].strip())
            current_heading = title
            heading_level = 1 if level <= 2 else min(level - 1, 3)
            p = doc.add_heading(title, level=heading_level)
            for run in p.runs:
                set_run_font(run, size=16 if heading_level == 1 else 13, color=PRIMARY, bold=True)
            i += 1
            continue
        if line.startswith("|"):
            rows, i = parse_markdown_table(lines, i)
            add_table(doc, rows)
            continue
        if line.startswith(">"):
            add_callout(doc, line[1:].strip())
            i += 1
            continue
        if line.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            add_markdown_runs(p, line[2:], size=11, color=NAVY)
            i += 1
            continue
        if line.startswith("```"):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.25)
            p.paragraph_format.space_after = Pt(8)
            run = p.add_run("\n".join(code_lines))
            set_run_font(run, size=9, color=NAVY)
            continue

        is_italic = len(line) >= 2 and line.startswith("*") and line.endswith("*")
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(6)
        add_markdown_runs(p, clean_inline(line) if is_italic else line, size=11, color=NAVY, italic=is_italic)
        i += 1

    flush_charts()


def build_docx() -> Path:
    charts = generate_charts()
    draft = read_text(DRAFT)
    model = read_text(MODEL)
    source_title = clean_inline(draft.splitlines()[0].lstrip("#").strip())

    angle_a = extract_between(draft, "## ANGOLO A", "## ANGOLO B")
    methodology_a = extract_between(model, "## Le analisi — Angolo A", "## Le analisi — Angolo B")

    doc = Document()
    style_doc(doc)
    add_title_block(doc, source_title)

    charts_by_heading = {
        "Per partita: quanto spende ogni profilo": [
            (charts["match_flat_vs_f2"], "Figura 1 — Costo per partita, tariffa flat vs F2 sera."),
        ],
        "La stagione: il conto vero": [
            (charts["season_8_profiles"], "Figura 2 — Costo stagione media da 8 partite."),
            (charts["season_8_vs_13"], "Figura 3 — Costo stagione: 8 vs 13 partite."),
        ],
        "Il confronto europeo: l'italiano paga il 61% più dello spagnolo": [
            (charts["eu_finale_tv55"], "Figura 4 — Confronto EU per finale su TV 55\" C."),
        ],
    }

    render_markdown_section(doc, angle_a, charts_by_heading=charts_by_heading)

    doc.add_section(WD_SECTION.NEW_PAGE)
    p = doc.add_heading("Appendice metodologica", level=1)
    for run in p.runs:
        set_run_font(run, size=16, color=PRIMARY, bold=True)
    intro = doc.add_paragraph()
    add_markdown_runs(
        intro,
        "Le tabelle e le formule seguenti sono riprese da modello_analisi.md per documentare il calcolo Angolo A.",
        size=10,
        color=MUTED,
        italic=True,
    )
    render_markdown_section(doc, methodology_a)

    doc.save(OUT)
    return OUT


def main() -> None:
    out = build_docx()
    print(f"OK -> {out}")


if __name__ == "__main__":
    main()
