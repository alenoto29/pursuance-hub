# Design — report-writer redesign (grilling 2026-06-05)

ADR: `vault/decisions/2026-06-05_report-writer-pipeline-redesign.md`

## Context

papers-references (advisor) → report-writer (hub) → outreach. Report = deliverable .docx data-driven pitchato a giornalisti top-tier IT. Iron rule: numeri da tool Python deterministici, MAI da ragionamento LLM.

Pipeline:
```
grill-off intent  →  intent.md
papers-references →  brief.md          (Brief consultant, sibling)
     [umano picka angolo + analisi]
analyzer          →  topic_analysis.xlsx + numbers.json
     [GATE 1: giudice rivede xlsx digest]    ← loop max 3 via grill-off issue
grill-off structure → brief_write.md + brief_graph.md + brief_layout.md
validate_briefs.py  → pre-flight (ogni {placeholder} ∈ numbers.json)
writer ‖ grapher    → testo + chart (parallelo, stessa fonte numbers.json)
compose-and-review  → report_draft.docx
     [GATE 2: umano rivede draft]
compose-and-review  → report-final.docx  (proofreader + pulito)
```

## Decisions

### D1 — SSOT: numbers.json + placeholder anti-divergenza (GUARDRAIL #1)

`numbers.json` (sidecar deterministico di `topic_analysis.xlsx`) = unica fonte numeri. Writer e grapher non ricevono valori letterali: i brief usano `{chiave}` (es. `{villa_appp_kwh_stagione}`), risolti da `numbers.json` a runtime.

`validate_briefs.py` è la gate hard: ogni `{placeholder}` trovato nei brief deve avere una corrispondente chiave in `numbers.json`. Chiave mancante o typo = exit 1, STOP. Non è un warning.

Schema naming chiavi: `{scope}_{entity}_{metric}` (es. `villa_appp_kwh_stagione`, `apt_g_eur_stagione`). Il naming viene fissato dall'`analyzer` in `numbers.json` e consumato verbatim da tutti gli stage a valle.

**Perché (vs verifica a posteriori):** se writer scrive 312 e grapher mostra 318, compose-and-review deve trovare la divergenza. Con i placeholder, la divergenza è **impossibile per costruzione**: entrambi pescano dalla stessa chiave. La verifica a posteriori è safety net, non primary defense.

**Guardrail per grill-off `structure`**: la skill DEVE produrre brief con `{chiave}`, mai numeri calcolati letterali. Regola esplicita in Gotchas: "se scrivi un numero che viene dall'analisi (non un anno, non una stat pubblicata esterna), fermati e scrivi `{chiave}` — validate_briefs.py lo rifiuterà comunque, ma non aspettare di arrivarci."

### D2 — analyzer = authoring per-topic, non runner generico (GUARDRAIL #2)

Ogni topic è un modello di dominio diverso (termofisica AC ≠ decomposizione tax ≠ consumo energetico Champions). Non esiste un "motore generico che fa analisi profonda su qualsiasi topic".

`/analyzer` standardizza **contract + gate**, non il modello:
- **Contract output obbligatorio**: `build_xlsx.py` + `numbers.json` + `build_xlsx_verify.py` (mirror check). Tutti e tre, sempre. Zero eccezioni.
- **Verifica al centesimo**: `build_xlsx_verify.py` deve passare (exit 0) — ogni cella del foglio Dashboard = il valore corrispondente in numbers.json, con lo stesso arrotondamento. Non "circa uguale". Al centesimo.
- **Modello parametrico**: foglio `Parametri` con input editabili, tutti gli altri fogli = formule che lo referenziano. Cambia un input = si ricalcola tutto.
- **Iron rule**: cella = input dichiarato O formula su input. Zero numeri hardcoded.

Reference implementation obbligatoria: `condizionatori-spagna/` (build_xlsx.py 38KB, 9 fogli, 6 param editabili, Google Sheets portable). La SKILL.md la cita esplicitamente, non come "esempio utile" ma come benchmark di profondità.

`fix_analysis_brief.md` → analyzer **patcha** il modello esistente (non ricostruisce da zero). Il patch document specifica cosa cambiare (parametri, metodi, analisi aggiuntive), non l'intero modello.

### D3 — 3 grill → 1 `grill-off` param stage (GUARDRAIL #3)

`grill-off` gestisce 3 stage con question bank diversi ma meccanica identica (1 domanda/turno + recommendation): `intent` (framing pre-analisi), `structure` (post-OK analisi: struttura report), `issue` (post-NOT-OK: diagnosi problema).

**Guardrail stage `structure`**: grill-off deve emettere `{placeholder}`, non numeri letterali. Regola esplicita nei Gotchas. validate_briefs.py è il gate automatico.

**Guardrail stage `issue`**: loop su analyzer ↔ grill-off `issue` ha un **cap di 3 iterazioni** scritto nel CLAUDE.md hub. Alla 3ª iterazione senza approvazione → STOP, escalation umana esplicita (log del motivo). No loop infinito.

Question bank per `intent` = placeholder (collega off-page in ferie 2026-06-05). Stato `structure` e `issue` = question bank completo.

### D4 — Gate 1 (analisi): digest deterministico + insight fattuali (GUARDRAIL #4)

Il giudice (collega off-page) rivede il foglio `Dashboard` dell'xlsx + `analysis_summary.md` auto-generato da `numbers.json`. Non i 9 tab grezzi.

`analysis_summary.md` è deterministico (generato da tool, non LLM): headline numbers + 1 riga per analisi su cosa mostra. Include **insight fattuali** = pattern computabili da `numbers.json` (outlier, ranking, comparazioni); es. "villa A+++ 41% sotto villa G" se emerge dai numeri. Insight = fatti leggibili dai dati, non interpretazione narrativa (quella è compito di writer).

Verdetto trascritto **verbatim** in testa al brief di uscita (dentro grill-off). Un file verdetto separato non esiste: il paper trail vive nell'header del brief.

### D5 — Gate 2 (report): compose-and-review = 2 passi nella stessa skill

`compose-and-review` è una skill a 2 passi:
1. **Assemble + riconcilia**: assembla testo + chart secondo `brief_layout.md`, poi verifica gate di riconciliazione (ogni numero nel testo e in ogni chart risale a una chiave di `numbers.json`; orfano = STOP).
2. **Finalize** (post-gate 2 umano): applica feedback verbatim → rimuove scaffolding → italian-proofreader finale → `report-final.docx`.

`report-final.docx` deve soddisfare: `has_appendix == False` + ogni numero tracciabile + proofreader passato.

### D6 — report_guidelines.md = prerequisito build di writer (GUARDRAIL #5)

`references/report_guidelines.md` viene arricchito dai 12 report reali pubblicati su papernest.it/report **prima** di scrivere la SKILL.md di writer. Non è un TODO residuo — è un prerequisito della task. Senza stile reale catturato, writer produce "scrivi chiaro" generico.

Pattern da estrarre: formula titolo (headline number + angolo), standfirst structure, lede number-led, schema h2 ricorrente, chiusura contatto/licenza.

### D7 — papers-references: input cambia da topic a intent.md

papers-references oggi prende il topic (es. "condizionatori-spagna"). Con il redesign prende `intent.md` (topic + angle + framing da grill-off `intent`). Cambia lo scope del Brief consultant: le analisi proposte sono già filtrate per angle, non generiche sul topic.

Aggiornamento limitato: `papers-references/CLAUDE.md` § Input. Non toccare SKILL.md (gestito in un task dedicato).

## Risks / Guardrails

Ogni rischio ha un guardrail architetturale, non solo una nota:

| Rischio | Guardrail |
|---|---|
| Testo ≠ chart (divergenza numeri) | Placeholder `{chiave}` + validate_briefs.py hard-fail |
| grill-off scrive numeri invece di {chiave} | Gotcha esplicita + validate_briefs.py |
| analyzer superficiale (non è push-button) | Contract 3 artefatti obbligatori + verify mirror exit 0 |
| report_guidelines generico | Prerequisito esplicito in tasks: enrich prima di writer |
| Loop analyzer infinito | Cap 3 iterazioni scritto in CLAUDE.md hub |
| Divergenza testo/chart non rilevata | Gate riconciliazione in compose-and-review (orfano = STOP) |
| pick.json stale vs nuovo numbers.json | validate_briefs.py verifica post-grill, non pre |

## Non-Goals

- Pubblicazione web del report (HTML papernest.it/report) — fuori scope.
- Rendere analyzer generico: ogni topic è un modello a mano.
- Modificare papers-references oltre al suo § Input.
- Outreach downstream (PR, outreach-*).

## Migration Plan

Report-writer directory già esiste con 3 skill + tools. Approccio:
1. Le 3 skill esistenti (deep/visual/final-draft) restano su disco fino alla build delle 6 nuove.
2. Build ordine (vedi tasks.md).
3. Una volta compose-and-review completa + pilota end-to-end OK → rimuovere le 3 skill vecchie.
4. CONTEXT.md aggiornato nell'ultimo task (dopo che il codice esiste).
