from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, Protection
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.comments import Comment

wb = Workbook()

NAVY = "212430"
PRIMARY = "5A52FF"
TEAL = "02C5AE"
WHITE = "FFFFFF"
LIGHT_BG = "F5F6FA"
HEADER_BG = "E8E6FF"
SUCCESS = "00BC7D"
WARNING = "FFA726"
BORDER_COLOR = "D0D3E0"
INPUT_BG = "FFFFF0"

font_title = Font(name="Arial", size=16, bold=True, color=WHITE)
font_subtitle = Font(name="Arial", size=11, color=WHITE)
font_header = Font(name="Arial", size=11, bold=True, color=WHITE)
font_body = Font(name="Arial", size=10, color=NAVY)
font_body_bold = Font(name="Arial", size=10, bold=True, color=NAVY)
font_section = Font(name="Arial", size=13, bold=True, color=PRIMARY)
font_small = Font(name="Arial", size=9, color="888888")
font_example = Font(name="Arial", size=10, color="999999", italic=True)
font_instruction = Font(name="Arial", size=10, color=PRIMARY)

fill_navy = PatternFill("solid", fgColor=NAVY)
fill_primary = PatternFill("solid", fgColor=PRIMARY)
fill_header = PatternFill("solid", fgColor=HEADER_BG)
fill_light = PatternFill("solid", fgColor=LIGHT_BG)
fill_white = PatternFill("solid", fgColor=WHITE)
fill_input = PatternFill("solid", fgColor=INPUT_BG)
fill_success = PatternFill("solid", fgColor="E8F5E9")
fill_warning = PatternFill("solid", fgColor="FFF3E0")

align_center = Alignment(horizontal="center", vertical="center", wrap_text=True)
align_left = Alignment(horizontal="left", vertical="center", wrap_text=True)

thin_border = Border(
    left=Side(style="thin", color=BORDER_COLOR),
    right=Side(style="thin", color=BORDER_COLOR),
    top=Side(style="thin", color=BORDER_COLOR),
    bottom=Side(style="thin", color=BORDER_COLOR),
)


# =====================================================
# SHEET 1 — DATABASE PUBLISHER (main working sheet)
# =====================================================
ws1 = wb.active
ws1.title = "Database Publisher"
ws1.sheet_properties.tabColor = PRIMARY

# Title banner
ws1.merge_cells("A1:N1")
ws1.cell(row=1, column=1, value="DATABASE PUBLISHER — Lead Generation Engine").font = font_title
ws1.cell(row=1, column=1).fill = fill_navy
ws1.cell(row=1, column=1).alignment = Alignment(horizontal="center", vertical="center")
for c in range(1, 15):
    ws1.cell(row=1, column=c).fill = fill_navy

ws1.merge_cells("A2:N2")
ws1.cell(row=2, column=1, value="Compila una riga per ogni publisher trovato su Ahrefs. Celle gialle = da compilare. Grigie = calcolate dal sistema.").font = font_subtitle
ws1.cell(row=2, column=1).fill = fill_navy
ws1.cell(row=2, column=1).alignment = Alignment(horizontal="center", vertical="center")
for c in range(1, 15):
    ws1.cell(row=2, column=c).fill = fill_navy

# Headers row 3
headers = [
    "Nome Testata",           # A - obbligatorio
    "Dominio",                # B - obbligatorio
    "DR (Ahrefs)",            # C - obbligatorio
    "Traffico Mensile",       # D - obbligatorio
    "Topic Principali",       # E - obbligatorio
    "Tipo Testata",           # F - obbligatorio (dropdown)
    "Paese",                  # G - obbligatorio (dropdown)
    "Lingua",                 # H - default IT
    "Contatto Trovato",       # I - opzionale
    "Ruolo Contatto",         # J - opzionale
    "Email Contatto",         # K - opzionale
    "LinkedIn Contatto",      # L - opzionale
    "Note",                   # M - opzionale
    "Priorita'",              # N - dropdown
]

for i, h in enumerate(headers, 1):
    cell = ws1.cell(row=3, column=i, value=h)
    cell.font = font_header
    cell.fill = fill_primary
    cell.alignment = align_center
    cell.border = thin_border

# Sub-header row 4: field type indicators
field_types = [
    "Obbligatorio", "Obbligatorio", "Obbligatorio", "Obbligatorio",
    "Obbligatorio", "Obbligatorio", "Obbligatorio", "Default: IT",
    "Se lo trovi", "Se lo trovi", "Se la trovi", "Se lo trovi",
    "Libero", "Scegli dal menu"
]
for i, ft in enumerate(field_types, 1):
    cell = ws1.cell(row=4, column=i, value=ft)
    cell.font = font_small
    if "Obbligatorio" in ft:
        cell.fill = PatternFill("solid", fgColor="FFF9C4")
    else:
        cell.fill = fill_light
    cell.alignment = align_center
    cell.border = thin_border

# Example row 5
examples = [
    "QualEnergia.it",
    "qualenergia.it",
    65,
    120000,
    "energia rinnovabile, fotovoltaico, mercato elettrico",
    "Testata specializzata",
    "Italia",
    "IT",
    "Mario Rossi",
    "Caporedattore",
    "redazione@qualenergia.it",
    "linkedin.com/in/mariorossi",
    "Pubblica spesso report di settore, veloce nella risposta",
    "Alta",
]
for i, ex in enumerate(examples, 1):
    cell = ws1.cell(row=5, column=i, value=ex)
    cell.font = font_example
    cell.fill = fill_light
    cell.alignment = align_left
    cell.border = thin_border

# Example row 6
examples2 = [
    "Rinnovabili.it",
    "rinnovabili.it",
    58,
    85000,
    "rinnovabili, transizione energetica, sostenibilita'",
    "Testata specializzata",
    "Italia",
    "IT",
    "",
    "",
    "info@rinnovabili.it",
    "",
    "Sezione news molto attiva",
    "Media",
]
for i, ex in enumerate(examples2, 1):
    cell = ws1.cell(row=6, column=i, value=ex)
    cell.font = font_example
    cell.fill = fill_light
    cell.alignment = align_left
    cell.border = thin_border

# Example row 7
examples3 = [
    "Il Sole 24 Ore — Energia",
    "ilsole24ore.com",
    89,
    2500000,
    "economia, finanza, energia, mercati",
    "Generalista con sezione energia",
    "Italia",
    "IT",
    "Laura Bianchi",
    "Giornalista sezione Energia",
    "",
    "linkedin.com/in/laurabianchi",
    "DR altissimo ma difficile da raggiungere, serve contatto diretto",
    "Alta",
]
for i, ex in enumerate(examples3, 1):
    cell = ws1.cell(row=7, column=i, value=ex)
    cell.font = font_example
    cell.fill = fill_light
    cell.alignment = align_left
    cell.border = thin_border

# Prepare 100 empty input rows (8-107) with yellow background for mandatory fields
for row in range(8, 108):
    for col in range(1, 15):
        cell = ws1.cell(row=row, column=col)
        cell.border = thin_border
        cell.font = font_body
        cell.alignment = align_left
        if col <= 7:
            cell.fill = fill_input
        else:
            cell.fill = fill_white

# Data validations
dv_tipo = DataValidation(
    type="list",
    formula1='"Testata specializzata,Generalista con sezione energia,Blog/magazine online,Agenzia di stampa,Portale istituzionale,Newsletter,Podcast/video,Altro"',
    allow_blank=True,
    showErrorMessage=True,
    errorTitle="Tipo non valido",
    error="Scegli un tipo dalla lista"
)
dv_tipo.prompt = "Scegli il tipo di testata"
dv_tipo.promptTitle = "Tipo Testata"
ws1.add_data_validation(dv_tipo)
dv_tipo.add("F8:F107")

dv_paese = DataValidation(
    type="list",
    formula1='"Italia,Spagna,Francia,Germania,UK,USA,Altro EU,Altro"',
    allow_blank=True,
    showErrorMessage=True,
)
ws1.add_data_validation(dv_paese)
dv_paese.add("G8:G107")

dv_priorita = DataValidation(
    type="list",
    formula1='"Alta,Media,Bassa,Da valutare"',
    allow_blank=True,
)
ws1.add_data_validation(dv_priorita)
dv_priorita.add("N8:N107")

dv_lingua = DataValidation(
    type="list",
    formula1='"IT,EN,ES,FR,DE,Altro"',
    allow_blank=True,
)
ws1.add_data_validation(dv_lingua)
dv_lingua.add("H8:H107")

# Default "IT" for lingua
for row in range(8, 108):
    ws1.cell(row=row, column=8, value="IT")

# Comments on headers
ws1.cell(row=3, column=1).comment = Comment("Nome completo della testata come appare su Ahrefs", "Sistema")
ws1.cell(row=3, column=2).comment = Comment("Solo il dominio, senza https:// — es: qualenergia.it", "Sistema")
ws1.cell(row=3, column=3).comment = Comment("Domain Rating da Ahrefs. Numero intero 0-100", "Sistema")
ws1.cell(row=3, column=4).comment = Comment("Traffico organico mensile stimato da Ahrefs", "Sistema")
ws1.cell(row=3, column=5).comment = Comment("I 2-4 topic principali della testata, separati da virgola", "Sistema")
ws1.cell(row=3, column=9).comment = Comment("Se trovi un nome specifico (editor, giornalista, caporedattore) scrivilo qui. Non obbligatorio.", "Sistema")
ws1.cell(row=3, column=11).comment = Comment("Email trovata sul sito o su LinkedIn. Anche generica (redazione@, editor@) va bene.", "Sistema")
ws1.cell(row=3, column=13).comment = Comment("Qualsiasi info utile: velocita' di risposta, rapporto esistente, note particolari", "Sistema")

# Column widths
widths = [25, 22, 12, 18, 40, 28, 12, 10, 20, 22, 28, 28, 40, 14]
for i, w in enumerate(widths, 1):
    ws1.column_dimensions[chr(64 + i) if i <= 26 else ""].width = w
from openpyxl.utils import get_column_letter
for i, w in enumerate(widths, 1):
    ws1.column_dimensions[get_column_letter(i)].width = w

# Freeze header
ws1.freeze_panes = "A5"

# Stats row at bottom
r = 109
ws1.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
ws1.cell(row=r, column=1, value="STATISTICHE").font = font_section
r += 1
stats = [
    ["Publisher inseriti", f'=COUNTA(A8:A107)'],
    ["DR medio", f'=IF(COUNTA(C8:C107)>0,AVERAGE(C8:C107),"-")'],
    ["Traffico medio", f'=IF(COUNTA(D8:D107)>0,AVERAGE(D8:D107),"-")'],
    ["Con contatto trovato", f'=COUNTA(I8:I107)'],
    ["Con email", f'=COUNTA(K8:K107)'],
    ["Priorita' Alta", f'=COUNTIF(N8:N107,"Alta")'],
    ["Priorita' Media", f'=COUNTIF(N8:N107,"Media")'],
    ["Priorita' Bassa", f'=COUNTIF(N8:N107,"Bassa")'],
]
for label, formula in stats:
    ws1.cell(row=r, column=1, value=label).font = font_body_bold
    ws1.cell(row=r, column=1).border = thin_border
    ws1.cell(row=r, column=1).fill = fill_light
    ws1.cell(row=r, column=2, value=formula).font = font_body
    ws1.cell(row=r, column=2).border = thin_border
    ws1.cell(row=r, column=2).alignment = align_center
    r += 1


# =====================================================
# SHEET 2 — ISTRUZIONI
# =====================================================
ws2 = wb.create_sheet("Istruzioni")
ws2.sheet_properties.tabColor = SUCCESS

ws2.merge_cells("A1:C1")
ws2.cell(row=1, column=1, value="ISTRUZIONI PER LA COMPILAZIONE").font = font_title
ws2.cell(row=1, column=1).fill = fill_navy
ws2.cell(row=1, column=1).alignment = Alignment(horizontal="center", vertical="center")
for c in range(1, 4):
    ws2.cell(row=1, column=c).fill = fill_navy

r = 3
instructions = [
    ("OBIETTIVO", "Questo sheet serve a raccogliere i publisher trovati su Ahrefs. Il sistema li usera' come seed list per arricchire automaticamente i contatti, qualificarli con uno score, e generare messaggi personalizzati per l'outreach."),
    ("COSA COMPILARE", "Vai al foglio 'Database Publisher'. Le colonne con sfondo giallo (A-G) sono obbligatorie. Le colonne H-N sono opzionali ma utilissime se le hai."),
    ("COME TROVARE I DATI", "Su Ahrefs → Content Explorer → cerca per topic (es. 'energia rinnovabile', 'mercato elettrico'). Filtra per DR e traffico. Ogni risultato rilevante = una riga nel foglio."),
    ("DOMINIO", "Scrivi solo il dominio senza https:// — es: qualenergia.it, NON https://www.qualenergia.it/articoli/"),
    ("DR E TRAFFICO", "Copia i numeri da Ahrefs come li vedi. DR e' un numero intero (0-100). Il traffico e' il traffico organico mensile stimato."),
    ("TOPIC PRINCIPALI", "Scrivi 2-4 topic separati da virgola. Es: 'energia, rinnovabili, gas, bollette'. Serve al sistema per capire quanto la testata e' rilevante."),
    ("TIPO TESTATA", "Scegli dal menu a tendina. Se non sai, scegli 'Altro' e scrivi nelle note."),
    ("CONTATTI", "Se durante la ricerca trovi il nome di un editor, giornalista, o contatto utile — scrivilo. Anche solo il nome senza email va bene. Il sistema cerchera' di completare."),
    ("EMAIL", "Vanno bene anche email generiche tipo redazione@, editor@, info@. Il sistema generera' anche email individuali con pattern. NON usare email personali (gmail, hotmail, etc)."),
    ("PRIORITA'", "La tua valutazione soggettiva: Alta = sicuramente in target, Media = probabilmente, Bassa = da valutare. Il sistema assegnera' anche uno score oggettivo."),
    ("NOTE", "Tutto cio' che puo' servire: 'risponde sempre', 'ha gia' pubblicato nostri report', 'difficile da raggiungere', 'sezione energia nuova'."),
    ("QUANTI PUBLISHER", "Ideale: 20-50. Minimo utile: 10. Il sistema arricchira' e trovera' altri publisher simili partendo dai tuoi."),
    ("RIGHE DI ESEMPIO", "Le righe 5-7 sono esempi (in grigio corsivo). NON cancellarle — inizia a scrivere dalla riga 8."),
    ("QUANDO HAI FINITO", "Avvisa Alessandro. Lui importera' i dati nel sistema e lancera' la pipeline di arricchimento e qualificazione."),
]

for title, text in instructions:
    ws2.cell(row=r, column=1, value=title).font = font_body_bold
    ws2.cell(row=r, column=1).fill = fill_header
    ws2.cell(row=r, column=1).border = thin_border
    ws2.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
    ws2.cell(row=r, column=2, value=text).font = font_body
    ws2.cell(row=r, column=2).alignment = align_left
    ws2.cell(row=r, column=2).border = thin_border
    ws2.cell(row=r, column=3).border = thin_border
    r += 1

r += 1
ws2.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
ws2.cell(row=r, column=1, value="LEGENDA COLORI").font = font_section
r += 1
legend = [
    ("Sfondo giallo", "Campo obbligatorio — da compilare sempre", PatternFill("solid", fgColor="FFFFF0")),
    ("Sfondo bianco", "Campo opzionale — compila se hai il dato", fill_white),
    ("Testo grigio corsivo", "Riga di esempio — NON modificare", fill_light),
]
for label, desc, fill in legend:
    ws2.cell(row=r, column=1, value=label).font = font_body_bold
    ws2.cell(row=r, column=1).fill = fill
    ws2.cell(row=r, column=1).border = thin_border
    ws2.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
    ws2.cell(row=r, column=2, value=desc).font = font_body
    ws2.cell(row=r, column=2).border = thin_border
    ws2.cell(row=r, column=3).border = thin_border
    r += 1

ws2.column_dimensions["A"].width = 25
ws2.column_dimensions["B"].width = 50
ws2.column_dimensions["C"].width = 40

ws2.freeze_panes = "A2"


# =====================================================
# SHEET 3 — GLOSSARIO TIPI TESTATA
# =====================================================
ws3 = wb.create_sheet("Glossario")
ws3.sheet_properties.tabColor = TEAL

ws3.merge_cells("A1:C1")
ws3.cell(row=1, column=1, value="GLOSSARIO — Tipi di testata e quando usarli").font = font_title
ws3.cell(row=1, column=1).fill = fill_navy
ws3.cell(row=1, column=1).alignment = Alignment(horizontal="center", vertical="center")
for c in range(1, 4):
    ws3.cell(row=1, column=c).fill = fill_navy

r = 3
headers_g = ["Tipo Testata", "Quando sceglierlo", "Esempi"]
for i, h in enumerate(headers_g, 1):
    cell = ws3.cell(row=r, column=i, value=h)
    cell.font = font_header
    cell.fill = fill_primary
    cell.alignment = align_center
    cell.border = thin_border
r += 1

glossario = [
    ["Testata specializzata", "Copre SOLO il settore energia/rinnovabili/utility. E' il loro focus principale.", "QualEnergia.it, Rinnovabili.it, Staffetta Quotidiana, E-Gazette"],
    ["Generalista con sezione energia", "Testata grande che copre molti settori ma ha una sezione dedicata a energia.", "Il Sole 24 Ore, Repubblica Economia, Corriere della Sera, ANSA"],
    ["Blog/magazine online", "Sito editoriale piu' piccolo, spesso indipendente, con contenuti di qualita'.", "Energia Italia News, Green Planner, Eco dalle Citta'"],
    ["Agenzia di stampa", "Pubblica news in tempo reale, riprese da altre testate. Effetto moltiplicatore.", "ANSA, AGI, Adnkronos, Radiocor"],
    ["Portale istituzionale", "Sito di ente/associazione che pubblica report e analisi.", "ENEA, GSE, ARERA, Confindustria Energia"],
    ["Newsletter", "Distribuzione via email con audience specifica.", "Morning Energy (Politico), Newsletter Energia (Staffetta)"],
    ["Podcast/video", "Contenuti audio/video su piattaforme come YouTube, Spotify.", "Canali YouTube energia, podcast settore"],
    ["Altro", "Non rientra nelle categorie sopra. Specifica nelle note.", "Directory, forum, community"],
]
for row_data in glossario:
    for i, val in enumerate(row_data, 1):
        cell = ws3.cell(row=r, column=i, value=val)
        cell.font = font_body
        cell.fill = fill_light if r % 2 == 0 else fill_white
        cell.alignment = align_left
        cell.border = thin_border
    r += 1

ws3.column_dimensions["A"].width = 30
ws3.column_dimensions["B"].width = 55
ws3.column_dimensions["C"].width = 50

ws3.freeze_panes = "A4"


# =====================================================
# Print settings
# =====================================================
for ws in wb.worksheets:
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_format.defaultRowHeight = 22

output_path = "/Users/alessandro.noto/Desktop/pursuance-hub/work/seo/lead-gen/output/template_publisher_collega.xlsx"
wb.save(output_path)
print(f"Saved: {output_path}")
