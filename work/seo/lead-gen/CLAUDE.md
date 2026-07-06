# CLAUDE.md — B2B Lead Generation Engine

Questo file sovrascrive le regole del root CLAUDE.md per tutto ciò che riguarda `work/seo/lead-gen/`.

## Cosa è questo progetto

Sistema automatizzato di lead generation B2B per Papernest. Dato un prodotto qualsiasi come input, il sistema trova società target in Italia, estrae lead qualificati con contatti, e prepara messaggi personalizzati per il sales team.

**Committente**: CMO Papernest (richiesto 2026-03-25)
**Obiettivo business**: Generare contatti lead qualificati per vendita B2B
**Obiettivo tecnico**: Infrastruttura riutilizzabile, deterministica, product-agnostic

## Architettura: 3 Orchestrazioni Sequenziali

Il sistema è una pipeline a 3 fasi. Ogni fase produce un output che è input della successiva. Ogni fase ha un checkpoint di approvazione umana.

```
INPUT (utente) → [Orch 1: Input Composer] → .tmp/context_brief.md
                                              ↓ (approvazione)
                 [Orch 2: Company Sourcer] → .tmp/companies.csv + .tmp/companies.md
                                              ↓ (approvazione)
                 [Orch 3: Lead Extractor]  → output/leads_YYYYMMDD.xlsx
```

### Orchestrazione 1 — Input Composer
- **Skill**: `skills/input-composer/SKILL.md`
- **Input**: `input/product_spec.md` + `input/icp_definition.md` + `input/target_params.md`
- **Primo step obbligatorio**: Validare input contro `data/input_schema.md`. Campi mancanti → stop + errore specifico.
- **Output**: `.tmp/context_brief.md` — documento ricco che la Fase 2 legge per sapere cosa cercare
- **Cosa fa**: Analizza prodotto, costruisce ICP scoring rubric deterministica (`data/icp_scoring.json`), mappa codici ATECO, compila search queries da template (`data/query_templates.json`)

### Orchestrazione 2 — Company Sourcer
- **Skill**: `skills/company-sourcer/SKILL.md`
- **Input**: `.tmp/context_brief.md`
- **Output**: `.tmp/companies.csv` (dati strutturati) + `.tmp/companies.md` (report leggibile)
- **Cosa fa**: Web search + scraping di società italiane matching ICP, classificazione ATECO, scoring deterministico, deduplicazione (dominio → P.IVA → fuzzy name), filtro
- **Post-check**: Se seed companies fornite in `input/target_params.md`, verificare che siano presenti nei risultati. Se mancano → segnalare perché.

### Orchestrazione 3 — Lead Extractor
- **Skill**: `skills/lead-extractor/SKILL.md`
- **Input**: `.tmp/companies.csv` + `.tmp/context_brief.md`
- **Output**: `output/leads_YYYYMMDD.xlsx`
- **Cosa fa**: Per ogni società → trova decision maker → scrape contatti → qualifica (BANT deterministico) → correla al prodotto → predice pain point (con evidenze) → scrive messaggio personalizzato
- **Checkpoint interno**: Scrive progresso in `.tmp/orch3_checkpoint.json` dopo ogni batch. Su restart, riprende da dove si era fermato.

## Regole assolute

1. **GDPR — Legittimo interesse**: La base legale è Art. 6(1)(f) GDPR. Leggere `references/gdpr_basis.md` PRIMA di ogni operazione di raccolta dati. Ogni messaggio generato DEVE includere una riga di opt-out. Solo email con dominio aziendale. MAI dati sensibili. MAI scraping con login.
2. **Input validation first**: Prima di qualsiasi elaborazione, validare gli input contro `data/input_schema.md`. Campi mancanti → stop con errore specifico ("icp_definition.md manca: seniority range").
3. **API budget check**: Prima di ogni orchestrazione che usa API esterne, verificare crediti residui in `data/api_budget.json`. Se crediti < soglia minima → stop + avvisa utente. Aggiornare il file dopo ogni run.
4. **Human-in-the-loop**: Checkpoint obbligatorio tra ogni orchestrazione. Mai procedere alla fase successiva senza approvazione esplicita.
5. **Product-agnostic**: Il sistema non assume quale prodotto si vende. Tutto viene dalla `input/product_spec.md`. Se manca contesto, fermarsi e chiedere.
6. **Output Excel CRM-ready**: Il deliverable finale è un Excel con colonne mappate a standard HubSpot/Salesforce + sheet "import_instructions". Mai solo markdown.
7. **Prompt optimizer first**: OGNI prompt di Alessandro in questo progetto va prima analizzato e ottimizzato. Se manca contesto, fare domande prima di eseguire.
8. **Progressivo con checkpoint**: Se una fase fallisce, si può ripartire da quella fase senza rifare le precedenti. Orch 3 ha checkpoint intra-orchestrazione (`.tmp/orch3_checkpoint.json`).
9. **Deterministico al 90%+**: BANT scoring è rule-based (`data/icp_scoring.json` + `data/industry_product_affinity.json`). Need usa matrice affinità settore-prodotto (deterministico); Claude interviene solo come fallback su aziende non coperte dalla matrice (~10-15%). Search queries usano template fissi (`data/query_templates.json`). Ogni pain point ha un campo `source`.
10. **Logging obbligatorio**: Ogni orchestrazione scrive un log strutturato in `.tmp/orch{N}_log.json` (fonti cercate, società trovate per fonte, filtrate con motivo, errori, API call fatte).

## Stack tecnico

| Layer | Tool | Note |
|-------|------|------|
| Scraping società | Apify MCP (Google Maps Actor, LinkedIn Company no-cookies) | Free tier — monitorare crediti in `data/api_budget.json` |
| Scraping siti | Firecrawl MCP | Free tier |
| Email finding | Pattern deterministico (MX check + `data/email_patterns.json`) + Hunter.io free come validazione bonus (25/mese) | Free. Email non verificata → flag "unverified". Budget Hunter in `data/api_budget.json` |
| Web search | Claude Code built-in | Free |
| Classificazione | `data/ateco_codes.json` (ATECO 2025, versioned) | Statico con data ultimo aggiornamento |
| Qualificazione | Rule-based scoring (`data/icp_scoring.json`) + Claude solo per "Need" | Deterministico per 3/4 criteri BANT |
| Output | Python `openpyxl` → Excel CRM-ready | Free |
| Orchestrazione | Claude Code skill workflow | Già incluso |

## MCP Server richiesti

1. **Apify MCP** — scraping Actors (LinkedIn no-cookies, Google Maps, siti)
2. **Firecrawl MCP** — estrazione dati strutturati da siti aziendali

Setup:
```bash
# Apify
claude mcp add apify -- npx -y @apify/actors-mcp-server
# Firecrawl
claude mcp add firecrawl -- npx -y @firecrawl/mcp
```

## Struttura cartelle

```
work/seo/lead-gen/
├── CLAUDE.md              ← questo file
├── SPEC.md                ← specifica tecnica completa del sistema
├── input/                 ← file forniti dall'utente per ogni run
│   ├── product_spec.md    ← scheda prodotto (cosa, a chi, perché)
│   ├── icp_definition.md  ← ICP: ruolo, seniority, settore, dimensione
│   └── target_params.md   ← parametri: geo, ATECO, filtri negativi, seed list
├── data/                  ← config persistenti tra run
│   ├── input_schema.md    ← campi obbligatori per ogni file input + regole validazione
│   ├── ateco_codes.json   ← codici ATECO 2025 (versioned, con data aggiornamento)
│   ├── icp_scoring.json   ← regole deterministiche scoring BANT (if/then, no LLM)
│   ├── query_templates.json ← template search queries (struttura fissa, variabili compilate da Claude)
│   ├── email_patterns.json  ← pattern email comuni aziende italiane (nome.cognome@, n.cognome@, etc.)
│   ├── industry_product_affinity.json ← matrice affinità settore-prodotto per Need deterministico (compilata da Orch 1)
│   ├── api_budget.json    ← crediti residui per servizio + soglie minime
│   └── message_templates/ ← template messaggi per tipo di prodotto/settore
├── .tmp/                  ← output intermedi tra orchestrazioni (gitignored)
│   ├── context_brief.md   ← output Orch 1, input Orch 2
│   ├── queries_used.json  ← queries compilate da Orch 1 (per riproducibilità)
│   ├── companies.csv      ← output Orch 2, input Orch 3 (schema: vedi SPEC.md §Fase 2)
│   ├── companies.md       ← report leggibile delle società trovate
│   ├── orch3_checkpoint.json ← progresso Orch 3 (ultima società processata)
│   ├── orch1_log.json     ← log esecuzione Orch 1
│   ├── orch2_log.json     ← log esecuzione Orch 2
│   ├── orch3_log.json     ← log esecuzione Orch 3
│   └── errors_log.md      ← errori scraping/API per debug (scritto da Orch 2 + Orch 3)
├── output/                ← deliverable finali
│   └── leads_YYYYMMDD.xlsx  ← Excel CRM-ready (sheet dati + sheet import_instructions)
├── skills/
│   ├── orchestrator/SKILL.md     ← entry point: gestisce il flusso completo
│   ├── input-composer/SKILL.md   ← Fase 1: validazione + analisi prodotto → context brief
│   ├── company-sourcer/SKILL.md  ← Fase 2: scraping → dedup → scoring → lista società
│   └── lead-extractor/SKILL.md   ← Fase 3: lead + contatti + qualifica + pain point + messaggio
├── dashboard/
│   ├── REPORT.md          ← report architetturale dashboard (decisioni, rischi, roadmap)
│   └── preview.html       ← preview statica con dati fittizi (stile Papernest)
└── references/
    ├── gdpr_basis.md      ← base legale, balancing test, opt-out, data retention
    └── (API docs, esempi)
```

## Dipendenze cross-progetto

- Nessuna dipendenza in ingresso da altri progetti
- Pattern Apify riutilizzabile da `work/seo/sentiment_insta/tools/apify_tools.py`
- Struttura pipeline ispirata a `work/seo/scheda-offerta/` (tool sequenziali 00-09)

## Come lavorare su questo progetto

1. Leggere SEMPRE questo CLAUDE.md prima di operare
2. Leggere `references/gdpr_basis.md` prima di qualsiasi raccolta dati
3. Leggere la SPEC.md per il contesto tecnico completo
4. Per ogni skill, leggere il SKILL.md corrispondente prima di eseguirla
5. Ogni modifica alla struttura → aggiornare questo file
6. Ogni fallimento ricorrente → aggiungere ai Gotchas della skill coinvolta
7. Dopo ogni run → aggiornare `data/api_budget.json` con crediti consumati
