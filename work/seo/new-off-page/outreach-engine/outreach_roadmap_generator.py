"""
Genera il file Excel interattivo con la roadmap completa del progetto Outreach.
Output: work/seo/outreach_roadmap_2026-03-30.xlsx

NOTE: Il progetto outreach NON include la generazione di articoli.
L'articolo/report è un INPUT (creato dalla collega o dalla skill off-page separata).
Questo progetto parte dal topic/articolo già esistente → lead → entity → messaggio.
"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from datetime import date
from pathlib import Path

wb = openpyxl.Workbook()

# ── Colori ──────────────────────────────────────────────────────────
NAVY = "1F2340"
PURPLE = "5A52FF"
TEAL = "02C5AE"
SUCCESS = "00BC7D"
ERROR = "FF2056"
LIGHT_GRAY = "F5F5F7"
WHITE = "FFFFFF"
YELLOW_LIGHT = "FFF8E1"
GREEN_LIGHT = "E8F5E9"
BLUE_LIGHT = "E3F2FD"
ORANGE_LIGHT = "FFF3E0"
RED_LIGHT = "FFEBEE"
PURPLE_LIGHT = "EDE7F6"

# ── Stili ───────────────────────────────────────────────────────────
title_font = Font(name="Calibri", size=16, bold=True, color=WHITE)
title_fill = PatternFill(start_color=NAVY, end_color=NAVY, fill_type="solid")
header_font = Font(name="Calibri", size=11, bold=True, color=WHITE)
header_fill = PatternFill(start_color=PURPLE, end_color=PURPLE, fill_type="solid")
section_font = Font(name="Calibri", size=12, bold=True, color=NAVY)
section_fill = PatternFill(start_color=LIGHT_GRAY, end_color=LIGHT_GRAY, fill_type="solid")
body_font = Font(name="Calibri", size=10)
bold_font = Font(name="Calibri", size=10, bold=True)
wrap_align = Alignment(wrap_text=True, vertical="top")
center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
thin_border = Border(
    left=Side(style="thin", color="DDDDDD"),
    right=Side(style="thin", color="DDDDDD"),
    top=Side(style="thin", color="DDDDDD"),
    bottom=Side(style="thin", color="DDDDDD"),
)

phase_fills = {
    "FASE 0": PatternFill(start_color=YELLOW_LIGHT, end_color=YELLOW_LIGHT, fill_type="solid"),
    "FASE 1": PatternFill(start_color=BLUE_LIGHT, end_color=BLUE_LIGHT, fill_type="solid"),
    "FASE 2": PatternFill(start_color=GREEN_LIGHT, end_color=GREEN_LIGHT, fill_type="solid"),
    "FASE 3": PatternFill(start_color=ORANGE_LIGHT, end_color=ORANGE_LIGHT, fill_type="solid"),
    "FASE 4": PatternFill(start_color=PURPLE_LIGHT, end_color=PURPLE_LIGHT, fill_type="solid"),
}

priority_fills = {
    "CRITICA": PatternFill(start_color="FFCDD2", end_color="FFCDD2", fill_type="solid"),
    "ALTA": PatternFill(start_color="FFE0B2", end_color="FFE0B2", fill_type="solid"),
    "MEDIA": PatternFill(start_color="FFF9C4", end_color="FFF9C4", fill_type="solid"),
    "BASSA": PatternFill(start_color="C8E6C9", end_color="C8E6C9", fill_type="solid"),
}


def style_title_row(ws, row, text, cols=8):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=cols)
    cell = ws.cell(row=row, column=1, value=text)
    cell.font = title_font
    cell.fill = title_fill
    cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[row].height = 36


def style_section_row(ws, row, text, cols=8):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=cols)
    cell = ws.cell(row=row, column=1, value=text)
    cell.font = section_font
    cell.fill = section_fill
    cell.alignment = Alignment(vertical="center")
    ws.row_dimensions[row].height = 28


def write_header_row(ws, row, headers):
    for i, h in enumerate(headers, 1):
        cell = ws.cell(row=row, column=i, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_align
        cell.border = thin_border


def write_data_row(ws, row, data, phase=None, priority=None):
    fill = None
    if phase and phase in phase_fills:
        fill = phase_fills[phase]
    for i, val in enumerate(data, 1):
        cell = ws.cell(row=row, column=i, value=val)
        cell.font = body_font
        cell.alignment = wrap_align
        cell.border = thin_border
        if fill:
            cell.fill = fill
    if priority and priority in priority_fills:
        ws.cell(row=row, column=3).fill = priority_fills[priority]


# ════════════════════════════════════════════════════════════════════
# SHEET 1: OVERVIEW
# ════════════════════════════════════════════════════════════════════
ws1 = wb.active
ws1.title = "OVERVIEW"
ws1.sheet_properties.tabColor = NAVY

for col in range(1, 9):
    ws1.column_dimensions[get_column_letter(col)].width = 18

r = 1
style_title_row(ws1, r, "OUTREACH ENGINE — OVERVIEW PROGETTO")
r += 2

style_section_row(ws1, r, "VISIONE")
r += 1
vision_items = [
    ("Obiettivo", "Workflow end-to-end: dati argomenti da trattare + specifiche prodotto → lead qualificati → entità completa → messaggio personalizzato → outreach"),
    ("Cosa NON fa", "NON genera articoli/report. Il report viene creato nel mentre dal progetto off-page (separato). Questo progetto lavora con topic e product spec come input grezzi."),
    ("Committente", "CMO Papernest — richiesto 2026-03-25"),
    ("Timeline", "Dopo Pasqua (6 aprile 2026): 3 processi mentali automatizzati"),
    ("Primo use case", "Publisher — outreach per articoli off-page (progetto Whale)"),
    ("Use case futuro", "Sales — stessa architettura, scoring e ICP diversi"),
    ("Ispirazione", "Clay.com (enrichment, entity building) + MiroFish (knowledge graph: entità + relazioni a grafo, non lista piatta)"),
    ("Vincolo collega", "Claude free plan → lavoro manuale/input. Claude Code entra solo per A→Z"),
    ("Qualità", "Accurato, completo, attendibile, deterministico"),
]
for label, desc in vision_items:
    ws1.cell(row=r, column=1, value=label).font = bold_font
    ws1.merge_cells(start_row=r, start_column=2, end_row=r, end_column=8)
    ws1.cell(row=r, column=2, value=desc).font = body_font
    ws1.cell(row=r, column=2).alignment = wrap_align
    ws1.row_dimensions[r].height = 28
    r += 1

r += 1
style_section_row(ws1, r, "ARCHITETTURA TARGET")
r += 1
arch_lines = [
    "work/seo/outreach-engine/          → Core riusabile (product/team-agnostic)",
    "├── CLAUDE.md + SPEC.md",
    "├── data/                      → Scoring framework, entity schema, topic graph, decision trees",
    "├── skills/",
    "│   ├── decision-mapper/       → Mappa processo mentale collega → albero decisionale",
    "│   ├── entity-builder/        → Profilo a grafo: lead ↔ topic ↔ publisher ↔ connessioni",
    "│   └── message-crafter/       → Messaggi personalizzati per lead + contesto",
    "└── references/                → GDPR, Clay/MiroFish patterns, template",
    "",
    "work/seo/outreach-publishers/      → Specializzazione Publisher (primo use case)",
    "├── CLAUDE.md + SPEC.md",
    "├── skills/",
    "│   ├── orchestrator/          → Entry point: topic + product spec → lead → entity → msg → sheet",
    "│   ├── scenario-router/       → Classifica: report-first | predittivo | gap-filling",
    "│   ├── lead-finder/           → Cerca publisher/testate/giornalisti per topic",
    "│   ├── lead-qualifier/        → BANT adattato publisher + scoring",
    "│   └── dashboard-pusher/      → Push a Google Sheets (v1) / Lovable (v2)",
    "├── data/                      → publisher_icp.json, publisher_scoring.json",
    "└── input/                     → Argomenti + specifiche prodotto + parametri target",
]
for line in arch_lines:
    ws1.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8)
    cell = ws1.cell(row=r, column=1, value=line)
    cell.font = Font(name="Consolas", size=9, color=NAVY)
    cell.alignment = Alignment(vertical="top")
    r += 1

r += 1
style_section_row(ws1, r, "3 SCENARI OPERATIVI (dal processo mentale della collega)")
r += 1
ws1.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8)
ws1.cell(row=r, column=1, value="Lo scenario determina il tipo di ricerca lead. Il report si crea nel mentre (progetto off-page, separato). Questo progetto lavora con topic + product spec come input.").font = Font(name="Calibri", size=9, italic=True, color="666666")
r += 1
scenarios = [
    ("1. REPORT-FIRST", "C'è una notizia/argomento interessante → trova/filtra lead publisher rilevanti per quel topic"),
    ("2. PREDITTIVO", "Da analisi dati/trend, si prevede una tendenza → trova lead publisher interessati a quel trend"),
    ("3. GAP-FILLING", "Pagine importanti mancano di dati → trova lead publisher che coprono quel settore/topic"),
]
for name, desc in scenarios:
    ws1.cell(row=r, column=1, value=name).font = bold_font
    ws1.merge_cells(start_row=r, start_column=2, end_row=r, end_column=8)
    ws1.cell(row=r, column=2, value=desc).font = body_font
    ws1.cell(row=r, column=2).alignment = wrap_align
    ws1.row_dimensions[r].height = 32
    r += 1

r += 1
style_section_row(ws1, r, "ENTITY A GRAFO (ispirazione MiroFish)")
r += 1
ws1.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8)
ws1.cell(row=r, column=1, value="Invece di un CSV piatto di contatti, l'entity-builder costruisce un mini-grafo di relazioni. Pattern da MiroFish: GraphRAG estrae entità + relazioni da dati reali → grafo navigabile.").font = Font(name="Calibri", size=9, italic=True, color="666666")
ws1.cell(row=r, column=1).alignment = wrap_align
ws1.row_dimensions[r].height = 32
r += 1

graph_items = [
    ("Nodi: TOPIC", "Argomenti trattabili (es. 'prezzi energia 2026', 'transizione energetica', 'bollette gas')"),
    ("Nodi: PUBLISHER", "Testate/siti (es. Il Sole 24 Ore, Staffetta Quotidiana, QualEnergia)"),
    ("Nodi: LEAD", "Giornalisti/editor con profilo completo (storico, topic coperti, segnali, score)"),
    ("Relazione: copre_topic", "LEAD → TOPIC (con peso: quante volte ha scritto su quel topic)"),
    ("Relazione: lavora_per", "LEAD → PUBLISHER"),
    ("Relazione: connesso_a", "LEAD → LEAD (stessa testata, co-autori, stessa nicchia)"),
    ("Relazione: correlato_a", "TOPIC → TOPIC (es. 'prezzi gas' correlato a 'ARERA', 'transizione')"),
    ("Come funziona", "Nuovo argomento → attraversi il topic index → trovi lead per relazione, non per keyword search"),
    ("v1 leggera", "JSON con struttura a grafo (no Neo4j). Ogni lead ha covers_topics[], works_at, connected_to[], published[]"),
    ("Valore", "Lead-finder più intelligente + entity-builder più ricco + messaggi più personalizzati"),
]
for label, desc in graph_items:
    ws1.cell(row=r, column=1, value=label).font = bold_font
    ws1.merge_cells(start_row=r, start_column=2, end_row=r, end_column=8)
    ws1.cell(row=r, column=2, value=desc).font = body_font
    ws1.cell(row=r, column=2).alignment = wrap_align
    ws1.row_dimensions[r].height = 28
    r += 1

r += 1
style_section_row(ws1, r, "COSA GIÀ ESISTE (asset riutilizzabili)")
r += 1
existing = [
    ("work/seo/lead-gen/", "Architettura completa: SPEC, CLAUDE.md, 8 file data, 3 fasi. SKILL.md vuoti, 0 implementazione.", "Riusare architettura + data config per lead-finder e lead-qualifier"),
    ("lead-gen/data/", "8 file config: ATECO, ICP scoring, email patterns, query templates, GDPR", "Core del scoring framework in outreach-engine"),
    ("lead-gen/dashboard/", "Architettura Google Sheets + preview HTML con dati fittizi", "Base per dashboard v1"),
    ("DB contatti collega", "Google Sheets con buon numero di contatti (non qualificati)", "Da analizzare → decidere: qualificare vs scrape da zero"),
]
write_header_row(ws1, r, ["Asset", "Stato attuale", "Come riusarlo", "", "", "", "", ""])
r += 1
for asset, stato, riuso in existing:
    ws1.cell(row=r, column=1, value=asset).font = bold_font
    ws1.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
    ws1.cell(row=r, column=2, value=stato).font = body_font
    ws1.cell(row=r, column=2).alignment = wrap_align
    ws1.merge_cells(start_row=r, start_column=5, end_row=r, end_column=8)
    ws1.cell(row=r, column=5, value=riuso).font = body_font
    ws1.cell(row=r, column=5).alignment = wrap_align
    ws1.row_dimensions[r].height = 40
    r += 1

r += 1
style_section_row(ws1, r, "FLUSSO END-TO-END (come funziona a regime)")
r += 1
flow_steps = [
    "1. COLLEGA: fornisce input (argomenti da trattare + specifiche prodotto + parametri target)",
    "2. SCENARIO-ROUTER: classifica lo scenario (report-first / predittivo / gap-filling), estrae topic/keywords",
    "3. LEAD-FINDER: cerca publisher/testate/giornalisti rilevanti per il topic",
    "4. LEAD-QUALIFIER: qualifica con BANT deterministico, filtra soglia ≥6",
    "5. ENTITY-BUILDER: per ogni lead qualificato, costruisce profilo completo (storico, topic, segnali)",
    "6. MESSAGE-CRAFTER: genera messaggio personalizzato basato su entità + contesto prodotto/topic",
    "7. DASHBOARD-PUSHER: esporta tutto a Google Sheets, pronto per outreach",
    "8. COLLEGA: revisiona, aggiusta messaggi, invia",
    "   (nel mentre, il report si crea in parallelo tramite il progetto off-page separato)",
]
for step in flow_steps:
    ws1.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8)
    ws1.cell(row=r, column=1, value=step).font = body_font
    ws1.cell(row=r, column=1).alignment = wrap_align
    ws1.row_dimensions[r].height = 22
    r += 1

r += 1
style_section_row(ws1, r, "CONFINE CON ALTRI PROGETTI")
r += 1
boundaries = [
    ("work/seo/off-page/", "Progetto SEPARATO. Genera report/articoli DOCX. Lavora in parallelo — non è input/output di questo progetto."),
    ("work/seo/lead-gen/", "Reference implementation. Architettura e data riusati, ma lead-gen resta intatto come progetto a sé."),
]
for proj, desc in boundaries:
    ws1.cell(row=r, column=1, value=proj).font = bold_font
    ws1.merge_cells(start_row=r, start_column=2, end_row=r, end_column=8)
    ws1.cell(row=r, column=2, value=desc).font = body_font
    ws1.cell(row=r, column=2).alignment = wrap_align
    ws1.row_dimensions[r].height = 32
    r += 1


# ════════════════════════════════════════════════════════════════════
# SHEET 2: ROADMAP
# ════════════════════════════════════════════════════════════════════
ws2 = wb.create_sheet("ROADMAP")
ws2.sheet_properties.tabColor = PURPLE

col_widths = [10, 42, 12, 12, 14, 24, 10, 36]
headers = ["Fase", "Task", "Priorità", "Status", "Owner", "Dipendenze", "Effort", "Note"]
for i, w in enumerate(col_widths, 1):
    ws2.column_dimensions[get_column_letter(i)].width = w

r = 1
style_title_row(ws2, r, "ROADMAP — OUTREACH ENGINE + PUBLISHERS")
r += 2
write_header_row(ws2, r, headers)
r += 1

tasks = [
    # ── FASE 0: FONDAMENTA ──
    ("FASE 0", "Ricevere questionario compilato dalla collega (processo decisionale)", "CRITICA", "⏳ ATTESA", "Collega", "—", "—", "Bloccante per decision-mapper. Sollecitare se non arriva entro 3 aprile."),
    ("FASE 0", "Mappare il TUO processo decisionale (come scegli scenario, topic, angle)", "CRITICA", "DA FARE", "Ale", "—", "1h", "Da fare subito, non dipende dalla collega. Scriverlo in un .md strutturato."),
    ("FASE 0", "Esportare database contatti collega (Google Sheets → CSV)", "ALTA", "DA FARE", "Ale", "—", "15min", "Serve per capire struttura dati esistente e decidere: qualificare vs scrape da zero."),
    ("FASE 0", "Creare struttura cartelle outreach-engine/ + outreach-publishers/", "ALTA", "DA FARE", "Claude", "—", "30min", "Scaffold con CLAUDE.md, SPEC.md, data/, skills/, references/"),
    ("FASE 0", "Scrivere SPEC.md outreach-engine (architettura core, entity schema, scoring framework)", "ALTA", "DA FARE", "Ale+Claude", "Scaffold", "2h", "Documento fondante. Definisce cosa è core vs specializzato."),
    ("FASE 0", "Migrare data/ riusabili da lead-gen → outreach-engine (ATECO, scoring, GDPR, patterns)", "MEDIA", "DA FARE", "Claude", "Scaffold", "30min", "Copy + adapt, non spostare (lead-gen resta come reference)."),
    ("FASE 0", "Analizzare CSV contatti esistente → capire struttura, gap, qualità", "MEDIA", "DA FARE", "Claude", "CSV esportato", "1h", "Output: report su cosa c'è, cosa manca, consiglio qualificare vs scrape."),

    # ── FASE 1: DECISION PROCESS ──
    ("FASE 1", "Costruire albero decisionale della collega da questionario", "CRITICA", "DA FARE", "Ale+Claude", "Questionario compilato", "2h", "Trasformare risposte in if/then deterministico. Salva in data/decision_trees/"),
    ("FASE 1", "Scrivere SKILL.md scenario-router (classifica: report | predittivo | gap)", "CRITICA", "DA FARE", "Claude", "Albero decisionale", "1.5h", "Skill L4. Input: argomenti + product spec. Output: scenario classificato + parametri ricerca lead."),
    ("FASE 1", "Scrivere SKILL.md decision-mapper (replica processo mentale)", "ALTA", "DA FARE", "Claude", "Albero decisionale", "2h", "Core skill. Deve funzionare identico a come pensa la collega."),
    ("FASE 1", "Test scenario-router con 5 casi reali dalla collega", "ALTA", "DA FARE", "Ale", "scenario-router SKILL.md", "1h", "Validare: la classificazione corrisponde a ciò che farebbe lei?"),
    ("FASE 1", "Definire entity schema A GRAFO (nodi: topic/publisher/lead + relazioni)", "ALTA", "DA FARE", "Ale+Claude", "—", "2h", "Ispirato a Clay + MiroFish GraphRAG. Nodi: topic, publisher, lead. Relazioni: copre_topic, lavora_per, connesso_a, correlato_a. JSON, no Neo4j."),

    # ── FASE 2: LEAD PIPELINE ──
    ("FASE 2", "Scrivere SKILL.md lead-finder (cerca lead per topic via topic_graph + scraping)", "ALTA", "DA FARE", "Claude", "outreach-engine SPEC + scenario-router + entity schema", "2h", "Step 1: attraversa topic_graph.json per lead già noti. Step 2: scraping per lead nuovi. Specializzato publisher."),
    ("FASE 2", "Scrivere SKILL.md lead-qualifier (BANT deterministico per publisher)", "ALTA", "DA FARE", "Claude", "entity schema + scoring", "2h", "BANT adattato: Authority=editor/journalist, Need=topic match, Budget=reach/DA."),
    ("FASE 2", "Decidere: qualificare DB esistente vs scrape da zero vs ibrido", "CRITICA", "DA FARE", "Ale+CMO", "Analisi CSV", "—", "Decisione strategica. Dipende da qualità CSV analizzato in Fase 0."),
    ("FASE 2", "Implementare lead-finder con MCP (Apify + Firecrawl)", "MEDIA", "DA FARE", "Claude", "lead-finder SKILL", "3h", "Setup MCP se non già fatto. Free tier: monitorare budget."),
    ("FASE 2", "Inizializzare topic_graph.json dal CSV contatti esistente della collega", "ALTA", "DA FARE", "Claude", "CSV analizzato + entity schema", "2h", "Seed del grafo: estrarre topic, publisher, lead dal DB esistente. Il grafo cresce a ogni run."),
    ("FASE 2", "Definire output contract: scenario-router → lead-finder (topic, keywords, angle)", "ALTA", "DA FARE", "Claude", "scenario-router + lead-finder SKILL", "1h", "Contratto che collega le due skill. Campi obbligatori, formato, validazione."),
    ("FASE 2", "Test pipeline: argomenti + product spec → scenario-router → lead-finder → lead-qualifier", "ALTA", "DA FARE", "Ale", "lead-finder + qualifier", "2h", "End-to-end test su 1 caso reale. Validare qualità lead trovati."),

    # ── FASE 3: ENTITY & MESSAGING ──
    ("FASE 3", "Scrivere SKILL.md entity-builder (profilo a grafo per ogni lead)", "ALTA", "DA FARE", "Claude", "entity schema + topic_graph", "2.5h", "Cuore del valore. Scrape → popola nodo lead nel grafo: topics[], works_at, connected_to[], published[]. Aggiorna topic_graph.json."),
    ("FASE 3", "Scrivere SKILL.md message-crafter (messaggio personalizzato)", "ALTA", "DA FARE", "Claude", "entity-builder", "2h", "Input: entità + contesto prodotto/topic. Output: messaggio che 'acchiappa' basato sulla persona."),
    ("FASE 3", "Test entity-builder su 10 lead reali + validare topic_graph", "ALTA", "DA FARE", "Ale", "entity-builder SKILL", "2h", "Validare: profili accurati? Relazioni corrette? Grafo navigabile? Fonti verificabili?"),
    ("FASE 3", "Test message-crafter: messaggi convincenti e personalizzati?", "ALTA", "DA FARE", "Ale+Collega", "message-crafter SKILL", "1.5h", "La collega valida: 'questo messaggio lo manderei?'"),

    # ── FASE 4: INTEGRATION & DELIVERY ──
    ("FASE 4", "Scrivere SKILL.md orchestrator publishers (pipeline completa)", "ALTA", "DA FARE", "Claude", "Tutte le skill", "2h", "L4 Pipeline: argomenti + product spec → scenario → lead → entity → messaggio → dashboard."),
    ("FASE 4", "Setup Google Sheets dashboard (v1)", "MEDIA", "DA FARE", "Claude", "orchestrator", "3h", "Basata su lead-gen/dashboard/. Colonne: lead, entity summary, score, messaggio, status."),
    ("FASE 4", "Definire workflow collega: cosa fa lei manualmente, dove entra Claude", "ALTA", "DA FARE", "Ale+Collega", "Orchestrator funzionante", "1h", "Mappa esatta: input collega → pipeline Claude → output su Sheets → review collega."),
    ("FASE 4", "Scrivere SKILL.md dashboard-pusher (output → Google Sheets)", "MEDIA", "DA FARE", "Claude", "Dashboard setup", "1.5h", "Python gspread o Apps Script. Push lead + entity + messaggio."),
    ("FASE 4", "End-to-end stress test (3 scenari × pipeline completa)", "CRITICA", "DA FARE", "Ale", "Tutto", "3h", "Test finale. 1 test per scenario. Validare accuratezza, completezza, tempi."),
    ("FASE 4", "Documentare: CLAUDE.md per entrambi i progetti + aggiornare root CLAUDE.md", "MEDIA", "DA FARE", "Claude", "Tutto", "1h", "Includere in root CLAUDE.md routing verso outreach-engine e outreach-publishers."),
]

for task in tasks:
    fase, desc, prio, status, owner, deps, effort, note = task
    write_data_row(ws2, r, [fase, desc, prio, status, owner, deps, effort, note], phase=fase, priority=prio)
    ws2.row_dimensions[r].height = 36
    r += 1

ws2.auto_filter.ref = f"A3:H{r-1}"

status_dv = DataValidation(
    type="list",
    formula1='"DA FARE,⏳ ATTESA,IN CORSO,FATTO,BLOCCATO"',
    allow_blank=True,
)
status_dv.error = "Scegli uno stato valido"
status_dv.errorTitle = "Stato non valido"
ws2.add_data_validation(status_dv)
for row_idx in range(4, r):
    status_dv.add(ws2.cell(row=row_idx, column=4))

prio_dv = DataValidation(
    type="list",
    formula1='"CRITICA,ALTA,MEDIA,BASSA"',
    allow_blank=True,
)
ws2.add_data_validation(prio_dv)
for row_idx in range(4, r):
    prio_dv.add(ws2.cell(row=row_idx, column=3))

ws2.freeze_panes = "A4"


# ════════════════════════════════════════════════════════════════════
# SHEET 3: ARCHITETTURA
# ════════════════════════════════════════════════════════════════════
ws3 = wb.create_sheet("ARCHITETTURA")
ws3.sheet_properties.tabColor = TEAL

for col in range(1, 7):
    ws3.column_dimensions[get_column_letter(col)].width = 22

r = 1
style_title_row(ws3, r, "ARCHITETTURA — COSA VA DOVE", cols=6)
r += 2

style_section_row(ws3, r, "outreach-engine/ — Core riusabile (product/team-agnostic)", cols=6)
r += 1
write_header_row(ws3, r, ["Componente", "Tipo", "Cosa fa", "Input", "Output", "Esiste?"])
r += 1

engine_components = [
    ("data/scoring_framework.md", "Config", "Regole BANT generiche, pesi, soglie", "—", "Letto da lead-qualifier", "Parziale (in lead-gen/data/)"),
    ("data/entity_schema.md", "Config", "Schema a grafo: nodi (topic, publisher, lead) + relazioni (copre, lavora_per, connesso_a)", "—", "Letto da entity-builder", "DA CREARE"),
    ("data/topic_graph.json", "Data", "Grafo topic↔publisher↔lead. Attraversato dal lead-finder per trovare lead per relazione", "Entity-builder lo popola", "Letto da lead-finder", "DA CREARE"),
    ("data/decision_trees/", "Config", "Alberi decisionali dei colleghi (if/then)", "Questionario", "Letto da decision-mapper", "DA CREARE"),
    ("data/ateco_codes.json", "Config", "Codici ATECO 2025 per classificazione", "—", "Letto da lead-finder", "✅ (in lead-gen)"),
    ("data/email_patterns.json", "Config", "Pattern email aziendali italiane", "—", "Letto da lead-qualifier", "✅ (in lead-gen)"),
    ("data/gdpr_basis.md", "Reference", "Base legale, opt-out, whitelist/blacklist dati", "—", "Gate obbligatorio", "✅ (in lead-gen)"),
    ("skills/decision-mapper/", "Skill", "Replica processo mentale collega → decisione strutturata", "Brief + scenario", "Decisione + parametri", "DA CREARE"),
    ("skills/entity-builder/", "Skill", "Costruisce profilo a grafo: lead ↔ topic ↔ publisher ↔ connessioni", "Lead base + fonti web", "Entity (nodo grafo) + aggiorna topic_graph.json", "DA CREARE"),
    ("skills/message-crafter/", "Skill", "Genera messaggio personalizzato per outreach", "Entity + contesto prodotto/topic", "Messaggio pronto", "DA CREARE"),
]
for comp in engine_components:
    write_data_row(ws3, r, list(comp))
    ws3.row_dimensions[r].height = 32
    r += 1

r += 1
style_section_row(ws3, r, "outreach-publishers/ — Specializzazione Publisher (primo use case)", cols=6)
r += 1
write_header_row(ws3, r, ["Componente", "Tipo", "Cosa fa", "Input", "Output", "Esiste?"])
r += 1

publisher_components = [
    ("skills/orchestrator/", "Skill L4", "Pipeline completa: input → scenario → lead → entity → msg → sheet", "Argomenti + product spec + parametri", "Dashboard popolata", "DA CREARE"),
    ("skills/scenario-router/", "Skill", "Classifica input in 3 scenari + estrae topic/keywords/angle", "Argomenti + product spec", "Scenario + parametri ricerca", "DA CREARE"),
    ("skills/lead-finder/", "Skill", "Cerca publisher/testate/giornalisti per topic", "Topic + ICP publisher", "companies.csv", "Parziale (lead-gen arch)"),
    ("skills/lead-qualifier/", "Skill", "BANT adattato publisher + scoring", "companies.csv + rules", "leads qualificati", "Parziale (lead-gen arch)"),
    ("skills/dashboard-pusher/", "Skill", "Push risultati a Google Sheets", "Leads + entities + msg", "Sheet aggiornata", "DA CREARE"),
    ("data/publisher_icp.json", "Config", "ICP specifico publisher: DA, reach, topic affinity", "—", "Letto da lead-qualifier", "DA CREARE"),
    ("data/publisher_scoring.json", "Config", "Scoring BANT adattato: Authority=editor level, Need=topic", "—", "Letto da lead-qualifier", "DA CREARE"),
]
for comp in publisher_components:
    write_data_row(ws3, r, list(comp))
    ws3.row_dimensions[r].height = 32
    r += 1

r += 1
style_section_row(ws3, r, "Pattern di orchestrazione scelto", cols=6)
r += 1
patterns = [
    ("outreach-publishers orchestrator", "PIPELINE con Gate", "Sequenziale: ogni fase dipende dalla precedente. Gate umano tra scenario→lead e entity→messaggio."),
    ("outreach-engine skills", "RIUSABILI (no orchestrazione)", "Skill indipendenti, chiamate dall'orchestrator di outreach-publishers (o futuro outreach-sales)."),
    ("topic_graph.json", "GRAFO PERSISTENTE (MiroFish pattern)", "Cresce a ogni run. Lead-finder lo attraversa prima di scraping. Entity-builder lo popola con nuovi nodi/relazioni. JSON, no database esterno."),
    ("Checkpoint", ".tmp/ con log strutturati", "Ogni fase scrive .tmp/. Se fallisce, riparte dalla fase fallita senza rifare le precedenti."),
    ("Confine con off-page", "Parallelo, non dipendente", "Off-page crea report in parallelo. Questo progetto lavora con topic + product spec, non aspetta il report."),
]
for name, pattern, desc in patterns:
    ws3.cell(row=r, column=1, value=name).font = bold_font
    ws3.cell(row=r, column=2, value=pattern).font = bold_font
    ws3.merge_cells(start_row=r, start_column=3, end_row=r, end_column=6)
    ws3.cell(row=r, column=3, value=desc).font = body_font
    ws3.cell(row=r, column=3).alignment = wrap_align
    ws3.row_dimensions[r].height = 40
    r += 1


# ════════════════════════════════════════════════════════════════════
# SHEET 4: DECISIONI APERTE
# ════════════════════════════════════════════════════════════════════
ws4 = wb.create_sheet("DECISIONI APERTE")
ws4.sheet_properties.tabColor = ERROR

col_widths = [6, 36, 40, 40, 14, 20]
for i, w in enumerate(col_widths, 1):
    ws4.column_dimensions[get_column_letter(i)].width = w

r = 1
style_title_row(ws4, r, "DECISIONI APERTE — DA RISOLVERE", cols=6)
r += 2
write_header_row(ws4, r, ["#", "Domanda", "Opzioni", "Raccomandazione", "Urgenza", "Chi decide"])
r += 1

decisions = [
    (1,
     "Qualificare i contatti esistenti dal DB collega OPPURE scrape da zero?",
     "A) Qualifica DB esistente (veloce, ma qualità ignota)\nB) Scrape da zero (più lento, più accurato)\nC) Ibrido: qualifica DB + integra con scrape per gap",
     "C) Ibrido. Analizza prima CSV per capire qualità → qualifica ciò che è buono → scrape il resto.",
     "CRITICA",
     "Ale + CMO"),
    (2,
     "Dashboard v1: Google Sheets o Lovable?",
     "A) Google Sheets + Apps Script (gratis, la collega lo conosce)\nB) Lovable (UI moderna, auth, filtri avanzati, ma hosting + complessità)",
     "A) Google Sheets per v1. Zero friction per la collega. Lovable come upgrade v2 se il CMO chiede qualcosa di più presentabile.",
     "MEDIA",
     "Ale"),
    (3,
     "Come gestire il limite Claude free della collega?",
     "A) Collega fa solo input manuale (argomenti, product spec, parametri)\nB) Collega usa Claude free per review/piccole edit\nC) Ale fa tutto con Claude Max",
     "A) Collega fornisce input strutturati (argomenti + product spec compilando template). Pipeline Claude Code parte solo quando c'è da processare A→Z. Collega revisiona output su Sheets.",
     "ALTA",
     "Ale + Collega"),
    (4,
     "Entity builder: quanto profondo il profilo?",
     "A) Base: nome, ruolo, azienda, contatti, 2-3 topic\nB) Medium: + storico pubblicazioni, segnali, DA/reach\nC) Full Clay: + tone analysis, network, frequency, seasonal patterns",
     "B) Medium per v1. Abbastanza per personalizzare messaggi senza consumare troppo API. Upgrade a C quando pipeline è stabile.",
     "ALTA",
     "Ale"),
    (5,
     "Dove mettere il lead-gen attuale? Mantenerlo separato o merge?",
     "A) Mantieni lead-gen come reference, costruisci outreach da zero\nB) Sposta tutto da lead-gen in outreach-engine\nC) lead-gen diventa 'deprecated', outreach lo sostituisce",
     "A) Mantieni lead-gen intatto come reference implementation. Copia i data/ files utili in outreach-engine. Quando outreach è stabile, archivi lead-gen.",
     "MEDIA",
     "Ale"),
    (6,
     "Integrare Clay o replicarne le funzioni internamente?",
     "A) Nessuna integrazione Clay (replica tutto internamente)\nB) Usa Clay API per enrichment dove disponibile\nC) Studia Clay come pattern, implementa internamente",
     "C) Clay come ispirazione. L'entity-builder replica il concetto con le nostre fonti (web, LinkedIn no-cookies, siti aziendali). Zero dipendenza da tool esterni a pagamento.",
     "BASSA",
     "Ale"),
    (7,
     "Il questionario collega è sufficiente o serve anche shadowing?",
     "A) Solo questionario\nB) Questionario + 1 sessione di osservazione (guardi come lavora)\nC) Questionario + 2-3 esempi reali commentati",
     "C) Questionario + chiedi 3 esempi reali: 'Per ognuno, dimmi perché hai scelto questo topic, come hai trovato i lead, perché quei lead.' Più valore del shadowing.",
     "ALTA",
     "Ale"),
]

for num, domanda, opzioni, reco, urgenza, chi in decisions:
    data = [num, domanda, opzioni, reco, urgenza, chi]
    prio = urgenza
    write_data_row(ws4, r, data, priority=prio)
    if urgenza in priority_fills:
        ws4.cell(row=r, column=5).fill = priority_fills[urgenza]
    ws4.row_dimensions[r].height = 72
    r += 1

dec_dv = DataValidation(
    type="list",
    formula1='"APERTA,DECISA,RIMANDATA"',
    allow_blank=True,
)
ws4.add_data_validation(dec_dv)
ws4.freeze_panes = "A4"


# ════════════════════════════════════════════════════════════════════
# SHEET 5: TIMELINE
# ════════════════════════════════════════════════════════════════════
ws5 = wb.create_sheet("TIMELINE")
ws5.sheet_properties.tabColor = SUCCESS

col_widths_tl = [14, 36, 18, 36]
for i, w in enumerate(col_widths_tl, 1):
    ws5.column_dimensions[get_column_letter(i)].width = w

r = 1
style_title_row(ws5, r, "TIMELINE — AFTER EASTER PLAN", cols=4)
r += 2
write_header_row(ws5, r, ["Periodo", "Focus", "Deliverable", "Dipendenze / Note"])
r += 1

timeline = [
    ("Pre-Pasqua\n30 mar - 5 apr", "FASE 0: Fondamenta",
     "Scaffold cartelle, SPEC outreach-engine, mappatura processo Ale, export CSV",
     "Fare subito: mappare il tuo processo + export CSV. Non dipende dalla collega."),
    ("Settimana 1\n7 - 11 apr", "FASE 1: Decision Process",
     "Albero decisionale, scenario-router SKILL.md, decision-mapper SKILL.md, entity schema",
     "Dipende da: questionario collega. Se non arriva, usa il tuo processo + ipotesi → valida dopo."),
    ("Settimana 2\n14 - 18 apr", "FASE 2: Lead Pipeline",
     "lead-finder + lead-qualifier SKILL.md, MCP setup, output contract, decisione DB vs scrape, test pipeline",
     "Dipende da: scenario-router funzionante + decisione critica #1 (qualificare vs scrape)."),
    ("Settimana 3\n21 - 25 apr", "FASE 3: Entity & Messaging",
     "entity-builder + message-crafter SKILL.md, test su 10 lead reali, validazione collega",
     "Skill più complesse del progetto. Serve tempo per iterare e validare."),
    ("Settimana 4\n28 apr - 2 mag", "FASE 4: Integration",
     "orchestrator L4, Google Sheets dashboard, dashboard-pusher, workflow collega definito",
     "Focus su connettere i pezzi, non costruire da zero. Tutto deve essere pronto."),
    ("Settimana 5\n5 - 9 mag", "FASE 4 cont.: Stress Test & Demo",
     "3 end-to-end test (1 per scenario), fix, documentazione, demo CMO",
     "Buffer per fix e iterazioni. Obiettivo: demo al CMO con pipeline funzionante."),
]

for periodo, focus, deliverable, note in timeline:
    ws5.cell(row=r, column=1, value=periodo).font = bold_font
    ws5.cell(row=r, column=1).alignment = wrap_align
    ws5.cell(row=r, column=2, value=focus).font = bold_font
    ws5.cell(row=r, column=2).alignment = wrap_align
    ws5.cell(row=r, column=3, value=deliverable).font = body_font
    ws5.cell(row=r, column=3).alignment = wrap_align
    ws5.cell(row=r, column=4, value=note).font = body_font
    ws5.cell(row=r, column=4).alignment = wrap_align
    ws5.row_dimensions[r].height = 64
    for key in phase_fills:
        if key in focus:
            for c in range(1, 5):
                ws5.cell(row=r, column=c).fill = phase_fills[key]
            break
    for c in range(1, 5):
        ws5.cell(row=r, column=c).border = thin_border
    r += 1

ws5.freeze_panes = "A4"


# ════════════════════════════════════════════════════════════════════
# SALVA
# ════════════════════════════════════════════════════════════════════
output_path = str(Path(__file__).resolve().parent / "outreach_roadmap_2026-03-30.xlsx")
wb.save(output_path)
print(f"✅ Roadmap salvata: {output_path}")
print(f"   Sheet: OVERVIEW | ROADMAP | ARCHITETTURA | DECISIONI APERTE | TIMELINE")
print(f"   Task totali nella roadmap: {len(tasks)}")
print(f"   Decisioni aperte: {len(decisions)}")
