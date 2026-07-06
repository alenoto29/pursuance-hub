"""build_draft_docx.py — compose-and-review passo 1 (mondiali-calcio-energia).

Assembles report_draft.docx from report_text.md and embeds the charts.
Verifies reconciliation log against numbers.json report_keys.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
from docx_writer import _rgb, NAVY, PRIMARY  # brand colors

# chart placement configuration based on headings
CHART_PLACEMENT = {
    "Il peso del climatizzatore negli stadi USA": "charts/chart_01_grouped_bar.png"
}

def parse_report(md: str):
    """Parses markdown and returns (title, standfirst, lede, sections)."""
    lines = md.splitlines()
    title, standfirst = None, None
    lede: list[str] = []
    sections: list[dict] = []
    cur = None
    seen_first_h2 = False

    for raw in lines:
        line = raw.rstrip()
        if line.startswith("# ") and title is None:
            title = line[2:].strip()
            continue
        if title and standfirst is None and line.startswith("## ") and not seen_first_h2:
            # wait, standfirst in our text starts with ##, so if line starts with ## and seen_first_h2 is False, we check if it is the standfirst
            # In our text:
            # # Il costo energetico dei Mondiali USA 2026: oltre 3.120,00 € a partita
            # ## Disputare una singola partita negli stadi americani...
            # So the first ## line is the standfirst!
            standfirst = line[2:].strip()
            seen_first_h2 = True  # mark that we saw the first heading (the standfirst)
            continue
        if line.startswith("## "):
            cur = {"heading": line[3:].strip(), "paragraphs": [], "bullets": []}
            sections.append(cur)
            continue
        if line.strip() == "---" or line.strip() == "":
            continue
        if line.startswith("- "):
            item = line[2:].strip()
            (cur["bullets"] if cur else lede).append(item)
            continue
        # plain paragraph
        if not sections:
            lede.append(line.strip())
        else:
            cur["paragraphs"].append(line.strip())

    return title, standfirst, lede, sections

def build_docx(title, standfirst, lede, sections, out_path):
    from docx import Document
    from docx.shared import Pt, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    doc = Document()

    t = doc.add_paragraph()
    r = t.add_run(title)
    r.bold = True
    r.font.size = Pt(22)
    r.font.color.rgb = _rgb(NAVY)

    if standfirst:
        sp = doc.add_paragraph()
        sr = sp.add_run(standfirst)
        sr.bold = True
        sr.font.size = Pt(13)
        sr.font.color.rgb = _rgb(PRIMARY)

    meta = doc.add_paragraph()
    mr = meta.add_run("Fonte: ARERA, EIA, eGRID & Terna · Retrieval: giugno 2026 · papernest")
    mr.italic = True
    mr.font.size = Pt(9)
    mr.font.color.rgb = _rgb(NAVY)
    doc.add_paragraph()

    for para in lede:
        if para:
            doc.add_paragraph(para)

    for sec in sections:
        h = doc.add_heading(sec["heading"], level=2)
        for r in h.runs:
            r.font.color.rgb = _rgb(NAVY)
        for para in sec["paragraphs"]:
            if para:
                doc.add_paragraph(para)
        for b in sec["bullets"]:
            if b:
                doc.add_paragraph(b, style="List Bullet")
                
        # embed chart if heading contains the key
        for key, png in CHART_PLACEMENT.items():
            if key in sec["heading"]:
                p = HERE / png
                if not p.exists():
                    raise FileNotFoundError(f"chart mancante: {p}")
                doc.add_paragraph()
                doc.add_picture(str(p), width=Inches(6.0))
                doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
                doc.add_paragraph()

    out = Path(out_path)
    doc.save(str(out))
    return out

def reconcile():
    rk = json.loads((HERE / "numbers.json").read_text(encoding="utf-8"))["report_keys"]
    wl = json.loads((HERE / "writer_log.json").read_text(encoding="utf-8"))
    gl = json.loads((HERE / "grapher_log.json").read_text(encoding="utf-8"))
    
    # Check that every key in writer_log and grapher_log exists in report_keys
    orphans_text = [k for k in wl if k not in rk]
    orphans_chart = [k for k in gl if k not in rk]
    status = "PASS" if not orphans_text and not orphans_chart else "FAIL"
    log = {
        "status": status,
        "checked_against": "numbers.json[report_keys]",
        "report_keys_count": len(rk),
        "text_keys": sorted(wl.keys()),
        "chart_keys": sorted(gl.keys()),
        "orphans_text": orphans_text,
        "orphans_chart": orphans_chart,
    }
    (HERE / "reconciliation_log.json").write_text(
        json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return status, orphans_text, orphans_chart

def main():
    status, ot, og = reconcile()
    if status != "PASS":
        print(f"STOP — orfani testo={ot} chart={og}", file=sys.stderr)
        sys.exit(1)
    md = (HERE / "report_text.md").read_text(encoding="utf-8")
    title, standfirst, lede, sections = parse_report(md)
    out = build_docx(title, standfirst, lede, sections, HERE / "report_draft.docx")
    print(f"OK — reconciliation PASS · {len(sections)} sezioni · {out.name}")

if __name__ == "__main__":
    main()
