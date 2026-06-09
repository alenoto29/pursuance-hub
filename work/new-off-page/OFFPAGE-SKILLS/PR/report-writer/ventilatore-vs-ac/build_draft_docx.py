"""build_draft_docx.py — compose-and-review passo 1 (ventilatore-vs-ac).

Assembla report_draft.docx da report_text.md (SSOT prosa) seguendo l'ordine
sezioni di brief_layout.md, con i chart embeddati nelle posizioni indicate.
Scrive reconciliation_log.json (ogni chiave testo+chart risale a report_keys).

NON genera numeri: testo da report_text.md (writer), chart da charts/*.png (grapher).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
from docx_writer import _rgb, NAVY, PRIMARY  # brand colors

# chart -> substring della heading dopo cui embeddarlo (da brief_layout.md)
CHART_PLACEMENT = {
    "Quanto costa davvero stare freschi": "charts/chart_02_costo_apparecchio.png",
    "La soglia nascosta": "charts/chart_01_curva_ore.png",
}
SOURCE_FOOTER = "Fonte: elaborazione papernest · prezzo luce 0,15 €/kWh · estate 2026 (giugno-agosto)"


def parse_report(md: str):
    lines = md.splitlines()
    title, standfirst = None, None
    lede: list[str] = []
    sections: list[dict] = []
    cur = None
    seen_first_h2 = False
    for raw in lines:
        line = raw.rstrip()
        if line.startswith("# ") and title is None:
            title = line[2:].strip(); continue
        if title and standfirst is None and line.startswith("*") and line.endswith("*") and not line.startswith("**"):
            standfirst = line.strip("*").strip(); continue
        if line.startswith("## "):
            seen_first_h2 = True
            cur = {"heading": line[3:].strip(), "paragraphs": [], "bullets": []}
            sections.append(cur); continue
        if line.strip() in ("---", ""):
            continue
        if line.startswith("- "):
            (cur["bullets"] if cur else lede).append(line[2:].strip()); continue
        if not seen_first_h2:
            lede.append(line.strip())
        else:
            cur["paragraphs"].append(line.strip())
    return title, standfirst, lede, sections


def _emit_runs(doc, text):
    """Paragrafo con grassetti **...** resi bold."""
    from docx.text.run import Run  # noqa
    p = doc.add_paragraph()
    parts = text.split("**")
    for i, part in enumerate(parts):
        if not part:
            continue
        r = p.add_run(part)
        r.bold = (i % 2 == 1)
    return p


def build_docx(title, standfirst, lede, sections, out_path):
    from docx import Document
    from docx.shared import Pt, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    doc = Document()
    t = doc.add_paragraph(); r = t.add_run(title)
    r.bold = True; r.font.size = Pt(20); r.font.color.rgb = _rgb(NAVY)

    if standfirst:
        sp = doc.add_paragraph(); sr = sp.add_run(standfirst)
        sr.bold = True; sr.italic = True; sr.font.size = Pt(12); sr.font.color.rgb = _rgb(PRIMARY)

    meta = doc.add_paragraph(); mr = meta.add_run(SOURCE_FOOTER)
    mr.italic = True; mr.font.size = Pt(9); mr.font.color.rgb = _rgb(NAVY)
    doc.add_paragraph()

    for para in lede:
        _emit_runs(doc, para)

    for sec in sections:
        h = doc.add_heading(sec["heading"], level=2)
        for rr in h.runs:
            rr.font.color.rgb = _rgb(NAVY)
        for para in sec["paragraphs"]:
            _emit_runs(doc, para)
        for b in sec["bullets"]:
            p = doc.add_paragraph(style="List Bullet")
            for i, part in enumerate(b.split("**")):
                if part:
                    rn = p.add_run(part); rn.bold = (i % 2 == 1)
        for needle, png in CHART_PLACEMENT.items():
            if needle in sec["heading"]:
                p = HERE / png
                if not p.exists():
                    raise FileNotFoundError(f"chart mancante: {p}")
                doc.add_picture(str(p), width=Inches(6.0))
                doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.save(str(out_path))
    return out_path


def reconcile():
    rk = json.loads((HERE / "numbers.json").read_text(encoding="utf-8"))["report_keys"]
    wl = json.loads((HERE / "writer_log.json").read_text(encoding="utf-8"))
    gl = json.loads((HERE / "grapher_log.json").read_text(encoding="utf-8"))
    orphans_text = [k for k in wl if k not in rk]
    orphans_chart = [k for k in gl if k not in rk]
    status = "PASS" if not orphans_text and not orphans_chart else "FAIL"
    log = {"status": status, "checked_against": "numbers.json[report_keys]",
           "report_keys_count": len(rk), "text_keys": sorted(wl.keys()),
           "chart_keys": sorted(gl.keys()), "orphans_text": orphans_text,
           "orphans_chart": orphans_chart}
    (HERE / "reconciliation_log.json").write_text(
        json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")
    return status, orphans_text, orphans_chart


def main():
    status, ot, og = reconcile()
    if status != "PASS":
        print(f"STOP — orfani testo={ot} chart={og}", file=sys.stderr); sys.exit(1)
    md = (HERE / "report_text.md").read_text(encoding="utf-8")
    title, standfirst, lede, sections = parse_report(md)
    out = build_docx(title, standfirst, lede, sections, HERE / "report_draft.docx")
    print(f"OK — reconciliation PASS · {len(sections)} sezioni · {out.name} ({out.stat().st_size} B)")


if __name__ == "__main__":
    main()
