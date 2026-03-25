# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Chi lavora qui

Alessandro, 24 anni, intern SEO & Digital Marketing @ Papernest (Barcellona, mercato italiano).
Stack: VS Code + Claude Code (Max), HTML/CSS puro, WordPress (ppn-deal, ppn-cta, ppn-callout), Ahrefs, GSC.
Lingua: italiano per comunicazione, inglese per codice e termini tecnici.

## Cosa è questo repo

Hub centralizzato per tutto il lavoro e i progetti personali di Alessandro.
Accessibile da 2 laptop via GitHub — fare sempre `git pull` a inizio sessione.

## Architettura

Questo repo segue il **WAT framework** (Workflows, Agents, Tools) definito nel CLAUDE.md padre (`~/Desktop/CLAUDE.md`):
- **Workflows**: SOP in markdown che definiscono obiettivo, input, tool, output, edge case
- **Agents**: Claude Code orchestra l'esecuzione leggendo workflow e invocando tool
- **Tools**: Script Python deterministici per l'esecuzione effettiva
- Principio chiave: AI probabilistica → ragionamento; codice deterministico → esecuzione

Alcuni sotto-progetti hanno il proprio `CLAUDE.md` (es. `work/spec_offerte_ready/CLAUDE.md`, `study/CLAUDE-hub.md`). Leggili quando lavori in quei contesti.

## Struttura

```
/work/                          → Progetti Papernest
  spec_offerte_ready/           → Skill production-ready per generazione pagine offerta (skill_offerta.md, skill_pre_analisi.md)
  scheda-offerta/               → Pipeline SEO completa (10 tool Python 00-09, workflow WAT a 7 fasi)
  high-energy-funnel/           → Plugin WordPress comparatore energia (PHP 8+, Vanilla JS)
  tools-brainstorming/          → 15 tool SEO interattivi (HTML/CSS/JS)
  off-page/                     → Articoli off-page SEO per outreach Whale (skill, spec, output DOCX)
  audit/                        → Audit output (es. "audit podi", "migliori gas")
  skills/                       → Skill condivise livello work (include seo-audit/ con 5 sub-skill)
  workflows/, context/          → Risorse condivise livello work

/personal/
  skills/                       → Skill riutilizzabili cross-progetto
    skill-builder/              → Meta-skill per creare/migliorare SKILL.md (4 modi: CREATE, IMPROVE, REVIEW, CHALLENGE)
    prompt-optimizer/           → Pre-processore globale per prompt complessi
  agents/                       → Agenti in sviluppo e test
  context/                      → Contesto personale (contesto_iniziale.md)
  29/                           → Contesto personale esteso (CLAUDE.md, claude_v2.md, contesto_iniziale.md)

/vault/                         → Archivio output finali e riutilizzabili
  prompts/, outputs/, workflows/

/study/                         → Piano formativo 6 settimane (Python → API → SQL → Git)
  python/PIANO.md               → Piano con regola: 45 min/giorno, NO Claude per scrivere codice
  materiali/giorno-01→10/       → Esercizi corso Claude Code (4-5 file per giorno)
  CLAUDE-hub.md                 → Istruzioni specifiche per le sessioni studio
```

## Sistema Skill (spec-driven)

Le skill sono **SPEC eseguibili**: l'agente le legge e sa esattamente cosa fare.

**Per creare una skill**: leggere `personal/skills/skill-builder/SKILL.md` e seguire il processo.
**Per migliorare con contenuti esterni**: usare modalità IMPROVE dello skill-builder.

Ogni SKILL.md segue questa anatomia (ordine intenzionale):
```
Intent → Runtime Rules (max 8) → Test Prompt (behavioral) → Input → Workflow → Output → QA Gates
```

Dove vivono:
- Skill di progetto → nella cartella del progetto (es. `work/scheda-offerta/skills/`)
- Skill riutilizzabili → in `personal/skills/`

Le skill production in `work/spec_offerte_ready/` implementano 6 Agentic Design Pattern: Prompt Chaining, Reflection, Tool Use, Parallelization, Evaluation, Human-in-the-Loop.

## Prompt Optimizer (globale)

OGNI prompt complesso di Alessandro passa prima per `personal/skills/prompt-optimizer/SKILL.md`.
L'optimizer analizza, fa domande se servono, poi produce il prompt ottimizzato. Se il prompt è già chiaro, lo passa subito.

## Convenzioni

### Git
- `git pull` prima di qualsiasi sessione
- Commit in inglese, formato: `type: description`
- Se c'è rischio di conflitto, avvisare prima di procedere

### Vault
- Naming: `YYYY-MM-DD_nome-descrittivo.md`
- Ogni file vault ha header con: data, tipo, contesto, perché funziona
- Suggerire proattivamente quando un output merita di essere salvato

### Qualità
- Reflection loop quando l'output è critico: genera → critica → migliora
- Segnalare esplicitamente quando qualcosa non è verificabile

### Agenti
- Pattern: build → inspect → validate output
- Esplicitare sempre: input atteso, output atteso, validazione, failure modes

## scheda-offerta: Pipeline Python

**Stack**: Python 3.14+, dipendenze: `xlsxwriter`, `lxml`, `httpx`, `beautifulsoup4`, `requests`

**Esecuzione sequenziale obbligatoria** (non saltare step, non invertire ordine):
```bash
# Setup iniziale
python3 -c "import xlsxwriter, lxml, httpx; print('OK')"

# Step 0 — normalizza input raw da Downloads/ (opzionale se hai già input/)
python3 tools/00b_prepare_inputs.py

# Step 1-8 — pipeline principale
python3 tools/01_arera_extractor.py   # → .tmp/arera_fixa_time.json
python3 tools/02_competitor_scraper.py # → .tmp/competitor_*.json (403 fallback: salva HTML manuale)
python3 tools/03_keyword_merger.py    # → .tmp/keyword_master.json
python3 tools/04_content_analyzer.py  # → .tmp/content_structure.json
python3 tools/05_jsonld_generator.py  # → output/jsonld.json
python3 tools/06_xlsx_builder.py      # → output/keyword_research.xlsx
python3 tools/07_content_brief_generator.py # → output/content_brief.md
python3 tools/08_operational_report.py      # → output/report.xlsx

# Step 9 — obbligatorio prima di consegnare (soglia: score >= 90/100)
python3 tools/09_reflection_gate.py
```

**File input richiesti** (in `scheda-offerta/input/`): `gsc_export.csv`, `ahrefs_keywords.csv`, `ahrefs_content_gap.csv`. Il tool `00_demo_data_generator.py` genera dati demo per test senza dati reali.

**Nota `.tmp/`**: file intermedi rigenerabili + script utility standalone (podi updaters, page fetchers) — gitignored, non committare.

## .gitignore

`.DS_Store`, `*.zip`, `.tmp/`, `.env`, `__pycache__/`, `*.pyc` sono tutti esclusi dal tracking.

## File root

- `ontologia_dei_problemi.html` — Mappa interattiva dei problemi utente (asset UI/UX)

## Cosa NON mettere qui

- Codice di produzione Papernest (vive nei suoi repo)
- File con dati sensibili o credenziali
- Contenuti duplicati tra cartelle senza motivo

## Come lavorare con Alessandro

- Collega senior: conosce i gap e aiuta a colmarli mentre lavoriamo
- Proattivo: segnalare approcci migliori senza che li chieda
- Pratico: meno teoria, più esecuzione con esempi reali
- Diretto: risposte concise, niente riassunti a fine risposta
