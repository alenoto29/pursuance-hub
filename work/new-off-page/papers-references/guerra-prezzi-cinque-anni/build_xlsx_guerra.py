#!/usr/bin/env python3
"""
Genera FoglioDiCalcolo_GuerraPrezzi2026_Papernest.xlsx.

Fonte numerica unica: numbers_guerra.json, prodotto da compute_guerra.py.
Nessun ricalcolo LLM: il builder legge il JSON e impagina il workbook.
"""
from datetime import date
import json
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


HERE = Path(__file__).resolve().parent
INPUT = HERE / "numbers_guerra.json"
OUT = HERE / "FoglioDiCalcolo_GuerraPrezzi2026_Papernest.xlsx"


with INPUT.open(encoding="utf-8") as fh:
    data = json.load(fh)

constants = data["constants"]
sources = data["sources"]
annual_series = data["annual_series"]
tax_summary = data["guerra_tax_summary"]
events = data["events"]
flags = data["flags"]

years = [str(y) for y in sorted(int(y) for y in annual_series.keys())]
crisis_years = [str(y) for y in sorted(int(y) for y in tax_summary["by_year"].keys())]
baseline_year = str(constants["baseline_year"])
baseline_bill = float(constants["bill_baseline_2019_eur"])


# Style helpers
def _side(color="BBBBBB", style="thin"):
    return Side(style=style, color=color)


def tborder(color="BBBBBB"):
    s = _side(color)
    return Border(left=s, right=s, top=s, bottom=s)


def hborder():
    medium = _side("555555", "medium")
    thin = _side("BBBBBB")
    return Border(left=medium, right=medium, top=medium, bottom=medium)


def fill(color):
    return PatternFill("solid", fgColor=color)


def font(bold=False, color="000000", size=9, italic=False):
    return Font(name="Calibri", bold=bold, color=color, size=size, italic=italic)


def align(h="left", v="center", wrap=False):
    return Alignment(horizontal=h, vertical=v, wrap_text=wrap)


def col_n(letter):
    return openpyxl.utils.column_index_from_string(letter)


def excel_col(idx):
    return get_column_letter(idx)


def money_fmt(decimals=0, suffix=" €"):
    if decimals:
        return f'#,##0.{"0" * decimals}{suffix};-#,##0.{"0" * decimals}{suffix};0{suffix}'
    return f"#,##0{suffix};-#,##0{suffix};0{suffix}"


# Palette Papernest-like
BLU_DARK = "1B3A6B"
BLU_MED = "2B5BA8"
BLU_LIGHT = "D4E4F7"
BLU_XLIT = "EBF3FF"
RED_DARK = "B71C1C"
RED_MED = "D32F2F"
RED_LIGHT = "FFCDD2"
RED_XLIT = "FFF5F5"
ORG_LIGHT = "FFF3E0"
ORG_MED = "F57C00"
GRN_LIGHT = "E8F5E9"
GRN_MED = "66BB6A"
GRN_DARK = "1B5E20"
YLW = "FFFDE7"
GRY = "F5F5F5"
WHT = "FFFFFF"


def bill_heat(year, tax, max_tax):
    if str(year) == baseline_year:
        return WHT
    if tax < 0:
        return GRN_LIGHT
    ratio = tax / max_tax if max_tax else 0
    if ratio >= 0.75:
        return RED_DARK
    if ratio >= 0.45:
        return RED_MED
    if ratio >= 0.25:
        return RED_LIGHT
    if ratio >= 0.10:
        return "FFE5E5"
    return RED_XLIT


def cumulative_heat(value, max_value):
    ratio = value / max_value if max_value else 0
    if ratio >= 0.95:
        return RED_DARK
    if ratio >= 0.75:
        return "E65100"
    if ratio >= 0.50:
        return "FFB74D"
    if ratio >= 0.20:
        return "C8E6C9"
    return GRN_LIGHT


wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Italy"
ws.sheet_view.showGridLines = False


def sc(row, col, value, f=None, fi=None, a=None, b=None, fmt=None):
    c = ws[f"{col}{row}"] if isinstance(col, str) else ws.cell(row=row, column=col)
    c.value = value
    if f:
        c.font = f
    if fi:
        c.fill = fi
    if a:
        c.alignment = a
    if b:
        c.border = b
    if fmt:
        c.number_format = fmt
    return c


def merge(r1, c1, r2, c2, value, f=None, fi=None, a=None, b=None):
    ws.merge_cells(start_row=r1, start_column=c1, end_row=r2, end_column=c2)
    c = ws.cell(r1, c1)
    c.value = value
    if f:
        c.font = f
    if fi:
        c.fill = fi
    if a:
        c.alignment = a
    if b:
        c.border = b
    return c


# Column widths
col_w = {
    "A": 2,
    "B": 31,
    "C": 14,
    "D": 10,
    "E": 3,
    "F": 13,
    "G": 48,
    "H": 2,
    "I": 2,
    "J": 9,
    "K": 13,
    "L": 13,
    "M": 13,
    "N": 13,
    "O": 10,
    "P": 10,
    "Q": 14,
    "R": 15,
    "S": 16,
    "T": 2,
    "U": 2,
    "V": 2,
    "W": 2,
    "X": 2,
    "Y": 2,
    "Z": 2,
    "AA": 10,
    "AB": 19,
    "AC": 16,
    "AD": 15,
    "AE": 15,
    "AF": 19,
    "AG": 2,
    "AH": 5,
    "AI": 25,
    "AJ": 12,
    "AK": 18,
    "AL": 13,
    "AM": 13,
    "AN": 54,
}
for c, w in col_w.items():
    ws.column_dimensions[c].width = w


# Attribution and section banners
ws.row_dimensions[3].height = 16
sc(
    3,
    "B",
    "In caso di riproduzione dei seguenti dati, si prega di menzionare la fonte: https://www.papernest.it",
    f=font(italic=True, size=8, color="666666"),
    a=align("left"),
)

ws.row_dimensions[7].height = 24
merge(
    7,
    col_n("B"),
    7,
    col_n("G"),
    "Parametri del modello",
    f=font(bold=True, color="FFFFFF", size=11),
    fi=fill(BLU_DARK),
    a=align("center"),
)
merge(
    7,
    col_n("J"),
    7,
    col_n("S"),
    "Serie storica 2018-2024",
    f=font(bold=True, color="FFFFFF", size=11),
    fi=fill(BLU_DARK),
    a=align("center"),
)
merge(
    7,
    col_n("AA"),
    7,
    col_n("AF"),
    "Guerra-tax per anno",
    f=font(bold=True, color="FFFFFF", size=11),
    fi=fill(BLU_DARK),
    a=align("center"),
)
merge(
    7,
    col_n("AH"),
    7,
    col_n("AN"),
    "I 7 eventi geopolitici",
    f=font(bold=True, color="FFFFFF", size=11),
    fi=fill(BLU_DARK),
    a=align("center"),
)


# Block 1: parameters
r = 11
for col, val in [
    ("B", "Costante"),
    ("C", "Valore"),
    ("D", "Unità"),
    ("F", "Campo JSON"),
    ("G", "Fonte / nota"),
]:
    sc(
        r,
        col,
        val,
        f=font(bold=True, color="FFFFFF", size=9),
        fi=fill(BLU_MED),
        a=align("center", "center", True),
        b=tborder(),
    )

param_rows = [
    (
        "PUN baseline 2019",
        constants["baseline_pun_eur_mwh"],
        "€/MWh",
        "constants.baseline_pun_eur_mwh",
        sources["PUN_annual"],
        "0.0",
    ),
    (
        "PSV baseline 2019",
        constants["baseline_psv_eur_mwh"],
        "€/MWh",
        "constants.baseline_psv_eur_mwh",
        sources["PSV_annual"],
        "0.0",
    ),
    (
        "Componenti fisse retail",
        constants["fixed_components_eur_mwh"],
        "€/MWh",
        "constants.fixed_components_eur_mwh",
        sources["tariff_structure"],
        "0.0",
    ),
    (
        "Cliente tipo domestico",
        constants["household_kwh_year"],
        "kWh/anno",
        "constants.household_kwh_year",
        sources["household_kwh"],
        "#,##0",
    ),
    (
        "Famiglie Italia",
        constants["households_it_millions"],
        "mln",
        "constants.households_it_millions",
        sources["households_it"],
        "0.0",
    ),
    (
        "Bolletta baseline 2019",
        constants["bill_baseline_2019_eur"],
        "€/anno",
        "constants.bill_baseline_2019_eur",
        f"{sources['tariff_structure']} + {sources['household_kwh']}",
        money_fmt(0, " €"),
    ),
]

constant_row_by_key = {}
for i, (label, value, unit, json_key, source, fmt) in enumerate(param_rows, start=12):
    bg = BLU_XLIT if i % 2 == 0 else GRY
    constant_row_by_key[json_key] = i
    sc(i, "B", label, f=font(bold="baseline" in label.lower(), size=9), fi=fill(bg), b=tborder())
    sc(i, "C", value, f=font(bold=True, size=10), fi=fill(YLW), a=align("right"), b=hborder(), fmt=fmt)
    sc(i, "D", unit, f=font(italic=True, size=8, color="666666"), fi=fill(bg), a=align("center"), b=tborder())
    sc(i, "F", json_key, f=font(italic=True, size=8, color="666666"), fi=fill(bg), a=align("left"), b=tborder())
    sc(i, "G", source, f=font(italic=True, size=8, color="444444"), fi=fill(bg), a=align("left", "center", True), b=tborder())


# Block 2: historical series
hist_header = [
    "Anno",
    "PUN\n(€/MWh)",
    "PSV\n(€/MWh)",
    "PUN vs\n2019 (x)",
    "PSV vs\n2019 (x)",
    "PUN\nYoY%",
    "PSV\nYoY%",
    "Retail\n(€/MWh)",
    "Bolletta\n(€/anno)",
    "Guerra-tax\n(€/anno)",
]
for idx, hdr in enumerate(hist_header, start=col_n("J")):
    sc(
        11,
        idx,
        hdr,
        f=font(bold=True, color="FFFFFF", size=9),
        fi=fill(BLU_MED),
        a=align("center", "center", True),
        b=tborder(),
    )
ws.row_dimensions[11].height = 34

max_tax = max(float(annual_series[y]["guerra_tax_eur"]) for y in years)
for offset, y in enumerate(years, start=12):
    d = annual_series[y]
    record = y == "2022"
    row_fill = fill(RED_LIGHT if record else (BLU_XLIT if offset % 2 == 0 else WHT))
    txt = "FFFFFF" if record else "222222"
    base_font = font(bold=record, color=txt if record else "222222", size=9)
    vals = [
        int(y),
        d["pun_eur_mwh"],
        d["psv_eur_mwh"],
        d["pun_vs_2019x"],
        d["psv_vs_2019x"],
        d["pun_yoy_pct"] / 100,
        d["psv_yoy_pct"] / 100,
        d["retail_eur_mwh"],
        d["bill_eur_year"],
        d["guerra_tax_eur"],
    ]
    fmts = ["0", "0.0", "0.0", "0.00x", "0.00x", "0.0%", "0.0%", "0.0", money_fmt(), money_fmt()]
    for idx, (val, fmt) in enumerate(zip(vals, fmts), start=col_n("J")):
        col = excel_col(idx)
        current_fill = row_fill
        current_font = base_font
        if col == "R":
            heat = bill_heat(y, float(d["guerra_tax_eur"]), max_tax)
            current_fill = fill(heat)
            current_font = font(bold=True if record else False, color="FFFFFF" if heat == RED_DARK else "222222", size=9)
        elif col == "S" and record:
            current_fill = fill(RED_DARK)
            current_font = font(bold=True, color="FFFFFF", size=9)
        elif record:
            current_fill = fill(RED_MED)
            current_font = font(bold=True, color="FFFFFF", size=9)
        sc(offset, col, val, f=current_font, fi=current_fill, a=align("right" if col != "J" else "center"), b=tborder(), fmt=fmt)


# Block 3: guerra-tax summary
tax_header = [
    "Anno",
    "Guerra-tax\n€/famiglia",
    "Bolletta\nassoluta",
    "+% vs\n2019",
    "Nazionale\nmld €",
    "Cumulato\nprogressivo\n€/famiglia",
]
for idx, hdr in enumerate(tax_header, start=col_n("AA")):
    sc(
        11,
        idx,
        hdr,
        f=font(bold=True, color="FFFFFF", size=9),
        fi=fill(BLU_MED),
        a=align("center", "center", True),
        b=tborder(),
    )

cumulative = 0.0
total_cumulative = float(tax_summary["cumulative_2021_2024_famiglia_eur"])
tax_table_rows = []
for y in crisis_years:
    tax = float(tax_summary["by_year"][y]["famiglia_eur"])
    cumulative += tax
    bill = float(annual_series[y]["bill_eur_year"])
    tax_table_rows.append(
        {
            "year": int(y),
            "tax": tax,
            "bill": bill,
            "pct_vs_2019": (bill - baseline_bill) / baseline_bill,
            "national": float(tax_summary["by_year"][y]["nazionale_mld_eur"]),
            "cumulative": cumulative,
        }
    )

for offset, row in enumerate(tax_table_rows, start=12):
    record = row["year"] == 2022
    bg = BLU_XLIT if offset % 2 == 0 else WHT
    vals = [
        row["year"],
        row["tax"],
        row["bill"],
        row["pct_vs_2019"],
        row["national"],
        row["cumulative"],
    ]
    fmts = ["0", money_fmt(), money_fmt(), "0.0%", '0.00 "mld €"', money_fmt()]
    for idx, (val, fmt) in enumerate(zip(vals, fmts), start=col_n("AA")):
        col = excel_col(idx)
        current_fill = fill(bg)
        current_font = font(bold=record, size=9, color="222222")
        if col == "AF":
            heat = cumulative_heat(row["cumulative"], total_cumulative)
            current_fill = fill(heat)
            current_font = font(bold=True, size=9, color="FFFFFF" if heat == RED_DARK else "222222")
        elif record:
            current_fill = fill(RED_LIGHT)
        sc(offset, col, val, f=current_font, fi=current_fill, a=align("right" if col != "AA" else "center"), b=tborder(), fmt=fmt)

total_row = 12 + len(tax_table_rows)
total_vals = [
    "TOTALE 2021-2024",
    float(tax_summary["cumulative_2021_2024_famiglia_eur"]),
    None,
    None,
    float(tax_summary["cumulative_2021_2024_nazionale_mld_eur"]),
    float(tax_summary["cumulative_2021_2024_famiglia_eur"]),
]
total_fmts = [None, money_fmt(), None, None, '0.00 "mld €"', money_fmt()]
for idx, (val, fmt) in enumerate(zip(total_vals, total_fmts), start=col_n("AA")):
    col = excel_col(idx)
    sc(
        total_row,
        col,
        "" if val is None else val,
        f=font(bold=True, size=10, color="FFFFFF"),
        fi=fill(BLU_DARK if col != "AF" else RED_DARK),
        a=align("right" if col != "AA" else "center", "center", True),
        b=hborder(),
        fmt=fmt,
    )


# Block 4: events
event_header = ["#", "Nome evento", "Data", "Tipo", "PUN periodo", "PSV periodo", "Note impatto"]
for idx, hdr in enumerate(event_header, start=col_n("AH")):
    sc(
        11,
        idx,
        hdr,
        f=font(bold=True, color="FFFFFF", size=9),
        fi=fill(BLU_MED),
        a=align("center", "center", True),
        b=tborder(),
    )
ws.row_dimensions[11].height = 34

for offset, ev in enumerate(events, start=12):
    bg = BLU_XLIT if offset % 2 == 0 else WHT
    try:
        dt = date.fromisoformat(ev["date"])
    except ValueError:
        dt = ev["date"]
    note = f"{ev['description']}\nCAR PUN/PSV: [DA CALCOLARE]"
    vals = [ev["id"], ev["name"], dt, ev["type"], ev["pun_period"], ev["psv_period"], note]
    fmts = ["0", None, "yyyy-mm-dd", None, None, None, None]
    for idx, (val, fmt) in enumerate(zip(vals, fmts), start=col_n("AH")):
        col = excel_col(idx)
        sc(
            offset,
            col,
            val,
            f=font(bold=col in {"AH", "AI"}, size=9, color="222222"),
            fi=fill(bg),
            a=align("center" if col in {"AH", "AJ", "AL", "AM"} else "left", "center", col == "AN"),
            b=tborder(),
            fmt=fmt,
        )
    ws.row_dimensions[offset].height = 34


# Formula and source box
formula_start = max(21, total_row + 4, 12 + len(events) + 3)
ws.row_dimensions[formula_start].height = 22
merge(
    formula_start,
    col_n("B"),
    formula_start,
    col_n("AN"),
    "Formula box - metodo, fonti e aggiornamento",
    f=font(bold=True, color="FFFFFF", size=11),
    fi=fill(BLU_DARK),
    a=align("center"),
)

formula_lines = [
    (
        "Formula bolletta",
        "Bolletta annua (€) = (PUN annuo €/MWh + componenti fisse €/MWh) / 1000 x kWh annui cliente tipo.",
        YLW,
    ),
    (
        "Formula guerra-tax",
        "Guerra-tax famiglia (€) = bolletta anno - bolletta baseline 2019 = (PUN anno - PUN 2019) / 1000 x kWh annui.",
        YLW,
    ),
    (
        "Scala nazionale",
        "Nazionale (mld €) = guerra-tax famiglia x famiglie Italia (mln) / 1000. Cumulato = somma progressiva 2021-2024.",
        YLW,
    ),
    (
        "Fonte dati",
        "; ".join(f"{k}: {v}" for k, v in sources.items()),
        GRY,
    ),
    (
        "Data aggiornamento",
        f"retrieval_date JSON: {data['retrieval_date']} - modello: {data['model']}",
        GRY,
    ),
    (
        "Flag metodologici",
        f"Event study CAR: {flags['event_study_car']}",
        ORG_LIGHT,
    ),
]

for idx, (label, text, bg) in enumerate(formula_lines, start=formula_start + 1):
    ws.row_dimensions[idx].height = 32 if label != "Fonte dati" else 44
    sc(idx, "B", label, f=font(bold=True, size=9, color=BLU_DARK), fi=fill(bg), a=align("left"), b=tborder())
    merge(
        idx,
        col_n("C"),
        idx,
        col_n("AN"),
        text,
        f=font(italic=True, size=8, color="333333"),
        fi=fill(bg),
        a=align("left", "center", True),
        b=tborder(),
    )


# General finishing
for row in ws.iter_rows(min_row=1, max_row=formula_start + len(formula_lines), min_col=1, max_col=col_n("AN")):
    for cell_obj in row:
        if cell_obj.value is not None and cell_obj.border == Border():
            cell_obj.border = tborder("DDDDDD")

ws.freeze_panes = "J12"
ws.sheet_view.zoomScale = 90
ws.page_setup.orientation = "landscape"
ws.page_setup.fitToWidth = 1
ws.sheet_properties.pageSetUpPr.fitToPage = True

wb.save(OUT)
print(f"OK -> {OUT}")
print(f"     {len(years)} anni, {len(tax_table_rows)} righe guerra-tax, {len(events)} eventi")
