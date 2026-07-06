from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, numbers
from openpyxl.utils import get_column_letter

wb = Workbook()

# === Colors ===
NAVY = "212430"
PRIMARY = "5A52FF"
TEAL = "02C5AE"
WHITE = "FFFFFF"
LIGHT_BG = "F5F6FA"
HEADER_BG = "E8E6FF"
SUCCESS = "00BC7D"
WARNING = "FFA726"
PENDING = "90CAF9"
PLANNED = "B0BEC5"
BORDER_COLOR = "D0D3E0"

font_title = Font(name="Arial", size=16, bold=True, color=WHITE)
font_subtitle = Font(name="Arial", size=11, color=WHITE)
font_header = Font(name="Arial", size=11, bold=True, color=WHITE)
font_header_dark = Font(name="Arial", size=11, bold=True, color=NAVY)
font_body = Font(name="Arial", size=10, color=NAVY)
font_body_bold = Font(name="Arial", size=10, bold=True, color=NAVY)
font_value = Font(name="Arial", size=12, bold=True, color=PRIMARY)
font_section = Font(name="Arial", size=13, bold=True, color=PRIMARY)
font_small = Font(name="Arial", size=9, color="666666")

fill_navy = PatternFill("solid", fgColor=NAVY)
fill_primary = PatternFill("solid", fgColor=PRIMARY)
fill_header = PatternFill("solid", fgColor=HEADER_BG)
fill_light = PatternFill("solid", fgColor=LIGHT_BG)
fill_white = PatternFill("solid", fgColor=WHITE)
fill_success = PatternFill("solid", fgColor="E8F5E9")
fill_warning = PatternFill("solid", fgColor="FFF3E0")
fill_pending = PatternFill("solid", fgColor="E3F2FD")
fill_planned = PatternFill("solid", fgColor="ECEFF1")

align_center = Alignment(horizontal="center", vertical="center", wrap_text=True)
align_left = Alignment(horizontal="left", vertical="center", wrap_text=True)
align_right = Alignment(horizontal="right", vertical="center")

thin_border = Border(
    left=Side(style="thin", color=BORDER_COLOR),
    right=Side(style="thin", color=BORDER_COLOR),
    top=Side(style="thin", color=BORDER_COLOR),
    bottom=Side(style="thin", color=BORDER_COLOR),
)

def style_range(ws, row, cols, font=font_body, fill=fill_white, alignment=align_left, border=thin_border):
    for c in range(1, cols + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = font
        cell.fill = fill
        cell.alignment = alignment
        cell.border = border

def write_header_row(ws, row, headers, fill=fill_primary, font=font_header):
    for i, h in enumerate(headers, 1):
        cell = ws.cell(row=row, column=i, value=h)
        cell.font = font
        cell.fill = fill
        cell.alignment = align_center
        cell.border = thin_border

def write_data_row(ws, row, data, bold_first=False):
    for i, val in enumerate(data, 1):
        cell = ws.cell(row=row, column=i, value=val)
        cell.font = font_body_bold if (bold_first and i == 1) else font_body
        cell.fill = fill_light if row % 2 == 0 else fill_white
        cell.alignment = align_left if i == 1 else align_center
        cell.border = thin_border

def write_section_title(ws, row, title, cols):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=cols)
    cell = ws.cell(row=row, column=1, value=title)
    cell.font = font_section
    cell.fill = fill_white
    cell.alignment = Alignment(horizontal="left", vertical="center")

def write_title_banner(ws, row, title, subtitle, cols):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=cols)
    cell = ws.cell(row=row, column=1, value=title)
    cell.font = font_title
    cell.fill = fill_navy
    cell.alignment = Alignment(horizontal="center", vertical="center")
    for c in range(1, cols + 1):
        ws.cell(row=row, column=c).fill = fill_navy
    row += 1
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=cols)
    cell = ws.cell(row=row, column=1, value=subtitle)
    cell.font = font_subtitle
    cell.fill = fill_navy
    cell.alignment = Alignment(horizontal="center", vertical="center")
    for c in range(1, cols + 1):
        ws.cell(row=row, column=c).fill = fill_navy
    return row + 1


# =====================================================
# SHEET 1 — EXECUTIVE OVERVIEW
# =====================================================
ws1 = wb.active
ws1.title = "Executive Overview"
ws1.sheet_properties.tabColor = PRIMARY

r = 1
r = write_title_banner(ws1, r, "LEAD GENERATION ENGINE", "Sistema automatizzato di lead generation per Papernest — Progettato da Alessandro Noto", 4)
r += 1

# Problem & Solution
write_section_title(ws1, r, "IL PROBLEMA", 4)
r += 1
ws1.merge_cells(start_row=r, start_column=1, end_row=r, end_column=4)
ws1.cell(row=r, column=1, value="Processo manuale: cercare aziende, trovare contatti, valutare target, scrivere messaggi. ~40 ore per 50 contatti.").font = font_body
ws1.cell(row=r, column=1).alignment = align_left
r += 2

write_section_title(ws1, r, "LA SOLUZIONE — 2 Fasi", 4)
r += 1
write_header_row(ws1, r, ["Fase", "Nome", "Descrizione", "Tempo"])
r += 1
write_data_row(ws1, r, ["A", "Costruzione Database", "Ricerca approfondita multi-canale, scoring, qualificazione contatti", "Asincrona (una tantum)"], True)
r += 1
write_data_row(ws1, r, ["B", "Attivazione Rapida", "Filtra publisher rilevanti dal DB pronto, genera lista distribuzione", "~2 ore da notizia"], True)
r += 2

# KPI
write_section_title(ws1, r, "NUMERI CHIAVE", 4)
r += 1
write_header_row(ws1, r, ["Metrica", "Valore", "Dettaglio", "Note"])
r += 1
kpis = [
    ["Entita' processabili/run", "30-80", "Free tier", "Scalabile con upgrade"],
    ["Canali di ricerca", "5+", "Web, Ahrefs, LinkedIn, Google News, Directory", "Multi-source"],
    ["Costo infrastruttura", "€0-100/mese", "4 tier disponibili", "Vedi foglio Forecast"],
    ["Tempo setup nuovo target", "~15 min", "3 file input da compilare", "Guida in SETUP_GUIDE.md"],
    ["Tempo attivazione (Fase B)", "~2 ore", "Da notizia a distribuzione", "DB gia' pronto"],
    ["Supervisione umana", "3 checkpoint", "Obbligatori tra ogni fase", "Human-in-the-loop"],
    ["Scoring deterministico", "~75%", "Rule-based, stessi input = stessi risultati", "AI solo per giudizio qualitativo"],
    ["Soglia qualificazione", "6/10", "Punteggio minimo per lead qualificato", "Configurabile"],
]
for row_data in kpis:
    write_data_row(ws1, r, row_data, True)
    r += 1
r += 1

# Differentiators
write_section_title(ws1, r, "COSA LO RENDE DIVERSO", 4)
r += 1
write_header_row(ws1, r, ["#", "Caratteristica", "Descrizione", "Impatto"])
r += 1
diffs = [
    ["1", "Product-agnostic", "Funziona per report, servizi B2B, partnership. Cambi input, stessa infrastruttura.", "Riusabile cross-progetto"],
    ["2", "2 velocita'", "Costruzione approfondita (Fase A) + attivazione reattiva (Fase B)", "Nessun compromesso qualita'/velocita'"],
    ["3", "Deterministico ~75%", "Scoring, dedup, classificazione rule-based. Non e' una black box.", "Riproducibile e verificabile"],
    ["4", "Human-in-the-loop", "3 checkpoint obbligatori. Il sistema non agisce mai da solo.", "Controllo totale operatore"],
    ["5", "GDPR-by-design", "Compliance integrata: blacklist, opt-out, retention, logging", "Nessun rischio legale"],
    ["6", "Scalabile 4 tier", "€0-100/mese, capacita' crescente. Si parte a costo zero.", "ROI immediato"],
]
for row_data in diffs:
    write_data_row(ws1, r, row_data, True)
    r += 1

ws1.column_dimensions["A"].width = 28
ws1.column_dimensions["B"].width = 28
ws1.column_dimensions["C"].width = 55
ws1.column_dimensions["D"].width = 30


# =====================================================
# SHEET 2 — SCORING MODELS
# =====================================================
ws2 = wb.create_sheet("Scoring Models")
ws2.sheet_properties.tabColor = TEAL

r = 1
r = write_title_banner(ws2, r, "SISTEMA DI SCORING", "Configurabile e trasparente — adattivo per tipo di target", 4)
r += 1

write_section_title(ws2, r, "MODELLO: Publisher Outreach (caso d'uso attivo)", 4)
r += 1
write_header_row(ws2, r, ["Criterio", "Come viene calcolato", "Peso", "Tipo calcolo"])
r += 1
scoring_pub = [
    ["Reach", "DR Ahrefs + traffico stimato", "30%", "Regole fisse"],
    ["Authority", "Chi decide di pubblicare (editor, direttore)", "25%", "Regole fisse"],
    ["Relevance", "Match topic testata vs contenuto", "30%", "Regole + AI"],
    ["Timeliness", "Velocita' di pubblicazione della testata", "15%", "Segnali osservabili"],
]
for row_data in scoring_pub:
    write_data_row(ws2, r, row_data, True)
    r += 1

# Total row
ws2.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
ws2.cell(row=r, column=1, value="TOTALE").font = font_body_bold
ws2.cell(row=r, column=1).fill = fill_header
ws2.cell(row=r, column=1).border = thin_border
ws2.cell(row=r, column=2).fill = fill_header
ws2.cell(row=r, column=2).border = thin_border
ws2.cell(row=r, column=3, value="=SUM(C{0}:C{1})".format(r-4, r-1)).font = font_body_bold
ws2.cell(row=r, column=3).fill = fill_header
ws2.cell(row=r, column=3).border = thin_border
ws2.cell(row=r, column=3).number_format = '0%'
ws2.cell(row=r, column=4).fill = fill_header
ws2.cell(row=r, column=4).border = thin_border
# Format peso as percentages
for pr in range(r-4, r):
    ws2.cell(row=pr, column=3).number_format = '0%'
    val = ws2.cell(row=pr, column=3).value
    if isinstance(val, str) and '%' in val:
        ws2.cell(row=pr, column=3).value = int(val.replace('%','')) / 100

r += 2

write_section_title(ws2, r, "MODELLO: B2B Sales (futuro)", 4)
r += 1
write_header_row(ws2, r, ["Criterio", "Come viene calcolato", "Peso", "Tipo calcolo"])
r += 1
scoring_b2b = [
    ["Budget", "Fatturato/dimensione azienda", 0.25, "Regole fisse"],
    ["Authority", "Job title del contatto", 0.30, "Regole fisse"],
    ["Need", "Correlazione prodotto-azienda", 0.30, "Regole + AI"],
    ["Timeline", "Segnali di mercato (hiring, funding)", 0.15, "Regole fisse"],
]
for row_data in scoring_b2b:
    write_data_row(ws2, r, row_data, True)
    ws2.cell(row=r, column=3).number_format = '0%'
    r += 1

ws2.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
ws2.cell(row=r, column=1, value="TOTALE").font = font_body_bold
ws2.cell(row=r, column=1).fill = fill_header
ws2.cell(row=r, column=1).border = thin_border
ws2.cell(row=r, column=2).fill = fill_header
ws2.cell(row=r, column=2).border = thin_border
ws2.cell(row=r, column=3, value="=SUM(C{0}:C{1})".format(r-4, r-1)).font = font_body_bold
ws2.cell(row=r, column=3).fill = fill_header
ws2.cell(row=r, column=3).border = thin_border
ws2.cell(row=r, column=3).number_format = '0%'
ws2.cell(row=r, column=4).fill = fill_header
ws2.cell(row=r, column=4).border = thin_border

r += 2

write_section_title(ws2, r, "PAIN POINT: Fonti e Affidabilita'", 4)
r += 1
write_header_row(ws2, r, ["Tipo Fonte", "Significato", "Affidabilita'", "Uso in conversazione"])
r += 1
sources = [
    ["website", "Trovato sul sito dell'azienda", "ALTA", "Citabile direttamente"],
    ["industry_report", "Da report/articolo di settore", "ALTA", "Citabile con fonte"],
    ["signal", "Da segnale osservabile (es. stanno assumendo)", "MEDIA", "Usabile con cautela"],
    ["speculative", "Dedotto senza evidenza diretta", "BASSA", "Solo come ipotesi — etichettato"],
]
for row_data in sources:
    write_data_row(ws2, r, row_data, True)
    cell_aff = ws2.cell(row=r, column=3)
    if row_data[2] == "ALTA":
        cell_aff.fill = fill_success
    elif row_data[2] == "MEDIA":
        cell_aff.fill = fill_warning
    else:
        cell_aff.fill = PatternFill("solid", fgColor="FFEBEE")
    r += 1

ws2.column_dimensions["A"].width = 22
ws2.column_dimensions["B"].width = 45
ws2.column_dimensions["C"].width = 18
ws2.column_dimensions["D"].width = 30


# =====================================================
# SHEET 3 — FORECAST TIER
# =====================================================
ws3 = wb.create_sheet("Forecast Investimento")
ws3.sheet_properties.tabColor = "00BC7D"

r = 1
r = write_title_banner(ws3, r, "FORECAST PER TIER DI INVESTIMENTO", "4 livelli: da €0 a €100/mese — stime conservative", 5)
r += 1

write_header_row(ws3, r, ["Metrica", "€0-10/mese", "€25/mese", "€50/mese", "€100/mese"])
r += 1

forecast = [
    ["Tool inclusi", "Ahrefs (gia' attivo) + free tier", "+ Hunter.io starter (200 verifiche)", "+ Apify pay-as-you-go", "+ Lemlist/Instantly (outreach)"],
    ["Publisher trovabili/mese", "10-15", "20-35", "40-60", "80-120"],
    ["Publisher raggiunti/report", "8-12", "15-25", "30-45", "50-80"],
    ["Pubblicazioni stimate/mese", "2-4", "5-9", "9-16", "15-25"],
    ["Follow-up", "Gmail manuale", "Gmail manuale", "Gmail + template", "Sequenze automatiche"],
    ["Collo di bottiglia", "Distribuzione manuale", "Verifiche email limitate", "Outreach manuale", "Setup iniziale (~2 sett.)"],
]

for row_data in forecast:
    write_data_row(ws3, r, row_data, True)
    r += 1

r += 1
ws3.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
ws3.cell(row=r, column=1, value="Stime conservative: answer rate 15-25%, publication rate 30-40%. Report scritti dal team, NON dall'AI.").font = font_small
ws3.cell(row=r, column=1).alignment = align_left

ws3.column_dimensions["A"].width = 30
ws3.column_dimensions["B"].width = 30
ws3.column_dimensions["C"].width = 30
ws3.column_dimensions["D"].width = 30
ws3.column_dimensions["E"].width = 30


# =====================================================
# SHEET 4 — ARCHITETTURA SISTEMA
# =====================================================
ws4 = wb.create_sheet("Architettura")
ws4.sheet_properties.tabColor = "FF2056"

r = 1
r = write_title_banner(ws4, r, "ARCHITETTURA DEL SISTEMA", "Pipeline a 2 fasi con 3 checkpoint umani", 5)
r += 1

# Phase A
write_section_title(ws4, r, "FASE A — Costruzione Database (asincrona)", 5)
r += 1
write_header_row(ws4, r, ["Step", "Nome", "Input", "Output", "Checkpoint"])
r += 1
steps_a = [
    ["1", "Capire cosa cercare", "Scheda prodotto, ICP, parametri", "Brief strutturato", "Approvazione brief prima di procedere"],
    ["2", "Trovare entita' target", "Brief strutturato", "Lista entita' con score", "Report numeri + distribuzione — operatore decide"],
    ["3", "Qualificare contatti", "Lista entita'", "Database contatti qualificati", "Review risultati finali"],
]
for row_data in steps_a:
    write_data_row(ws4, r, row_data, True)
    r += 1
r += 1

# Phase B
write_section_title(ws4, r, "FASE B — Attivazione Rapida (target: 2 ore)", 5)
r += 1
write_header_row(ws4, r, ["Step", "Azione", "Input", "Output", "Tempo"])
r += 1
steps_b = [
    ["1", "Selezionare publisher pertinenti", "Notizia + Database", "Lista filtrata", "~30 min"],
    ["2", "Generare lista distribuzione", "Lista filtrata", "Contatti pronti", "~30 min"],
    ["3", "Inviare report", "Lista distribuzione", "Outreach completato", "~1 ora"],
]
for row_data in steps_b:
    write_data_row(ws4, r, row_data, True)
    r += 1
r += 2

# Output structure
write_section_title(ws4, r, "OUTPUT: Excel CRM-Ready (struttura)", 5)
r += 1
write_header_row(ws4, r, ["Foglio", "Campo", "Tipo dato", "Esempio", "Mappatura CRM"])
r += 1
output_fields = [
    ["Lead", "Nome / Cognome", "Testo", "Mario Rossi", "firstname / lastname"],
    ["Lead", "Azienda", "Testo", "Energia SpA", "company"],
    ["Lead", "Ruolo", "Testo", "Head of Digital", "jobtitle"],
    ["Lead", "Email", "Email aziendale", "m.rossi@energia.it", "email"],
    ["Lead", "Telefono", "Telefono", "+39 02 1234567", "phone"],
    ["Lead", "LinkedIn", "URL", "linkedin.com/in/mrossi", "linkedin_url"],
    ["Lead", "Settore", "ATECO", "35.11 - Energia elettrica", "industry"],
    ["Lead", "Dimensione azienda", "Range", "50-200 dipendenti", "numberofemployees"],
    ["Lead", "Regione", "Testo", "Lombardia", "state"],
    ["Lead", "Score ICP", "0-10", "8.5", "lead_score"],
    ["Lead", "Score BANT", "0-10", "7.2", "hs_analytics_score"],
    ["Lead", "Qualificato", "Si'/No", "Si'", "lifecyclestage"],
    ["Lead", "Pain point", "Testo + fonte", "Costi energia +30% [website]", "custom_field"],
    ["Lead", "Messaggio personalizzato", "Testo lungo", "Gentile Dott. Rossi...", "custom_field"],
    ["Import", "Mapping colonne", "Istruzioni", "HubSpot / Salesforce", "-"],
]
for row_data in output_fields:
    write_data_row(ws4, r, row_data, True)
    r += 1

ws4.column_dimensions["A"].width = 12
ws4.column_dimensions["B"].width = 28
ws4.column_dimensions["C"].width = 22
ws4.column_dimensions["D"].width = 35
ws4.column_dimensions["E"].width = 40


# =====================================================
# SHEET 5 — COMPLIANCE GDPR
# =====================================================
ws5 = wb.create_sheet("Compliance GDPR")
ws5.sheet_properties.tabColor = SUCCESS

r = 1
r = write_title_banner(ws5, r, "COMPLIANCE GDPR", "Privacy by design — integrata nel sistema, non aggiunta dopo", 4)
r += 1

write_header_row(ws5, r, ["Principio", "Implementazione", "Base legale", "Stato"])
r += 1
gdpr = [
    ["Base legale", "Art. 6(1)(f) GDPR — Legittimo interesse con balancing test documentato", "Art. 6(1)(f)", "Attivo"],
    ["Solo dati professionali", "Email aziendali, ruoli, telefoni aziendali — MAI dati personali", "Minimizzazione", "Attivo"],
    ["Solo fonti pubbliche", "Siti web, LinkedIn pubblico, registri — MAI scraping con login", "Trasparenza", "Attivo"],
    ["Opt-out in ogni messaggio", "'Se non desideri essere contattato, rispondi cancellami'", "Art. 21 GDPR", "Attivo"],
    ["Data retention", "Dati eliminati dopo 90 giorni se nessuna risposta", "Limitazione conservazione", "Attivo"],
    ["Logging", "Ogni operazione tracciata: fonti, date, numero soggetti", "Accountability", "Attivo"],
]
for row_data in gdpr:
    write_data_row(ws5, r, row_data, True)
    ws5.cell(row=r, column=4).fill = fill_success
    r += 1

ws5.column_dimensions["A"].width = 28
ws5.column_dimensions["B"].width = 60
ws5.column_dimensions["C"].width = 25
ws5.column_dimensions["D"].width = 12


# =====================================================
# SHEET 6 — TEAM & EFFORT
# =====================================================
ws6 = wb.create_sheet("Team & Effort")
ws6.sheet_properties.tabColor = WARNING

r = 1
r = write_title_banner(ws6, r, "TEAM, EFFORT E FLUSSO OPERATIVO", "Chi fa cosa e come collaborano", 4)
r += 1

write_section_title(ws6, r, "TEAM", 4)
r += 1
write_header_row(ws6, r, ["Chi", "Effort", "Ruolo", "Responsabilita' principali"])
r += 1
write_data_row(ws6, r, ["Alessandro", "20%", "Architettura & Esecuzione", "Design sistema, configurazione, esecuzione pipeline, scoring"], True)
r += 1
write_data_row(ws6, r, ["Collega Off-page", "50%", "Ricerca & Outreach", "Ricerca publisher (Ahrefs), compilazione DB, outreach, relazioni"], True)
r += 2

write_section_title(ws6, r, "FLUSSO OPERATIVO", 4)
r += 1
write_header_row(ws6, r, ["Step", "Azione", "Responsabile", "Output"])
r += 1
flow = [
    ["1", "Cerca publisher su Ahrefs, compila Google Sheet template", "Collega off-page", "Sheet compilato"],
    ["2", "Importa dati come seed list nel sistema", "Alessandro", "Seed list importata"],
    ["3", "Sistema arricchisce, qualifica, produce DB completo", "Sistema (auto)", "Database completo"],
    ["4", "Usa database per outreach quotidiano", "Collega off-page", "Contatti inviati"],
    ["5", "Notizia esce → Fase B → lista distribuzione", "Sistema + collega", "Report distribuito"],
]
for row_data in flow:
    write_data_row(ws6, r, row_data, True)
    r += 1

ws6.column_dimensions["A"].width = 22
ws6.column_dimensions["B"].width = 50
ws6.column_dimensions["C"].width = 22
ws6.column_dimensions["D"].width = 28


# =====================================================
# SHEET 7 — ROADMAP
# =====================================================
ws7 = wb.create_sheet("Roadmap")
ws7.sheet_properties.tabColor = PENDING

r = 1
r = write_title_banner(ws7, r, "ROADMAP PROGETTO", "Stato avanzamento e prossimi step", 4)
r += 1

write_header_row(ws7, r, ["Fase", "Descrizione", "Stato", "Note / Deadline"])
r += 1

roadmap = [
    ["Architettura e design", "Spec, data model, scoring rules, GDPR framework", "Completato", "-"],
    ["Architettura 2 fasi", "Separazione build database / attivazione rapida", "Completato", "-"],
    ["Scoring configurabile", "Modelli adattivi per publisher e B2B", "Completato", "-"],
    ["Dashboard preview", "Preview statica 3 pagine, stile Papernest", "Completato", "-"],
    ["Setup Guide", "Guida operativa completa per setup e run", "Completato", "-"],
    ["Domande collega off-page", "35 domande strutturate per mappare workflow attuale", "Completato", "-"],
    ["Domande + forecast CMO", "7 domande strategiche + forecast 4 tier", "Completato", "-"],
    ["Dashboard architecture", "Stack: Google Sheets + Apps Script, 3 pagine, auth Workspace", "Completato", "-"],
    ["Brief CMO", "Meeting con CMO per allineare KPI, target, budget, mercati", "Prossimo", "Lunedi' 31 marzo"],
    ["Setup orchestrazione", "Skill workflow, MCP servers, pipeline", "In corso", "-"],
    ["Interview collega", "Raccolta risposte alle 35 domande → requisiti sistema", "Da fare", "Post-brief"],
    ["Google Sheet collega", "Template strutturato per ricerca publisher", "Da fare", "Post-brief"],
    ["Prima run pilota", "Test end-to-end: report off-page → publisher", "Da fare", "Settimana 7-11 aprile"],
    ["Dashboard live", "Google Sheets + Apps Script, dati reali", "Pianificato", "Post-primo run"],
    ["Multi-mercato", "Publisher stranieri (da confermare al brief)", "Pianificato", "Roadmap futura"],
]

status_fills = {
    "Completato": fill_success,
    "In corso": fill_warning,
    "Prossimo": PatternFill("solid", fgColor="FFF9C4"),
    "Da fare": fill_pending,
    "Pianificato": fill_planned,
}

for row_data in roadmap:
    write_data_row(ws7, r, row_data, True)
    status_cell = ws7.cell(row=r, column=3)
    if row_data[2] in status_fills:
        status_cell.fill = status_fills[row_data[2]]
    r += 1

ws7.column_dimensions["A"].width = 30
ws7.column_dimensions["B"].width = 55
ws7.column_dimensions["C"].width = 15
ws7.column_dimensions["D"].width = 25


# =====================================================
# SHEET 8 — PREPARAZIONE OPERATIVA
# =====================================================
ws8 = wb.create_sheet("Preparazione")
ws8.sheet_properties.tabColor = "FFA726"

r = 1
r = write_title_banner(ws8, r, "PREPARAZIONE OPERATIVA", "Documenti pronti e prossimi step", 4)
r += 1

write_header_row(ws8, r, ["Documento", "Cosa contiene", "Stato", "Dove trovarlo"])
r += 1
prep = [
    ["SETUP_GUIDE.md", "Guida passo-passo: setup MCP, compilare input, lanciare run, calibrare scoring", "Pronto", "work/seo/lead-gen/"],
    ["DOMANDE_COLLEGA_OFFPAGE.md", "35 domande strutturate (7 sezioni: publisher, workflow, metriche, tool, contenuti, pain point, dashboard)", "Pronto", "work/seo/lead-gen/"],
    ["Domande CMO", "7 domande strategiche per il meeting (chi scrive, target, mercati, KPI, budget, timeline, scenario)", "Pronto", "work/seo/lead-gen/output/"],
    ["Dashboard preview", "Preview 3 pagine stile Papernest con dati fittizi", "Pronto", "work/seo/lead-gen/dashboard/"],
    ["Forecast 4 tier", "Tabella €0-100/mese con stime conservative", "Pronto", "In questo Excel"],
]
for row_data in prep:
    write_data_row(ws8, r, row_data, True)
    ws8.cell(row=r, column=3).fill = fill_success
    r += 1
r += 1

write_section_title(ws8, r, "STACK DASHBOARD OPERATIVA", 4)
r += 1
write_header_row(ws8, r, ["Pagina", "Contenuto", "Funzionalita'", "Utente target"])
r += 1
dashboard = [
    ["Welcome", "4 KPI live + funnel conversione", "Lead Attivi, Qualificati, Tasso Conversione, Da Contattare", "Manager / CMO"],
    ["Lead Attivi", "Tabella filtri per prodotto, score, settore, regione", "Colonne CRM-ready, messaggio sales espandibile", "Sales team"],
    ["Storico", "Filtri per data e status", "Dropdown: Non contattato → In attesa → Convertito", "Sales team"],
]
for row_data in dashboard:
    write_data_row(ws8, r, row_data, True)
    r += 1

ws8.column_dimensions["A"].width = 28
ws8.column_dimensions["B"].width = 50
ws8.column_dimensions["C"].width = 45
ws8.column_dimensions["D"].width = 22


# =====================================================
# Print settings for all sheets
# =====================================================
for ws in wb.worksheets:
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_format.defaultRowHeight = 22
    ws.freeze_panes = "A4"

output_path = "/Users/alessandro.noto/Desktop/pursuance-hub/work/seo/lead-gen/output/lead_gen_executive_report.xlsx"
wb.save(output_path)
print(f"Saved: {output_path}")
