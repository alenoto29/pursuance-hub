"""Build a deep live XLSX model for bnb-mare-vs-casa-citta.

Structure mirrors the expected analyzer depth: 9 sheets, editable parameters,
formulas downstream, scenario matrix, sources, and Dashboard report_keys.
"""
from __future__ import annotations

import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from compute_run import compute


HERE = Path(__file__).resolve().parent
XLSX = HERE / "topic_analysis.xlsx"

NAVY = "1F4E79"
LBLUE = "D6E4F0"
YELLOW = "FFF2CC"
HEAD = Font(bold=True, color="FFFFFF")
TITLE = Font(bold=True, size=14, color=NAVY)
BOLD = Font(bold=True)
ITAL = Font(italic=True, color="555555")
HFILL = PatternFill("solid", fgColor=NAVY)
IFILL = PatternFill("solid", fgColor=YELLOW)
BFILL = PatternFill("solid", fgColor=LBLUE)
THIN = Side(style="thin", color="BBBBBB")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
CTR = Alignment(horizontal="center", vertical="center", wrap_text=True)
LEFT = Alignment(horizontal="left", vertical="top", wrap_text=True)
EUR = '#,##0.00 "€"'
NUM1 = "0.0"
NUM2 = "0.00"
PCT1 = '0.0"%"'


S_DASH = "Dashboard"
S_PAR = "Parametri"
S_PROF = "Profili"
S_A1 = "#1 Delta annuo"
S_A2 = "#2 Stagione"
S_A3 = "#3 Raffrescamento"
S_A4 = "#4 Costi fissi"
S_A5 = "#5 Occupazione"
S_SCEN = "Scenari"
S_SRC = "Fonti"


def ref(sheet: str, col: str, row: int) -> str:
    return f"'{sheet}'!${col}${row}"


def put(ws, row, col, value, fmt=None, fill=None, font=None, align=CTR):
    cell = ws.cell(row=row, column=col, value=value)
    cell.border = BORDER
    cell.alignment = align
    if fmt:
        cell.number_format = fmt
    if fill:
        cell.fill = fill
    if font:
        cell.font = font
    return cell


def head(ws, row, labels):
    for i, label in enumerate(labels, 1):
        put(ws, row, i, label, fill=HFILL, font=HEAD)


def title(ws, text, span=8):
    ws["A1"] = "In caso di riproduzione, citare fonte: papernest"
    ws["A1"].font = BOLD
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=span)
    ws["A3"] = text
    ws["A3"].font = TITLE
    ws.merge_cells(start_row=3, start_column=1, end_row=3, end_column=span)


def autosize(ws):
    for col in range(1, ws.max_column + 1):
        letter = get_column_letter(col)
        width = max(len(str(ws.cell(r, col).value or "")) for r in range(1, ws.max_row + 1))
        ws.column_dimensions[letter].width = min(max(width + 2, 10), 54)
    ws.freeze_panes = "A5"


def write_param_sheet(wb, n):
    ws = wb.create_sheet(S_PAR)
    title(ws, "Parametri editabili — BnB mare vs casa citta", 8)
    ws["A4"] = "Modifica solo le celle gialle. Tutti gli altri fogli sono formule su questi input."
    ws["A4"].font = ITAL
    head(ws, 6, ["Chiave", "Valore", "Unita", "Fonte/nota"])
    rows = [
        ("electricity_price_eur_kwh", n["constants"]["electricity_price_eur_kwh"], "EUR/kWh", "ARERA Q1 2026"),
        ("gas_price_eur_smc", n["constants"]["gas_price_eur_smc"], "EUR/Smc", "ARERA Jan 2026"),
        ("electricity_fixed_eur_year", n["constants"]["electricity_fixed_eur_year"], "EUR/year", "quota fissa/POD scenario"),
        ("italy_cdd_2024", n["constants"]["italy_cdd_2024"], "CDD", "Eurostat 2024 Italy anchor"),
        ("u_avg_w_m2k", n["constants"]["u_avg_w_m2k"], "W/m2K", "scenario envelope"),
        ("ach", n["constants"]["ach"], "vol/h", "scenario ventilation"),
        ("height_m", n["constants"]["height_m"], "m", "scenario geometry"),
        ("rho_c_air_wh_m3k", n["constants"]["rho_c_air_wh_m3k"], "Wh/m3K", "air heat capacity proxy"),
        ("seer_base", n["constants"]["seer_base"], "-", "cooling efficiency"),
        ("cooling_behavior_factor", n["constants"]["cooling_behavior_factor"], "-", "guest AC behavior multiplier"),
        ("turnover_avg_stay_nights", n["constants"]["turnover_avg_stay_nights"], "nights", "avg stay scenario"),
        ("night_gross_margin_eur", n["constants"]["night_gross_margin_eur"], "EUR/night", "analysis 5 margin proxy"),
    ]
    for r, row in enumerate(rows, 7):
        for c, val in enumerate(row, 1):
            put(ws, r, c, val, fill=IFILL if c == 2 else None)
    return {row[0]: ref(S_PAR, "B", idx) for idx, row in enumerate(rows, 7)}


def write_profiles(wb, n, P):
    ws = wb.create_sheet(S_PROF)
    title(ws, "Profili scenario — input BnB e casa citta", 14)
    head(ws, 6, ["id", "nome", "m2", "ospiti", "notti", "CDD", "standby kWh", "ops kWh/notte", "ACS kWh/ospite/notte", "cucina kWh/notte", "turnover kWh", "area factor", "summer non-cooling", "city kWh", "city Smc"])
    rows = []
    for b in n["bnb_profiles"]:
        rows.append([b["id"], b["name"], b["m2"], b["guests"], b["occupied_nights"], b["cdd"], b["standby_kwh_year"], b["guest_ops_kwh_night"], b["hot_water_kwh_guest_night"], b["cooking_kwh_night"], b["turnover_kwh"], b["envelope_area_factor"], b["summer_share_non_cooling"], "", ""])
    start_city = 7 + len(rows) + 2
    for r, row in enumerate(rows, 7):
        for c, val in enumerate(row, 1):
            put(ws, r, c, val, fill=IFILL if c in range(3, 14) else None)
    ws.cell(start_city - 1, 1, "Profili casa citta").font = BOLD
    for i, cprof in enumerate(n["city_profiles"], start_city):
        row = [cprof["id"], cprof["name"], "", "", "", "", "", "", "", "", "", "", "", cprof["electricity_kwh"], cprof["gas_smc"]]
        for c, val in enumerate(row, 1):
            put(ws, i, c, val, fill=IFILL if c in (14, 15) else None)
    return {
        "bnb_start": 7,
        "bnb_count": len(n["bnb_profiles"]),
        "city_start": start_city,
        "city_count": len(n["city_profiles"]),
    }


def write_a1(wb, n, P, pos):
    ws = wb.create_sheet(S_A1)
    title(ws, "Analisi 1 — delta bolletta totale annua", 12)
    head(ws, 6, ["scenario", "kWh tot", "bolletta BnB", "casa citta", "kWh citta", "Smc citta", "bolletta citta", "delta EUR", "delta %"])
    b_start = pos["bnb_start"]
    c_base = pos["city_start"] + 1
    for i in range(pos["bnb_count"]):
        r = 7 + i
        pr = b_start + i
        put(ws, r, 1, f"={ref(S_PROF,'B',pr)}")
        # cooling subformula direct from profile inputs
        cooling = f"(({P['u_avg_w_m2k']}*{ref(S_PROF,'C',pr)}*{ref(S_PROF,'L',pr)}+{P['rho_c_air_wh_m3k']}*{P['ach']}*{ref(S_PROF,'C',pr)}*{P['height_m']})*{ref(S_PROF,'F',pr)}*24/1000/{P['seer_base']}*{P['cooling_behavior_factor']})"
        turnovers = f"({ref(S_PROF,'E',pr)}/{P['turnover_avg_stay_nights']})"
        total_kwh = f"({ref(S_PROF,'G',pr)}+{ref(S_PROF,'H',pr)}*{ref(S_PROF,'E',pr)}+{ref(S_PROF,'I',pr)}*{ref(S_PROF,'D',pr)}*{ref(S_PROF,'E',pr)}+{ref(S_PROF,'J',pr)}*{ref(S_PROF,'E',pr)}+{ref(S_PROF,'K',pr)}*{turnovers}+{cooling})"
        put(ws, r, 2, f"=ROUND({total_kwh},1)", NUM1)
        put(ws, r, 3, f"=ROUND(B{r}*{P['electricity_price_eur_kwh']}+{P['electricity_fixed_eur_year']},2)", EUR)
        put(ws, r, 4, f"={ref(S_PROF,'B',c_base)}")
        put(ws, r, 5, f"={ref(S_PROF,'N',c_base)}", NUM1)
        put(ws, r, 6, f"={ref(S_PROF,'O',c_base)}", NUM1)
        put(ws, r, 7, f"=ROUND(E{r}*{P['electricity_price_eur_kwh']}+F{r}*{P['gas_price_eur_smc']},2)", EUR)
        put(ws, r, 8, f"=ROUND(C{r}-G{r},2)", EUR)
        put(ws, r, 9, f"=ROUND(H{r}/G{r}*100,1)", PCT1)


def write_a2(wb, P):
    ws = wb.create_sheet(S_A2)
    title(ws, "Analisi 2 — peso stagione estiva", 8)
    head(ws, 6, ["scenario", "non-cooling kWh", "cooling kWh", "summer share non-cooling", "summer kWh", "summer EUR", "share su bolletta"])
    for i in range(3):
        src = 7 + i
        r = 7 + i
        put(ws, r, 1, f"='{S_A1}'!A{src}")
        put(ws, r, 2, f"='{S_A1}'!B{src}-'{S_A3}'!H{r}", NUM1)
        put(ws, r, 3, f"='{S_A3}'!H{r}", NUM1)
        put(ws, r, 4, f"='{S_PROF}'!M{src}", NUM2)
        put(ws, r, 5, f"=ROUND(B{r}*D{r}+C{r},1)", NUM1)
        put(ws, r, 6, f"=ROUND(E{r}*{P['electricity_price_eur_kwh']},2)", EUR)
        put(ws, r, 7, f"=ROUND(F{r}/'{S_A1}'!C{src}*100,1)", PCT1)


def write_a3(wb, P):
    ws = wb.create_sheet(S_A3)
    title(ws, "Analisi 3 — raffrescamento da CDD e involucro", 12)
    head(ws, 6, ["scenario", "m2", "CDD", "K_cond", "K_inf", "K_tot", "kWh termici", "kWh elettrici", "EUR", "share bolletta"])
    for i in range(3):
        pr = 7 + i
        r = 7 + i
        put(ws, r, 1, f"={ref(S_PROF,'B',pr)}")
        put(ws, r, 2, f"={ref(S_PROF,'C',pr)}", NUM1)
        put(ws, r, 3, f"={ref(S_PROF,'F',pr)}", NUM1)
        put(ws, r, 4, f"=ROUND({P['u_avg_w_m2k']}*B{r}*{ref(S_PROF,'L',pr)},2)", NUM2)
        put(ws, r, 5, f"=ROUND({P['rho_c_air_wh_m3k']}*{P['ach']}*B{r}*{P['height_m']},2)", NUM2)
        put(ws, r, 6, f"=ROUND(D{r}+E{r},2)", NUM2)
        put(ws, r, 7, f"=ROUND(F{r}*C{r}*24/1000,1)", NUM1)
        put(ws, r, 8, f"=ROUND(G{r}/{P['seer_base']}*{P['cooling_behavior_factor']},1)", NUM1)
        put(ws, r, 9, f"=ROUND(H{r}*{P['electricity_price_eur_kwh']},2)", EUR)
        put(ws, r, 10, f"=ROUND(I{r}/'{S_A1}'!C{r}*100,1)", PCT1)


def write_a4(wb, P):
    ws = wb.create_sheet(S_A4)
    title(ws, "Analisi 4 — costi fissi e bolletta a casa vuota", 7)
    head(ws, 6, ["scenario", "quota fissa annua", "bolletta totale", "quota fissa %", "costo per mese vuoto", "note"])
    for i in range(3):
        r = 7 + i
        put(ws, r, 1, f"='{S_A1}'!A{r}")
        put(ws, r, 2, f"={P['electricity_fixed_eur_year']}", EUR)
        put(ws, r, 3, f"='{S_A1}'!C{r}", EUR)
        put(ws, r, 4, f"=ROUND(B{r}/C{r}*100,1)", PCT1)
        put(ws, r, 5, f"=ROUND(B{r}/12,2)", EUR)
        put(ws, r, 6, "quota elettrica fissa scenario")


def write_a5(wb, P):
    ws = wb.create_sheet(S_A5)
    title(ws, "Analisi 5 — occupazione e break-even", 9)
    head(ws, 6, ["scenario", "notti occupate", "bolletta totale", "EUR/notte", "margine lordo/notte", "notti break-even", "turnover", "kWh per notte"])
    for i in range(3):
        pr = 7 + i
        r = 7 + i
        put(ws, r, 1, f"='{S_A1}'!A{r}")
        put(ws, r, 2, f"={ref(S_PROF,'E',pr)}", NUM1)
        put(ws, r, 3, f"='{S_A1}'!C{r}", EUR)
        put(ws, r, 4, f"=ROUND(C{r}/B{r},2)", EUR)
        put(ws, r, 5, f"={P['night_gross_margin_eur']}", EUR)
        put(ws, r, 6, f"=ROUND(C{r}/E{r},2)", NUM2)
        put(ws, r, 7, f"=ROUND(B{r}/{P['turnover_avg_stay_nights']},1)", NUM1)
        put(ws, r, 8, f"=ROUND('{S_A1}'!B{r}/B{r},1)", NUM1)


def write_scenarios(wb):
    ws = wb.create_sheet(S_SCEN)
    title(ws, "Sensitivity matrix — delta BnB vs profili casa citta", 8)
    head(ws, 6, ["BnB scenario", "Casa efficiente", "Casa base", "Casa gas alta"])
    for i in range(3):
        r = 7 + i
        put(ws, r, 1, f"='{S_A1}'!A{7+i}")
        for j, city_row in enumerate([12, 13, 14], 2):
            put(ws, r, j, f"=ROUND('{S_A1}'!C{7+i}-({ref(S_PROF,'N',city_row)}*'{S_PAR}'!$B$7+{ref(S_PROF,'O',city_row)}*'{S_PAR}'!$B$8),2)", EUR)


def write_dashboard(wb, n):
    ws = wb.active
    ws.title = S_DASH
    title(ws, "Dashboard — report_keys verificati", 8)
    head(ws, 6, ["report_key", "Formula"])
    rows = [
        ("headline_number", "='#1 Delta annuo'!H8"),
        ("bnb_base_total_bill_eur_year", "='#1 Delta annuo'!C8"),
        ("city_base_total_bill_eur_year", "='#1 Delta annuo'!G8"),
        ("bnb_vs_city_base_delta_eur_year", "='#1 Delta annuo'!H8"),
        ("bnb_vs_city_base_delta_pct", "='#1 Delta annuo'!I8"),
        ("bnb_base_total_kwh_year", "='#1 Delta annuo'!B8"),
        ("city_base_electricity_kwh_year", "='#1 Delta annuo'!E8"),
        ("city_base_gas_smc_year", "='#1 Delta annuo'!F8"),
        ("bnb_base_summer_bill_eur", "='#2 Stagione'!F8"),
        ("bnb_base_summer_kwh", "='#2 Stagione'!E8"),
        ("bnb_base_summer_share_pct", "='#2 Stagione'!G8"),
        ("bnb_base_cooling_bill_eur", "='#3 Raffrescamento'!I8"),
        ("bnb_base_cooling_kwh", "='#3 Raffrescamento'!H8"),
        ("bnb_base_cooling_share_pct", "='#3 Raffrescamento'!J8"),
        ("bnb_base_fixed_eur_year", "='#4 Costi fissi'!B8"),
        ("bnb_base_fixed_share_pct", "='#4 Costi fissi'!D8"),
        ("bnb_base_eur_per_occupied_night", "='#5 Occupazione'!D8"),
        ("bnb_base_break_even_nights_at_100eur", "='#5 Occupazione'!F8"),
        ("bnb_base_occupied_nights", "='#5 Occupazione'!B8"),
        ("bnb_conservative_delta_vs_city_base_eur", "='Scenari'!C7"),
        ("bnb_high_use_delta_vs_city_base_eur", "='Scenari'!C9"),
        ("electricity_price_eur_kwh", "='Parametri'!B7"),
        ("gas_price_eur_smc", "='Parametri'!B8"),
        ("italy_cdd_2024", "='Parametri'!B10"),
    ]
    for r, (k, f) in enumerate(rows, 7):
        put(ws, r, 1, k, align=LEFT)
        put(ws, r, 2, f, NUM2)


def write_sources(wb, n):
    ws = wb.create_sheet(S_SRC)
    title(ws, "Fonti e note metodologiche", 6)
    head(ws, 6, ["id", "nome", "url", "uso", "note", "retrieved"])
    for r, (sid, meta) in enumerate(n["sources"].items(), 7):
        for c, val in enumerate([sid, meta["name"], meta["url"], meta["used_for"], meta["notes"], meta["retrieved"]], 1):
            put(ws, r, c, val, align=LEFT)


def main() -> None:
    n = compute()
    (HERE / "numbers.json").write_text(json.dumps(n, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    wb = Workbook()
    write_dashboard(wb, n)
    P = write_param_sheet(wb, n)
    pos = write_profiles(wb, n, P)
    write_a1(wb, n, P, pos)
    write_a3(wb, P)
    write_a2(wb, P)
    write_a4(wb, P)
    write_a5(wb, P)
    write_scenarios(wb)
    write_sources(wb, n)
    for ws in wb.worksheets:
        autosize(ws)
    wb.save(XLSX)
    print(f"OK — {XLSX}")


if __name__ == "__main__":
    main()
