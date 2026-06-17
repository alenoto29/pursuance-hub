"""
13_build_candidate_xlsx.py
Costruisce to_append.xlsx per ogni fornitore Fase 2: 1 file per supplier
con sheet nel formato MAIN (TEXT | AUTHOR | PLATFORM | SOURCE_URL | N).

Input:
  processed_data/{supplier}/cleaned.json

Output:
  processed_data/{supplier}/to_append.xlsx (1 sheet con nome upper)

Skip: octopus (già in MAIN sheet OCTOPUS), enel/plenitude/iren (Fase 1 chiusa).

Usage:
  python3 scripts/13_build_candidate_xlsx.py
  python3 scripts/13_build_candidate_xlsx.py --supplier sorgenia
  python3 scripts/13_build_candidate_xlsx.py --include-octopus  # se vuoi anche octopus
"""

import argparse
import json
from pathlib import Path

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

ROOT = Path(__file__).parent.parent

with open(ROOT / "config.json") as f:
    config = json.load(f)

parser = argparse.ArgumentParser()
parser.add_argument("--supplier", choices=list(config["suppliers"].keys()))
parser.add_argument("--include-octopus", action="store_true")
parser.add_argument("--include-phase1", action="store_true")
args = parser.parse_args()

SKIP_DEFAULT = set(config["meta"].get("phase1_done", [])) | {"octopus"}
if args.include_octopus:
    SKIP_DEFAULT.discard("octopus")
if args.include_phase1:
    SKIP_DEFAULT -= set(config["meta"].get("phase1_done", []))

# Header style
HEADER_FILL = PatternFill(start_color="5A52FF", end_color="5A52FF", fill_type="solid")
HEADER_FONT = Font(name="Avenir", size=11, bold=True, color="FFFFFF")
CENTER = Alignment(horizontal="center", vertical="center")


def build_xlsx(supplier_key: str):
    cleaned_path = ROOT / "processed_data" / supplier_key / "cleaned.json"
    if not cleaned_path.exists():
        print(f"[SKIP {supplier_key}] cleaned.json mancante")
        return

    items = json.loads(cleaned_path.read_text(encoding="utf-8"))
    if not items:
        print(f"[SKIP {supplier_key}] cleaned.json vuoto")
        return

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = supplier_key.upper()

    # Header
    headers = ["TEXT", "AUTHOR", "PLATFORM", "SOURCE_URL", "N"]
    for col, h in enumerate(headers, 1):
        c = ws.cell(row=1, column=col, value=h)
        c.fill = HEADER_FILL
        c.font = HEADER_FONT
        c.alignment = CENTER

    # Rows
    for i, it in enumerate(items, start=2):
        ws.cell(row=i, column=1, value=it.get("text", ""))
        ws.cell(row=i, column=2, value=it.get("author", ""))
        ws.cell(row=i, column=3, value=it.get("platform", ""))
        ws.cell(row=i, column=4, value=it.get("url", ""))
        ws.cell(row=i, column=5, value=1)

    # SUM formula in column F
    last_row = len(items) + 1
    sum_cell = ws.cell(row=last_row + 1, column=6, value=f"=SUM(E2:E{last_row})")
    sum_cell.font = Font(bold=True)

    # Column widths
    ws.column_dimensions["A"].width = 80
    ws.column_dimensions["B"].width = 20
    ws.column_dimensions["C"].width = 12
    ws.column_dimensions["D"].width = 50
    ws.column_dimensions["E"].width = 6

    # Wrap text on TEXT column
    for row in ws.iter_rows(min_row=2, max_row=last_row, min_col=1, max_col=1):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")

    out = cleaned_path.parent / "to_append.xlsx"
    wb.save(out)
    print(f"[OK] {supplier_key}: {len(items)} righe → {out}")


def main():
    targets = (
        [args.supplier]
        if args.supplier
        else [k for k in config["suppliers"].keys() if k not in SKIP_DEFAULT]
    )

    for k in targets:
        if k in SKIP_DEFAULT and args.supplier != k:
            continue
        build_xlsx(k)


if __name__ == "__main__":
    main()
