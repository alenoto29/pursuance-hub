# report-writer — redesign pipeline (9 idee → 6 skill, 2 gate, SSOT placeholder)

- **Data**: 2026-06-05
- **Tipo**: ADR (architettura progetto)
- **Contesto**: `work/new-off-page/OFFPAGE-SKILLS/PR/report-writer/`. Grilling pre-execution (`grill-with-docs`) sul redesign della pipeline report off-page. Sostituisce la forma attuale a 3 skill (`report-deep-draft` / `report-visual-draft` / `report-final-draft`).

## Decisione

report-writer diventa l'**hub di orchestrazione** della pipeline report intera (input topic+angle → `report-final.docx`). Forma: **6 skill + 1 tool deterministico + 2 gate umani**.

```
report-writer/                          ← HUB (CLAUDE.md = pipeline 1→6)
  skills/grill-off/        param stage: intent | structure | issue   (collassa 3 grill in 1)
  skills/analyzer/         authoring per-topic
  skills/writer/           da brief_write.md + report_guidelines.md
  skills/grapher/          da brief_graph.md
  skills/compose-and-review/   2 passi: assemble+riconcilia → (gate) → finalize
  tools/validate_briefs.py     pre-flight (no LLM)
  references/report_guidelines.md
PR/papers-references/      ← SIBLING (advisor, NON assorbito)
```

Punti chiave:

1. **`/analyzer` = skill di authoring per-topic, non runner generico.** Ogni topic è un modello di dominio diverso (termofisica AC ≠ decomposizione tax guerra-prezzi). La skill standardizza solo *scaffold* (`compute.py` deterministico ⟷ xlsx parametrico mirror, verifica al centesimo), *contract* (`numbers.json` + xlsx) e *gate* (iron rule: cella = input dichiarato o formula). Il modello lo autora Opus a mano per quel topic. Benchmark profondità = `condizionatori-spagna` (9 fogli, what-if).

2. **Single source of truth + anti-divergenza per costruzione.** `numbers.json` (sidecar dell'xlsx) = unica fonte numeri. I brief usano **placeholder `{chiave}`**, non valori letterali; writer e grapher li risolvono da `numbers.json` a runtime → testo e chart non possono divergere. `compose-and-review` chiude con una **gate di riconciliazione** (ogni numero risale a una chiave; orfano → STOP).

3. **3 grill → 1 `grill-off` con param `stage`** (`intent` pre-analisi, `structure` post-OK, `issue` post-NOT-OK). Stessa meccanica interview, question bank per-stage.

4. **`report-generator` ucciso come skill** → `validate_briefs.py` (tool deterministico: `{chiave}` ⊆ `numbers.json`) + orchestrazione nel CLAUDE.md hub.

5. **2 gate umani**: (a) sull'analisi — il giudice (collega off-page) rivede il foglio `Dashboard` dell'xlsx + `analysis_summary.md` (digest deterministico: headline + 1 riga/analisi + insight fattuali da `numbers.json`); verdetto trascritto **verbatim** dentro grill-off. (b) sul report — `report_draft.docx` → feedback umano → finalize. **Loop guard max 3** su analyzer ↔ grill-off `issue`.

6. **`fix_analysis_brief.md` → analyzer PATCHA il modello esistente** (non ricostruisce da zero).

7. **Naming brief (anti-collisione)**: `intent.md` (→papers-references) · `brief.md` = **Brief consultant**, intoccato (→pick→analyzer) · `brief_write.md`/`brief_graph.md`/`brief_layout.md` (→writer/grapher/compose) · `fix_analysis_brief.md` (→analyzer). Una sola `brief.md` nel sistema.

8. **papers-references resta sibling** (advisor glossario-canonico con deps proprie), non assorbito nell'hub.

9. **Stile writer da `references/report_guidelines.md` versionato** (arricchito una-tantum dai 12 report pubblicati su papernest.it/report), **no fetch live** a runtime.

Iron rule, `italian-proofreader` e deliverable pulito (no scaffolding nel `.docx` finale) ereditati dal design attuale.

## Alternative considerate

- **9 skill come da bozza iniziale**: scartato — over-fragmentation (3 grill identici nella meccanica, `report-generator` router sottile). Più handoff/contract/reload per nessun guadagno.
- **`/analyzer` generico con libreria di method-template**: scartato — non regge la profondità termofisica di AC-Spagna; template generici = analisi superficiale.
- **Verifica-only senza placeholder** (writer/grapher scrivono numeri letterali, compose verifica a posteriori): scartato a favore dei placeholder, che eliminano la divergenza *per costruzione* invece di sperare che la gate la peschi.
- **Assorbire papers-references nell'hub**: scartato — rompe glossario + reference, accoppia un advisor riusabile a un solo hub.
- **Pipeline fully-auto dopo il gate analisi** (zero gate sul report): scartato — si perde controllo editoriale sul deliverable pitchato ai giornalisti.

## Conseguenze

- Il glossario `CONTEXT.md` va aggiornato **in execution** (non prima: il vecchio report-writer a 3 skill esiste finché non lo si ricostruisce): `Report (off-page)` (no più "3 draft"), `report-writer (progetto)` (pipeline 6-skill), nuovi termini brief, `Brief consultant` (input = `intent.md`).
- `condizionatori-spagna` resta come worked-example/benchmark e va migrato al nuovo contract durante l'execution.
- OpenSpec esistente `openspec/changes/add-report-writer-pipeline/` da rivedere contro questa forma.

## Open questions

- **Internal questions di grill-off `intent`**: pending (collega in ferie). Stage `intent` parte con question bank placeholder, da completare dopo.

## Riferimenti

- Progetto: `work/new-off-page/OFFPAGE-SKILLS/PR/report-writer/CLAUDE.md`
- Benchmark: `report-writer/condizionatori-spagna/` (`build_xlsx.py`, `compute_run.py`, `numbers.json`)
- Glossario: `CONTEXT.md` → **Report (off-page)**, **Brief consultant**, **report-writer (progetto)**, **Modello AC (deliverable xlsx)**
- ADR correlati: `2026-05-29_pr-outreach-engine-standalone-free.md`
