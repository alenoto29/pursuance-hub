"""Assemble report_draft.docx from report_text.md and charts."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "tools"))
from docx_writer import build_report  # noqa: E402


def parse_report_text(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    title = lines[0].removeprefix("# ").strip()
    subtitle = ""
    if len(lines) > 2 and lines[2].startswith("*") and lines[2].endswith("*"):
        subtitle = lines[2].strip("*")

    sections = []
    current = None
    for line in lines[3:]:
        if line.startswith("## "):
            if current:
                sections.append(current)
            current = {"heading": line.removeprefix("## ").strip(), "level": 1, "paragraphs": [], "bullets": [], "charts": []}
        elif current and line.startswith("- "):
            current["bullets"].append(line[2:].strip())
        elif current and line.strip():
            current["paragraphs"].append(line.strip())
    if current:
        sections.append(current)

    chart_map = {
        "241 € in più: quando la bolletta del BnB supera quella di casa": [HERE / "charts/chart_01_delta_annuo.png"],
        "Il raffrescamento può pesare fino a 338 €: più ospiti, più caldo, più conto": [HERE / "charts/chart_03_bnb_decomposition.png"],
        "Da -292 € a +820 €: non è il mare, è come si usa la casa": [HERE / "charts/chart_02_sensitivity_delta.png"],
    }
    for section in sections:
        if section["heading"] in chart_map:
            section["charts"] = [str(p) for p in chart_map[section["heading"]]]

    return {
        "title": title,
        "subtitle": subtitle,
        "meta": {"data": "2026-06-05", "fonte": "Papernest"},
        "sections": sections,
    }


def reconcile() -> dict:
    numbers = json.loads((HERE / "numbers.json").read_text(encoding="utf-8"))
    report_keys = numbers["report_keys"]
    writer_log = json.loads((HERE / "writer_log.json").read_text(encoding="utf-8"))
    grapher_log = json.loads((HERE / "grapher_log.json").read_text(encoding="utf-8"))
    missing_writer = [k for k in writer_log if k not in report_keys]
    missing_grapher = [k for k in grapher_log if k not in report_keys]
    if missing_writer or missing_grapher:
        raise SystemExit(f"STOP — orphan keys writer={missing_writer} grapher={missing_grapher}")
    text = (HERE / "report_text.md").read_text(encoding="utf-8")
    if re.search(r"\{[a-zA-Z0-9_]+\}", text):
        raise SystemExit("STOP — unresolved placeholder in report_text.md")
    return {
        "status": "PASS",
        "writer_keys": sorted(writer_log),
        "grapher_keys": sorted(grapher_log),
        "report_keys_total": len(report_keys),
        "notes": "All writer/grapher keys exist in numbers.json['report_keys']; report_text has no placeholders.",
    }


def main() -> None:
    reconciliation = reconcile()
    model = parse_report_text(HERE / "report_text.md")
    build_report(model, HERE / "report_draft.docx")
    (HERE / "reconciliation_log.json").write_text(
        json.dumps(reconciliation, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print("OK — report_draft.docx + reconciliation_log.json")


if __name__ == "__main__":
    main()
