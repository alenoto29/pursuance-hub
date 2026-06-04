"""Stage 5 report-final for condizionatori-spagna (report-final-draft).

Consumes draft2 + feedback/draft2.md. Final gate answers were:
  1- si  2- formato ok  3- solo in parodoja  4- ok, per co2 giusto una riga

Those confirm the draft2 body unchanged, so stage 5 = clean deliverable:
reuse the shared body (build_draft2_docx.build_body) and DROP the appendix
("Domande per continuare" / "Commenti finali"). No new numbers, no new charts.
Run build_visuals_draft2.py first (charts must exist).
"""
from __future__ import annotations

from pathlib import Path

from docx import Document

import build_draft1_docx as d1
import build_draft2_docx as d2

BASE_DIR = Path(__file__).resolve().parent
OUT_PATH = BASE_DIR / "report-final.docx"

APPENDIX_HEADINGS = {"Domande per continuare", "Commenti finali"}


def build_final() -> Path:
    data = d1.load_data()
    doc = Document()
    d1.configure_doc(doc)
    d2.build_body(doc, data, final=True)
    doc.save(OUT_PATH)
    return OUT_PATH


def assert_no_appendix(path: Path) -> None:
    doc = Document(str(path))
    texts = {p.text.strip() for p in doc.paragraphs}
    leaked = APPENDIX_HEADINGS & texts
    assert not leaked, f"appendix leaked into final: {leaked}"


if __name__ == "__main__":
    out = build_final()
    assert_no_appendix(out)
    print(out)
