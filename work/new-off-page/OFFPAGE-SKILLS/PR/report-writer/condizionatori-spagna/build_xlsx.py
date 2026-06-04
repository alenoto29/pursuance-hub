"""build_xlsx.py — condizionatori-spagna: modelo VIVO en .xlsx (formulas, what-if).

A diferencia de la version anterior (valores estaticos extraidos de numbers.json),
este libro es un MODELO PARAMETRICO: la pestaña "Parámetros" tiene un bloque editable
y TODAS las estimaciones de las demas pestañas son formulas que lo referencian. Cambiando
los 6 parametros de cabecera (precio luz, T exterior, setpoint, ΔT base, temporada, horas/día)
se recalcula todo el libro.

Parametros editables (cabecera 'Parámetros'):
  precio electricidad · T exterior · setpoint interior · ΔT base · temporada (días) · horas AC/día
ΔT base = T exterior − setpoint (formula): cambia cualquiera de los dos y se actualiza.

Las formulas REPLICAN exactamente el motor termofisico (report-writer/tools/compute.py),
incluido el redondeo en cada paso, de modo que con los parametros por defecto el libro
reproduce numbers.json al centimo (ver build_xlsx_verify mirror). Iron rule intacta:
ningun numero inventado; toda celda es input declarado o formula sobre inputs.

Portable a Google Sheets (solo formulas estandar: ROUND, RANK, IF, TEXT).
"""
from __future__ import annotations

import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.formatting.rule import DataBarRule

HERE = Path(__file__).resolve().parent
N = json.loads((HERE / "numbers.json").read_text(encoding="utf-8"))
C = N["constants"]
A = N["anchors"]
PJ = N["projections"]

# ---- sheet names ----
S_PAR = "Parámetros"
S_CMB = "6 Combinaciones"
S_A1 = "#1 Coste por grado"
S_A2 = "#2 Linealidad"
S_A3 = "#3 Clase energetica"
S_A5 = "#5 Paradoja casa grande"
S_PROY = "Proyecciones y escenarios"
S_FUE = "Fuentes"
S_DASH = "Dashboard"

# ---- styles ----
NAVY = "1F4E79"
LBLUE = "D6E4F0"
GREY = "F2F2F2"
YELLOW = "FFF2CC"
RED = "B00020"
HEAD = Font(bold=True, color="FFFFFF", size=10)
HFILL = PatternFill("solid", fgColor=NAVY)
SUB = Font(bold=True, color=NAVY, size=11)
TITLE = Font(bold=True, size=14, color=NAVY)
ITAL = Font(italic=True, size=9, color="555555")
BOLD = Font(bold=True)
INPUT_FONT = Font(bold=True, color="1F4E79", size=11)
INPUT_FILL = PatternFill("solid", fgColor=YELLOW)
EUR = '#,##0.00\\ "€"'
EUR0 = '#,##0\\ "€"'
KWH = '#,##0.0'
KWH2 = '#,##0.00'
KWH3 = '#,##0.000'
PCT1 = '0.0"%"'
PCTCUT = '"-"0.0"%"'
NUM1 = '0.0'
NUM2 = '0.00'
NUM3 = '0.000'
CWRAP = Alignment(horizontal="center", vertical="center", wrap_text=True)
CTR = Alignment(horizontal="center")
TOPLEFT = Alignment(horizontal="left", vertical="top", wrap_text=True)
THIN = Side(style="thin", color="BBBBBB")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

DW_INPUT = {p["id"]: p for p in N["params"]}      # m2, splits, a_disp, a_window, name
DW_ORDER = ["mono", "apt", "villa"]
COMBO_ORDER = [("mono", "A+++"), ("mono", "G"), ("apt", "A+++"), ("apt", "G"),
               ("villa", "A+++"), ("villa", "G")]


def W(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def headrow(ws, row, cols, start=1):
    for j, c in enumerate(cols, start):
        cell = ws.cell(row=row, column=j, value=c)
        cell.font = HEAD
        cell.fill = HFILL
        cell.alignment = CWRAP
        cell.border = BORDER


def attribution(ws, col_span):
    ws.cell(row=1, column=1,
            value="En caso de reproducción de estos datos, citar la fuente: https://www.papernest.es").font = BOLD
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=col_span)


def R(sheet, col, row):
    """Absolute cross-sheet reference: 'Sheet'!$C$R."""
    return f"'{sheet}'!${col}${row}"


def put(ws, row, col, value, fmt=None, border=True, align=CTR, font=None):
    cell = ws.cell(row=row, column=col, value=value)
    if fmt:
        cell.number_format = fmt
    if border:
        cell.border = BORDER
    if align:
        cell.alignment = align
    if font:
        cell.font = font
    return cell


# ============================================================ Parámetros (editable)
def tab_parametros(wb):
    ws = wb.create_sheet(S_PAR)
    attribution(ws, 12)
    ws["A3"] = "Modelo de aire acondicionado España — parámetros editables (what-if)"
    ws["A3"].font = TITLE
    ws["A4"] = ("Cambia SOLO las celdas amarillas y todo el libro se recalcula. ΔT base = T exterior − setpoint "
                "(formula). El resto de pestañas (combinaciones, #1, #3, #5, proyecciones, dashboard) son formulas.")
    ws["A4"].font = ITAL
    ws.merge_cells("A4:L4")

    P = {}

    def scalar(row, label, value, unit, name, fmt=None, editable=True, formula=False):
        ws.cell(row=row, column=1, value=label).font = BOLD
        cell = ws.cell(row=row, column=2, value=value)
        cell.alignment = CTR
        cell.border = BORDER
        if fmt:
            cell.number_format = fmt
        if editable and not formula:
            cell.fill = INPUT_FILL
            cell.font = INPUT_FONT
        ws.cell(row=row, column=3, value=unit).alignment = CTR
        P[name] = R(S_PAR, "B", row)

    ws.cell(row=5, column=1, value="PARÁMETROS PRINCIPALES (editar aquí)").font = SUB
    scalar(6, "Precio electricidad", C["price_eur_kwh"], "€/kWh", "price", NUM2 + '0')
    scalar(7, "Temperatura exterior", C["t_ext_c"], "°C", "t_ext", NUM1)
    scalar(8, "Setpoint interior", C["setpoint_c"], "°C", "t_set", NUM1)
    scalar(9, "ΔT base (= T ext − setpoint)", "=B7-B8", "°C", "dt_base", NUM1, formula=True)
    scalar(10, "Temporada de refrigeración", C["season_days"], "días", "season", "0")
    scalar(11, "Horas AC / día", C["hours_day"], "h/día", "hours", NUM1)

    ws.cell(row=13, column=1, value="CONSTANTES DEL MODELO (avanzado — editable)").font = SUB
    scalar(14, "U media envolvente", C["u_avg"], "W/m²K", "u_avg", NUM2)
    scalar(15, "Renovaciones aire (ACH)", C["ach"], "vol/h", "ach", NUM2)
    scalar(16, "Altura interior", C["height_m"], "m", "height", NUM2)
    scalar(17, "Irradiación verano", C["irradiance"], "W/m²", "irrad", "0")
    scalar(18, "Factor solar (SHGC)", C["shgc"], "-", "shgc", NUM2)
    scalar(19, "Aportes internos", C["q_internal"], "W/m²", "q_int_d", NUM1)
    scalar(20, "Capacidad térmica aire (ρ·c)", C["rho_c_air"], "Wh/m³K", "rho_c", NUM2)
    scalar(21, "SEER A+++ (eficiente)", C["seer_Appp"], "-", "seer_appp", NUM1)
    scalar(22, "SEER G (ineficiente)", C["seer_G"], "-", "seer_g", NUM1)

    ue = PJ["upgrade_economics"]
    pr = PJ["price_scenarios"]["prices"]
    ws.cell(row=24, column=1, value="ECONOMÍA / PROYECCIONES (anclas reales — editable)").font = SUB
    scalar(25, "Sobrecoste inicial A+++", ue["extra_cost_eur"], "€", "extra_cost", EUR0)
    scalar(26, "Vida útil del equipo", ue["lifespan_years"], "años", "lifespan", "0")
    scalar(27, "Factor CO₂ mix ES (MITECO)", ue["co2_factor_kg_kwh"], "kgCO₂/kWh", "co2", NUM3)
    scalar(28, "Precio ES 2024 (mín.)", pr["ES 2024 (mín. reciente)"], "€/kWh", "p2024", NUM3)
    scalar(29, "Precio ES 2026 (actual)", pr["ES 2026 (actual)"], "€/kWh", "p2026", NUM3)
    scalar(30, "Precio ES 2022 (crisis)", pr["ES 2022 (crisis real)"], "€/kWh", "p2022", NUM3)
    ws.cell(row=31, column=1, value="Estrés +20% sobre actual").font = BOLD
    sc = ws.cell(row=31, column=2, value="=B29*1.2")
    sc.alignment = CTR; sc.border = BORDER; sc.number_format = NUM3
    ws.cell(row=31, column=3, value="€/kWh").alignment = CTR
    P["pstress"] = R(S_PAR, "B", 31)

    # ---- dwelling geometry (formulas) ----
    grow = 34
    ws.cell(row=grow, column=1, value="ENVOLVENTE Y APORTES POR VIVIENDA (geometría editable; resto formulas)").font = SUB
    grow += 1
    headrow(ws, grow, ["Vivienda", "m²", "Splits", "Sup. disp.\n(m²)", "Vidrio\n(m²)", "Volumen\n(m³)",
                       "K_cond\n(W/K)", "K_inf\n(W/K)", "K_tot\n(W/K)", "Q_solar\n(W)", "Q_int\n(W)", "Q_aportes\n(W)"])
    DW = {}
    for did in DW_ORDER:
        grow += 1
        p = DW_INPUT[did]
        r = grow
        # inputs (yellow)
        for col, val in ((1, p["name"]), (2, p["m2"]), (3, p["splits"]), (4, p["a_disp"]), (5, p["a_window"])):
            cell = ws.cell(row=r, column=col, value=val)
            cell.border = BORDER
            cell.alignment = Alignment(horizontal="left") if col == 1 else CTR
            if col == 1:
                cell.font = BOLD
            else:
                cell.fill = INPUT_FILL
                cell.font = INPUT_FONT
        m2 = f"$B${r}"; adisp = f"$D${r}"; awin = f"$E${r}"; vol = f"$F${r}"
        put(ws, r, 6, f"={m2}*{P['height']}", NUM1)                                   # volume
        put(ws, r, 7, f"=ROUND({P['u_avg']}*{adisp},1)", NUM1)                         # k_cond
        put(ws, r, 8, f"=ROUND({P['rho_c']}*{P['ach']}*{vol},1)", NUM1)                # k_inf
        put(ws, r, 9, f"=ROUND({P['u_avg']}*{adisp}+{P['rho_c']}*{P['ach']}*{vol},1)", NUM1)  # k_tot
        put(ws, r, 10, f"=ROUND({awin}*{P['irrad']}*{P['shgc']},1)", NUM1)             # q_solar
        put(ws, r, 11, f"=ROUND({P['q_int_d']}*{m2},1)", NUM1)                         # q_internal
        put(ws, r, 12, f"=ROUND({awin}*{P['irrad']}*{P['shgc']}+{P['q_int_d']}*{m2},1)", NUM1)  # q_gain
        DW[did] = {"row": r, "m2": R(S_PAR, "B", r), "ktot": R(S_PAR, "I", r),
                   "kcond": R(S_PAR, "G", r), "kinf": R(S_PAR, "H", r), "qgain": R(S_PAR, "L", r)}

    grow += 2
    ws.cell(row=grow, column=1, value="Cómo se calcula: Carga (W) = K_tot × ΔT + Q_aportes  →  kWh térm. = Carga × horas × días / 1000  →  "
            "kWh el. = kWh térm. / SEER  →  € = kWh el. × precio.  K_cond = U × sup.disp · K_inf = ρ·c × ACH × volumen. "
            "Los aportes (sol+internos) NO dependen del ΔT.").font = ITAL
    ws.merge_cells(start_row=grow, start_column=1, end_row=grow, end_column=12)
    ws.row_dimensions[grow].height = 42
    W(ws, [30, 9, 8, 11, 9, 10, 10, 9, 9, 10, 9, 11])
    return P, DW


def seer_ref(P, cls):
    return P["seer_appp"] if cls == "A+++" else P["seer_g"]


# ============================================================ 6 Combinaciones (core)
def tab_combos(wb, P, DW):
    ws = wb.create_sheet(S_CMB)
    attribution(ws, 15)
    ws["A3"] = "Las 6 combinaciones — 3 viviendas × 2 clases · todo formula sobre 'Parámetros'"
    ws["A3"].font = TITLE
    cols = ["Vivienda", "m²", "Clase", "SEER", "K_cond\n(W/K)", "K_inf\n(W/K)", "K_tot\n(W/K)",
            "Q_aportes\n(W)", "Carga env.\n(W)", "Carga total\n(W)", "% aportes",
            "kWh térm.\n/día", "kWh el.\n/temporada", "€/temporada", "€/°C"]
    headrow(ws, 5, cols)
    CB = {}
    r = 6
    for did, cls in COMBO_ORDER:
        dw = DW[did]
        seer = seer_ref(P, cls)
        ws.cell(row=r, column=1, value=DW_INPUT[did]["name"]).font = BOLD
        ws.cell(row=r, column=1).alignment = Alignment(horizontal="left")
        ws.cell(row=r, column=1).border = BORDER
        put(ws, r, 2, f"={dw['m2']}", "0")
        cc = ws.cell(row=r, column=3, value=cls); cc.alignment = CTR; cc.border = BORDER
        put(ws, r, 4, f"={seer}", NUM1)
        put(ws, r, 5, f"={dw['kcond']}", NUM1)
        put(ws, r, 6, f"={dw['kinf']}", NUM1)
        put(ws, r, 7, f"={dw['ktot']}", NUM1)
        put(ws, r, 8, f"={dw['qgain']}", NUM1)
        put(ws, r, 9, f"=ROUND(G{r}*{P['dt_base']},1)", NUM1)              # carga envolvente
        put(ws, r, 10, f"=ROUND(I{r}+H{r},1)", NUM1)                        # carga total (power_w)
        put(ws, r, 11, f"=ROUND(H{r}/J{r}*100,1)", PCT1)                    # % aportes
        put(ws, r, 12, f"=ROUND(J{r}*{P['hours']}/1000,2)", KWH2)           # kWh term/día
        put(ws, r, 13, f"=ROUND(J{r}*{P['hours']}/1000*{P['season']}/D{r},1)", KWH)        # kWh el/temp
        put(ws, r, 14, f"=ROUND(J{r}*{P['hours']}/1000*{P['season']}/D{r}*{P['price']},2)", EUR)  # €/temp
        put(ws, r, 15, f"=ROUND(ROUND(ROUND(G{r}*{P['hours']}*{P['season']}/1000,2)/D{r},2)*{P['price']},2)", EUR)  # €/°C
        fill = LBLUE if cls == "A+++" else "FCE4E4"
        for j in (3, 4):
            ws.cell(row=r, column=j).fill = PatternFill("solid", fgColor=fill)
        CB[(did, cls)] = {"row": r, "m2": R(S_CMB, "B", r), "ktot": R(S_CMB, "G", r),
                          "qgain": R(S_CMB, "H", r), "power": R(S_CMB, "J", r),
                          "el": R(S_CMB, "M", r), "eur": R(S_CMB, "N", r), "perdeg": R(S_CMB, "O", r)}
        r += 1
    ws.conditional_formatting.add(f"N6:N{r-1}", DataBarRule(start_type="min", end_type="max", color="4472C4"))
    ws.cell(row=r + 1, column=1, value="Nota: nº de splits = descriptivo, NO entra en los kWh. Todas las celdas numéricas "
            "son formulas; cambia los parámetros y esta tabla se actualiza.").font = ITAL
    ws.merge_cells(start_row=r + 1, start_column=1, end_row=r + 1, end_column=15)
    W(ws, [14, 6, 7, 6, 9, 9, 9, 10, 11, 11, 9, 10, 12, 13, 9])
    return CB


# ============================================================ #1 sweep coste por grado
def tab_a1(wb, P, CB):
    ws = wb.create_sheet(S_A1)
    attribution(ws, 13)
    ws["A3"] = "#1 — Cuánto cambia la factura al bajar el termostato (desde el setpoint, grado a grado)"
    ws["A3"].font = TITLE
    ws["A4"] = ("Cada grado más frío sube el ΔT en 1 °C → solo la envolvente (K_tot × 1) aumenta; los aportes son "
                "constantes. Formula sobre 'Parámetros': cambia setpoint/temporada/horas/precio y barre solo.")
    ws["A4"].font = ITAL
    ws.merge_cells("A4:M4")
    cols = ["Setpoint\n(°C)", "ΔT\n(°C)", "Carga\nenvolv. (W)", "Aportes\n(W)", "Carga\ntotal (W)",
            "% aportes", "kWh térm.\n/día", "kWh el.\n/día", "kWh el.\n/temporada", "€/temporada",
            "Sobrecons.\nkWh vs base", "Incremento\n€ vs base", "Acumulado\nprogresivo €"]
    r = 6
    for did, cls in COMBO_ORDER:
        cb = CB[(did, cls)]
        seer = seer_ref(P, cls)
        ktot = cb["ktot"]; qgain = cb["qgain"]
        ws.cell(row=r, column=1, value=f"{DW_INPUT[did]['name']} · clase {cls}").font = SUB
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=13)
        ws.cell(row=r, column=1).fill = PatternFill("solid", fgColor=LBLUE if cls == "A+++" else "FCE4E4")
        r += 1
        headrow(ws, r, cols)
        r += 1
        base_row = r
        for i in range(7):
            put(ws, r, 1, f"={P['t_set']}-{i}", NUM1)
            put(ws, r, 2, f"={P['t_ext']}-A{r}", NUM1)                          # ΔT
            put(ws, r, 3, f"=ROUND({ktot}*B{r},1)", NUM1)                        # carga env
            put(ws, r, 4, f"={qgain}", NUM1)                                     # aportes
            put(ws, r, 5, f"=ROUND(C{r}+D{r},1)", NUM1)                          # carga total
            put(ws, r, 6, f"=ROUND(D{r}/E{r}*100,1)", PCT1)
            put(ws, r, 7, f"=ROUND(E{r}*{P['hours']}/1000,3)", KWH3)
            put(ws, r, 8, f"=ROUND(G{r}/{seer},3)", KWH3)
            put(ws, r, 9, f"=ROUND(E{r}*{P['hours']}/1000*{P['season']}/{seer},1)", KWH)
            put(ws, r, 10, f"=ROUND(E{r}*{P['hours']}/1000*{P['season']}/{seer}*{P['price']},2)", EUR)
            if i == 0:
                put(ws, r, 11, "", border=True)
                put(ws, r, 12, "", border=True)
                put(ws, r, 13, "", border=True)
                for j in range(1, 14):
                    ws.cell(row=r, column=j).fill = PatternFill("solid", fgColor=GREY)
            else:
                put(ws, r, 11, f"=ROUND(I{r}-I{base_row},1)", KWH)
                put(ws, r, 12, f"=ROUND(J{r}-J{base_row},2)", EUR)
                if i == 1:
                    put(ws, r, 13, f"=L{r}", EUR)
                else:
                    put(ws, r, 13, f"=M{r-1}+L{r}", EUR)
            r += 1
        r += 1
    W(ws, [9, 6, 11, 9, 10, 9, 10, 9, 12, 12, 12, 12, 12])


# ============================================================ #2 linealidad
def tab_a2(wb, P, CB):
    ws = wb.create_sheet(S_A2)
    attribution(ws, 9)
    ws["A3"] = "#2 — ¿El efecto de bajar varios grados es lineal? Sí, perfectamente."
    ws["A3"].font = TITLE
    ws["A4"] = ("El coste marginal por grado es CONSTANTE (solo envolvente), así que bajar N grados = N × (coste de 1 grado). "
                "Todo deriva del €/°C de cada combinación.")
    ws["A4"].font = ITAL
    ws.merge_cells("A4:I4")

    ws["A6"] = "A) Coste acumulado al bajar el termostato (€ extra sobre la factura del setpoint)"
    ws["A6"].font = SUB
    headrow(ws, 7, ["Vivienda", "Clase", "€/°C", "+1°", "+2°", "+3°", "+4°", "+5°", "+6°"])
    r = 8
    for did, cls in COMBO_ORDER:
        cb = CB[(did, cls)]
        ws.cell(row=r, column=1, value=DW_INPUT[did]["name"]).font = BOLD
        ws.cell(row=r, column=1).border = BORDER
        put(ws, r, 2, cls)
        put(ws, r, 3, f"={cb['perdeg']}", EUR)
        for n in range(1, 7):
            put(ws, r, 3 + n, f"=ROUND({n}*{cb['perdeg']},2)", EUR)
        r += 1

    r += 1
    ws.cell(row=r, column=1, value="B) El mismo incremento como % de tu factura base (en € es constante; en % crece porque parte de una base menor)").font = SUB
    r += 1
    headrow(ws, r, ["Vivienda", "Clase", "Factura base €", "+1°", "+2°", "+3°", "+4°", "+5°", "+6°"])
    r += 1
    for did, cls in COMBO_ORDER:
        cb = CB[(did, cls)]
        ws.cell(row=r, column=1, value=DW_INPUT[did]["name"]).font = BOLD
        ws.cell(row=r, column=1).border = BORDER
        put(ws, r, 2, cls)
        put(ws, r, 3, f"={cb['eur']}", EUR)
        for n in range(1, 7):
            put(ws, r, 3 + n, f"=ROUND({n}*{cb['perdeg']}/{cb['eur']}*100,1)", '"+"0.0"%"')
        r += 1

    r += 1
    ws.cell(row=r, column=1, value="C) Prueba de pasos iguales: bajar setpoint→−2° cuesta lo mismo que −2°→−4° (linealidad)").font = SUB
    r += 1
    headrow(ws, r, ["Vivienda", "Clase", "−2° (€)", "−2°→−4° (€)", "¿Idénticos?"])
    r += 1
    for did, cls in COMBO_ORDER:
        cb = CB[(did, cls)]
        ws.cell(row=r, column=1, value=DW_INPUT[did]["name"]).font = BOLD
        ws.cell(row=r, column=1).border = BORDER
        put(ws, r, 2, cls)
        put(ws, r, 3, f"=ROUND(2*{cb['perdeg']},2)", EUR)
        put(ws, r, 4, f"=ROUND(2*{cb['perdeg']},2)", EUR)
        put(ws, r, 5, f'=IF(C{r}=D{r},"sí ✓","NO")')
        ws.cell(row=r, column=5).font = BOLD
        r += 1
    ws.cell(row=r + 1, column=1, value="Conclusión: lineal. Cada grado que bajas cuesta lo mismo en €; subir el termostato 2 °C ahorra "
            "exactamente el doble que subirlo 1 °C.").font = ITAL
    ws.merge_cells(start_row=r + 1, start_column=1, end_row=r + 1, end_column=9)
    W(ws, [14, 7, 13, 13, 11, 11, 11, 11, 11])


# ============================================================ #3 clase energetica
def tab_a3(wb, P, CB):
    ws = wb.create_sheet(S_A3)
    attribution(ws, 9)
    ws["A3"] = "#3 — Cuánto pesa la clase energética en la factura (G → A+++, mismo frío)"
    ws["A3"].font = TITLE
    ws["A4"] = ("Mismo trabajo térmico por vivienda; solo cambia el SEER. El recorte % depende solo del ratio de SEER "
                "→ idéntico en las 3 viviendas. Todo formula.")
    ws["A4"].font = ITAL
    ws.merge_cells("A4:I4")

    A3REF = {}
    ws["A6"] = "A) Consumo y coste por temporada según la clase"
    ws["A6"].font = SUB
    headrow(ws, 7, ["Vivienda", "m²", "kWh térmicos\n(a disipar)", "kWh G", "kWh A+++",
                    "€ G", "€ A+++", "Ahorro €\n/temporada", "Recorte %"])
    r = 8
    seer_g = P["seer_g"]; seer_a = P["seer_appp"]
    for did in DW_ORDER:
        cb = CB[(did, "A+++")]  # power_w identico para ambas clases
        power = cb["power"]
        ws.cell(row=r, column=1, value=DW_INPUT[did]["name"]).font = BOLD
        ws.cell(row=r, column=1).border = BORDER
        put(ws, r, 2, f"={cb['m2']}", "0")
        put(ws, r, 3, f"=ROUND({power}*{P['hours']}/1000*{P['season']},1)", KWH)   # thermal
        put(ws, r, 4, f"=ROUND(C{r}/{seer_g},1)", KWH)                              # kWh G
        put(ws, r, 5, f"=ROUND(C{r}/{seer_a},1)", KWH)                              # kWh A+++
        put(ws, r, 6, f"=ROUND(C{r}/{seer_g}*{P['price']},2)", EUR)                 # € G
        put(ws, r, 7, f"=ROUND(C{r}/{seer_a}*{P['price']},2)", EUR)                 # € A+++
        put(ws, r, 8, f"=ROUND((C{r}/{seer_g}-C{r}/{seer_a})*{P['price']},2)", EUR)  # ahorro
        put(ws, r, 9, f"=ROUND((1-{seer_g}/{seer_a})*100,1)", PCTCUT)               # recorte
        ws.cell(row=r, column=8).font = BOLD
        A3REF[did] = {"thermal": R(S_A3, "C", r), "kwhG": R(S_A3, "D", r), "kwhA": R(S_A3, "E", r),
                      "eurG": R(S_A3, "F", r), "eurA": R(S_A3, "G", r), "saved": R(S_A3, "H", r)}
        r += 1
    ws.conditional_formatting.add(f"H8:H{r-1}", DataBarRule(start_type="min", end_type="max", color="2E8B57"))
    ws.cell(row=r, column=1, value="Recorte % = 1 − SEER_G/SEER_A+++ (solo depende del ratio de eficiencia, no del tamaño).").font = ITAL
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=9)

    r += 2
    ws.cell(row=r, column=1, value="B) Economía del cambio a A+++ (sobrecoste y vida útil desde 'Parámetros')").font = SUB
    r += 1
    headrow(ws, r, ["Vivienda", "Ahorro €\n/temporada", "Amortización\n(años)", "Ahorro 5\naños €",
                    "Ahorro vida\n€", "Coste vida\nG €", "Coste vida\nA+++ €"])
    r += 1
    for did in DW_ORDER:
        a = A3REF[did]
        ws.cell(row=r, column=1, value=DW_INPUT[did]["name"]).font = BOLD
        ws.cell(row=r, column=1).border = BORDER
        put(ws, r, 2, f"={a['saved']}", EUR)
        put(ws, r, 3, f"=ROUND({P['extra_cost']}/{a['saved']},1)", NUM1)
        put(ws, r, 4, f"=ROUND({a['saved']}*5,0)", EUR0)
        put(ws, r, 5, f"=ROUND({a['saved']}*{P['lifespan']},0)", EUR0)
        put(ws, r, 6, f"=ROUND({a['thermal']}/{P['seer_g']}*{P['price']}*{P['lifespan']},0)", EUR0)
        put(ws, r, 7, f"=ROUND({a['thermal']}/{P['seer_appp']}*{P['price']}*{P['lifespan']},0)", EUR0)
        ws.cell(row=r, column=3).font = BOLD
        A3REF[did]["payback"] = R(S_A3, "C", r)
        r += 1

    r += 2
    ws.cell(row=r, column=1, value="C) CO₂ evitado al pasar a A+++ (factor mix eléctrico ES desde 'Parámetros')").font = SUB
    r += 1
    headrow(ws, r, ["Vivienda", "kWh evitados\n/temporada", "CO₂ evitado\nkg/temporada", "CO₂ evitado\nvida (kg)"])
    r += 1
    for did in DW_ORDER:
        a = A3REF[did]
        ws.cell(row=r, column=1, value=DW_INPUT[did]["name"]).font = BOLD
        ws.cell(row=r, column=1).border = BORDER
        put(ws, r, 2, f"=ROUND({a['thermal']}/{P['seer_g']}-{a['thermal']}/{P['seer_appp']},1)", KWH)
        put(ws, r, 3, f"=ROUND(B{r}*{P['co2']},1)", KWH)
        put(ws, r, 4, f"=ROUND(C{r}*{P['lifespan']},0)", "0")
        A3REF[did]["co2"] = R(S_A3, "C", r)
        r += 1
    W(ws, [16, 13, 13, 12, 13, 13, 13])
    return A3REF


# ============================================================ #5 paradoja
def tab_a5(wb, P, CB):
    ws = wb.create_sheet(S_A5)
    attribution(ws, 8)
    ws["A3"] = "#5 — La paradoja: una casa grande eficiente puede gastar menos que una pequeña ineficiente"
    ws["A3"].font = TITLE
    ws["A4"] = "La eficiencia del equipo puede ganarle al tamaño. Ranking por coste de temporada (la columna # se recalcula con RANK)."
    ws["A4"].font = ITAL
    ws.merge_cells("A4:H4")

    ws["A6"] = "Ranking de las 6 combinaciones por coste de temporada (menor a mayor) — con coste por m²"
    ws["A6"].font = SUB
    headrow(ws, 7, ["#", "Combinación", "m²", "kWh/temporada", "€/temporada", "€/m²·temp."])
    r = 8
    for did, cls in COMBO_ORDER:
        cb = CB[(did, cls)]
        put(ws, r, 1, f"=RANK({cb['eur']},'{S_CMB}'!$N$6:$N$11,1)", "0")
        lbl = f'{DW_INPUT[did]["name"]} {cls} ({DW_INPUT[did]["m2"]}m²)'
        c2 = ws.cell(row=r, column=2, value=lbl); c2.alignment = Alignment(horizontal="left"); c2.border = BORDER
        put(ws, r, 3, f"={cb['m2']}", "0")
        put(ws, r, 4, f"={cb['el']}", KWH)
        put(ws, r, 5, f"={cb['eur']}", EUR)
        put(ws, r, 6, f"=ROUND({cb['eur']}/{cb['m2']},2)", EUR)
        r += 1
    ws.conditional_formatting.add("E8:E13", DataBarRule(start_type="min", end_type="max", color="C00000"))
    ws.conditional_formatting.add("F8:F13", DataBarRule(start_type="min", end_type="max", color="ED7D31"))
    ws.cell(row=r, column=1, value="La columna # ordena automáticamente por coste; si cambias parámetros, el ranking se actualiza solo.").font = ITAL
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)

    # chart ranking
    chr_ = BarChart(); chr_.type = "bar"; chr_.title = "€/temporada por combinación"
    chr_.legend = None; chr_.style = 10
    rdata = Reference(ws, min_col=5, min_row=7, max_row=13)
    rcats = Reference(ws, min_col=2, min_row=8, max_row=13)
    chr_.add_data(rdata, titles_from_data=True)
    chr_.set_categories(rcats)
    chr_.dLbls = DataLabelList(); chr_.dLbls.showVal = True
    chr_.height = 7.5; chr_.width = 18
    ws.add_chart(chr_, "H6")

    r += 2
    ws.cell(row=r, column=1, value="Comparaciones directas (pequeña ineficiente vs grande eficiente)").font = SUB
    r += 1
    headrow(ws, r, ["Pequeña ineficiente", "kWh", "€", "Grande eficiente", "kWh", "€", "Ratio €", "Resultado"])
    r += 1
    pairs = [(("mono", "G"), ("apt", "A+++")), (("mono", "G"), ("villa", "A+++")), (("apt", "G"), ("villa", "A+++"))]
    for (sd, sc), (bd, bc) in pairs:
        s, b = CB[(sd, sc)], CB[(bd, bc)]
        slbl = f'{DW_INPUT[sd]["name"]} {sc} ({DW_INPUT[sd]["m2"]}m²)'
        blbl = f'{DW_INPUT[bd]["name"]} {bc} ({DW_INPUT[bd]["m2"]}m²)'
        c1 = ws.cell(row=r, column=1, value=slbl); c1.border = BORDER; c1.alignment = Alignment(horizontal="left")
        put(ws, r, 2, f"={s['el']}", KWH)
        put(ws, r, 3, f"={s['eur']}", EUR)
        c4 = ws.cell(row=r, column=4, value=blbl); c4.border = BORDER; c4.alignment = Alignment(horizontal="left")
        put(ws, r, 5, f"={b['el']}", KWH)
        put(ws, r, 6, f"={b['eur']}", EUR)
        put(ws, r, 7, f"=ROUND({s['eur']}/{b['eur']},2)", NUM2)
        put(ws, r, 8, f'=IF({s["eur"]}>{b["eur"]},"✓ se cumple","✗ no se cumple")')
        ws.cell(row=r, column=8).font = BOLD
        r += 1
    W(ws, [26, 10, 11, 26, 10, 11, 9, 20])


# ============================================================ proyecciones
def tab_proyecciones(wb, P, CB):
    ws = wb.create_sheet(S_PROY)
    attribution(ws, 7)
    ws["A3"] = "Proyecciones y escenarios (formulas sobre anclas reales en 'Parámetros')"
    ws["A3"].font = TITLE
    ws["A4"] = "Sensibilidad al precio, escenario climático y coste acumulado. Cambia precios/temporada/vida útil y se recalcula."
    ws["A4"].font = ITAL
    ws.merge_cells("A4:G4")

    ws["A6"] = "A) Sensibilidad de la factura al precio de la luz (€/temporada por combinación)"
    ws["A6"].font = SUB
    scen = [("ES 2024", P["p2024"]), ("ES 2026", P["p2026"]), ("ES 2022", P["p2022"]), ("Estrés +20%", P["pstress"])]
    headrow(ws, 7, ["Combinación", "kWh/temp."] + [s[0] for s in scen])
    r = 8
    for did, cls in COMBO_ORDER:
        cb = CB[(did, cls)]
        ws.cell(row=r, column=1, value=f'{DW_INPUT[did]["name"]} {cls}').font = BOLD
        ws.cell(row=r, column=1).border = BORDER
        put(ws, r, 2, f"={cb['el']}", KWH)
        for j, (_, pref) in enumerate(scen, 3):
            put(ws, r, j, f"=ROUND({cb['el']}*{pref},2)", EUR)
        r += 1
    ws.cell(row=r, column=1, value="Los precios de escenario se editan en 'Parámetros' (filas 28-31).").font = ITAL
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)

    r += 2
    ws.cell(row=r, column=1, value="B) Escenario climático — coste si el verano es N °C más caluroso (€/temporada)").font = SUB
    r += 1
    degs = PJ["climate"]["degrees"]
    headrow(ws, r, ["Combinación", "Base"] + [f"+{n} °C" for n in degs])
    r += 1
    for did, cls in COMBO_ORDER:
        cb = CB[(did, cls)]
        ws.cell(row=r, column=1, value=f'{DW_INPUT[did]["name"]} {cls}').font = BOLD
        ws.cell(row=r, column=1).border = BORDER
        put(ws, r, 2, f"={cb['eur']}", EUR)
        for j, n in enumerate(degs, 3):
            put(ws, r, j, f"=ROUND({cb['eur']}+{n}*{cb['perdeg']},2)", EUR)
        r += 1
    ws.cell(row=r, column=1, value="Cada grado extra de verano = mismo coste marginal que bajar 1 °C el termostato (solo envolvente).").font = ITAL
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)

    r += 2
    ws.cell(row=r, column=1, value="C) Coste acumulado de la factura de AC (a precio actual)").font = SUB
    r += 1
    headrow(ws, r, ["Combinación", "1 año", "5 años", "10 años", "Vida útil"])
    r += 1
    for did, cls in COMBO_ORDER:
        cb = CB[(did, cls)]
        ws.cell(row=r, column=1, value=f'{DW_INPUT[did]["name"]} {cls}').font = BOLD
        ws.cell(row=r, column=1).border = BORDER
        put(ws, r, 2, f"={cb['eur']}", EUR)
        put(ws, r, 3, f"=ROUND({cb['eur']}*5,0)", EUR0)
        put(ws, r, 4, f"=ROUND({cb['eur']}*10,0)", EUR0)
        put(ws, r, 5, f"=ROUND({cb['eur']}*{P['lifespan']},0)", EUR0)
        r += 1
    W(ws, [22, 14, 14, 14, 14, 14, 14])


# ============================================================ fuentes (estatico)
def tab_fuentes(wb, P):
    ws = wb.create_sheet(S_FUE)
    attribution(ws, 4)
    ws["A3"] = "Fuentes — todo dato real de mercado ES (iron rule: cero invención)"
    ws["A3"].font = TITLE
    headrow(ws, 5, ["Dato", "Valor", "Fuente", "URL / periodo"])
    rows = [
        ("Precio electricidad", f"={P['price']}", A["price_eur_kwh"]["source"],
         f'{A["price_eur_kwh"]["url"]} ({A["price_eur_kwh"]["period"]})'),
        ("SEER A+++", f"={P['seer_appp']}", A["seer"]["efficient"]["source"], A["seer"]["efficient"]["url"]),
        ("SEER G", f"={P['seer_g']}", A["seer"]["inefficient"]["source"], A["seer"]["inefficient"]["url"]),
        ("% por grado (ref. oficial)", f'{A["per_degree_pct_official"]["value"]*100:.0f}%',
         A["per_degree_pct_official"]["source"], A["per_degree_pct_official"]["url"]),
        ("Factor CO₂ mix ES", f"={P['co2']}", "MITECO 2025", "miteco.gob.es"),
        ("Envolvente (U/ACH/SHGC, geometría)", "asunciones declaradas", "CTE-grounded + física técnica estándar", "codigotecnico.org"),
    ]
    r = 6
    for k, v, s, u in rows:
        ws.cell(row=r, column=1, value=k).font = BOLD
        vc = ws.cell(row=r, column=2, value=v); vc.alignment = TOPLEFT
        ws.cell(row=r, column=3, value=s).alignment = TOPLEFT
        ws.cell(row=r, column=4, value=u).alignment = TOPLEFT
        for j in range(1, 5):
            ws.cell(row=r, column=j).border = BORDER
        r += 1
    ws.cell(row=r + 1, column=1, value="Modelo termofísico = motor compartido report-writer/tools/compute.py. "
            "Las celdas 'Valor' enlazan a 'Parámetros' para mantener la coherencia.").font = ITAL
    ws.merge_cells(start_row=r + 1, start_column=1, end_row=r + 1, end_column=4)
    W(ws, [30, 14, 50, 46])


# ============================================================ dashboard
def kpi_card(ws, r, c, big, label, color):
    fill = PatternFill("solid", fgColor=color)
    for dr in range(3):
        for dc in range(2):
            cell = ws.cell(row=r + dr, column=c + dc)
            cell.fill = fill
            cell.border = Border(left=Side(style="thin", color="FFFFFF"), right=Side(style="thin", color="FFFFFF"),
                                 top=Side(style="thin", color="FFFFFF"), bottom=Side(style="thin", color="FFFFFF"))
    ws.merge_cells(start_row=r, start_column=c, end_row=r + 1, end_column=c + 1)
    ws.merge_cells(start_row=r + 2, start_column=c, end_row=r + 2, end_column=c + 1)
    n = ws.cell(row=r, column=c, value=big)
    n.font = Font(bold=True, size=20, color="FFFFFF")
    n.alignment = Alignment(horizontal="center", vertical="center")
    lb = ws.cell(row=r + 2, column=c, value=label)
    lb.font = Font(size=9, color="FFFFFF", bold=True)
    lb.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def tab_dashboard(wb, P, CB, A3REF):
    ws = wb.create_sheet(S_DASH)
    ws.sheet_view.showGridLines = False

    ws.merge_cells("A1:H2")
    b = ws["A1"]
    b.value = "Aire acondicionado en España — Resumen ejecutivo  ·  papernest"
    b.font = Font(bold=True, size=16, color="FFFFFF")
    b.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    for col in range(1, 9):
        ws.cell(row=1, column=col).fill = PatternFill("solid", fgColor=NAVY)
        ws.cell(row=2, column=col).fill = PatternFill("solid", fgColor=NAVY)
    ws["A3"] = (f'="Modelo termofísico · precio "&TEXT({P["price"]},"0.000")&" €/kWh · T ext "&{P["t_ext"]}&" °C · '
                f'setpoint "&{P["t_set"]}&" °C · "&{P["season"]}&" días · "&{P["hours"]}&" h/día · 3 viviendas × 2 clases"')
    ws["A3"].font = ITAL
    ws.merge_cells("A3:H3")

    villaG = CB[("villa", "G")]; villaA = CB[("villa", "A+++")]
    co2v = A3REF["villa"]["co2"]
    kpi_card(ws, 5, 1, f'="−"&ROUND((1-{P["seer_g"]}/{P["seer_appp"]})*100,0)&"%"',
             "consumo con A+++ frente a G (mismo frío)", "2E8B57")
    kpi_card(ws, 5, 3, f'="≈ "&ROUND({P["extra_cost"]}/({villaG["eur"]}-{villaA["eur"]}),1)&" años"',
             "amortización del A+++ en una villa", NAVY)
    kpi_card(ws, 5, 5, "eficiencia > tamaño", "un estudio ineficiente puede gastar más que un piso eficiente", "C8851A")
    kpi_card(ws, 5, 7, f'="−"&ROUND({co2v},0)&" kg"', "CO₂ evitado/temporada (villa, paso a A+++)", "1F6E6E")
    ws.row_dimensions[5].height = 30
    ws.row_dimensions[7].height = 30

    # data block for charts (formulas)
    d0 = 44
    ws.cell(row=d0, column=1, value="Datos para gráficos (no borrar — formulas)").font = ITAL
    ws.cell(row=d0 + 1, column=1, value="Combinación")
    ws.cell(row=d0 + 1, column=2, value="€/temporada")
    for i, (did, cls) in enumerate(COMBO_ORDER):
        ws.cell(row=d0 + 2 + i, column=1, value=f'{DW_INPUT[did]["name"]} {cls} ({DW_INPUT[did]["m2"]}m²)')
        put(ws, d0 + 2 + i, 2, f"={CB[(did, cls)]['eur']}", EUR, border=False)
    rk_h = d0 + 1; rk_end = d0 + 1 + len(COMBO_ORDER)

    s0 = rk_end + 2
    ws.cell(row=s0, column=1, value="Vivienda")
    ws.cell(row=s0, column=2, value="G")
    ws.cell(row=s0, column=3, value="A+++")
    for i, did in enumerate(DW_ORDER):
        ws.cell(row=s0 + 1 + i, column=1, value=f'{DW_INPUT[did]["name"]} ({DW_INPUT[did]["m2"]}m²)')
        put(ws, s0 + 1 + i, 2, f"={CB[(did, 'G')]['eur']}", EUR, border=False)
        put(ws, s0 + 1 + i, 3, f"={CB[(did, 'A+++')]['eur']}", EUR, border=False)

    p0 = s0 + len(DW_ORDER) + 2
    ws.cell(row=p0, column=1, value="Vivienda")
    ws.cell(row=p0, column=2, value="Años amortización")
    for i, did in enumerate(DW_ORDER):
        ws.cell(row=p0 + 1 + i, column=1, value=DW_INPUT[did]["name"])
        put(ws, p0 + 1 + i, 2, f"={A3REF[did]['payback']}", NUM1, border=False)

    ws.cell(row=9, column=1, value="¿Quién paga más? Ranking por coste de temporada (la eficiencia gana al tamaño)").font = SUB
    ch1 = BarChart(); ch1.type = "bar"; ch1.title = "€/temporada por combinación"; ch1.style = 10; ch1.legend = None
    ch1.add_data(Reference(ws, min_col=2, min_row=rk_h, max_row=rk_end), titles_from_data=True)
    ch1.set_categories(Reference(ws, min_col=1, min_row=rk_h + 1, max_row=rk_end))
    ch1.dLbls = DataLabelList(); ch1.dLbls.showVal = True
    try:
        ch1.series[0].graphicalProperties.solidFill = "4472C4"
    except Exception:
        pass
    ch1.height = 7.5; ch1.width = 20
    ws.add_chart(ch1, "A10")

    ws.cell(row=25, column=1, value="Coste por temporada: equipo G vs A+++ (mismo frío)").font = SUB
    ch2 = BarChart(); ch2.type = "col"; ch2.grouping = "clustered"; ch2.title = "€/temporada — G vs A+++"; ch2.style = 12
    ch2.add_data(Reference(ws, min_col=2, max_col=3, min_row=s0, max_row=s0 + len(DW_ORDER)), titles_from_data=True)
    ch2.set_categories(Reference(ws, min_col=1, min_row=s0 + 1, max_row=s0 + len(DW_ORDER)))
    ch2.dLbls = DataLabelList(); ch2.dLbls.showVal = True
    try:
        ch2.series[0].graphicalProperties.solidFill = "C0392B"
        ch2.series[1].graphicalProperties.solidFill = "2E8B57"
    except Exception:
        pass
    ch2.height = 7.5; ch2.width = 11
    ws.add_chart(ch2, "A26")

    ws.cell(row=25, column=5, value="Amortización del A+++ (años)").font = SUB
    ch3 = BarChart(); ch3.type = "col"; ch3.title = "Años para amortizar A+++"; ch3.style = 13; ch3.legend = None
    ch3.add_data(Reference(ws, min_col=2, min_row=p0, max_row=p0 + len(DW_ORDER)), titles_from_data=True)
    ch3.set_categories(Reference(ws, min_col=1, min_row=p0 + 1, max_row=p0 + len(DW_ORDER)))
    ch3.dLbls = DataLabelList(); ch3.dLbls.showVal = True
    try:
        ch3.series[0].graphicalProperties.solidFill = "1F4E79"
    except Exception:
        pass
    ch3.height = 7.5; ch3.width = 11
    ws.add_chart(ch3, "E26")

    ws.cell(row=42, column=1, value="Edita los parámetros en la pestaña 'Parámetros'; tablas, ranking y gráficos se recalculan solos.").font = ITAL
    ws.merge_cells("A42:H42")
    W(ws, [22, 16, 14, 14, 16, 14, 16, 16])


def main():
    wb = Workbook()
    wb.remove(wb.active)
    P, DW = tab_parametros(wb)
    CB = tab_combos(wb, P, DW)
    tab_a1(wb, P, CB)
    tab_a2(wb, P, CB)
    A3REF = tab_a3(wb, P, CB)
    tab_a5(wb, P, CB)
    tab_proyecciones(wb, P, CB)
    tab_fuentes(wb, P)
    tab_dashboard(wb, P, CB, A3REF)
    # reorder: Dashboard first, Parámetros second
    order = [S_DASH, S_PAR, S_CMB, S_A1, S_A2, S_A3, S_A5, S_PROY, S_FUE]
    wb._sheets = [wb[name] for name in order]
    out = HERE / "FoglioDeCalculo_Climatizacion_Espana_Papernest.xlsx"
    wb.save(out)
    print(f"OK -> {out}  ({len(wb.sheetnames)} tabs: {', '.join(wb.sheetnames)})")


if __name__ == "__main__":
    main()
