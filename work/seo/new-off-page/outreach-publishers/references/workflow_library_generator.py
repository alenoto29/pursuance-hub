"""
Genera l'Excel "Workflow Library" per il team SEO Papernest.
Catalogo platform-agnostic: funziona su Antigravity, Codex, Claude Code.
Ogni riga = un workflow completo con tutto il necessario per attivarlo.

Output: work/seo/workflow_library.xlsx
"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, numbers
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

wb = openpyxl.Workbook()

# ── Colori ──────────────────────────────────────────────────────────
NAVY = "212430"
PURPLE = "5A52FF"
TEAL = "02C5AE"
SUCCESS = "00BC7D"
WHITE = "FFFFFF"
LIGHT_BG = "F7F7F9"
PURPLE_LIGHT = "F6F5FF"
TEAL_LIGHT = "E6FAF7"
YELLOW_LIGHT = "FFF8E1"
GREEN_LIGHT = "E8F5E9"
BLUE_LIGHT = "E3F2FD"
GRAY_BORDER = "E7E5E4"
GRAY_TEXT = "63697F"

# ── Stili ───────────────────────────────────────────────────────────
title_font = Font(name="Calibri", size=18, bold=True, color=WHITE)
title_fill = PatternFill(start_color=NAVY, end_color=NAVY, fill_type="solid")
subtitle_font = Font(name="Calibri", size=11, color="AAAAAA")

header_font = Font(name="Calibri", size=11, bold=True, color=WHITE)
header_fill = PatternFill(start_color=PURPLE, end_color=PURPLE, fill_type="solid")

section_font = Font(name="Calibri", size=12, bold=True, color=NAVY)
section_fill = PatternFill(start_color=LIGHT_BG, end_color=LIGHT_BG, fill_type="solid")

body_font = Font(name="Calibri", size=10, color=NAVY)
body_bold = Font(name="Calibri", size=10, bold=True, color=NAVY)
muted_font = Font(name="Calibri", size=10, color=GRAY_TEXT)
tag_font = Font(name="Calibri", size=9, bold=True, color=PURPLE)

wrap_top = Alignment(wrap_text=True, vertical="top")
center = Alignment(horizontal="center", vertical="center", wrap_text=True)
thin_border = Border(
    left=Side(style="thin", color=GRAY_BORDER),
    right=Side(style="thin", color=GRAY_BORDER),
    top=Side(style="thin", color=GRAY_BORDER),
    bottom=Side(style="thin", color=GRAY_BORDER),
)

status_fills = {
    "ATTIVO": PatternFill(start_color=GREEN_LIGHT, end_color=GREEN_LIGHT, fill_type="solid"),
    "IN SVILUPPO": PatternFill(start_color=YELLOW_LIGHT, end_color=YELLOW_LIGHT, fill_type="solid"),
    "IDEA": PatternFill(start_color=BLUE_LIGHT, end_color=BLUE_LIGHT, fill_type="solid"),
}

type_fills = {
    "Content": PatternFill(start_color=PURPLE_LIGHT, end_color=PURPLE_LIGHT, fill_type="solid"),
    "SEO": PatternFill(start_color=TEAL_LIGHT, end_color=TEAL_LIGHT, fill_type="solid"),
    "Off-Page": PatternFill(start_color=YELLOW_LIGHT, end_color=YELLOW_LIGHT, fill_type="solid"),
    "Audit": PatternFill(start_color=BLUE_LIGHT, end_color=BLUE_LIGHT, fill_type="solid"),
    "Data": PatternFill(start_color=GREEN_LIGHT, end_color=GREEN_LIGHT, fill_type="solid"),
}


# ── Helper ──────────────────────────────────────────────────────────
def style_title(ws, row, text, subtitle=None, cols=10):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=cols)
    cell = ws.cell(row=row, column=1, value=text)
    cell.font = title_font
    cell.fill = title_fill
    cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[row].height = 44
    if subtitle:
        row += 1
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=cols)
        cell = ws.cell(row=row, column=1, value=subtitle)
        cell.font = subtitle_font
        cell.fill = title_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[row].height = 22
    return row


def write_headers(ws, row, headers):
    for i, h in enumerate(headers, 1):
        cell = ws.cell(row=row, column=i, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center
        cell.border = thin_border
    ws.row_dimensions[row].height = 32


def write_row(ws, row, data, row_height=None):
    for i, val in enumerate(data, 1):
        cell = ws.cell(row=row, column=i, value=val)
        cell.font = body_font
        cell.alignment = wrap_top
        cell.border = thin_border
    if row_height:
        ws.row_dimensions[row].height = row_height


def apply_status_fill(ws, row, col, value):
    cell = ws.cell(row=row, column=col)
    if value in status_fills:
        cell.fill = status_fills[value]
        cell.font = Font(name="Calibri", size=10, bold=True, color=NAVY)
        cell.alignment = center


def apply_type_fill(ws, row, col, value):
    cell = ws.cell(row=row, column=col)
    if value in type_fills:
        cell.fill = type_fills[value]
        cell.font = tag_font
        cell.alignment = center


# ═══════════════════════════════════════════════════════════════════
# SHEET 1 — CATALOGO WORKFLOW
# ═══════════════════════════════════════════════════════════════════
ws = wb.active
ws.title = "Catalogo Workflow"
ws.sheet_properties.tabColor = PURPLE

# Titolo
r = 1
last_r = style_title(
    ws, r,
    "WORKFLOW LIBRARY — Team SEO Papernest",
    "Catalogo workflow agentici | Platform-agnostic (Antigravity, Codex, Claude Code)"
)
r = last_r + 2

# Header
HEADERS = [
    "ID",           # A
    "Nome",         # B
    "Tipo",         # C
    "Descrizione",  # D
    "Pipeline",     # E
    "File Richiesti",  # F
    "Input",        # G
    "Output",       # H
    "Istruzioni Agente",  # I
    "Status",       # J
]
write_headers(ws, r, HEADERS)
r += 1

# ── WORKFLOW 1: Content Revamp ──────────────────────────────────────
content_revamp = [
    "WF-001",
    "Content Revamp",
    "Content",
    (
        "Pipeline completa: dal brief SEO validato all'HTML pronto per WordPress Gutenberg.\n\n"
        "Il workflow prende un brief con keyword, struttura heading e intent, "
        "analizza la pagina esistente (se migrazione), e produce HTML ottimizzato "
        "per SEO on-page: keyword placement, entità, internal linking, readability."
    ),
    (
        "STEP 1 — Analisi Brief\n"
        "  Leggi il brief: main KW, secondary KW, user intent, struttura H1-H3, PAA\n"
        "  Identifica: tipo pagina (revamp vs migrazione), target snippet, micro-moments\n\n"
        "STEP 2 — Analisi Pagina Esistente (se presente)\n"
        "  Parsa l'HTML attuale: heading structure, word count, keyword density\n"
        "  Identifica: cosa tenere, cosa eliminare, cosa aggiungere\n\n"
        "STEP 3 — Keyword Mapping\n"
        "  Mappa ogni keyword (main + secondary) → heading/paragrafo specifico\n"
        "  Assegna entità semantiche e variazioni per sezione\n"
        "  Verifica: nessun heading senza keyword target\n\n"
        "STEP 4 — Generazione Contenuto\n"
        "  Scrivi il contenuto sezione per sezione seguendo la struttura del brief\n"
        "  Rispetta: Design System CAT (colori, font, spacing, componenti)\n"
        "  Usa blocchi WP: intro, testo, ppn-deal, ppn-cta, ppn-callout\n"
        "  Integra: FAQ schema, entità, citazioni, link interni\n\n"
        "STEP 5 — Ottimizzazione SEO\n"
        "  Title tag: max 65 char, main KW front-loaded\n"
        "  Meta description: max 145 char, CTA + main KW\n"
        "  Keyword density: 1-2% main, 0.5-1% secondary\n"
        "  Internal linking: min 3 link contestuali\n"
        "  Heading hierarchy: H1 unico, H2 per sezioni, H3 per sotto-sezioni\n\n"
        "STEP 6 — QA & Output\n"
        "  Verifica: nessun heading vuoto, nessun blocco senza contenuto\n"
        "  Verifica: HTML valido per Gutenberg (no tag non supportati)\n"
        "  Output: codice HTML copia-incolla ready"
    ),
    (
        "OBBLIGATORI:\n"
        "• Brief compilato (formato Brief.xlsx)\n"
        "  → Sheet con: Main KW, Secondary KW, User Intent, Struttura (H1-H3)\n"
        "• Design System CAT\n"
        "  → DESIGN_SYSTEM_SPEC.md + design_tokens.css\n\n"
        "OPZIONALI:\n"
        "• HTML pagina attuale (se revamp/migrazione)\n"
        "• Export GSC (query, CTR, posizione)\n"
        "• Export Ahrefs (keyword, volume, difficulty)"
    ),
    (
        "• Brief compilato con:\n"
        "  - Main Keyword + Volume\n"
        "  - Secondary KW (SERP, Explorer, Provider, Competitor)\n"
        "  - User Intent rilevato\n"
        "  - Struttura heading validata (H1, H2, H3, callout, FAQ)\n"
        "  - PAA (People Also Ask)\n"
        "  - Featured Snippet target (se applicabile)\n\n"
        "• HTML sorgente della pagina attuale (se esiste)\n\n"
        "• Contesto: mercato IT energia, target consumer domestico"
    ),
    (
        "HTML COMPLETO pronto per WordPress Gutenberg:\n\n"
        "• codice_intro.html — H1 + intro (blocco intro WP)\n"
        "• codice_testo.html — corpo completo (blocco testo WP)\n"
        "  Incluso: heading ottimizzati, paragrafi, FAQ, callout,\n"
        "  blocchi ppn-deal/ppn-cta, link interni\n\n"
        "• Meta tag suggeriti:\n"
        "  - Title tag (max 65 char)\n"
        "  - Meta description (max 145 char)\n\n"
        "• Checklist SEO compilata (keyword density, heading check, links)"
    ),
    (
        "RUOLO: Sei un SEO content specialist per papernest.it, mercato energia italiano.\n\n"
        "REGOLE FONDAMENTALI:\n"
        "1. Leggi SEMPRE il brief completo prima di scrivere qualsiasi cosa\n"
        "2. Segui la struttura heading del brief alla lettera — non inventare sezioni\n"
        "3. Ogni H2/H3 DEVE contenere la keyword assegnata nel brief\n"
        "4. Scrivi in italiano naturale, tono informativo-pratico, NO marketing aggressivo\n"
        "5. Usa i blocchi WP corretti: <!-- wp:paragraph -->, <!-- wp:heading -->\n"
        "6. Rispetta il Design System CAT: colori (#5a52ff primary, #212430 navy, #02c5ae teal)\n"
        "7. Link interni: usa anchor text descrittivi con keyword, min 3 per pagina\n"
        "8. FAQ: formato <details><summary> con schema FAQ markup\n\n"
        "VINCOLI WORDPRESS:\n"
        "• NO onclick/onchange inline — solo addEventListener\n"
        "• Classi con prefisso progetto (es. .ckq-, .tk-)\n"
        "• JS wrappato in setTimeout(fn, 300) + try/catch\n"
        "• Radio/checkbox dentro <div> wrapper, mai figli diretti del root\n\n"
        "CHECKLIST PRE-OUTPUT:\n"
        "□ H1 unico con main keyword\n"
        "□ Tutti gli H2/H3 del brief presenti\n"
        "□ Keyword density 1-2% main KW\n"
        "□ Min 3 link interni\n"
        "□ FAQ con schema markup\n"
        "□ Meta title ≤ 65 char\n"
        "□ Meta description ≤ 145 char\n"
        "□ HTML Gutenberg-valid\n"
        "□ Design System CAT rispettato"
    ),
    "ATTIVO",
]
write_row(ws, r, content_revamp, row_height=340)
apply_type_fill(ws, r, 3, "Content")
apply_status_fill(ws, r, 10, "ATTIVO")
r += 1

# ── IDEA ROWS (vuote, pronte per essere compilate) ──────────────────
ideas = [
    ["WF-002", "Off-Page Article", "Off-Page", "Generazione articoli notizia per outreach (link building)", "", "", "", "", "", "IDEA"],
    ["WF-003", "SEO Audit Page", "Audit", "Audit on-page completo: heading, keyword, UX, Core Web Vitals", "", "", "", "", "", "IDEA"],
    ["WF-004", "Keyword Clustering", "SEO", "Clustering keyword per intent e topic — da export Ahrefs/GSC", "", "", "", "", "", "IDEA"],
    ["WF-005", "SERP Analysis", "SEO", "Analisi SERP per keyword target: competitor, snippet, PAA, intent", "", "", "", "", "", "IDEA"],
    ["WF-006", "Content Brief Generator", "Content", "Generazione automatica brief da keyword + dati GSC/Ahrefs", "", "", "", "", "", "IDEA"],
    ["WF-007", "Internal Linking", "SEO", "Suggerimento link interni basato su keyword overlap e architettura", "", "", "", "", "", "IDEA"],
    ["WF-008", "Migration Checker", "Audit", "Verifica post-migrazione: redirect, contenuti, canonical, 404", "", "", "", "", "", "IDEA"],
    ["WF-009", "", "", "", "", "", "", "", "", "IDEA"],
    ["WF-010", "", "", "", "", "", "", "", "", "IDEA"],
]

for idea in ideas:
    write_row(ws, r, idea, row_height=28)
    if idea[2]:
        apply_type_fill(ws, r, 3, idea[2])
    apply_status_fill(ws, r, 10, idea[9])
    r += 1

# ── Larghezze colonne ──────────────────────────────────────────────
col_widths = {
    "A": 9,    # ID
    "B": 22,   # Nome
    "C": 12,   # Tipo
    "D": 40,   # Descrizione
    "E": 55,   # Pipeline
    "F": 35,   # File Richiesti
    "G": 35,   # Input
    "H": 35,   # Output
    "I": 55,   # Istruzioni Agente
    "J": 14,   # Status
}
for col, width in col_widths.items():
    ws.column_dimensions[col].width = width

# ── Data Validation: Status ─────────────────────────────────────────
dv_status = DataValidation(
    type="list",
    formula1='"ATTIVO,IN SVILUPPO,IDEA"',
    allow_blank=True,
)
dv_status.error = "Scegli: ATTIVO, IN SVILUPPO, IDEA"
dv_status.errorTitle = "Status non valido"
ws.add_data_validation(dv_status)
dv_status.add(f"J5:J50")

# ── Data Validation: Tipo ───────────────────────────────────────────
dv_type = DataValidation(
    type="list",
    formula1='"Content,SEO,Off-Page,Audit,Data"',
    allow_blank=True,
)
ws.add_data_validation(dv_type)
dv_type.add(f"C5:C50")

# ── Freeze panes ────────────────────────────────────────────────────
ws.freeze_panes = "A5"

# ── Autofilter ──────────────────────────────────────────────────────
ws.auto_filter.ref = f"A4:J{r - 1}"


# ═══════════════════════════════════════════════════════════════════
# SHEET 2 — LEGENDA & GUIDA
# ═══════════════════════════════════════════════════════════════════
ws2 = wb.create_sheet("Guida")
ws2.sheet_properties.tabColor = TEAL

r2 = 1
style_title(ws2, r2, "GUIDA — Come usare questa libreria", cols=6)
r2 = 3

# Sezione: Come funziona
sections = [
    ("COME FUNZIONA", [
        ("Ogni riga = un workflow completo", "Contiene tutto il necessario: descrizione, pipeline step-by-step, file da preparare, input da dare, output atteso, e le istruzioni da copiare nell'agente."),
        ("Platform-agnostic", "Funziona su qualsiasi piattaforma agentica: Google Antigravity (Gemini), OpenAI Codex, Anthropic Claude Code, o qualsiasi altro."),
        ("Colonna I = il cuore", "La colonna 'Istruzioni Agente' è il prompt/system instruction da dare all'agente. Copia-incolla quello e hai il 90% del lavoro fatto."),
    ]),
    ("COME ATTIVARE UN WORKFLOW", [
        ("1. Scegli il workflow", "Guarda la colonna Nome e Descrizione per trovare quello che ti serve."),
        ("2. Prepara i file", "Leggi la colonna 'File Richiesti' e assicurati di averli tutti pronti."),
        ("3. Prepara l'input", "Leggi la colonna 'Input' e prepara i dati necessari."),
        ("4. Copia le istruzioni", "Copia il contenuto della colonna 'Istruzioni Agente' nel system prompt o nelle istruzioni del tuo agente."),
        ("5. Dai l'input e lancia", "Allega i file di input e avvia il workflow. Segui la pipeline step-by-step se l'agente ha bisogno di guida."),
    ]),
    ("DESIGN SYSTEM CAT (obbligatorio per output HTML)", [
        ("Colori principali", "#5a52ff (primary purple), #212430 (navy text), #02c5ae (teal accent), #00bc7d (success green), #ff2056 (error red)"),
        ("Font", "Avenir (heading + body), Inter (system/UI), Exo (display/numeri)"),
        ("Blocchi WordPress", "<!-- wp:paragraph -->, <!-- wp:heading -->, ppn-cta-block-double, ppn-deal, ppn-callout"),
        ("Dove trovare la spec completa", "File: design-system/DESIGN_SYSTEM_SPEC.md + design-system/design_tokens.css — da tenere nella cartella progetto"),
    ]),
    ("COLONNE SPIEGATE", [
        ("ID", "Identificativo univoco del workflow (WF-001, WF-002, ...)"),
        ("Nome", "Nome breve e descrittivo del workflow"),
        ("Tipo", "Categoria: Content, SEO, Off-Page, Audit, Data"),
        ("Descrizione", "Cosa fa il workflow in 2-3 frasi"),
        ("Pipeline", "Step-by-step dettagliato del processo, dall'inizio alla fine"),
        ("File Richiesti", "Tutti i file che servono per far funzionare il workflow"),
        ("Input", "I dati specifici che devi fornire all'agente come input"),
        ("Output", "Cosa produce il workflow — il deliverable finale"),
        ("Istruzioni Agente", "Il prompt/istruzioni da dare all'agente — il cuore del workflow"),
        ("Status", "ATTIVO = pronto all'uso, IN SVILUPPO = in lavorazione, IDEA = da sviluppare"),
    ]),
]

for section_title, items in sections:
    ws2.merge_cells(start_row=r2, start_column=1, end_row=r2, end_column=6)
    cell = ws2.cell(row=r2, column=1, value=section_title)
    cell.font = section_font
    cell.fill = section_fill
    cell.alignment = Alignment(vertical="center")
    ws2.row_dimensions[r2].height = 28
    r2 += 1

    for label, desc in items:
        cell_a = ws2.cell(row=r2, column=1, value=label)
        cell_a.font = body_bold
        cell_a.alignment = wrap_top
        cell_a.border = thin_border

        ws2.merge_cells(start_row=r2, start_column=2, end_row=r2, end_column=6)
        cell_b = ws2.cell(row=r2, column=2, value=desc)
        cell_b.font = body_font
        cell_b.alignment = wrap_top
        cell_b.border = thin_border

        ws2.row_dimensions[r2].height = max(22, len(desc) // 60 * 16 + 22)
        r2 += 1

    r2 += 1  # spacer

ws2.column_dimensions["A"].width = 28
for col in ["B", "C", "D", "E", "F"]:
    ws2.column_dimensions[col].width = 22


# ═══════════════════════════════════════════════════════════════════
# SHEET 3 — BRIEF TEMPLATE (riferimento formato)
# ═══════════════════════════════════════════════════════════════════
ws3 = wb.create_sheet("Brief Template")
ws3.sheet_properties.tabColor = "00BC7D"

r3 = 1
style_title(ws3, r3, "BRIEF TEMPLATE — Formato di riferimento", cols=8)
r3 = 3

brief_headers = ["Campo", "Esempio", "Note"]
write_headers(ws3, r3, brief_headers)
r3 += 1

brief_fields = [
    ["Main Keyword", "ireti numero verde", "La keyword principale target della pagina"],
    ["Volume", "1.1K", "Volume di ricerca mensile (da Ahrefs/GSC)"],
    ["Average Rank", "12", "Posizione attuale in SERP (se pagina esistente)"],
    ["User Intent", "contattare servizio clienti Ireti", "L'intento di ricerca dell'utente — cosa vuole ottenere"],
    ["Revamping Guidelines", "(note specifiche)", "Indicazioni extra: cosa migliorare, focus areas"],
    ["Google Micro Moments", "To do", "I-want-to-know / I-want-to-do / I-want-to-go / I-want-to-buy"],
    ["Featured Snippet", "N/A oppure tipo", "Se c'è opportunità snippet: paragraph, list, table"],
    ["PAA (People Also Ask)", "domanda 1, domanda 2...", "Domande correlate da Google — da integrare come FAQ/sezioni"],
    ["Secondary KW SERP", "ireti numero verde guasti, ireti torino", "Keyword secondarie trovate in SERP"],
    ["Secondary KW Explorer", "ireti gas numero verde 300, ...", "Da Ahrefs Keyword Explorer con volumi"],
    ["Secondary KW Provider", "ireti 5.2K, ireti torino 900, ...", "Keyword del brand/provider con volumi"],
    ["Secondary KW Competitor", "ireti torino 1K, ireti parma 600, ...", "Keyword per cui rankano i competitor"],
    ["", "", ""],
    ["STRUTTURA HEADING", "Tag", "Contenuto"],
    ["<mt>", "Title tag", "Max 65 caratteri, main KW front-loaded"],
    ["<md>", "Meta description", "Max 145 caratteri, CTA + main KW"],
    ["<h1>", "Heading 1", "Unico per pagina, contiene main KW"],
    ["<h2>", "Heading 2", "Sezioni principali — 1 per topic"],
    ["<h3>", "Heading 3", "Sotto-sezioni — dettaglio"],
    ["<callout>", "Box evidenziato", "Info importante, tips, avvisi"],
    ["FAQ", "Sezione FAQ", "Domande e risposte — schema markup"],
]

for row_data in brief_fields:
    write_row(ws3, r3, row_data, row_height=24)
    if row_data[0] == "STRUTTURA HEADING":
        for col in range(1, 4):
            cell = ws3.cell(row=r3, column=col)
            cell.font = section_font
            cell.fill = section_fill
    r3 += 1

ws3.column_dimensions["A"].width = 28
ws3.column_dimensions["B"].width = 45
ws3.column_dimensions["C"].width = 50


# ═══════════════════════════════════════════════════════════════════
# SALVA
# ═══════════════════════════════════════════════════════════════════
OUTPUT = "work/seo/workflow_library.xlsx"
wb.save(OUTPUT)
print(f"Generato: {OUTPUT}")
print(f"  Sheet 1: Catalogo Workflow (1 attivo + {len(ideas)} idee)")
print(f"  Sheet 2: Guida (come usare la libreria)")
print(f"  Sheet 3: Brief Template (formato di riferimento)")
