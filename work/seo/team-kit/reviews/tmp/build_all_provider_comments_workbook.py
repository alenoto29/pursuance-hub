from __future__ import annotations

import csv
import re
from collections import Counter
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import get_column_letter


ROOT = Path(__file__).resolve().parents[1]
RUNS_DIR = ROOT / "runs"
OUTPUT_PATH = ROOT / "reports" / f"commenti_tutti_fornitori_per_cluster_{date.today().isoformat()}.xlsx"

CLUSTER_ORDER = {
    "Tariffe e risparmio": 1,
    "Assistenza e cambio tariffa": 2,
    "App, bolletta e digitale": 3,
    "Attivazione e cambio fornitore": 4,
    "Reputazione e trasparenza": 5,
}

HEADERS = [
    "cluster",
    "fornitore",
    "comment_id",
    "commento",
    "cluster_secondario",
    "cluster_confidence",
    "social",
    "autore",
    "url",
    "data_o_note",
    "excluded",
    "exclude_reason",
    "review_cluster",
    "cluster_motivo",
    "raw_row",
    "source_file",
]


def latest_clustering_csv(provider_dir: Path) -> Path | None:
    files = sorted(
        provider_dir.glob("clustering/*clustering_export*.csv"),
        key=lambda path: [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", path.name)],
    )
    return files[-1] if files else None


def pick(row: dict[str, str], *names: str) -> str:
    for name in names:
        value = row.get(name)
        if value is not None and str(value).strip() != "":
            return str(value).strip()
    return ""


def normalize_bool(value: str) -> str:
    normalized = str(value).strip().lower()
    if normalized in {"true", "1", "si", "sì", "yes", "y"}:
        return "TRUE"
    if normalized in {"false", "0", "no", "n"}:
        return "FALSE"
    return str(value).strip()


def load_rows() -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for provider_dir in sorted(RUNS_DIR.iterdir()):
        if not provider_dir.is_dir() or provider_dir.name.startswith("_"):
            continue

        source = latest_clustering_csv(provider_dir)
        if source is None:
            continue

        with source.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            for source_row in reader:
                provider = pick(source_row, "fornitore") or provider_dir.name.upper()
                cluster = pick(source_row, "cluster_consigliato", "cluster")
                if not cluster:
                    cluster = "Escluso / non classificato"
                comment = pick(source_row, "commento", "quote", "TEXT", "testo")
                if not comment:
                    continue

                rows.append(
                    {
                        "cluster": cluster,
                        "fornitore": provider,
                        "comment_id": pick(source_row, "comment_id", "local_id", "legacy_id"),
                        "commento": comment,
                        "cluster_secondario": pick(source_row, "cluster_secondario"),
                        "cluster_confidence": pick(source_row, "cluster_confidence"),
                        "social": pick(source_row, "platform", "social", "fonte", "source"),
                        "autore": pick(source_row, "author", "autore"),
                        "url": pick(source_row, "source_url", "link_commento", "url"),
                        "data_o_note": pick(
                            source_row,
                            "source_date_note",
                            "data_commento",
                            "date_raw",
                            "data_approssimata",
                            "data",
                            "DATE",
                        ),
                        "excluded": normalize_bool(pick(source_row, "excluded")),
                        "exclude_reason": pick(source_row, "exclude_reason", "exclusion_reason"),
                        "review_cluster": normalize_bool(pick(source_row, "review_cluster")),
                        "cluster_motivo": pick(source_row, "cluster_motivo"),
                        "raw_row": pick(source_row, "raw_row", "riga_csv", "excel_row", "source_n"),
                        "source_file": source.relative_to(ROOT).as_posix(),
                    }
                )

    rows.sort(
        key=lambda item: (
            CLUSTER_ORDER.get(item["cluster"], 99),
            item["cluster"].lower(),
            item["fornitore"].lower(),
            item["comment_id"].lower(),
        )
    )
    return rows


def build_workbook(rows: list[dict[str, str]]) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Commenti"

    ws.append(HEADERS)
    for item in rows:
        ws.append([item.get(header, "") for header in HEADERS])

    max_row = ws.max_row
    max_col = ws.max_column
    table_ref = f"A1:{get_column_letter(max_col)}{max_row}"
    table = Table(displayName="TabellaCommenti", ref=table_ref)
    table.tableStyleInfo = TableStyleInfo(
        name="TableStyleMedium2",
        showFirstColumn=False,
        showLastColumn=False,
        showRowStripes=True,
        showColumnStripes=False,
    )
    ws.add_table(table)
    ws.auto_filter.ref = table_ref
    ws.freeze_panes = "A2"
    ws.sheet_view.showGridLines = False

    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(color="FFFFFF", bold=True)
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    widths = {
        "A": 30,
        "B": 22,
        "C": 18,
        "D": 90,
        "E": 30,
        "F": 18,
        "G": 14,
        "H": 22,
        "I": 55,
        "J": 18,
        "K": 12,
        "L": 38,
        "M": 14,
        "N": 55,
        "O": 10,
        "P": 42,
    }
    for col_letter, width in widths.items():
        ws.column_dimensions[col_letter].width = width

    for row in ws.iter_rows(min_row=2, max_row=max_row):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
        row[3].alignment = Alignment(vertical="top", wrap_text=True)
        row[8].hyperlink = row[8].value if row[8].value else None
        row[8].style = "Hyperlink" if row[8].value else "Normal"

    for row_idx in range(2, max_row + 1):
        ws.row_dimensions[row_idx].height = 72

    ws.auto_filter.add_filter_column(
        0,
        [
            "Tariffe e risparmio",
            "Assistenza e cambio tariffa",
            "App, bolletta e digitale",
            "Attivazione e cambio fornitore",
            "Reputazione e trasparenza",
            "Escluso / non classificato",
        ],
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUTPUT_PATH)


if __name__ == "__main__":
    all_rows = load_rows()
    build_workbook(all_rows)
    print(f"created={OUTPUT_PATH}")
    print(f"rows={len(all_rows)}")
    print("clusters=" + ", ".join(f"{k}:{v}" for k, v in sorted(Counter(row["cluster"] for row in all_rows).items())))
