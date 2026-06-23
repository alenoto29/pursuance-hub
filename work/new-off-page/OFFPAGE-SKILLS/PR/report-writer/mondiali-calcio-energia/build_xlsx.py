"""build_xlsx.py — mondiali-calcio-energia: modello VIVO in .xlsx (formulas, what-if).

Presents all energy computations as live formulas referencing the 'Parametri' sheet.
Includes a 'Spiegazione' column for each calculation row in all sheets.
Produces topic_analysis.xlsx.
"""
from __future__ import annotations

import json
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
N = json.loads((HERE / "numbers.json").read_text(encoding="utf-8"))
C = N["constants"]
A = N["sources"]

# ---- sheet names ----
S_DASH = "Dashboard"
S_PAR = "Parametri"
S_ILL = "Illuminazione"
S_SCR = "Schermi"
S_TOT = "Totali Match"
S_CO2 = "CO2 Footprint"
S_FUE = "Fuentes"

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
KWH = '#,##0'
NUM1 = '0.0'
NUM2 = '0.00'
NUM3 = '0.000'

CWRAP = Alignment(horizontal="center", vertical="center", wrap_text=True)
CTR = Alignment(horizontal="center")
LEFT = Alignment(horizontal="left")
TOPLEFT = Alignment(horizontal="left", vertical="top", wrap_text=True)
THIN = Side(style="thin", color="BBBBBB")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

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
            value="In caso di riproduzione di questi dati, citare la fonte: https://www.papernest.it").font = BOLD
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=col_span)

def R(sheet, col, row):
    """Absolute cross-sheet reference: 'Sheet'!$Col$Row."""
    return f"'{sheet}'!${col}${row}"

def put(ws, row, col, value, fmt=None, border=True, align=CTR, font=None, fill=None):
    cell = ws.cell(row=row, column=col, value=value)
    if fmt:
        cell.number_format = fmt
    if border:
        cell.border = BORDER
    if align:
        cell.alignment = align
    if font:
        cell.font = font
    if fill:
        cell.fill = fill
    return cell

# ============================================================ 1. Parametri
def tab_parametros(wb):
    ws = wb.create_sheet(S_PAR)
    attribution(ws, 5)
    
    ws["A3"] = "Parametri di calcolo — Costi ed Elettrodomestici Stadi (What-If)"
    ws["A3"].font = TITLE
    ws["A4"] = "Modifica SOLO le celdas in giallo. Le altre schede si ricalcolano automaticamente."
    ws["A4"].font = ITAL
    ws.merge_cells("A4:E4")
    
    P = {}
    
    def scalar(row, label, value, unit, name, fmt=None):
        ws.cell(row=row, column=1, value=label).font = BOLD
        ws.cell(row=row, column=1).alignment = LEFT
        cell = ws.cell(row=row, column=2, value=value)
        cell.alignment = CTR
        cell.border = BORDER
        cell.fill = INPUT_FILL
        cell.font = INPUT_FONT
        if fmt:
            cell.number_format = fmt
        ws.cell(row=row, column=3, value=unit).alignment = LEFT
        P[name] = R(S_PAR, "B", row)

    ws.cell(row=5, column=1, value="TARIFFE ELETTRICITÀ").font = SUB
    scalar(6, "Prezzo elettricità domestica Italia", C["italy_domestic_price_eur_kwh"], "€/kWh", "p_it_dom", NUM2)
    scalar(7, "Prezzo elettricità commerciale Italia", C["italy_commercial_price_eur_kwh"], "€/kWh", "p_it_com", NUM2)
    scalar(8, "Prezzo elettricità commerciale USA", C["usa_commercial_price_eur_kwh"], "€/kWh", "p_usa_com", NUM2)
    
    ws.cell(row=10, column=1, value="FATTORI DI EMISSIONE E CONSUMI DOMESTICI").font = SUB
    scalar(11, "Consumo elettrico annuo famiglia italiana", C["family_annual_consumption_kwh"], "kWh/anno", "fam_kwh", "0")
    scalar(12, "Fattore emissione CO2 mix USA", C["usa_grid_co2_factor"], "kg CO2 / kWh", "co2_usa", NUM2)
    scalar(13, "Fattore emissione CO2 mix Italia", C["italy_grid_co2_factor"], "kg CO2 / kWh", "co2_it", NUM2)
    
    ws.cell(row=15, column=1, value="TEMPI DI FUNZIONAMENTO (ORE)").font = SUB
    scalar(16, "Durata illuminazione campo a partita", C["lighting_runtime_h"], "ore", "h_light", NUM1)
    scalar(17, "Durata maxischermi a partita", C["screens_runtime_h"], "ore", "h_screen", NUM1)
    scalar(18, "Durata HVAC (climatizzazione) a partita", C["hvac_runtime_h"], "ore", "h_hvac", NUM1)
    scalar(19, "Durata servizi ausiliari a partita", C["aux_runtime_h"], "ore", "h_aux", NUM1)
    
    ws.cell(row=21, column=1, value="SPECIFICHE POTENZA STADI (kW)").font = SUB
    ws.cell(row=22, column=1, value="Stadio").font = BOLD
    ws.cell(row=22, column=2, value="Illuminazione").font = BOLD
    ws.cell(row=22, column=3, value="Schermi").font = BOLD
    ws.cell(row=22, column=4, value="HVAC").font = BOLD
    ws.cell(row=22, column=5, value="Ausiliari").font = BOLD
    
    stadiums = [
        ("usa", "Mondiale USA Stadium", C["usa_stadium_lighting_kw"], C["usa_stadium_screens_kw"], C["usa_stadium_hvac_kw"], C["usa_stadium_aux_kw"], 23),
        ("italy", "Serie A Italy Stadium", C["italy_stadium_lighting_kw"], C["italy_stadium_screens_kw"], C["italy_stadium_hvac_kw"], C["italy_stadium_aux_kw"], 24)
    ]
    
    for code, label, l_kw, s_kw, h_kw, a_kw, r in stadiums:
        ws.cell(row=r, column=1, value=label).font = BOLD
        ws.cell(row=r, column=1).alignment = LEFT
        
        for idx, val in enumerate([l_kw, s_kw, h_kw, a_kw], 2):
            cell = ws.cell(row=r, column=idx, value=val)
            cell.alignment = CTR
            cell.border = BORDER
            cell.fill = INPUT_FILL
            cell.font = INPUT_FONT
            
        P[f"{code}_light_kw"] = R(S_PAR, "B", r)
        P[f"{code}_screen_kw"] = R(S_PAR, "C", r)
        P[f"{code}_hvac_kw"] = R(S_PAR, "D", r)
        P[f"{code}_aux_kw"] = R(S_PAR, "E", r)

    W(ws, [35, 15, 12, 12, 12])
    return P

# ============================================================ 2. Illuminazione
def tab_illuminazione(wb, P):
    ws = wb.create_sheet(S_ILL)
    attribution(ws, 4)
    
    ws["A3"] = "Analisi #1 — Consumo e Costo dell'Illuminazione del Campo"
    ws["A3"].font = TITLE
    ws.merge_cells("A3:D3")
    
    cols = ["Parametro di Calcolo", "Mondiale USA", "Serie A Italia", "Spiegazione (Linguaggio Semplice)"]
    headrow(ws, 5, cols)
    
    rows = [
        ("Potenza impianto illuminazione (kW)", f"={P['usa_light_kw']}", f"={P['italy_light_kw']}", "Potenza elettrica assorbita dai proiettori dello stadio", "0"),
        ("Ore di utilizzo per partita (h)", f"={P['h_light']}", f"={P['h_light']}", "Ore di funzionamento totali dei fari (pre, durante e post partita)", NUM1),
        ("Energia consumata per partita (kWh)", "=ROUND(B6*B7,0)", "=ROUND(C6*C7,0)", "Energia totale consumata calcolata come Potenza x Ore", KWH),
        ("Tariffa elettrica commerciale (€/kWh)", f"={P['p_it_com']}", f"={P['p_it_com']}", "Tariffa microimprese italiana utilizzata come benchmark omogeneo", NUM2),
        ("Costo elettricità per match (€)", "=ROUND(B8*B9,2)", "=ROUND(C8*C9,2)", "Costo in bolletta dell'illuminazione per disputare una partita", EUR)
    ]
    
    for idx, (label, val_usa, val_it, desc, fmt) in enumerate(rows, 6):
        ws.cell(row=idx, column=1, value=label).font = BOLD
        ws.cell(row=idx, column=1).alignment = LEFT
        put(ws, idx, 2, val_usa, fmt)
        put(ws, idx, 3, val_it, fmt)
        
        desc_cell = ws.cell(row=idx, column=4, value=desc)
        desc_cell.alignment = LEFT
        desc_cell.border = BORDER
        desc_cell.font = ITAL
        
    W(ws, [35, 15, 15, 55])
    
    # Store references for dashboard/verify
    return {
        "usa_lighting_kwh": R(S_ILL, "B", 8),
        "usa_lighting_eur": R(S_ILL, "B", 10),
        "italy_lighting_kwh": R(S_ILL, "C", 8),
        "italy_lighting_eur": R(S_ILL, "C", 10)
    }

# ============================================================ 3. Schermi
def tab_schermi(wb, P):
    ws = wb.create_sheet(S_SCR)
    attribution(ws, 4)
    
    ws["A3"] = "Analisi #3 — Consumo e Costo dei Maxischermi LED"
    ws["A3"].font = TITLE
    ws.merge_cells("A3:D3")
    
    cols = ["Parametro di Calcolo", "Mondiale USA", "Serie A Italia", "Spiegazione (Linguaggio Semplice)"]
    headrow(ws, 5, cols)
    
    rows = [
        ("Potenza totale maxischermi (kW)", f"={P['usa_screen_kw']}", f"={P['italy_screen_kw']}", "Potenza elettrica dei tabelloni digitali dello stadio", "0"),
        ("Ore di utilizzo per partita (h)", f"={P['h_screen']}", f"={P['h_screen']}", "Ore di funzionamento totali degli schermi durante l'evento", NUM1),
        ("Energia consumata per partita (kWh)", "=ROUND(B6*B7,0)", "=ROUND(C6*C7,0)", "Energia assorbita dai maxischermi LED in una partita", KWH),
        ("Tariffa elettrica commerciale (€/kWh)", f"={P['p_it_com']}", f"={P['p_it_com']}", "Tariffa microimprese italiana per il confronto", NUM2),
        ("Costo elettricità per match (€)", "=ROUND(B8*B9,2)", "=ROUND(C8*C9,2)", "Spesa in bolletta per l'intrattenimento e le grafiche sugli schermi", EUR)
    ]
    
    for idx, (label, val_usa, val_it, desc, fmt) in enumerate(rows, 6):
        ws.cell(row=idx, column=1, value=label).font = BOLD
        ws.cell(row=idx, column=1).alignment = LEFT
        put(ws, idx, 2, val_usa, fmt)
        put(ws, idx, 3, val_it, fmt)
        
        desc_cell = ws.cell(row=idx, column=4, value=desc)
        desc_cell.alignment = LEFT
        desc_cell.border = BORDER
        desc_cell.font = ITAL
        
    W(ws, [35, 15, 15, 55])
    
    return {
        "usa_screens_kwh": R(S_SCR, "B", 8),
        "usa_screens_eur": R(S_SCR, "B", 10),
        "italy_screens_kwh": R(S_SCR, "C", 8),
        "italy_screens_eur": R(S_SCR, "C", 10)
    }

# ============================================================ 4. Totali Match
def tab_totali(wb, P, ILL_REF, SCR_REF):
    ws = wb.create_sheet(S_TOT)
    attribution(ws, 4)
    
    ws["A3"] = "Analisi #4 e #5 — Consumo e Costo Totale a Partita"
    ws["A3"].font = TITLE
    ws.merge_cells("A3:D3")
    
    cols = ["Componente / Parametro", "Mondiale USA", "Serie A Italia", "Spiegazione (Linguaggio Semplice)"]
    headrow(ws, 5, cols)
    
    rows = [
        ("Energia Illuminazione (kWh)", f"={ILL_REF['usa_lighting_kwh']}", f"={ILL_REF['italy_lighting_kwh']}", "Consumo fari campo", KWH),
        ("Energia Maxischermi (kWh)", f"={SCR_REF['usa_screens_kwh']}", f"={SCR_REF['italy_screens_kwh']}", "Consumo tabelloni digitali", KWH),
        ("Energia Aria Condizionata (HVAC) (kWh)", f"=ROUND({P['usa_hvac_kw']}*{P['h_hvac']},0)", f"=ROUND({P['italy_hvac_kw']}*{P['h_hvac']},0)", "Consumo per condizionamento dell'aria stadi (enorme in USA d'estate)", KWH),
        ("Energia Servizi Ausiliari (kWh)", f"=ROUND({P['usa_aux_kw']}*{P['h_aux']},0)", f"=ROUND({P['italy_aux_kw']}*{P['h_aux']},0)", "Consumo audio, catering, uffici e regie televisive", KWH),
        ("Energia Totale Match (kWh)", "=B6+B7+B8+B9", "=C6+C7+C8+C9", "Energia totale consumata in 90 minuti complessivi di evento", KWH),
        ("Costo a tariffa IT (€)", "=ROUND(B10*Parametri!$B$7,2)", "=ROUND(C10*Parametri!$B$7,2)", "Costo se disputata in Italia (tariffa 0,20 €/kWh)", EUR),
        ("Costo a tariffa locale USA / locale (€)", "=ROUND(B10*Parametri!$B$8,2)", "=ROUND(C10*Parametri!$B$7,2)", "Costo con tariffa reale della location (USA 0,12 €/kWh vs IT 0,20 €/kWh)", EUR),
        ("Equivalenza in anni di consumo famiglia IT", "=ROUND(B10/Parametri!$B$11,2)", "=ROUND(C10/Parametri!$B$11,2)", "Anni di consumo di una famiglia italiana (2.700 kWh/anno) coperti da 1 match", NUM2)
    ]
    
    for idx, (label, val_usa, val_it, desc, fmt) in enumerate(rows, 6):
        ws.cell(row=idx, column=1, value=label).font = BOLD
        ws.cell(row=idx, column=1).alignment = LEFT
        put(ws, idx, 2, val_usa, fmt)
        put(ws, idx, 3, val_it, fmt)
        
        desc_cell = ws.cell(row=idx, column=4, value=desc)
        desc_cell.alignment = LEFT
        desc_cell.border = BORDER
        desc_cell.font = ITAL
        
    W(ws, [35, 15, 15, 55])
    
    return {
        "usa_total_kwh": R(S_TOT, "B", 10),
        "usa_total_it_eur": R(S_TOT, "B", 11),
        "usa_total_local_eur": R(S_TOT, "B", 12),
        "italy_total_kwh": R(S_TOT, "C", 10),
        "italy_total_eur": R(S_TOT, "C", 11),
        "usa_family_years": R(S_TOT, "B", 13),
        "italy_family_years": R(S_TOT, "C", 13)
    }

# ============================================================ 5. CO2 Footprint
def tab_co2(wb, P, TOT_REF):
    ws = wb.create_sheet(S_CO2)
    attribution(ws, 4)
    
    ws["A3"] = "Analisi #8 — Impronta di Carbonio (Carbon Footprint)"
    ws["A3"].font = TITLE
    ws.merge_cells("A3:D3")
    
    cols = ["Parametro di Calcolo", "Mondiale USA", "Serie A Italia", "Spiegazione (Linguaggio Semplice)"]
    headrow(ws, 5, cols)
    
    rows = [
        ("Consumo totale partita (kWh)", f"={TOT_REF['usa_total_kwh']}", f"={TOT_REF['italy_total_kwh']}", "Consumo elettrico totale a partita", KWH),
        ("Fattore di emissione CO2 mix (kg/kWh)", f"={P['co2_usa']}", f"={P['co2_it']}", "Intensità di carbonio della rete elettrica del paese (USA vs IT)", NUM3),
        ("Emissioni totali di CO2 (kg CO2)", "=ROUND(B6*B7,2)", "=ROUND(C6*C7,2)", "Chilogrammi di CO2 generati per l'energia di una singola partita", NUM2),
        ("Rapporto emissioni (Mondiale vs Serie A)", "=ROUND(B8/C8,2)", "-", "Quante volte in più CO2 emette una partita in USA rispetto all'Italia", NUM2)
    ]
    
    for idx, (label, val_usa, val_it, desc, fmt) in enumerate(rows, 6):
        ws.cell(row=idx, column=1, value=label).font = BOLD
        ws.cell(row=idx, column=1).alignment = LEFT
        put(ws, idx, 2, val_usa, fmt)
        put(ws, idx, 3, val_it, fmt)
        
        desc_cell = ws.cell(row=idx, column=4, value=desc)
        desc_cell.alignment = LEFT
        desc_cell.border = BORDER
        desc_cell.font = ITAL
        
    W(ws, [35, 15, 15, 55])
    
    return {
        "usa_co2_kg": R(S_CO2, "B", 8),
        "italy_co2_kg": R(S_CO2, "C", 8),
        "usa_vs_it_co2_ratio": R(S_CO2, "B", 9)
    }

# ============================================================ 6. Fuentes
def tab_fuentes(wb):
    ws = wb.create_sheet(S_FUE)
    attribution(ws, 4)
    
    ws["A3"] = "Fonti dei Dati — Report Mondiali Calcio Energia"
    ws["A3"].font = TITLE
    ws.merge_cells("A3:D3")
    
    cols = ["Dato / Parametro", "Fonte Principale", "Dettaglio / Note", "URL di Riferimento"]
    headrow(ws, 5, cols)
    
    r = 6
    for key, val in A.items():
        ws.cell(row=r, column=1, value=val["name"]).font = BOLD
        ws.cell(row=r, column=2, value="Ufficiale / Istituzionale").alignment = LEFT
        ws.cell(row=r, column=3, value=val["notes"]).alignment = TOPLEFT
        ws.cell(row=r, column=4, value=val["url"]).alignment = TOPLEFT
        
        for j in range(1, 5):
            ws.cell(row=r, column=j).border = BORDER
        r += 1
        
    W(ws, [35, 25, 45, 45])

# ============================================================ 7. Dashboard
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

def tab_dashboard(wb, ILL_REF, SCR_REF, TOT_REF, CO2_REF):
    ws = wb.create_sheet(S_DASH)
    ws.sheet_view.showGridLines = False
    
    ws.merge_cells("A1:H2")
    b = ws["A1"]
    b.value = "Report Mondiali Calcio Energia — Sintesi Esecutiva  ·  papernest"
    b.font = Font(bold=True, size=16, color="FFFFFF")
    b.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    for col in range(1, 9):
        ws.cell(row=1, column=col).fill = PatternFill("solid", fgColor=NAVY)
        ws.cell(row=2, column=col).fill = PatternFill("solid", fgColor=NAVY)
        
    ws["A3"] = f'="Consumo totale partita del Mondiale negli USA: "&TEXT({TOT_REF["usa_total_kwh"]},"#,##0")&" kWh · Serie A in Italia: "&TEXT({TOT_REF["italy_total_kwh"]},"#,##0")&" kWh"'
    ws["A3"].font = ITAL
    ws.merge_cells("A3:H3")
    
    # KPI cards
    kpi_card(ws, 5, 1, f'="x "&TEXT(ROUND({TOT_REF["usa_total_kwh"]}/{TOT_REF["italy_total_kwh"]},1),"0.0")',
             "Consumo energetico USA vs Serie A (circa 6 volte superiore)", "B00020")
    
    kpi_card(ws, 5, 3, f'=TEXT({TOT_REF["usa_family_years"]},"0.0")&" anni"',
             "Consumo annuo di una famiglia coperto da 1 sola partita del Mondiale", NAVY)
             
    kpi_card(ws, 5, 5, f'=TEXT({CO2_REF["usa_vs_it_co2_ratio"]},"0.0")&" volte"',
             "Intensità di emissioni di CO2 stadi USA rispetto agli stadi italiani", "2E8B57")
             
    kpi_card(ws, 5, 7, f'=TEXT({TOT_REF["usa_total_it_eur"]},"#,##0")&" €"',
             "Costo stimato dell'energia di 1 match USA a tariffe italiane", "C8851A")
             
    ws.row_dimensions[5].height = 30
    ws.row_dimensions[7].height = 30
    
    # Data table for charts
    ws.cell(row=10, column=1, value="Scomposizione Energetica Match (kWh)").font = SUB
    ws.merge_cells("A10:C10")
    
    ws.cell(row=11, column=1, value="Componente").font = BOLD
    ws.cell(row=11, column=2, value="Mondiale USA").font = BOLD
    ws.cell(row=11, column=3, value="Serie A Italia").font = BOLD
    
    ws.cell(row=12, column=1, value="Illuminazione")
    ws.cell(row=12, column=2, value=f"={ILL_REF['usa_lighting_kwh']}")
    ws.cell(row=12, column=3, value=f"={ILL_REF['italy_lighting_kwh']}")
    
    ws.cell(row=13, column=1, value="Maxischermi")
    ws.cell(row=13, column=2, value=f"={SCR_REF['usa_screens_kwh']}")
    ws.cell(row=13, column=3, value=f"={SCR_REF['italy_screens_kwh']}")
    
    # Read hvac directly from sheet Totali Match row 8 (B8/C8)
    ws.cell(row=14, column=1, value="Aria Condizionata (HVAC)")
    ws.cell(row=14, column=2, value=f"='{S_TOT}'!$B$8")
    ws.cell(row=14, column=3, value=f"='{S_TOT}'!$C$8")
    
    ws.cell(row=15, column=1, value="Ausiliari / Altro")
    ws.cell(row=15, column=2, value=f"='{S_TOT}'!$B$9")
    ws.cell(row=15, column=3, value=f"='{S_TOT}'!$C$9")
    
    ws.cell(row=16, column=1, value="Totale")
    ws.cell(row=16, column=2, value=f"={TOT_REF['usa_total_kwh']}")
    ws.cell(row=16, column=3, value=f"={TOT_REF['italy_total_kwh']}")
    
    for r in range(11, 17):
        for c in range(1, 4):
            cell = ws.cell(row=r, column=c)
            cell.border = BORDER
            if r == 11:
                cell.fill = PatternFill("solid", fgColor=GREY)
            if r == 16:
                cell.font = BOLD
            if c > 1 and r > 11:
                cell.number_format = KWH
                
    ws.cell(row=18, column=1, value="Modifica i parametri sulla scheda 'Parametri' e tutti i grafici si ricalcoleranno.").font = ITAL
    ws.merge_cells("A18:D18")
    
    W(ws, [22, 16, 16, 16, 16, 16, 16, 16])

def main():
    wb = Workbook()
    wb.remove(wb.active)
    
    P = tab_parametros(wb)
    ILL_REF = tab_illuminazione(wb, P)
    SCR_REF = tab_schermi(wb, P)
    TOT_REF = tab_totali(wb, P, ILL_REF, SCR_REF)
    CO2_REF = tab_co2(wb, P, TOT_REF)
    tab_fuentes(wb)
    tab_dashboard(wb, ILL_REF, SCR_REF, TOT_REF, CO2_REF)
    
    # Reorder sheets to place Dashboard first
    order = [S_DASH, S_PAR, S_ILL, S_SCR, S_TOT, S_CO2, S_FUE]
    wb._sheets = [wb[name] for name in order]
    
    out = HERE / "topic_analysis.xlsx"
    wb.save(out)
    print(f"OK -> {out} ({len(wb.sheetnames)} tabs: {', '.join(wb.sheetnames)})")

if __name__ == "__main__":
    main()
