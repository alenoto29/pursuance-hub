# report-writer — redesign pipeline (6 skill, 2 gate, SSOT placeholder)

**Supersede**: design precedente a 3 skill (deep-draft/visual-draft/final-draft), deciso in sessione grilling 2026-06-01. Questo redesign è frutto di un secondo grilling 2026-06-05 (ADR: `vault/decisions/2026-06-05_report-writer-pipeline-redesign.md`).

## Why

La pipeline report off-page esiste ma è sottile: papers-references produce il Brief consultant, poi 3 skill si spartiscono la scrittura. Tre problemi emersi dalla prima implementazione reale (condizionatori-spagna, champions, guerra-prezzi):

1. **Nessun front-loading della strategia**: l'analisi partiva dal brief, non da un framing editoriale. Le domande "quale angolo" e "quali dati per il report" non avevano un posto.
2. **Numeri statici nel docx**: i numeri erano scritti nel docx, non in un modello parametrico vivo. Cambiare un'assunzione = riscrivere tutto. Il benchmark `condizionatori-spagna` (con xlsx formula-driven) dimostra che il pattern giusto è un modello computazionale separato.
3. **Rischio divergenza testo/grafici**: writer e grapher lavorano in parallelo da brief diversi — niente garantiva che il testo dicesse 312 kWh e il grafico mostrasse lo stesso.

## What Changes

- **Hub report-writer esteso** con 6 skill + `grill-me` (globale) che coprono la pipeline intera (topic+angle → `report-final.docx`). papers-references resta sibling.
- **Nuove skill**: `grill-off` (param stage), `analyzer` (authoring xlsx parametrico), `writer`, `grapher`, `compose-and-review`.
- **Augment 2026-06-09** (sessione "cambio pipeline report"): `analyzer` diventa due passi — `scan` (modello + `insights.md` = 10 insight) e `deepen` (approfondisce SOLO gli insight scelti). Nuovo **gate 0** (pick insight umano) + nuovo step **grill-me** (skill globale verbatim Matt Pocock + regola report: 5 domande/insight scelto, fino a ≥96% intento) → `focus.md`. Ogni calcolo nello xlsx ha una colonna "Spiegazione" in linguaggio semplice (no formule).
- **Nuovo tool deterministico** `validate_briefs.py`: pre-flight che verifica ogni `{placeholder}` nei brief risolve in `numbers.json`.
- **SSOT + placeholder**: `numbers.json` = unica fonte numeri. Brief usano `{chiave}`, mai valori letterali. writer e grapher risolvono da `numbers.json` a runtime.
- **2 gate umani**: sull'analisi (xlsx digest) + sul report (draft).
- **Loop guard** max 3 su analyzer ↔ grill-off `issue`.
- **Migrazione condizionatori-spagna** al nuovo contract durante build di `analyzer`.

## Capabilities

### New
- `grill-off` (param `stage: intent|structure|issue`): interview strutturata → brief specifici per stage.
- `grill-me` (skill GLOBALE `~/.claude/skills/grill-me/SKILL.md`): verbatim Matt Pocock + regola report (5 domande/insight scelto, fino a ≥96% intento). Step 3b → `focus.md`. NON è grill-off.
- `analyzer`: authoring per-topic di `compute.py` ⟷ xlsx parametrico, verifica al centesimo. Due passi: `scan` (10 insight in `insights.md`) e `deepen` (solo insight scelti, profondità benchmark). Colonna "Spiegazione" su ogni calcolo.
- `writer`: brief_write.md + {placeholder} → testo h1+h2 stile papernest.
- `grapher`: brief_graph.md + {placeholder} → portfolio chart branded.
- `compose-and-review`: 2 passi (assemble+riconcilia → gate umano → finalize).
- `validate_briefs.py`: tool deterministico pre-flight.

### Modified
- `report-writer/CLAUDE.md`: esteso a pipeline intera 1→6.
- `papers-references`: input cambia da topic a `intent.md` (framing pre-analisi).
- `references/report_guidelines.md`: arricchito con pattern reali dai 12 report pubblicati.

### Removed / Superseded
- `report-deep-draft`, `report-visual-draft`, `report-final-draft`: supersedute dalle nuove skill.
  Le spec esistono ancora in `specs/` per riferimento storico (marcate `superseded`).

## Impact

- Affected: tutto `work/seo/new-off-page/OFFPAGE-SKILLS/PR/report-writer/`.
- Read-only deps: `papers-references/<TOPIC>/brief.md` (via `intent.md` ora), snapshot ARERA, team-kit/italian-proofreader.
- CONTEXT.md: aggiornare **dopo** che la pipeline è built (`Report (off-page)`, `report-writer (progetto)`, `Brief consultant`, nuovi termini brief).
- OpenSpec change `add-condizionatori-spagna-model`: `condizionatori-spagna/` diventa reference implementation di `analyzer` — nessuna modifica al codice, solo riposizionamento.
