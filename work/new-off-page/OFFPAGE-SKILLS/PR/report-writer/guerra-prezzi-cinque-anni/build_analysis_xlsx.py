"""Build an Angle B analysis workbook from deterministic numbers_guerra.json."""
from __future__ import annotations

import json
from pathlib import Path

import xlsxwriter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
NUMBERS_PATH = (
    ROOT
    / "work"
    / "new-off-page"
    / "papers-references"
    / "guerra-prezzi-cinque-anni"
    / "numbers_guerra.json"
)
OUT = HERE / "analisi_angle_b_guerra_tax.xlsx"

N = json.loads(NUMBERS_PATH.read_text(encoding="utf-8"))
S = {int(year): data for year, data in N["annual_series"].items()}
C = N["constants"]
G = N["guerra_tax_summary"]
P = N["peak_analysis"]
Q = N["pun_quarterly_2022"]
M = N["monthly_peaks"]
CORR = N["pun_psv_correlation"]
NEXUS = N["gas_electricity_nexus"]

YEARS = sorted(S)


def annual_row(year: int) -> int:
    """Return the 1-based Excel row for a year in the Annual Series sheet."""
    return 5 + YEARS.index(year)


def bill_from_pun(pun: float) -> float:
    return (pun + C["fixed_components_eur_mwh"]) / 1000 * C["household_kwh_year"]


def national_bn(extra_family: float) -> float:
    return extra_family * C["households_it_millions"] / 1000


wb = xlsxwriter.Workbook(OUT)
wb.set_properties(
    {
        "title": "Analisi Angle B - guerra-tax energia",
        "subject": "PUN, PSV, bolletta e costo cumulato 2021-2024",
        "author": "papernest / report-writer",
        "comments": f"Numeri da {NUMBERS_PATH.name}, retrieval {N['retrieval_date']}",
    }
)

navy = "#212430"
primary = "#5A52FF"
surface = "#F4F6F9"
soft = "#E8EEF5"
green = "#1F7A4D"
red = "#9B1C1C"
muted = "#5F6673"
border = "#D8DCE5"

fmt_title = wb.add_format({"bold": True, "font_size": 18, "font_color": navy})
fmt_subtitle = wb.add_format({"font_size": 10, "font_color": muted})
fmt_section = wb.add_format(
    {"bold": True, "font_color": "white", "bg_color": navy, "border": 1, "border_color": navy}
)
fmt_header = wb.add_format(
    {"bold": True, "font_color": navy, "bg_color": soft, "border": 1, "border_color": border}
)
fmt_body = wb.add_format({"border": 1, "border_color": border})
fmt_text = wb.add_format({"border": 1, "border_color": border, "text_wrap": True, "valign": "top"})
fmt_note = wb.add_format({"font_color": muted, "text_wrap": True, "valign": "top"})
fmt_kpi_label = wb.add_format({"font_color": muted, "font_size": 9, "bg_color": surface})
fmt_kpi = wb.add_format({"bold": True, "font_size": 15, "font_color": navy, "bg_color": surface})
fmt_kpi_small = wb.add_format({"font_color": muted, "font_size": 9, "bg_color": surface, "text_wrap": True})
fmt_eur0 = wb.add_format({"num_format": '#,##0 "€"', "border": 1, "border_color": border})
fmt_eur0_red = wb.add_format(
    {"num_format": '#,##0 "€"', "font_color": red, "border": 1, "border_color": border}
)
fmt_eurbn = wb.add_format({"num_format": '0.00 "mld €"', "border": 1, "border_color": border})
fmt_mwh = wb.add_format({"num_format": '0.0 "€/MWh"', "border": 1, "border_color": border})
fmt_pct = wb.add_format({"num_format": "0.0%", "border": 1, "border_color": border})
fmt_x = wb.add_format({"num_format": "0.00x", "border": 1, "border_color": border})
fmt_int = wb.add_format({"num_format": "0", "border": 1, "border_color": border})
fmt_decimal = wb.add_format({"num_format": "0.0000", "border": 1, "border_color": border})
fmt_source = wb.add_format({"font_color": primary, "text_wrap": True, "valign": "top"})
fmt_gap = wb.add_format(
    {"font_color": red, "bg_color": "#FFF1F1", "border": 1, "border_color": border, "text_wrap": True}
)
fmt_computed = wb.add_format(
    {"font_color": green, "bg_color": "#EEF8F1", "border": 1, "border_color": border, "text_wrap": True}
)


def style_sheet(ws):
    ws.hide_gridlines(2)
    ws.freeze_panes(1, 0)


def write_headers(ws, row, headers):
    for col, header in enumerate(headers):
        ws.write(row, col, header, fmt_header)


# Assumptions
ass = wb.add_worksheet("Assumptions")
style_sheet(ass)
ass.set_column("A:A", 32)
ass.set_column("B:B", 22)
ass.set_column("C:C", 62)
ass.write("A1", "Assunzioni e fonti", fmt_title)
ass.write("A2", f"Fonte numerica: {NUMBERS_PATH}", fmt_subtitle)
write_headers(ass, 3, ["Parametro", "Valore", "Nota"])
assumptions = [
    ("baseline_year", C["baseline_year"], "Anno normale pre-crisi usato come baseline."),
    ("baseline_pun_eur_mwh", C["baseline_pun_eur_mwh"], "PUN baseline 2019."),
    ("baseline_psv_eur_mwh", C["baseline_psv_eur_mwh"], "PSV baseline 2019."),
    ("fixed_components_eur_mwh", C["fixed_components_eur_mwh"], "Componenti fisse nel modello bolletta."),
    ("household_kwh_year", C["household_kwh_year"], "Cliente tipo ARERA."),
    ("households_it_millions", C["households_it_millions"], "ISTAT 2023-24."),
    ("bill_baseline_2019_eur", C["bill_baseline_2019_eur"], "Bolletta baseline 2019."),
    ("pun_psv_corr_r", CORR["pearson_r"], CORR["note"]),
    ("gas_price_setting_pct", NEXUS["gas_price_setting_pct"] / 100, NEXUS["source"]),
    ("gas_specific_pct", NEXUS["gas_specific_pct"] / 100, NEXUS["interpretation"]),
    ("retrieval_date", N["retrieval_date"], "Data retrieval del compute output."),
]
for idx, (name, value, note) in enumerate(assumptions, start=4):
    ass.write(idx, 0, name, fmt_body)
    if isinstance(value, float) and name.endswith("_pct"):
        ass.write_number(idx, 1, value, fmt_pct)
    elif isinstance(value, float):
        ass.write_number(idx, 1, value, fmt_body)
    elif isinstance(value, int):
        ass.write_number(idx, 1, value, fmt_body)
    else:
        ass.write(idx, 1, value, fmt_body)
    ass.write(idx, 2, note, fmt_text)

# Annual Series
annual = wb.add_worksheet("Annual Series")
style_sheet(annual)
annual.set_column("A:A", 10)
annual.set_column("B:C", 14)
annual.set_column("D:E", 12)
annual.set_column("F:G", 11)
annual.set_column("H:J", 15)
annual.set_column("K:K", 16)
annual.write("A1", "Serie annuale PUN/PSV e bolletta", fmt_title)
annual.write("A2", "Input GME/ARERA e formule derivate per la guerra-tax.", fmt_subtitle)
headers = [
    "Anno",
    "PUN",
    "PSV",
    "PUN YoY",
    "PSV YoY",
    "PUN/2019",
    "PSV/2019",
    "Retail",
    "Bolletta",
    "Extra vs 2019",
    "Extra nazionale",
]
write_headers(annual, 3, headers)
for r, year in enumerate(YEARS, start=4):
    data = S[year]
    annual.write_number(r, 0, year, fmt_int)
    annual.write_number(r, 1, data["pun_eur_mwh"], fmt_mwh)
    annual.write_number(r, 2, data["psv_eur_mwh"], fmt_mwh)
    if year == YEARS[0]:
        annual.write_formula(r, 3, "=0", fmt_pct, 0)
        annual.write_formula(r, 4, "=0", fmt_pct, 0)
    else:
        prev = r
        annual.write_formula(r, 3, f"=B{r+1}/B{prev}-1", fmt_pct, data["pun_yoy_pct"] / 100)
        annual.write_formula(r, 4, f"=C{r+1}/C{prev}-1", fmt_pct, data["psv_yoy_pct"] / 100)
    annual.write_formula(r, 5, f"=B{r+1}/INDEX($B$5:$B$11,MATCH(Assumptions!$B$5,$A$5:$A$11,0))", fmt_x, data["pun_vs_2019x"])
    annual.write_formula(r, 6, f"=C{r+1}/INDEX($C$5:$C$11,MATCH(Assumptions!$B$5,$A$5:$A$11,0))", fmt_x, data["psv_vs_2019x"])
    annual.write_formula(r, 7, f"=B{r+1}+Assumptions!$B$8", fmt_mwh, data["retail_eur_mwh"])
    annual.write_formula(r, 8, f"=H{r+1}/1000*Assumptions!$B$9", fmt_eur0, data["bill_eur_year"])
    annual.write_formula(r, 9, f"=I{r+1}-Assumptions!$B$11", fmt_eur0_red, data["guerra_tax_eur"])
    annual.write_formula(r, 10, f"=J{r+1}*Assumptions!$B$10/1000", fmt_eurbn, national_bn(data["guerra_tax_eur"]))
annual.autofilter(3, 0, 10, len(headers) - 1)

# Guerra Tax
tax = wb.add_worksheet("Guerra Tax")
style_sheet(tax)
tax.set_column("A:A", 10)
tax.set_column("B:D", 18)
tax.set_column("E:E", 62)
tax.write("A1", "Angle B - guerra-tax osservata", fmt_title)
tax.write("A2", "Costo incrementale rispetto al baseline 2019. Non è synthetic control.", fmt_subtitle)
write_headers(tax, 3, ["Anno", "€/famiglia", "Nazionale", "Quota cumulato", "Nota editoriale"])
tax_years = [2021, 2022, 2023, 2024]
notes = {
    2021: "Prima rata della crisi: gas crunch e rimbalzo post-COVID.",
    2022: "Anno di massimo impatto: concentra oltre metà del costo cumulato.",
    2023: "Normalizzazione parziale, ma bolletta ancora sopra baseline.",
    2024: "Nuovo floor: mercato sotto il picco ma non tornato al 2019.",
}
for r, year in enumerate(tax_years, start=4):
    row_ref = annual_row(year) + 1
    family = G["by_year"][str(year)]["famiglia_eur"]
    bn = G["by_year"][str(year)]["nazionale_mld_eur"]
    tax.write_number(r, 0, year, fmt_int)
    tax.write_formula(r, 1, f"='Annual Series'!J{row_ref}", fmt_eur0_red, family)
    tax.write_formula(r, 2, f"='Annual Series'!K{row_ref}", fmt_eurbn, bn)
    tax.write_formula(r, 3, f"=B{r+1}/$B$9", fmt_pct, family / G["cumulative_2021_2024_famiglia_eur"])
    tax.write(r, 4, notes[year], fmt_text)
total_row = 8
tax.write(total_row, 0, "Totale", fmt_header)
tax.write_formula(total_row, 1, "=SUM(B5:B8)", fmt_eur0_red, G["cumulative_2021_2024_famiglia_eur"])
tax.write_formula(total_row, 2, "=SUM(C5:C8)", fmt_eurbn, G["cumulative_2021_2024_nazionale_mld_eur"])
tax.write_blank(total_row, 3, None, fmt_header)
tax.write(total_row, 4, "Numero headline del draft B.", fmt_text)

# Peak 2022
peak = wb.add_worksheet("Peak 2022")
style_sheet(peak)
peak.set_column("A:A", 13)
peak.set_column("B:C", 18)
peak.set_column("D:D", 58)
peak.write("A1", "Anatomia del picco 2022", fmt_title)
peak.write("A2", "Trimestri e picchi mensili già disponibili nel compute output.", fmt_subtitle)
write_headers(peak, 3, ["Periodo", "PUN", "Bolletta annualizzata", "Nota"])
for r, q in enumerate(["Q1", "Q2", "Q3", "Q4"], start=4):
    pun_value = Q[q]
    peak.write(r, 0, f"{q}-2022", fmt_body)
    peak.write_number(r, 1, pun_value, fmt_mwh)
    peak.write_formula(r, 2, f"=(B{r+1}+Assumptions!$B$8)/1000*Assumptions!$B$9", fmt_eur0, bill_from_pun(pun_value))
    note = "Picco assoluto del 2022." if q == "Q3" else "Trimestre laterale sotto il picco Q3."
    peak.write(r, 3, note, fmt_text)
peak.write(10, 0, "Picchi mensili", fmt_section)
write_headers(peak, 11, ["Mercato", "Mese", "Valore", "Nota"])
peak.write(12, 0, "PUN", fmt_body)
peak.write(12, 1, M["PUN"]["peak_month"], fmt_body)
peak.write_number(12, 2, M["PUN"]["peak_value_eur_mwh"], fmt_mwh)
peak.write(12, 3, M["PUN"]["note"], fmt_text)
peak.write(13, 0, "PSV", fmt_body)
peak.write(13, 1, M["PSV"]["peak_month"], fmt_body)
peak.write_number(13, 2, M["PSV"]["peak_value_eur_mwh"], fmt_mwh)
peak.write(13, 3, M["PSV"]["note"], fmt_text)

# Events
events = wb.add_worksheet("Events")
style_sheet(events)
events.set_column("A:A", 6)
events.set_column("B:B", 13)
events.set_column("C:D", 24)
events.set_column("E:E", 16)
events.set_column("F:F", 60)
events.set_column("G:G", 24)
events.write("A1", "Sette shock geopolitici", fmt_title)
events.write("A2", "Classificazione qualitativa: il ranking CAR richiede daily GME.", fmt_subtitle)
write_headers(events, 3, ["ID", "Data", "Evento", "Tipo", "Periodo PUN", "Descrizione", "Stato evidenza"])
for r, ev in enumerate(N["events"], start=4):
    events.write_number(r, 0, ev["id"], fmt_int)
    events.write(r, 1, ev["date"], fmt_body)
    events.write(r, 2, ev["name"], fmt_text)
    events.write(r, 3, ev["type"], fmt_body)
    events.write(r, 4, ev["pun_period"], fmt_body)
    events.write(r, 5, ev["description"], fmt_text)
    status = "annual/trimestral available" if ev["id"] <= 3 else "daily needed for CAR"
    events.write(r, 6, status, fmt_gap if ev["id"] > 3 else fmt_computed)
events.autofilter(3, 0, 10, 6)

# Gaps
gaps = wb.add_worksheet("To Calculate")
style_sheet(gaps)
gaps.set_column("A:A", 8)
gaps.set_column("B:B", 30)
gaps.set_column("C:C", 18)
gaps.set_column("D:E", 58)
gaps.write("A1", "Gap quantitativi dichiarati", fmt_title)
gaps.write("A2", "Nessun numero hard viene riempito senza feed/tool deterministico.", fmt_subtitle)
write_headers(gaps, 3, ["ID", "Analisi", "Status", "Motivo", "Next step"])
gap_rows = [
    (1, "Event study CAR", "DA CALCOLARE", N["flags"]["event_study_car"], "Download serie GME MGP giornaliera e calcolo CAR ±7/14/30gg."),
    (4, "Structural break", "DA CALCOLARE", N["flags"]["structural_break"], "Serie daily + test Bai-Perron/ruptures."),
    (8, "Guerra-tax osservata", "CALCOLATA", "Disponibile da numbers_guerra.json su baseline 2019.", "Usare come headline Angle B."),
    (9, "Synthetic control", "DA CALCOLARE", N["flags"]["synthetic_control"], "ENTSO-E donor pool AT/CH/FR + no-war path."),
    (7, "Pass-through retail", "FRAMEWORK", "Zakeri et al. 2023 disponibile; stima puntuale lag/% non calcolata.", "Allineare wholesale GME e retail ARERA mensile."),
]
for r, row in enumerate(gap_rows, start=4):
    for cidx, value in enumerate(row):
        fmt = fmt_computed if row[2] == "CALCOLATA" else fmt_gap if row[2] == "DA CALCOLARE" else fmt_text
        if cidx == 0:
            gaps.write_number(r, cidx, value, fmt_int)
        else:
            gaps.write(r, cidx, value, fmt)

# Summary last so chart references exist.
summary = wb.add_worksheet("Summary")
summary.hide_gridlines(2)
summary.set_column("A:A", 18)
summary.set_column("B:C", 18)
summary.set_column("D:D", 4)
summary.set_column("E:E", 18)
summary.set_column("F:G", 18)
summary.set_column("H:H", 4)
summary.set_column("I:K", 18)
summary.merge_range("A1:K1", "Angle B - guerra-tax energia", fmt_title)
summary.merge_range(
    "A2:K2",
    "Workbook analitico per il draft B: costo osservato, nuovo floor, picco 2022 e gap hard da calcolare.",
    fmt_subtitle,
)
summary.write("A4", "KPI", fmt_section)
cards = [
    ("Extra famiglia 2021-24", "='Guerra Tax'!B9", G["cumulative_2021_2024_famiglia_eur"], fmt_eur0_red, "Costo osservato vs baseline 2019."),
    ("Extra nazionale 2021-24", "='Guerra Tax'!C9", G["cumulative_2021_2024_nazionale_mld_eur"], fmt_eurbn, "Scala su 26,3 mln famiglie."),
    ("Bolletta Q3 annualizzata", "='Peak 2022'!C7", P["bill_annualized_peak_eur"], fmt_eur0, "Picco trimestrale 2022."),
    ("PUN 2024 / 2019", "='Annual Series'!F11", S[2024]["pun_vs_2019x"], fmt_x, "Nuovo floor sopra baseline."),
    ("Corr. annuale PUN-PSV", "=Assumptions!B12", CORR["pearson_r"], fmt_decimal, "n=7, non sostituisce daily lead-lag."),
    ("Gas price-setting EU", "=Assumptions!B13", NEXUS["gas_price_setting_pct"] / 100, fmt_pct, "Zakeri et al. 2023."),
]
positions = [(4, 0), (4, 4), (4, 8), (8, 0), (8, 4), (8, 8)]
for (label, formula, cached, num_fmt, note), (row, col) in zip(cards, positions):
    summary.merge_range(row, col, row, col + 1, label, fmt_kpi_label)
    summary.merge_range(row + 1, col, row + 1, col + 1, "", fmt_kpi)
    summary.write_formula(row + 1, col, formula, num_fmt, cached)
    summary.merge_range(row + 2, col, row + 2, col + 1, note, fmt_kpi_small)

chart_line = wb.add_chart({"type": "line"})
chart_line.add_series(
    {
        "name": "PUN",
        "categories": "='Annual Series'!$A$5:$A$11",
        "values": "='Annual Series'!$B$5:$B$11",
        "line": {"color": primary, "width": 2.25},
        "marker": {"type": "circle", "size": 5, "border": {"color": primary}, "fill": {"color": primary}},
    }
)
chart_line.add_series(
    {
        "name": "PSV",
        "categories": "='Annual Series'!$A$5:$A$11",
        "values": "='Annual Series'!$C$5:$C$11",
        "line": {"color": green, "width": 2.25},
        "marker": {"type": "circle", "size": 5, "border": {"color": green}, "fill": {"color": green}},
    }
)
chart_line.set_title({"name": "PUN e PSV annuali"})
chart_line.set_y_axis({"name": "€/MWh", "num_format": "0"})
chart_line.set_x_axis({"name": "Anno"})
chart_line.set_legend({"position": "bottom"})
chart_line.set_size({"width": 520, "height": 300})
summary.insert_chart("A13", chart_line)

chart_tax = wb.add_chart({"type": "column"})
chart_tax.add_series(
    {
        "name": "€/famiglia",
        "categories": "='Guerra Tax'!$A$5:$A$8",
        "values": "='Guerra Tax'!$B$5:$B$8",
        "fill": {"color": primary},
        "border": {"color": primary},
        "data_labels": {"value": True, "num_format": '0 "€"'},
    }
)
chart_tax.set_title({"name": "Guerra-tax per famiglia"})
chart_tax.set_y_axis({"name": "€/famiglia", "num_format": "0"})
chart_tax.set_x_axis({"name": "Anno"})
chart_tax.set_legend({"none": True})
chart_tax.set_size({"width": 520, "height": 300})
summary.insert_chart("G13", chart_tax)

summary.merge_range(
    "A30:K31",
    "Note: #1, #4 e #9 restano gap quantitativi. Il workbook usa solo numeri già presenti nel compute output e formule Excel auditabili.",
    fmt_note,
)

# Keep Summary first.
summary.activate()
wb.worksheets_objs.insert(0, wb.worksheets_objs.pop(wb.worksheets_objs.index(summary)))

wb.close()
print(f"OK -> {OUT}")
