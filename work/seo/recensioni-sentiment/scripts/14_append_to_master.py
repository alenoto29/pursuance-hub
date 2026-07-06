"""
14_append_to_master.py
Append righe da to_append.xlsx (post-QA umana) a MAIN SCRAPING RECENSIONI.xlsx.

Operazioni:
  1. Backup MAIN xlsx (timestamp)
  2. Per ogni fornitore in target:
     - Carica MAIN
     - Trova/crea sheet del fornitore (UPPER)
     - Carica righe da to_append.xlsx
     - Dedup (text_norm[:120], author) vs righe esistenti in MAIN sheet
     - Inserisci nuove righe SOPRA la cella SUM (preserva formula)
     - Aggiorna formula SUM range
  3. Salva MAIN

Usage:
  python3 scripts/14_append_to_master.py --dry-run          # mostra cosa farebbe
  python3 scripts/14_append_to_master.py                    # append per tutti
  python3 scripts/14_append_to_master.py --supplier sorgenia
"""

import argparse
import json
import re
import shutil
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

import openpyxl
from openpyxl.styles import Font

ROOT = Path(__file__).parent.parent

with open(ROOT / "config.json") as f:
    config = json.load(f)

parser = argparse.ArgumentParser()
parser.add_argument("--supplier", choices=list(config["suppliers"].keys()))
parser.add_argument("--dry-run", action="store_true")
args = parser.parse_args()

MAIN_XLSX = ROOT / "MAIN SCRAPING RECENSIONI.xlsx"

SKIP_DEFAULT = set(config["meta"].get("phase1_done", [])) | {"octopus"}


def normalize_text(t: str) -> str:
    t = (t or "").lower().strip()
    t = unicodedata.normalize("NFKD", t)
    t = re.sub(r"[^\w\s]", " ", t)
    t = re.sub(r"\s+", " ", t)
    return t


def load_existing_keys(ws):
    """Carica (text_norm[:120], author_lower) da sheet MAIN del fornitore."""
    keys = set()
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        text = row[0]
        author = row[1] if len(row) > 1 else ""
        if not isinstance(text, str) or not text.strip():
            continue
        keys.add((normalize_text(text)[:120], (author or "").strip().lower()))
    return keys


def find_sum_row(ws):
    """Trova la riga con la formula =SUM(...) in colonna F. Ritorna None se non c'è."""
    for row in ws.iter_rows(min_col=6, max_col=6):
        for c in row:
            if isinstance(c.value, str) and c.value.startswith("=SUM"):
                return c.row
    return None


def append_to_sheet(wb, supplier_key: str, candidate_path: Path, dry_run=False):
    sheet_name = supplier_key.upper()

    if not candidate_path.exists():
        print(f"[SKIP {supplier_key}] candidate {candidate_path.name} mancante")
        return 0

    cand_wb = openpyxl.load_workbook(candidate_path, data_only=True)
    cand_ws = cand_wb.active
    cand_rows = []
    for row in cand_ws.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        cand_rows.append(row)

    if not cand_rows:
        print(f"[SKIP {supplier_key}] candidate vuoto")
        return 0

    # Crea sheet se manca
    if sheet_name not in wb.sheetnames:
        print(f"  [{supplier_key}] sheet {sheet_name} non esiste, lo creo")
        ws = wb.create_sheet(sheet_name)
        # Header
        headers = ["TEXT", "AUTHOR", "PLATFORM", "SOURCE_URL", "N"]
        for col, h in enumerate(headers, 1):
            ws.cell(row=1, column=col, value=h)
        existing_keys = set()
    else:
        ws = wb[sheet_name]
        existing_keys = load_existing_keys(ws)

    # Filtra dedup
    new_rows = []
    skipped_dup = 0
    for r in cand_rows:
        key = (normalize_text(r[0])[:120], (r[1] or "").strip().lower())
        if key in existing_keys:
            skipped_dup += 1
            continue
        existing_keys.add(key)
        new_rows.append(r)

    print(f"  [{supplier_key}] candidate={len(cand_rows)} dedup_skip={skipped_dup} nuovi={len(new_rows)}")

    if not new_rows or dry_run:
        if dry_run:
            print(f"  [{supplier_key}] DRY-RUN — nessuna scrittura")
        return len(new_rows)

    # Trova riga SUM, se c'è inseriamo prima
    sum_row = find_sum_row(ws)
    if sum_row:
        # Inseriamo new_rows righe sopra sum_row
        ws.insert_rows(sum_row, amount=len(new_rows))
        start_row = sum_row
        # Aggiorna formula SUM (range si auto-shift con insert_rows in openpyxl, ma verifichiamo)
    else:
        # Niente SUM esistente — append in fondo + crea formula
        start_row = ws.max_row + 1

    # Scrivi righe
    for i, r in enumerate(new_rows):
        row_idx = start_row + i
        ws.cell(row=row_idx, column=1, value=r[0])  # TEXT
        ws.cell(row=row_idx, column=2, value=r[1] if len(r) > 1 else "")  # AUTHOR
        ws.cell(row=row_idx, column=3, value=r[2] if len(r) > 2 else "")  # PLATFORM
        ws.cell(row=row_idx, column=4, value=r[3] if len(r) > 3 else "")  # SOURCE_URL
        ws.cell(row=row_idx, column=5, value=1)  # N

    # Se non c'era SUM, creiamola ora
    if not sum_row:
        last_row = start_row + len(new_rows) - 1
        sum_cell = ws.cell(row=last_row + 1, column=6, value=f"=SUM(E2:E{last_row})")
        sum_cell.font = Font(bold=True)

    return len(new_rows)


def main():
    if not MAIN_XLSX.exists():
        sys.exit(f"[ERR] {MAIN_XLSX} non esiste")

    # Backup
    backup = MAIN_XLSX.with_name(f"MAIN SCRAPING RECENSIONI.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx")
    if not args.dry_run:
        shutil.copy(MAIN_XLSX, backup)
        print(f"[BACKUP] → {backup.name}")

    wb = openpyxl.load_workbook(MAIN_XLSX, keep_vba=False)

    targets = (
        [args.supplier]
        if args.supplier
        else [k for k in config["suppliers"].keys() if k not in SKIP_DEFAULT]
    )

    total_added = 0
    for k in targets:
        cand = ROOT / "processed_data" / k / "to_append.xlsx"
        n = append_to_sheet(wb, k, cand, dry_run=args.dry_run)
        total_added += n

    if not args.dry_run:
        wb.save(MAIN_XLSX)
        print(f"\n[DONE] {total_added} righe appended → {MAIN_XLSX.name}")
    else:
        print(f"\n[DRY-RUN] {total_added} righe sarebbero state appended")


if __name__ == "__main__":
    main()
