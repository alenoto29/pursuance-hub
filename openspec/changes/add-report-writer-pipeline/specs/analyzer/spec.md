# spec: analyzer

**Tipo**: Skill (authoring per-topic)
**Path**: `work/seo/new-off-page/OFFPAGE-SKILLS/PR/report-writer/skills/analyzer/SKILL.md`
**Model tier**: opus-xhigh
**Trigger**: `/analyzer scan topic:<TOPIC>` · `/analyzer deepen topic:<TOPIC>` · `/analyzer fix:<fix_analysis_brief.md>`

## Due passi (augment 2026-06-09)

- **scan**: costruisce il modello parametrico + `<TOPIC>/insights.md` (ESATTAMENTE 10 insight shallow dai dati, numerati, 1-2 righe ciascuno) → STOP. **Gate 0**: l'umano sceglie quali insight entrano nel report.
- **deepen**: dato il pick + `<TOPIC>/focus.md` (output grill-me, focus per insight scelto), approfondisce SOLO gli insight scelti — un foglio dedicato per insight, alla profondità del benchmark. Non approfondisce i 10.
- **Colonna "Spiegazione"** accanto a ogni calcolo (scan e deepen): linguaggio semplice, ZERO formule, leggibile da chi non conosce il modello. Cella calcolata senza spiegazione = task non done.

## Responsabilità

Dato il Brief consultant (1 angolo + 3-4 analisi scelte dall'umano), autora un modello computazionale deterministico per QUEL topic:
- `compute.py` (motore numerico, domain-specific)
- `build_xlsx.py` → `topic_analysis.xlsx` (modello parametrico, foglio Parametri + formule)
- `numbers.json` (sidecar: ogni numero tracciabile, schema `{scope}_{entity}_{metric}`)
- `build_xlsx_verify.py` (mirror: verifica xlsx == numbers.json al centesimo, exit 0 obbligatorio)
- `analysis_summary.md` (digest gate 1: auto-generato da `build_analysis_summary.py`)

## Contratto output (TUTTI obbligatori)

1. `build_xlsx.py` → `topic_analysis.xlsx` (modello parametrico)
2. `numbers.json` (chiavi schema `{scope}_{entity}_{metric}`)
3. `build_xlsx_verify.py` exit 0 (verifica al centesimo)
4. `analysis_summary.md` (digest deterministico)

Nessun artefatto mancante = task non done.

**scan** aggiunge `<TOPIC>/insights.md` (10 insight). **deepen** consuma `<TOPIC>/focus.md` (input grill-me) e produce gli artefatti deep sopra.

## Benchmark profondità

`condizionatori-spagna/` (reference implementation obbligatoria):
- 9 fogli (Parámetros + 6 analisi + Proyecciones + Dashboard + Fuentes)
- 6 param editabili nel foglio Parámetros: tutto il resto sono formule
- Google Sheets portable (solo ROUND/RANK/IF/TEXT)
- `build_xlsx_verify.py` mirror passa al centesimo

Ogni topic deve raggiungere almeno questo livello di profondità.

## Modalità fix (patch)

Con `fix:<fix_analysis_brief.md>`: patcha il modello esistente (non ricostruisce). Il fix document specifica delta (parametri da cambiare, analisi da aggiungere/rimuovere, metodi da correggere). Rebuild `build_xlsx.py` + rigenera `numbers.json` + ri-run verify.

## Guardrail critici

- Iron rule: ogni cella = input dichiarato O formula su input. Zero numeri hardcoded.
- Verify exit 0 = prerequisito per gate 1. Non presentare digest prima che il verify passi.
- Schema naming chiavi rispetta `references/numbers_contract.md`.
- Insight fattuali in `analysis_summary.md` = pattern da numbers.json (outlier, ranking, comparazioni). Non interpretazione narrativa.
