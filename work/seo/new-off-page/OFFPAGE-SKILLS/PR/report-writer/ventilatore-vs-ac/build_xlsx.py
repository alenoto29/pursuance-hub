"""build_xlsx.py — ventilatore-vs-ac: modello VIVO in .xlsx (what-if parametrico).

Foglio "Parametri" = blocco celle gialle editabili (prezzo luce, potenze W, ore, °C,
prezzo AC, copertura, 4 scenari prezzo). TUTTI gli altri fogli sono formule che lo
referenziano. Profondità allineata a condizionatori-spagna: 5 apparecchi × sweep ore ×
4 scenari prezzo + ranking + 2 grafici colorati.

Le formule replicano compute_run.py (stesso ROUND a ogni passo) → con i default il libro
riproduce numbers.json al centesimo (build_xlsx_verify.py). Portable Google Sheets (solo ROUND).

Esegui: python3 build_xlsx.py   (richiede openpyxl)
"""
from __future__ import annotations

import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, LineChart, Reference, Series
from openpyxl.formatting.rule import DataBarRule

HERE = Path(__file__).resolve().parent
N = json.loads((HERE / "numbers.json").read_text(encoding="utf-8"))
I = N["inputs"]
SCEN = N["scen_prices"]
SCEN_LBL = N["scen_labels"]
SWEEP_H = N["sweep_hours"]
ENT = N["entities"]  # [{key,label,w_key}]
RK = N["report_keys"]

XLSX = HERE / "ventilatore_vs_ac_papernest.xlsx"

S_PAR = "Parametri"; S_COST = "1-2 Costo"; S_SWEEP = "3 Sweep ore"; S_SCEN = "Scenari prezzo"
S_RANK = "Ranking"; S_PAY = "4 Payback"; S_DEG = "5 Indice gradi"; S_EFF = "6 Efficacia"
S_DASH = "Dashboard"; S_CHART = "Grafici"; S_FUE = "Fonti"

NAVY = "1F4E79"; YELLOW = "FFF2CC"; GREEN = "548235"; RED = "C0392B"; ORANGE = "E67E22"
HEAD = Font(bold=True, color="FFFFFF", size=10); HFILL = PatternFill("solid", fgColor=NAVY)
TITLE = Font(bold=True, size=14, color=NAVY); ITAL = Font(italic=True, size=9, color="555555")
BOLD = Font(bold=True); INPUT_FONT = Font(bold=True, color=NAVY, size=11)
INPUT_FILL = PatternFill("solid", fgColor=YELLOW)
EUR2 = '#,##0.00\\ "€"'; EUR4 = '#,##0.0000\\ "€"'; NUM1 = '0.0'; PCT1 = '0.0"%"'
CTR = Alignment(horizontal="center", vertical="center"); LCTR = Alignment(horizontal="left", vertical="center")
WRAP = Alignment(horizontal="center", vertical="center", wrap_text=True)
LEFT = Alignment(horizontal="left", vertical="top", wrap_text=True)
THIN = Side(style="thin", color="BBBBBB"); BORDER = Border(THIN, THIN, THIN, THIN)


def W(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def put(ws, row, col, value, fmt=None, align=CTR, font=None, fill=None):
    c = ws.cell(row=row, column=col, value=value)
    c.border = BORDER
    if fmt: c.number_format = fmt
    if align: c.alignment = align
    if font: c.font = font
    if fill: c.fill = fill
    return c


def headrow(ws, row, cols, start=1):
    for j, c in enumerate(cols, start):
        cell = ws.cell(row=row, column=j, value=c)
        cell.font = HEAD; cell.fill = HFILL; cell.alignment = WRAP; cell.border = BORDER


def attribution(ws, span):
    ws.cell(row=1, column=1, value="In caso di riproduzione di questi dati, citare la fonte: https://www.papernest.it").font = BOLD
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=span)


# ============================================================ Parametri (riga 7+)
BASE_ROWS = [
    ("p_el_eur_kwh", "Prezzo energia elettrica retail all-in", "€/kWh", '#,##0.00'),
    ("season_days", "Giorni stagione (giu+lug+ago)", "giorni", "0"),
    ("prof_light_h", "Profilo leggero", "ore/giorno", "0"),
    ("prof_heavy_h", "Profilo intenso", "ore/giorno", "0"),
    ("fan_table_w", "Ventilatore da tavolo", "W", "0"),
    ("fan_stand_w", "Ventilatore a piantana", "W", "0"),
    ("fan_ceil_w", "Ventilatore a soffitto (DC)", "W", "0"),
    ("ac_inv_w", "AC split inverter (media esercizio)", "W", "0"),
    ("ac_onoff_w", "AC vecchio on/off", "W", "0"),
    ("fan_perceived_dc", "Ventilatore: °C PERCEPITI (wind-chill)", "°C", NUM1),
    ("ac_real_dc", "AC: °C REALI abbattuti", "°C", NUM1),
    ("ac_price_eur", "Prezzo acquisto+installazione AC", "€", "0"),
    ("ac_life_years", "Vita utile AC", "anni", "0"),
    ("fan_coverage_m2", "Ventilatore: copertura zona-persona", "m²", "0"),
    ("ac_coverage_m2", "AC: area servita", "m²", "0"),
    ("ac_time_min", "AC: tempo per rinfrescare stanza", "min", "0"),
    ("fan_real_dc", "Ventilatore: °C REALI abbattuti", "°C", NUM1),
    ("fan_time_min", "Ventilatore: tempo per rinfrescare ARIA", "min", "0"),
]
SCEN_ROWS = [(sc, f"Scenario prezzo — {SCEN_LBL[sc]}", "€/kWh", '#,##0.00') for sc in SCEN]
ALL_ROWS = BASE_ROWS + SCEN_ROWS
PR = {key: 7 + idx for idx, (key, *_r) in enumerate(ALL_ROWS)}
VAL = {**I, **SCEN}


def ref(key):
    return f"{S_PAR}!$B${PR[key]}"


def _R():
    R = {k: ref(k) for k in PR}
    R.update(pel=ref("p_el_eur_kwh"), days=ref("season_days"), hl=ref("prof_light_h"),
             hh=ref("prof_heavy_h"), wt=ref("fan_table_w"), wsd=ref("fan_stand_w"),
             wc=ref("fan_ceil_w"), wi=ref("ac_inv_w"), wo=ref("ac_onoff_w"),
             pdc=ref("fan_perceived_dc"), adc=ref("ac_real_dc"), price=ref("ac_price_eur"),
             life=ref("ac_life_years"), fcov=ref("fan_coverage_m2"), acov=ref("ac_coverage_m2"),
             atime=ref("ac_time_min"), ftime=ref("fan_time_min"), frdc=ref("fan_real_dc"))
    return R


def f_eh(wref, R, pref=None):
    return f"ROUND({wref}/1000*{pref or R['pel']},4)"


def f_sea(wref, href, R, pref=None):
    return f"ROUND({f_eh(wref, R, pref)}*{href}*{R['days']},2)"


WKEY = {"fan_table": "wt", "fan_stand": "wsd", "fan_ceil": "wc", "ac_inv": "wi", "ac_onoff": "wo"}


def tab_parametri(wb):
    ws = wb.active; ws.title = S_PAR
    attribution(ws, 4)
    ws["A3"] = "Ventilatore vs aria condizionata — parametri editabili (what-if)"; ws["A3"].font = TITLE
    ws["A4"] = "Cambia SOLO le celle gialle (colonna B): tutto il libro si ricalcola."; ws["A4"].font = ITAL
    ws.merge_cells("A3:D3"); ws.merge_cells("A4:D4")
    headrow(ws, 6, ["Parametro", "Valore", "Unità", "Note"])
    for key, label, unit, fmt in ALL_ROWS:
        rr = PR[key]
        put(ws, rr, 1, label, align=LCTR)
        put(ws, rr, 2, VAL[key], fmt=fmt, font=INPUT_FONT, fill=INPUT_FILL)
        put(ws, rr, 3, unit); put(ws, rr, 4, "", align=LEFT)
    W(ws, [44, 14, 12, 26])


# ============================================================ 1-2 Costo (tabella + righe derivate)
def tab_costo(wb):
    R = _R(); ws = wb.create_sheet(S_COST); attribution(ws, 5)
    ws["A3"] = "Analisi 1-2 — Costo orario e stagionale per apparecchio"; ws["A3"].font = TITLE
    ws.merge_cells("A3:E3")
    headrow(ws, 5, ["Apparecchio", "Potenza (W)", "€/ora", "€/stagione (leggero 4h)", "€/stagione (intenso 8h)"])
    for i, e in enumerate(ENT):
        rr = 6 + i; wref = ref(e["w_key"])
        put(ws, rr, 1, e["label"], align=LCTR)
        put(ws, rr, 2, f"={wref}", fmt="0")
        put(ws, rr, 3, f"={f_eh(wref, R)}", fmt=EUR4)
        put(ws, rr, 4, f"={f_sea(wref, R['hl'], R)}", fmt=EUR2)
        put(ws, rr, 5, f"={f_sea(wref, R['hh'], R)}", fmt=EUR2)
    # data-bar sulla colonna €/stagione 8h
    ws.conditional_formatting.add("E6:E10",
        DataBarRule(start_type="min", end_type="max", color=ORANGE))
    put(ws, 13, 1, "AC inverter costa Nx il ventilatore a piantana (€/ora)", align=LCTR, font=BOLD)
    put(ws, 13, 3, f"=ROUND({f_eh(R['wi'], R)}/{f_eh(R['wsd'], R)},1)", fmt=NUM1, font=BOLD)
    put(ws, 14, 1, "Risparmio ventilatore vs AC inverter (€/stagione, intenso)", align=LCTR)
    put(ws, 14, 3, f"=ROUND({f_sea(R['wi'], R['hh'], R)}-{f_sea(R['wsd'], R['hh'], R)},2)", fmt=EUR2)
    put(ws, 15, 1, "Risparmio % ventilatore vs AC inverter (intenso)", align=LCTR)
    put(ws, 15, 3, f"=ROUND((1-{f_sea(R['wsd'], R['hh'], R)}/{f_sea(R['wi'], R['hh'], R)})*100,1)", fmt=PCT1)
    put(ws, 16, 1, "Break-even: ore/giorno di AC inverter per ~100€ a stagione", align=LCTR)
    put(ws, 16, 3, f"=ROUND(100/{f_eh(R['wi'], R)}/{R['days']},1)", fmt=NUM1)
    W(ws, [40, 12, 13, 22, 22])


# ============================================================ 3 Sweep ore/giorno
def tab_sweep(wb):
    R = _R(); ws = wb.create_sheet(S_SWEEP); attribution(ws, len(ENT) + 1)
    ws["A3"] = "Analisi 3 — €/stagione al variare delle ore/giorno (curva costo)"; ws["A3"].font = TITLE
    ws.merge_cells(f"A3:{get_column_letter(len(ENT)+1)}3")
    headrow(ws, 5, ["Ore/giorno"] + [e["label"] for e in ENT])
    for i, h in enumerate(SWEEP_H):
        rr = 6 + i
        put(ws, rr, 1, h, fmt="0", font=BOLD)
        for j, e in enumerate(ENT):
            put(ws, rr, 2 + j, f"={f_sea(ref(e['w_key']), h, R)}", fmt=EUR2)
    W(ws, [12] + [18] * len(ENT))
    return ws


# ============================================================ Scenari prezzo (sensitivity)
def tab_scenari(wb):
    R = _R(); ws = wb.create_sheet(S_SCEN); attribution(ws, len(SCEN) + 1)
    ws["A3"] = "Scenari prezzo — €/stagione (profilo intenso 8h) per scenario di prezzo luce"; ws["A3"].font = TITLE
    ws.merge_cells(f"A3:{get_column_letter(len(SCEN)+1)}3")
    headrow(ws, 5, ["Apparecchio"] + [SCEN_LBL[sc] for sc in SCEN])
    for i, e in enumerate(ENT):
        rr = 6 + i
        put(ws, rr, 1, e["label"], align=LCTR)
        for j, sc in enumerate(SCEN):
            put(ws, rr, 2 + j, f"={f_sea(ref(e['w_key']), R['hh'], R, pref=ref(sc))}", fmt=EUR2)
    last = get_column_letter(len(SCEN) + 1)
    ws.conditional_formatting.add(f"B6:{last}10",
        DataBarRule(start_type="min", end_type="max", color=RED))
    W(ws, [28] + [18] * len(SCEN))


# ============================================================ Ranking
def tab_ranking(wb):
    R = _R(); ws = wb.create_sheet(S_RANK); attribution(ws, 3)
    ws["A3"] = "Ranking — costo stagionale (8h) ed efficienza per m²"; ws["A3"].font = TITLE
    ws.merge_cells("A3:C3")
    headrow(ws, 5, ["Apparecchio", "€/stagione (8h)", "€/m² coperto"])
    cov = {"fan_table": R['fcov'], "fan_stand": R['fcov'], "fan_ceil": R['fcov'],
           "ac_inv": R['acov'], "ac_onoff": R['acov']}
    for i, e in enumerate(N["ranking"]):
        rr = 6 + i; wref = ref(e["key"] + "_w") if False else ref(N["entities"][[x["key"] for x in N["entities"]].index(e["key"])]["w_key"])
        sea = f_sea(wref, R['hh'], R)
        put(ws, rr, 1, e["label"], align=LCTR)
        put(ws, rr, 2, f"={sea}", fmt=EUR2)
        put(ws, rr, 3, f"=ROUND({sea}/{cov[e['key']]},2)", fmt=EUR2)
    ws.conditional_formatting.add("B6:B10", DataBarRule(start_type="min", end_type="max", color=ORANGE))
    put(ws, 12, 1, "Paradosso: l'AC vecchio on/off costa di più ma il ventilatore abbatte 0 °C reali — non confrontabili a parità.",
        align=LEFT, font=ITAL); ws.merge_cells("A12:C12")
    W(ws, [30, 18, 16])


# ============================================================ 4 Payback
def tab_payback(wb):
    R = _R(); ws = wb.create_sheet(S_PAY); attribution(ws, 3)
    ws["A3"] = "Analisi 4 — Payback acquisto AC e costo di proprietà"; ws["A3"].font = TITLE
    ws.merge_cells("A3:C3")
    sea_wi = f_sea(R['wi'], R['hh'], R); sea_wo = f_sea(R['wo'], R['hh'], R); sea_fan = f_sea(R['wsd'], R['hh'], R)
    rows = [
        ("Risparmio annuo inverter vs vecchio on/off (€, intenso)", f"=ROUND({sea_wo}-{sea_wi},2)", EUR2),
        ("Payback sostituzione vecchio AC → inverter (anni)", f"=ROUND({R['price']}/ROUND({sea_wo}-{sea_wi},2),1)", NUM1),
        ("Costo AC all-in per stagione (acquisto/vita + esercizio)", f"=ROUND({R['price']}/{R['life']}+{sea_wi},2)", EUR2),
        ("Costo all-in AC ÷ ventilatore (quante volte)", f"=ROUND(ROUND({R['price']}/{R['life']}+{sea_wi},2)/{sea_fan},1)", NUM1),
    ]
    headrow(ws, 5, ["Metrica", "Valore", ""])
    for i, (label, formula, fmt) in enumerate(rows):
        rr = 6 + i; put(ws, rr, 1, label, align=LCTR); put(ws, rr, 2, formula, fmt=fmt); put(ws, rr, 3, "")
    put(ws, 11, 1, "Nota: rispetto al solo ventilatore l'AC non si ripaga mai in denaro — si paga il comfort reale.",
        align=LEFT, font=ITAL); ws.merge_cells("A11:C11")
    W(ws, [50, 14, 4])


# ============================================================ 5 Indice gradi (sistemato)
def tab_degree(wb):
    R = _R(); ws = wb.create_sheet(S_DEG); attribution(ws, 3)
    ws["A3"] = "Analisi 5 — Indice costo-freschezza (€ per grado)"; ws["A3"].font = TITLE
    ws.merge_cells("A3:C3")
    eh_fan = f_eh(R['wsd'], R); eh_ac = f_eh(R['wi'], R)
    fan_deg = f"ROUND({eh_fan}/{R['pdc']},4)"; ac_deg = f"ROUND({eh_ac}/{R['adc']},4)"
    ac_eq = f"ROUND({eh_ac}*({R['pdc']}/{R['adc']}),4)"
    rows = [
        ("Ventilatore: € per grado PERCEPITO (€/°C-ora)", f"={fan_deg}", EUR4),
        ("AC inverter: € per grado REALE (€/°C-ora)", f"={ac_deg}", EUR4),
        ("Rapporto AC/ventilatore per grado", f"=ROUND({ac_deg}/{fan_deg},1)", NUM1),
        ("AC inverter: €/ora per -3 °C reali (= effetto percepito ventilatore)", f"={ac_eq}", EUR4),
        ("A pari effetto percepito (-3 °C), ventilatore costa Nx meno", f"=ROUND({ac_eq}/{eh_fan},1)", NUM1),
        ("Ventilatore: °C reali abbattuti", f"={R['frdc']}", NUM1),
        ("Ventilatore: °C percepiti", f"={R['pdc']}", NUM1),
        ("AC: °C reali abbattuti", f"={R['adc']}", NUM1),
    ]
    headrow(ws, 5, ["Metrica", "Valore", ""])
    for i, (label, formula, fmt) in enumerate(rows):
        rr = 6 + i; put(ws, rr, 1, label, align=LCTR); put(ws, rr, 2, formula, fmt=fmt); put(ws, rr, 3, "")
    put(ws, 15, 1, "Onestà: il grado del ventilatore è solo PERCEPITO (0 °C reali); il costo per grado REALE del ventilatore è ∞ (non raffredda l'aria).",
        align=LEFT, font=ITAL); ws.merge_cells("A15:C15")
    W(ws, [52, 14, 4])


# ============================================================ 6 Efficacia
def tab_efficacia(wb):
    R = _R(); ws = wb.create_sheet(S_EFF); attribution(ws, 3)
    ws["A3"] = "Analisi 6 — Efficacia e spazio"; ws["A3"].font = TITLE; ws.merge_cells("A3:C3")
    sea_fan = f_sea(R['wsd'], R['hh'], R); sea_ac = f_sea(R['wi'], R['hh'], R)
    rows = [
        ("Ventilatore: € per m² coperto (stagione, intenso)", f"=ROUND({sea_fan}/{R['fcov']},2)", EUR2),
        ("AC inverter: € per m² servito (stagione, intenso)", f"=ROUND({sea_ac}/{R['acov']},2)", EUR2),
        ("Ventilatore: copertura (m²)", f"={R['fcov']}", "0"),
        ("AC inverter: area servita (m²)", f"={R['acov']}", "0"),
        ("AC: tempo per rinfrescare la stanza (min)", f"={R['atime']}", "0"),
        ("Ventilatore: tempo per rinfrescare l'ARIA (min)", f"={R['ftime']}", "0"),
    ]
    headrow(ws, 5, ["Metrica", "Valore", ""])
    for i, (label, formula, fmt) in enumerate(rows):
        rr = 6 + i; put(ws, rr, 1, label, align=LCTR); put(ws, rr, 2, formula, fmt=fmt); put(ws, rr, 3, "")
    put(ws, 13, 1, "Il ventilatore 'copre' una zona-persona ma abbassa 0 °C l'aria; l'AC raffredda davvero l'intera stanza.",
        align=LEFT, font=ITAL); ws.merge_cells("A13:C13")
    W(ws, [46, 14, 4])


# ============================================================ Dashboard
def dash_formula(key, R):
    days = R['days']; hl = R['hl']; hh = R['hh']
    eh = lambda w: f_eh(R[w], R)
    sea = lambda w, h: f_sea(R[w], h, R)
    sea_p = lambda w, h, sc: f_sea(R[w], h, R, pref=ref(sc))
    M = {
        "headline_number": f"ROUND({sea('wi', hh)}-{sea('wsd', hh)},2)",
        "fan_table_eur_h": eh('wt'), "fan_stand_eur_h": eh('wsd'), "fan_ceil_eur_h": eh('wc'),
        "ac_inv_eur_h": eh('wi'), "ac_onoff_eur_h": eh('wo'),
        "fan_stand_light_season_eur": sea('wsd', hl), "fan_stand_heavy_season_eur": sea('wsd', hh),
        "ac_inv_light_season_eur": sea('wi', hl), "ac_inv_heavy_season_eur": sea('wi', hh),
        "ac_onoff_heavy_season_eur": sea('wo', hh),
        "savings_fan_vs_acinv_heavy_eur": f"ROUND({sea('wi', hh)}-{sea('wsd', hh)},2)",
        "savings_fan_vs_acinv_heavy_pct": f"ROUND((1-{sea('wsd', hh)}/{sea('wi', hh)})*100,1)",
        "acinv_vs_fanstand_hour_ratio": f"ROUND({eh('wi')}/{eh('wsd')},1)",
        "breakeven_acinv_100eur_hours": f"ROUND(100/{eh('wi')}/{days},1)",
        "acinv_vs_onoff_annual_saving_eur": f"ROUND({sea('wo', hh)}-{sea('wi', hh)},2)",
        "payback_inverter_vs_onoff_years": f"ROUND({R['price']}/ROUND({sea('wo', hh)}-{sea('wi', hh)},2),1)",
        "ac_allin_season_eur": f"ROUND({R['price']}/{R['life']}+{sea('wi', hh)},2)",
        "ac_allin_vs_fan_ratio": f"ROUND(ROUND({R['price']}/{R['life']}+{sea('wi', hh)},2)/{sea('wsd', hh)},1)",
        "fan_stand_eur_per_degree": f"ROUND({eh('wsd')}/{R['pdc']},4)",
        "ac_inv_eur_per_degree": f"ROUND({eh('wi')}/{R['adc']},4)",
        "acinv_vs_fan_degree_ratio": f"ROUND(ROUND({eh('wi')}/{R['adc']},4)/ROUND({eh('wsd')}/{R['pdc']},4),1)",
        "ac_inv_eur_h_for_3dc_equiv": f"ROUND({eh('wi')}*({R['pdc']}/{R['adc']}),4)",
        "fan_vs_acequiv_3dc_ratio": f"ROUND(ROUND({eh('wi')}*({R['pdc']}/{R['adc']}),4)/{eh('wsd')},1)",
        "fan_stand_eur_per_m2": f"ROUND({sea('wsd', hh)}/{R['fcov']},2)",
        "ac_inv_eur_per_m2": f"ROUND({sea('wi', hh)}/{R['acov']},2)",
        "ac_inv_season_plow_eur": sea_p('wi', hh, 'p_low'),
        "ac_inv_season_pcrisis_eur": sea_p('wi', hh, 'p_crisis'),
        "fan_stand_season_pcrisis_eur": sea_p('wsd', hh, 'p_crisis'),
        "acinv_crisis_vs_now_extra_eur": f"ROUND({sea_p('wi', hh, 'p_crisis')}-{sea_p('wi', hh, 'p_now')},2)",
        "ac_inv_season_12h_eur": sea('wi', 12), "fan_stand_season_12h_eur": sea('wsd', 12),
        "fan_vs_acinv_hour_cheaper_pct": f"ROUND((1-{eh('wsd')}/{eh('wi')})*100,1)",
        "fan_real_dc_pct_of_ac": f"ROUND({R['frdc']}/{R['adc']}*100,1)",
        "fan_perceived_pct_of_ac_real": f"ROUND({R['pdc']}/{R['adc']}*100,1)",
        "fan_coverage_pct_of_ac": f"ROUND({R['fcov']}/{R['acov']}*100,1)",
        "fan_vs_acequiv_cheaper_pct": f"ROUND((1-{eh('wsd')}/ROUND({eh('wi')}*({R['pdc']}/{R['adc']}),4))*100,1)",
    }
    return M[key]


def fmt_for(key):
    if key.endswith(("_ratio", "_hours", "_years")):
        return NUM1
    if key.endswith("_pct"): return PCT1
    if key.endswith(("_eur_h", "_per_degree", "_equiv")): return EUR4
    return EUR2


def tab_dashboard(wb):
    R = _R(); ws = wb.create_sheet(S_DASH); attribution(ws, 3)
    ws["A3"] = "Dashboard — numeri citabili (specchio di numbers.json)"; ws["A3"].font = TITLE
    ws.merge_cells("A3:C3")
    headrow(ws, 5, ["#", "Chiave", "Valore"])
    for i, key in enumerate(N["dashboard_order"]):
        rr = 6 + i
        put(ws, rr, 1, i + 1, fmt="0")
        put(ws, rr, 2, key, align=LCTR)
        put(ws, rr, 3, f"={dash_formula(key, R)}", fmt=fmt_for(key),
            font=BOLD if key == "headline_number" else None)
    W(ws, [5, 36, 16])


# ============================================================ Grafici
def tab_grafici(wb):
    ws = wb.create_sheet(S_CHART)
    ws["A1"] = "Grafici — costo stagionale per apparecchio e curva costo vs ore/giorno"; ws["A1"].font = TITLE
    # Chart 1: barre €/stagione 8h per apparecchio (da '1-2 Costo' E6:E10, cat A6:A10)
    bar = BarChart(); bar.type = "col"; bar.title = "Costo a stagione (8h) per apparecchio"
    bar.y_axis.title = "€/stagione"; bar.varyColors = True; bar.legend = None
    data = Reference(wb[S_COST], min_col=5, min_row=6, max_row=10)
    cats = Reference(wb[S_COST], min_col=1, min_row=6, max_row=10)
    bar.add_data(data, titles_from_data=False); bar.set_categories(cats)
    bar.height = 9; bar.width = 18
    ws.add_chart(bar, "A3")
    # Chart 2: linee €/stagione vs ore/giorno (da '3 Sweep ore'), 3 serie chiave
    line = LineChart(); line.title = "€/stagione al variare delle ore/giorno"
    line.y_axis.title = "€/stagione"; line.x_axis.title = "Ore/giorno"
    nrow = 5 + len(SWEEP_H)
    cats2 = Reference(wb[S_SWEEP], min_col=1, min_row=6, max_row=nrow)
    # colonne: A ore, B tavolo, C piantana, D soffitto, E ac_inv, F ac_onoff
    for col, color in [(3, GREEN), (5, RED), (6, ORANGE)]:  # piantana, ac_inv, ac_onoff
        s = Series(Reference(wb[S_SWEEP], min_col=col, min_row=5, max_row=nrow), title_from_data=True)
        s.graphicalProperties.line.solidFill = color
        s.graphicalProperties.line.width = 28000
        line.series.append(s)
    line.set_categories(cats2)
    line.height = 9; line.width = 18
    ws.add_chart(line, "A22")


# ============================================================ Fonti
def tab_fonti(wb):
    ws = wb.create_sheet(S_FUE)
    ws["A3"] = "Fonti e assunzioni (input dichiarati)"; ws["A3"].font = TITLE; ws.merge_cells("A3:C3")
    headrow(ws, 5, ["Input", "Valore", "Fonte / assunzione"])
    for i, s in enumerate(N["sources"]):
        rr = 6 + i
        put(ws, rr, 1, s["input"], align=LEFT)
        put(ws, rr, 2, str(s["value"]), align=LEFT)
        put(ws, rr, 3, s["source"], align=LEFT)
    W(ws, [22, 20, 72])


def main():
    wb = Workbook()
    tab_parametri(wb)
    tab_costo(wb)
    tab_sweep(wb)
    tab_scenari(wb)
    tab_ranking(wb)
    tab_payback(wb)
    tab_degree(wb)
    tab_efficacia(wb)
    tab_dashboard(wb)
    tab_grafici(wb)
    tab_fonti(wb)
    wb.save(XLSX)
    print(f"Scritto {XLSX.name} · {len(wb.sheetnames)} fogli: {wb.sheetnames}")


if __name__ == "__main__":
    main()
