from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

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
ERROR = "FF2056"

font_title = Font(name="Arial", size=16, bold=True, color=WHITE)
font_subtitle = Font(name="Arial", size=11, color=WHITE)
font_header = Font(name="Arial", size=11, bold=True, color=WHITE)
font_body = Font(name="Arial", size=10, color=NAVY)
font_body_bold = Font(name="Arial", size=10, bold=True, color=NAVY)
font_section = Font(name="Arial", size=13, bold=True, color=PRIMARY)
font_small = Font(name="Arial", size=9, color="666666")
font_code = Font(name="Courier New", size=9, color=NAVY)

fill_navy = PatternFill("solid", fgColor=NAVY)
fill_primary = PatternFill("solid", fgColor=PRIMARY)
fill_header = PatternFill("solid", fgColor=HEADER_BG)
fill_light = PatternFill("solid", fgColor=LIGHT_BG)
fill_white = PatternFill("solid", fgColor=WHITE)
fill_success = PatternFill("solid", fgColor="E8F5E9")
fill_warning = PatternFill("solid", fgColor="FFF3E0")
fill_pending = PatternFill("solid", fgColor="E3F2FD")
fill_planned = PatternFill("solid", fgColor="ECEFF1")
fill_error = PatternFill("solid", fgColor="FFEBEE")
fill_teal_light = PatternFill("solid", fgColor="E0F7FA")

align_center = Alignment(horizontal="center", vertical="center", wrap_text=True)
align_left = Alignment(horizontal="left", vertical="center", wrap_text=True)
align_top = Alignment(horizontal="left", vertical="top", wrap_text=True)

thin_border = Border(
    left=Side(style="thin", color=BORDER_COLOR),
    right=Side(style="thin", color=BORDER_COLOR),
    top=Side(style="thin", color=BORDER_COLOR),
    bottom=Side(style="thin", color=BORDER_COLOR),
)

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
        cell.alignment = align_left if i <= 2 else align_center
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
# SHEET 1 — PIPELINE DETTAGLIATA
# =====================================================
ws1 = wb.active
ws1.title = "Pipeline Fase A"
ws1.sheet_properties.tabColor = PRIMARY

r = 1
r = write_title_banner(ws1, r, "PIPELINE FASE A — BUILD DATABASE", "3 orchestrazioni sequenziali con checkpoint umani", 6)
r += 1

# Step 1
write_section_title(ws1, r, "STEP 1 — Input Composer (preparazione)", 6)
r += 1
write_header_row(ws1, r, ["Aspetto", "Dettaglio", "File coinvolto", "Modificabile?", "Quando modificare", "Note"])
r += 1
step1 = [
    ["Input richiesto", "Scheda prodotto: cosa distribuisci/vendi, a chi, perche'", "input/product_spec.md", "Si'", "Prima di ogni run", "Obbligatorio"],
    ["Input richiesto", "Profilo target ideale: ruolo, seniority, settore, dimensione", "input/icp_definition.md", "Si'", "Prima di ogni run", "Obbligatorio"],
    ["Input richiesto", "Parametri: geo, ATECO, filtri negativi, seed list", "input/target_params.md", "Si'", "Prima di ogni run", "Obbligatorio"],
    ["Validazione", "Controlla campi mancanti → si ferma e dice cosa manca", "data/input_schema.md", "Si'", "Per rendere piu'/meno strict", "Gate bloccante"],
    ["Selezione modello", "Sceglie publisher_outreach vs b2b_sales in base a product_spec", "data/icp_scoring.json", "Si'", "Per calibrare pesi/soglie", "Automatico"],
    ["Queries di ricerca", "Compila da template fissi (non inventa, riempie variabili)", "data/query_templates.json", "Si'", "Per aggiungere fonti", "Deterministico"],
    ["Output", "Brief strutturato: value proposition, queries, criteri scoring", ".tmp/context_brief.md", "No", "-", "Checkpoint: approva o rigenera"],
]
for row_data in step1:
    write_data_row(ws1, r, row_data, True)
    r += 1
r += 1

# Step 2
write_section_title(ws1, r, "STEP 2 — Entity Sourcer (trovare le entita')", 6)
r += 1
write_header_row(ws1, r, ["Fonte", "Cosa cerca", "Tipo target", "Dati raccolti", "Costo", "Note"])
r += 1
step2 = [
    ["Ahrefs", "Content Explorer per topic + filtro DR/traffico", "Publisher", "DR, traffico, tipo testata, topic", "Gia' pagato", "Primo caso d'uso"],
    ["Google News", "Testate che coprono il settore", "Publisher", "Nome, sito, topic coperti", "Free", "-"],
    ["Web search", "Blog, media per keyword di settore", "Publisher", "Nome, sito, settore", "Incluso", "Claude Code built-in"],
    ["LinkedIn", "Profili editoriali", "Publisher", "Nome, ruolo, testata", "Free", "No-cookies via Apify"],
    ["Directory editoriali", "Elenchi testate di settore", "Publisher", "Nome, sito, contatti", "Free", "-"],
    ["Web search", "Aziende per settore + geo", "B2B (futuro)", "Nome, sito, settore", "Incluso", "-"],
    ["Google Maps (Apify)", "Aziende locali", "B2B (futuro)", "Nome, indirizzo, telefono, sito", "Free tier $5/mese", "-"],
    ["LinkedIn Company (Apify)", "Profili aziendali", "B2B (futuro)", "Nome, dimensione, settore", "Free tier", "No-cookies, no login"],
    ["Registri pubblici", "Camera di Commercio", "B2B (futuro)", "P.IVA, ATECO, fatturato", "Free", "-"],
    ["Directory di settore", "Elenchi aziende specializzate", "B2B (futuro)", "Nome, sito, settore", "Free", "-"],
]
for row_data in step2:
    write_data_row(ws1, r, row_data, True)
    r += 1
r += 1

# Dedup
write_section_title(ws1, r, "DEDUPLICAZIONE (3 livelli, deterministica)", 6)
r += 1
write_header_row(ws1, r, ["Livello", "Metodo", "Azione", "Tipo", "Affidabilita'", "Esempio"])
r += 1
dedup = [
    ["1", "Stesso dominio web", "Merge automatico", "Deterministico", "ALTA", "www.energia.it e energia.it → merge"],
    ["2", "Stessa P.IVA (se presente)", "Merge automatico", "Deterministico", "ALTA", "IT12345678901 duplicato → merge"],
    ["3", "Nome simile >=85%", "Flag 'possible_duplicate'", "Fuzzy", "MEDIA", "Energia SpA vs Energia S.p.A. → flag"],
]
for row_data in dedup:
    write_data_row(ws1, r, row_data, True)
    aff = ws1.cell(row=r, column=5)
    aff.fill = fill_success if row_data[4] == "ALTA" else fill_warning
    r += 1
r += 1

# Step 2 output
ws1.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
ws1.cell(row=r, column=1, value="Output Step 2: .tmp/entities.csv (dati strutturati) + .tmp/entities.md (report leggibile). Checkpoint: 'Trovate N testate, X% con score >= soglia. Procedere?'").font = font_body_bold
ws1.cell(row=r, column=1).alignment = align_left
ws1.cell(row=r, column=1).fill = fill_teal_light
ws1.cell(row=r, column=1).border = thin_border
r += 2

# Step 3
write_section_title(ws1, r, "STEP 3 — Contact Enricher (persone + qualificazione)", 6)
r += 1
write_header_row(ws1, r, ["Sub-step", "Azione", "Metodo", "Per Publisher", "Per B2B", "Note"])
r += 1
step3 = [
    ["3.1", "Trova contatto giusto", "LinkedIn pubblico, pagina Team, Apify", "Editor, content manager, giornalista", "CEO, VP, Director", "Decision maker"],
    ["3.2", "Genera email", "Pattern deterministici (nome.cognome@, n.cognome@)", "Anche editor@, redazione@", "Solo individuali", "Tutte marcate 'unverified'"],
    ["3.3", "Qualifica (scoring)", "Rule-based JSON + AI fallback", "Reach/Authority/Relevance/Timeliness", "Budget/Authority/Need/Timeline", "~75% deterministico"],
    ["3.4", "Predici pain point/hook", "Scraping sito + segnali + report settore", "Hook: perche' ripubblicare", "Pain point: problema risolvibile", "Fonte esplicita sempre"],
    ["3.5", "Scrivi messaggio", "Template + personalizzazione AI", "Partnership editoriale, non vendita", "Opener → value prop → CTA soft", "Max 150 parole, check anti-template"],
    ["3.6", "Opt-out", "Riga fissa in ogni messaggio", "'Rispondi cancellami'", "'Rispondi cancellami'", "GDPR obbligatorio"],
]
for row_data in step3:
    write_data_row(ws1, r, row_data, True)
    r += 1

ws1.column_dimensions["A"].width = 22
ws1.column_dimensions["B"].width = 38
ws1.column_dimensions["C"].width = 40
ws1.column_dimensions["D"].width = 30
ws1.column_dimensions["E"].width = 25
ws1.column_dimensions["F"].width = 25


# =====================================================
# SHEET 2 — SCORING DETTAGLIATO
# =====================================================
ws2 = wb.create_sheet("Scoring Dettagliato")
ws2.sheet_properties.tabColor = TEAL

r = 1
r = write_title_banner(ws2, r, "SCORING — DETTAGLIO TECNICO", "Formula, regole, pesi, soglie — tutto configurabile", 6)
r += 1

write_section_title(ws2, r, "MODELLO: Publisher Outreach", 6)
r += 1
write_header_row(ws2, r, ["Criterio", "Peso", "Range", "Metodo", "Esempio regola", "Tipo"])
r += 1
sp = [
    ["Reach", 0.30, "1-5", "DR Ahrefs + traffico → regole fisse", "DR>50 e traffico>50K → 5; DR 30-50 → 3", "Deterministico"],
    ["Authority", 0.25, "1-5", "Ruolo di chi decide → regole su job title", "Editor-in-chief=5, Editor=4, Journalist=3", "Deterministico"],
    ["Relevance", 0.30, "1-5", "Match topic testata-contenuto → regole + AI fallback", "Topic 'energia' su testata economia → 4", "Regole + AI"],
    ["Timeliness", 0.15, "1-5", "Frequenza e velocita' pubblicazione → segnali", "Pubblica daily=5, weekly=3, monthly=1", "Deterministico"],
]
for row_data in sp:
    write_data_row(ws2, r, row_data, True)
    ws2.cell(row=r, column=2).number_format = '0%'
    tipo_cell = ws2.cell(row=r, column=6)
    tipo_cell.fill = fill_success if row_data[5] == "Deterministico" else fill_warning
    r += 1
r += 1

ws2.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
ws2.cell(row=r, column=1, value="Formula: (D1 x w1 + D2 x w2 + D3 x w3 + D4 x w4) x 2 → Score 0-10. Qualificato se >= 6/10.").font = font_body_bold
ws2.cell(row=r, column=1).fill = fill_teal_light
ws2.cell(row=r, column=1).alignment = align_left
ws2.cell(row=r, column=1).border = thin_border
r += 2

write_section_title(ws2, r, "MODELLO: B2B Sales (futuro)", 6)
r += 1
write_header_row(ws2, r, ["Criterio", "Peso", "Range", "Metodo", "Esempio regola", "Tipo"])
r += 1
sb = [
    ["Budget", 0.25, "1-5", "Fatturato/dipendenti → regole fisse", ">500 dip.=5, 200-500=4, 50-200=3", "Deterministico"],
    ["Authority", 0.30, "1-5", "Job title → regex pattern matching", "CEO=5, VP=4, Director=3, Manager=2", "Deterministico"],
    ["Need", 0.30, "1-5", "Correlazione prodotto-azienda → matrice affinita'", "Manifatturiero+report energia → 4 (da JSON)", "Regole + AI"],
    ["Timeline", 0.15, "1-5", "Base 2 + bonus per segnali osservabili", "Hiring energy role +1, funding round +1", "Deterministico"],
]
for row_data in sb:
    write_data_row(ws2, r, row_data, True)
    ws2.cell(row=r, column=2).number_format = '0%'
    tipo_cell = ws2.cell(row=r, column=6)
    tipo_cell.fill = fill_success if row_data[5] == "Deterministico" else fill_warning
    r += 1
r += 2

# Pain points
write_section_title(ws2, r, "PAIN POINT / HOOK — Fonti e affidabilita'", 6)
r += 1
write_header_row(ws2, r, ["Tipo fonte", "Significato", "Affidabilita'", "Uso in conversazione", "Esempio publisher", "Esempio B2B"])
r += 1
sources = [
    ["website", "Trovato sul sito dell'entita'", "ALTA", "Citabile direttamente", "'Rubrica energia attiva dal 2020'", "'Reparti produttivi energivori'"],
    ["industry_report", "Da report/articolo di settore", "ALTA", "Citabile con fonte", "'Settore in crescita +12% (ANSA)'", "'Costi energia +30% (ARERA)'"],
    ["signal", "Segnale osservabile (hiring, nuova sezione)", "MEDIA", "Usabile con cautela", "'Nuova sezione economia aperta'", "'Assume Energy Manager'"],
    ["speculative", "Dedotto senza evidenza diretta", "BASSA", "Solo come ipotesi — ETICHETTATO", "'Potrebbe coprire topic energia'", "'Probabili costi elevati'"],
]
for row_data in sources:
    write_data_row(ws2, r, row_data, True)
    aff = ws2.cell(row=r, column=3)
    if row_data[2] == "ALTA": aff.fill = fill_success
    elif row_data[2] == "MEDIA": aff.fill = fill_warning
    else: aff.fill = fill_error
    r += 1
r += 2

# Data quality
write_section_title(ws2, r, "DATA QUALITY — Regole di scarto", 6)
r += 1
write_header_row(ws2, r, ["Regola", "Condizione", "Azione", "Motivo", "Recuperabile?", "Come"])
r += 1
quality = [
    ["Entita' senza nome", "nome = null", "Scartata", "Non identificabile", "No", "-"],
    ["Entita' senza sito", "sito = null", "Scartata", "Non verificabile", "No", "-"],
    ["Contatto senza nome + ruolo", "nome = null AND ruolo = null", "Scartato", "Non qualificabile", "Si'", "Ricerca manuale"],
    ["Score non calcolabile", "Dati insufficienti per scoring", "Flag 'manual_review'", "Richiede giudizio umano", "Si'", "Review manuale"],
    ["Email dominio personale", "gmail, hotmail, yahoo, libero...", "Scartata", "GDPR — solo email aziendali", "No", "Blacklist in email_patterns.json"],
]
for row_data in quality:
    write_data_row(ws2, r, row_data, True)
    r += 1

ws2.column_dimensions["A"].width = 25
ws2.column_dimensions["B"].width = 30
ws2.column_dimensions["C"].width = 18
ws2.column_dimensions["D"].width = 40
ws2.column_dimensions["E"].width = 35
ws2.column_dimensions["F"].width = 30


# =====================================================
# SHEET 3 — FILE DI CONFIGURAZIONE
# =====================================================
ws3 = wb.create_sheet("Configurazione")
ws3.sheet_properties.tabColor = WARNING

r = 1
r = write_title_banner(ws3, r, "FILE DI CONFIGURAZIONE", "Cosa toccare, quando, e perche'", 6)
r += 1

write_header_row(ws3, r, ["File", "Path", "Cosa controlla", "Quando modificarlo", "Formato", "Rischio se sbagliato"])
r += 1
configs = [
    ["icp_scoring.json", "data/", "Modelli scoring (publisher + B2B), pesi, soglie", "Per calibrare su target diverso", "JSON", "Score errati → lead non qualificati o falsi positivi"],
    ["query_templates.json", "data/", "Template queries di ricerca con variabili", "Per aggiungere fonti o raffinare ricerche", "JSON", "Basso — queries meno efficaci"],
    ["email_patterns.json", "data/", "Pattern email + blacklist domini personali", "Per aggiungere pattern (editor@, redazione@)", "JSON", "Email non trovate o GDPR violation"],
    ["ateco_codes.json", "data/", "Codici ATECO 2025 per classificazione B2B", "Raro — solo se ISTAT aggiorna", "JSON", "Classificazione errata aziende"],
    ["industry_product_affinity.json", "data/", "Matrice affinita' settore-prodotto (Need)", "Compilata automaticamente da Orch 1", "JSON", "Need score impreciso"],
    ["api_budget.json", "data/", "Crediti API rimasti per servizio + soglie", "Dopo ogni run — sistema controlla prima di partire", "JSON", "Pipeline si ferma per budget"],
    ["input_schema.md", "data/", "Campi obbligatori per i 3 file input", "Per rendere piu'/meno strict validazione", "Markdown", "Input incompleti passano validazione"],
    ["publishers_schema.json", "data/", "Schema CSV per output Orch 2 (publisher)", "DA CREARE — schema formale passaggio dati", "JSON", "Inconsistenza tra step"],
    ["excel_output_schema.json", "data/", "Schema colonne Excel finale", "DA CREARE — per coerenza output", "JSON", "Output non CRM-ready"],
    ["product_spec.md", "input/", "Scheda prodotto: cosa, a chi, perche'", "Prima di ogni run", "Markdown", "Sistema non sa cosa cercare"],
    ["icp_definition.md", "input/", "Profilo target ideale", "Prima di ogni run", "Markdown", "Target sbagliato"],
    ["target_params.md", "input/", "Geo, ATECO, filtri, seed list", "Prima di ogni run", "Markdown", "Ricerca troppo ampia/stretta"],
]
for row_data in configs:
    write_data_row(ws3, r, row_data, True)
    if "DA CREARE" in row_data[3]:
        ws3.cell(row=r, column=4).fill = fill_warning
    r += 1

ws3.column_dimensions["A"].width = 30
ws3.column_dimensions["B"].width = 10
ws3.column_dimensions["C"].width = 42
ws3.column_dimensions["D"].width = 38
ws3.column_dimensions["E"].width = 12
ws3.column_dimensions["F"].width = 38


# =====================================================
# SHEET 4 — STACK TECNICO
# =====================================================
ws4 = wb.create_sheet("Stack Tecnico")
ws4.sheet_properties.tabColor = SUCCESS

r = 1
r = write_title_banner(ws4, r, "STACK TECNICO", "Tutti i componenti — costo, limiti, alternative", 6)
r += 1

write_header_row(ws4, r, ["Componente", "Tool", "Costo", "Limite free tier", "Alternativa upgrade", "Note"])
r += 1
stack = [
    ["Ricerca publisher", "Ahrefs (gia' in uso)", "Gia' pagato", "-", "-", "Content Explorer + filtro DR/traffico"],
    ["Scraping siti", "Firecrawl MCP", "Free", "500 pagine/mese", "Pay-as-you-go", "Estrazione dati strutturati"],
    ["Scraping entita'", "Apify MCP", "Free tier $5/mese", "~30-80 entita'/run", "Pay-as-you-go", "Google Maps, LinkedIn no-cookies"],
    ["Email finding", "Pattern deterministico", "Free", "-", "Hunter.io starter €25/mese", "Pattern in email_patterns.json"],
    ["Email validazione", "Hunter.io free", "Free", "25 verifiche/mese", "Starter: 200 verifiche", "Solo validazione, non discovery"],
    ["Web search", "Claude Code built-in", "Incluso", "-", "-", "Per queries generiche"],
    ["Classificazione", "ATECO codes JSON", "Free", "-", "-", "Statico, versioned"],
    ["Qualificazione", "Rule-based JSON", "Incluso", "-", "-", "~75% deterministico"],
    ["AI fallback", "Claude (Relevance/Need)", "Incluso", "~10-15% dei lead", "-", "Solo dove matrice affinita' non copre"],
    ["Output Excel", "Python openpyxl", "Free", "-", "-", "CRM-ready con 2 sheet"],
    ["Database", "Google Sheets", "Free", "-", "-", "Backend persistente"],
    ["Dashboard", "Google Sheets + Apps Script", "Free", "-", "-", "Web App, auth Workspace"],
    ["Orchestrazione", "Claude Code skill workflow", "Incluso", "-", "-", "3 skill sequenziali"],
]
for row_data in stack:
    write_data_row(ws4, r, row_data, True)
    cost = ws4.cell(row=r, column=3)
    if "Free" in row_data[2] or "Incluso" in row_data[2]:
        cost.fill = fill_success
    elif "pagato" in row_data[2]:
        cost.fill = fill_pending
    r += 1
r += 2

# MCP Servers
write_section_title(ws4, r, "MCP SERVER RICHIESTI", 6)
r += 1
write_header_row(ws4, r, ["MCP Server", "Comando setup", "Cosa fa", "Actors usati", "Costo", "Note"])
r += 1
mcp = [
    ["Apify MCP", "npx -y @apify/actors-mcp-server", "Scraping Actors per entita'", "Google Maps, LinkedIn no-cookies", "Free tier $5/mese", "No login, no cookies"],
    ["Firecrawl MCP", "npx -y @firecrawl/mcp", "Estrazione dati strutturati da siti", "-", "Free 500 pag/mese", "Per pagine Team/Chi siamo"],
]
for row_data in mcp:
    write_data_row(ws4, r, row_data, True)
    r += 1

ws4.column_dimensions["A"].width = 22
ws4.column_dimensions["B"].width = 35
ws4.column_dimensions["C"].width = 18
ws4.column_dimensions["D"].width = 30
ws4.column_dimensions["E"].width = 28
ws4.column_dimensions["F"].width = 30


# =====================================================
# SHEET 5 — FASE B + GUIDA OPERATIVA
# =====================================================
ws5 = wb.create_sheet("Fase B & Operativita'")
ws5.sheet_properties.tabColor = "FF2056"

r = 1
r = write_title_banner(ws5, r, "FASE B + GUIDA OPERATIVA", "Attivazione rapida e come dare input al sistema", 5)
r += 1

write_section_title(ws5, r, "FASE B — Attivazione rapida (target: 2 ore)", 5)
r += 1
write_header_row(ws5, r, ["Step", "Azione", "Input", "Output", "Tempo stimato"])
r += 1
faseb = [
    ["1", "Filtra publisher per topic match, DR, velocita'", "Notizia + Database", "Publisher rilevanti", "~30 min"],
    ["2", "Genera lista distribuzione con hook personalizzato", "Publisher filtrati", "Nome, email, hook specifico", "~30 min"],
    ["3", "Output per outreach: CSV / lista pronta per invio", "Lista distribuzione", "Deliverable per team off-page", "~1 ora"],
]
for row_data in faseb:
    write_data_row(ws5, r, row_data, True)
    r += 1
r += 2

# Come lanciare
write_section_title(ws5, r, "COME LANCIARE — Fase A (build database)", 5)
r += 1
write_header_row(ws5, r, ["Step", "Comando", "Cosa succede", "Tuo ruolo", "Tempo"])
r += 1
launch_a = [
    ["1", "Compila 3 file in input/", "Definisci prodotto, target, parametri", "Scrivi/aggiorna i file", "~15 min"],
    ["2", "'Lancia step 1'", "Sistema valida e produce brief", "Rivedi brief → approva o correggi", "~5 min"],
    ["3", "'Lancia step 2'", "Trova entita' da tutte le fonti", "Rivedi numeri → approva/amplia/restringi", "~10-30 min"],
    ["4", "'Lancia step 3'", "Arricchisce contatti, qualifica, scrive messaggi", "Rivedi output finale → approva", "~15-45 min"],
    ["5", "Database pronto", "Excel in output/ + push a Google Sheet", "Consegna alla collega per outreach", "-"],
]
for row_data in launch_a:
    write_data_row(ws5, r, row_data, True)
    r += 1
r += 2

write_section_title(ws5, r, "COME LANCIARE — Fase B (attivazione rapida)", 5)
r += 1
write_header_row(ws5, r, ["Step", "Comando", "Cosa succede", "Tuo ruolo", "Tempo"])
r += 1
launch_b = [
    ["1", "'Notizia: [descrizione]'", "Sistema filtra publisher dal DB", "Rivedi lista → approva", "~15 min"],
    ["2", "Lista pronta", "CSV/lista distribuzione generata", "Consegna alla collega", "~5 min"],
]
for row_data in launch_b:
    write_data_row(ws5, r, row_data, True)
    r += 1
r += 2

# Come calibrare
write_section_title(ws5, r, "COME CALIBRARE I RISULTATI", 5)
r += 1
write_header_row(ws5, r, ["Scenario", "Cosa dire", "Cosa cambia", "File modificato", "Effetto"])
r += 1
calibrate = [
    ["Reach conta di piu'", "'La reach conta di piu''", "Peso reach nel modello", "data/icp_scoring.json", "Publisher con alto DR/traffico salgono"],
    ["Ampliare settori", "'Cerca anche testate di economia'", "Parametri di ricerca", "input/target_params.md", "Piu' risultati, forse meno rilevanti"],
    ["Abbassare soglia", "'Soglia qualificazione a 5'", "qualification_threshold", "data/icp_scoring.json", "Piu' lead qualificati, qualita' media piu' bassa"],
    ["Aggiungere seed", "'Aggiungi queste testate come seed'", "Seed list", "input/target_params.md", "Sistema verifica e include"],
    ["Query migliori", "'Questa query funziona bene'", "Template queries", "data/query_templates.json", "Ricerche future piu' efficaci"],
    ["Scoring da aggiustare", "'Questo lead non doveva passare'", "Regole scoring", "data/icp_scoring.json", "Scoring piu' preciso"],
]
for row_data in calibrate:
    write_data_row(ws5, r, row_data, True)
    r += 1

ws5.column_dimensions["A"].width = 22
ws5.column_dimensions["B"].width = 38
ws5.column_dimensions["C"].width = 38
ws5.column_dimensions["D"].width = 28
ws5.column_dimensions["E"].width = 35


# =====================================================
# SHEET 6 — GDPR & PROTEZIONI
# =====================================================
ws6 = wb.create_sheet("GDPR & Protezioni")
ws6.sheet_properties.tabColor = SUCCESS

r = 1
r = write_title_banner(ws6, r, "GDPR & PROTEZIONI", "Privacy by design — regole, budget, data quality", 5)
r += 1

write_section_title(ws6, r, "COMPLIANCE GDPR", 5)
r += 1
write_header_row(ws6, r, ["Principio", "Implementazione", "Base legale", "Publisher vs B2B", "Stato"])
r += 1
gdpr = [
    ["Base legale", "Art. 6(1)(f) — Legittimo interesse con balancing test", "Art. 6(1)(f) GDPR", "B2B: cold sales. Publisher: partnership editoriale (balancing test diverso)", "Attivo (publisher da estendere)"],
    ["Solo dati professionali", "Email aziendali, ruoli, telefoni aziendali", "Minimizzazione", "Uguale", "Attivo"],
    ["Solo fonti pubbliche", "Siti web, LinkedIn pubblico, registri", "Trasparenza", "Uguale", "Attivo"],
    ["Blacklist domini personali", "gmail, hotmail, yahoo, libero → scartati", "GDPR", "Publisher: accettati editor@, redazione@", "Attivo"],
    ["Opt-out obbligatorio", "'Rispondi cancellami' in ogni messaggio", "Art. 21 GDPR", "Uguale", "Attivo"],
    ["Data retention 90 giorni", "Eliminazione automatica se nessuna risposta", "Limitazione conservazione", "Uguale", "Attivo"],
    ["Logging trattamenti", "Fonti, date, n. soggetti per ogni operazione", "Accountability", "Uguale", "Attivo"],
]
for row_data in gdpr:
    write_data_row(ws6, r, row_data, True)
    r += 1
r += 2

write_section_title(ws6, r, "BUDGET API — Controlli automatici", 5)
r += 1
write_header_row(ws6, r, ["Servizio", "Limite free tier", "Soglia allarme", "Azione se sotto soglia", "File di controllo"])
r += 1
budget = [
    ["Apify", "$5/mese (free tier)", "Crediti < soglia minima", "Stop + avvisa utente", "data/api_budget.json"],
    ["Firecrawl", "500 pagine/mese", "Pagine < 50 rimaste", "Stop + avvisa utente", "data/api_budget.json"],
    ["Hunter.io", "25 verifiche/mese", "Verifiche < 5 rimaste", "Stop + avvisa utente", "data/api_budget.json"],
]
for row_data in budget:
    write_data_row(ws6, r, row_data, True)
    r += 1

ws6.column_dimensions["A"].width = 28
ws6.column_dimensions["B"].width = 38
ws6.column_dimensions["C"].width = 28
ws6.column_dimensions["D"].width = 42
ws6.column_dimensions["E"].width = 30


# =====================================================
# SHEET 7 — LIMITAZIONI & PUNTI CRITICI
# =====================================================
ws7 = wb.create_sheet("Limitazioni")
ws7.sheet_properties.tabColor = "FF2056"

r = 1
r = write_title_banner(ws7, r, "LIMITAZIONI ATTUALI E PUNTI CRITICI", "Cosa manca, cosa dipende da cosa, rischi", 5)
r += 1

write_header_row(ws7, r, ["Limitazione", "Descrizione", "Impatto", "Dipende da", "Soluzione / Workaround"])
r += 1
limits = [
    ["Skill non scritte", "Le 4 SKILL.md in skills/ sono da popolare", "Pipeline non eseguibile", "Brief CMO 31 marzo", "Scrivere dopo il meeting"],
    ["Schema intermedi mancanti", "publishers_schema.json e excel_output_schema.json da creare", "Possibile inconsistenza tra step", "Definizione output Orch 2", "Creare prima del primo run"],
    ["GDPR basis incompleta", "gdpr_basis.md scritto per B2B, manca sezione publisher", "Balancing test non documentato", "Tipo di outreach", "Aggiungere sezione partnership editoriale"],
    ["Scoring ~75% (non 90%)", "Dipende da copertura matrice affinita'", "Per prodotti nuovi, AI fallback > 15%", "Matrice industry_product_affinity.json", "Compilare matrice per ogni nuovo prodotto"],
    ["Dashboard non live", "Architettura decisa, preview pronta", "Nessun monitoraggio real-time", "Primo run con dati reali", "Implementare Apps Script post-run"],
    ["Free tier limitato", "30-80 entita' per run", "Non scalabile per volumi alti", "Budget", "Upgrade API (vedi forecast tier)"],
    ["Email non verificate", "Sistema genera pattern, non verifica", "Possibili bounce", "Hunter.io 25/mese", "Upgrade Hunter.io starter (200/mese)"],
    ["Meeting CMO (31 marzo)", "Budget, KPI, mercati, chi scrive report", "Parametri operativi da confermare", "Decisioni management", "Prepararsi con le 7 domande"],
    ["Interview collega non fatta", "35 domande pronte, risposte pendenti", "Requisiti reali non mappati", "Disponibilita' collega", "Schedulare post-brief CMO"],
]

for row_data in limits:
    write_data_row(ws7, r, row_data, True)
    r += 1

ws7.column_dimensions["A"].width = 28
ws7.column_dimensions["B"].width = 45
ws7.column_dimensions["C"].width = 30
ws7.column_dimensions["D"].width = 32
ws7.column_dimensions["E"].width = 38


# =====================================================
# SHEET 8 — DIVISIONE LAVORO
# =====================================================
ws8 = wb.create_sheet("Team & Workflow")
ws8.sheet_properties.tabColor = PENDING

r = 1
r = write_title_banner(ws8, r, "TEAM, WORKFLOW E FEEDBACK LOOP", "Chi fa cosa, flusso operativo, come migliorare il sistema", 5)
r += 1

write_section_title(ws8, r, "DIVISIONE LAVORO", 5)
r += 1
write_header_row(ws8, r, ["Chi", "Effort", "Ruolo", "Tool", "Responsabilita'"])
r += 1
write_data_row(ws8, r, ["Alessandro", "20%", "Architettura & Esecuzione", "Claude Code Max, repo", "Design, config, esecuzione pipeline, quality check"], True)
r += 1
write_data_row(ws8, r, ["Collega off-page", "50%", "Ricerca & Outreach", "Ahrefs, Google Sheet, tool outreach, Claude free", "Ricerca publisher, compilazione DB, outreach, relazioni"], True)
r += 2

write_section_title(ws8, r, "FLUSSO OPERATIVO", 5)
r += 1
write_header_row(ws8, r, ["Step", "Azione", "Chi", "Output", "Note"])
r += 1
workflow = [
    ["1", "Cerca publisher su Ahrefs, compila Google Sheet template", "Collega off-page", "Sheet compilato", "Seed list per il sistema"],
    ["2", "Importa dati come seed list nel sistema", "Alessandro", "Seed list in target_params.md", "Copia da Sheet a file"],
    ["3", "Sistema arricchisce, qualifica, produce DB completo", "Sistema (auto)", "Database completo", "3 checkpoint approvazione"],
    ["4", "Usa database per outreach quotidiano", "Collega off-page", "Contatti inviati", "Dal Google Sheet persistente"],
    ["5", "Notizia → Fase B → lista distribuzione → invio", "Sistema + collega", "Report distribuito", "Target: 2 ore"],
]
for row_data in workflow:
    write_data_row(ws8, r, row_data, True)
    r += 1
r += 2

# Feedback loop
write_section_title(ws8, r, "COME MIGLIORARE IL SISTEMA (feedback loop)", 5)
r += 1
write_header_row(ws8, r, ["Evento", "Azione", "File da aggiornare", "Chi lo fa", "Effetto"])
r += 1
feedback = [
    ["Fallimento ricorrente", "Aggiornare Gotchas della skill", "skills/*/SKILL.md", "Alessandro", "Evita stesso errore in futuro"],
    ["Nuovo pattern email scoperto", "Aggiungere al JSON", "data/email_patterns.json", "Alessandro", "Piu' email trovate"],
    ["Query che funziona bene", "Aggiungere al template", "data/query_templates.json", "Alessandro", "Ricerche future migliori"],
    ["Scoring da aggiustare", "Modificare regole/pesi", "data/icp_scoring.json", "Alessandro", "Lead piu' precisi"],
    ["Nuova fonte da aggiungere", "Aggiungere canale di ricerca", "skills/company-sourcer/SKILL.md", "Alessandro", "Piu' entita' trovate"],
    ["Post-run", "Aggiornare crediti API", "data/api_budget.json", "Alessandro", "Budget sempre aggiornato"],
]
for row_data in feedback:
    write_data_row(ws8, r, row_data, True)
    r += 1

ws8.column_dimensions["A"].width = 25
ws8.column_dimensions["B"].width = 45
ws8.column_dimensions["C"].width = 30
ws8.column_dimensions["D"].width = 22
ws8.column_dimensions["E"].width = 32


# =====================================================
# Print settings
# =====================================================
for ws in wb.worksheets:
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_format.defaultRowHeight = 22
    ws.freeze_panes = "A4"

output_path = "/Users/alessandro.noto/Desktop/pursuance-hub/work/seo/lead-gen/output/lead_gen_report_tecnico.xlsx"
wb.save(output_path)
print(f"Saved: {output_path}")
