# Tasks — report-writer redesign (6 skill, 2 gate, SSOT)

Ordine obbligatorio: il contract (task 1) blocca tutto il resto. Ogni task ha un verify esplicito.

---

## 0. Prerequisiti cross-task

- [ ] 0.1 Arricchire `references/report_guidelines.md` con pattern reali dai 12 report pubblicati su papernest.it/report (formula titolo, standfirst, lede number-led, schema h2, chiusura Teresa Monaco). **Prerequisito per task 5.1 (writer).**
- [ ] 0.2 Aggiornare `papers-references/CLAUDE.md` § Input: trigger ora consuma `intent.md` (topic+angle+framing), non solo topic. § Stato: pipeline 6-skill in build.

---

## 1. Contract numbers.json + placeholder (BLOCCA TUTTO)

> Finché questo task non è fatto, nessuna skill può essere scritta o usata.

- [ ] 1.1 Definire naming convention chiavi `numbers.json`: schema `{scope}_{entity}_{metric}` (es. `villa_appp_kwh_stagione`). Documento: `references/numbers_contract.md` (1 pagina: convenzione + esempi da condizionatori-spagna come baseline).
- [ ] 1.2 Verificare che `condizionatori-spagna/numbers.json` rispetti (o documentare le eccezioni di naming legacy).
- [ ] 1.3 Scrivere `tools/validate_briefs.py`: parse tutti i `{placeholder}` nei brief passati come argomento → verifica ogni chiave esiste in `numbers.json` → exit 1 se mancante/typo (hard fail, mai warning). Include scan euristico per "numeri analitici senza placeholder" (pattern €/kWh/% in contesto analitico → avviso).
- [ ] 1.4 Test: `validate_briefs.py` su brief con placeholder corretti (exit 0) + placeholder orfano (exit 1) + numero letterale non-placeholder (avviso).
  - verify: `python3 tools/validate_briefs.py --brief <brief_ok.md> --numbers <numbers.json>` → exit 0
  - verify: brief con `{kwh_inesistente}` → exit 1 + messaggio chiaro

---

## 2. skill: grill-off (param stage)

- [ ] 2.1 Creare `skills/grill-off/SKILL.md` (opsx skill-builder). Param: `stage: intent | structure | issue`. Meccanica: 1 domanda/turno + recommendation.
- [ ] 2.2 `references/questions_intent.md`: question bank placeholder (`[TO BE ADDED — collega in ferie]`). Struttura: tema domanda + obiettivo + recommendation pattern.
- [ ] 2.3 `references/questions_structure.md`: question bank completo. Focus: quale insight nel report, struttura sezioni, quali grafici. Output brief usano `{chiave}`, MAI numeri letterali (Gotcha esplicita + Runtime Rule).
- [ ] 2.4 `references/questions_issue.md`: question bank completo. Focus: diagnosi problema analisi, cosa non va, fix specifico. Loop guard: dopo 3 iterazioni senza approvazione → STOP + segnala motivo.
- [ ] 2.5 Output contract per stage:
  - `intent` → `<TOPIC>/intent.md`
  - `structure` → `brief_write.md` + `brief_graph.md` + `brief_layout.md` (tutti con {placeholder})
  - `issue` → `fix_analysis_brief.md`
  - Verdetto gate 1/2 trascritto **verbatim** in header del brief di uscita.
  - verify: `validate_briefs.py` sui brief di structure → exit 0

---

## 3. skill: analyzer (authoring per-topic)

- [ ] 3.1 Creare `skills/analyzer/SKILL.md` (opsx skill-builder). Model tier: opus-xhigh. Chiarire: authoring, non runner generico.
- [ ] 3.2 Gotchas obbligatorie nel SKILL.md:
  - Contract 3 artefatti: `build_xlsx.py` + `numbers.json` + `build_xlsx_verify.py`. Tutti e tre, exit 0 sul verify, prima di passare al gate.
  - Reference implementation esplicita: `condizionatori-spagna/` (9 fogli, 6 param, formule live). Citare path, non "come esempio".
  - Modello parametrico: foglio Parametri con input editabili, tutti gli altri fogli = formule.
  - Iron rule: cella = input dichiarato O formula. Zero numeri hardcoded.
  - `fix_analysis_brief.md` → patcha l'esistente, non ricostruisce.
- [ ] 3.3 Output gate 1: tool deterministico `tools/build_analysis_summary.py` → `<TOPIC>/analysis_summary.md` (headline numbers + 1 riga/analisi + insight fattuali da numbers.json). Auto-generato, non scritto da Opus.
- [ ] 3.4 Migrare `condizionatori-spagna/` al contract: verificare che `numbers.json` rispetti naming convention (task 1.1), che `build_xlsx_verify.py` esista e passi exit 0.
  - verify: `python3 condizionatori-spagna/build_xlsx_verify.py` → exit 0
- [ ] 3.5 Aggiungere `condizionatori-spagna/` come `references/examples/condizionatori-spagna/` (symlink o nota path) dentro `skills/analyzer/` per accesso diretto del modello.

---

## 4. tool: validate_briefs.py + CLAUDE.md hub

- [ ] 4.1 (già coperto in task 1.3-1.4)
- [ ] 4.2 Aggiornare `report-writer/CLAUDE.md` (hub): documentare pipeline intera 1→6, loop guard (max 3 su analyzer↔issue), naming brief canonico, call a papers-references come sibling, ordine task per run manuale.
  - Loop guard: sezione dedicata "Iterazione analyzer — MAX 3. Alla 3ª iterazione senza OK: STOP, segnala al collega il motivo specifico."

---

## 5. skill: writer + grapher (parallelizzabili, dopo task 0.1)

### 5.1 writer

- [ ] 5.1a Creare `skills/writer/SKILL.md`. Input: `brief_write.md` + `numbers.json` (risolve {placeholder} a runtime). Output: testo h1+h2+content, stile `report_guidelines.md`.
- [ ] 5.1b Gotcha esplicita: "NON scrivere numeri letterali nel testo — usa `{chiave}` finché sei nei brief; in fase di scrittura del testo, risolvi dalla chiave di numbers.json. Non ricalcolare, non stimare."
- [ ] 5.1c Output contract: `<TOPIC>/report_text.md` (markdown) + log risoluzione placeholder.
- [ ] 5.1d Prerequisito check: `validate_briefs.py` su `brief_write.md` deve essere exit 0 prima di procedere.
  - verify: output testo cita almeno 1 numero risolto da numbers.json, zero numeri inventati

### 5.2 grapher

- [ ] 5.2a Creare `skills/grapher/SKILL.md`. Input: `brief_graph.md` + `numbers.json` (risolve {placeholder}). Output: portfolio chart branded.
- [ ] 5.2b Usa `tools/charts.py` esistente (branded, matplotlib). Parametri chart (assi, scala, titolo) da `brief_graph.md`. Dati da `numbers.json`.
- [ ] 5.2c Output contract: `<TOPIC>/charts/` (PNG branded + sidecar JSON dati).
- [ ] 5.2d Prerequisito check: `validate_briefs.py` su `brief_graph.md` exit 0 prima di procedere.
  - verify: ogni chart ha sidecar JSON tracciabile a chiave numbers.json

---

## 6. skill: compose-and-review (2 passi)

- [ ] 6.1 Creare `skills/compose-and-review/SKILL.md`. 2 passi nella stessa skill:
  - **Passo 1 — Assemble + riconcilia**: assembla `report_text.md` + `charts/` secondo `brief_layout.md` → `report_draft.docx`. Gate riconciliazione: ogni numero nel testo e in ogni chart → trova chiave in `numbers.json`. Orfano = STOP con lista orfani.
  - **Passo 2 — Finalize** (post-gate 2): applica feedback verbatim → rimuove scaffolding → italian-proofreader gate → `report-final.docx`.
- [ ] 6.2 Gotchas:
  - "Orfano silenzioso": un numero nel testo che non ha placeholder (perché writer lo ha scritto senza risolverlo) → non assume sia corretto, lo flaga.
  - Gate 2 verbatim: trascrivi le parole del giudice esatte nell'header del docx prima di applicare.
  - `has_appendix(report-final.docx) == False`: assert esplicito prima di dichiarare done.
- [ ] 6.3 QA gates finali: `has_appendix == False` · ogni numero tracciabile · italian-proofreader passato · zero `[DA CALCOLARE]` residui non accettati.
  - verify: `python3 tools/docx_writer.py --check-appendix report-final.docx` → False

---

## 7. Pilota end-to-end

- [ ] 7.1 Topic pilota = un brief già in papers-references (candidato: `consumo-condizionatori`, brief esistente). Esegui pipeline intera: grill-off intent → papers-references → pick → analyzer → gate 1 → grill-off structure → validate → writer ‖ grapher → compose (passo 1) → gate 2 → compose (passo 2).
- [ ] 7.2 Popolare Gotchas di ogni SKILL.md con cosa si è rotto nel pilota (feedback loop spec-driven).
- [ ] 7.3 Verify: `report-final.docx` prodotto, `has_appendix == False`, ogni numero tracciabile a numbers.json, nessun numero LLM-inventato.

---

## 9. Augment scan/deepen + gate 0 + grill-me (2026-06-09)

> Sessione "cambio pipeline report". Inserisce pick insight umano + grill-me focus tra analyzer e grill-off structure.

- [x] 9.1 Creare skill GLOBALE `~/.claude/skills/grill-me/SKILL.md`: verbatim Matt Pocock + descrizione modificata + "Report insights focus mode" (5 domande/insight scelto, fino a ≥96% intento). Spec: `specs/grill-me/spec.md`.
- [x] 9.2 `analyzer` due passi: `scan` produce `insights.md` (10 insight) → gate 0 pick → `deepen` approfondisce SOLO scelti consumando `focus.md`. SKILL.md: description + 3 Gotchas (10 insight / deepen-only-picked / colonna Spiegazione) + input `focus.md` + output `insights.md` + nota workflow.
- [x] 9.3 Colonna "Spiegazione" (linguaggio semplice, no formule) su ogni calcolo xlsx, scan e deepen.
- [x] 9.4 `report-writer/CLAUDE.md` hub: pipeline 3a/gate0/3b grill-me/3c + naming table (`insights.md`, `focus.md`) + dir structure + Dipendenze grill-me. Header "7 skill + grill-me + 3 gate umani".
- [ ] 9.5 Verify sul prossimo topic reale: scan dà 10 insight, gate 0 pick, grill-me ≥5 Q/insight, deepen solo scelti, ogni calcolo con Spiegazione. (condizionatori-spagna = benchmark profondità, non rerun.)

---

## 8. Cleanup + glossario

- [ ] 8.1 Aggiornare `CONTEXT.md`: `Report (off-page)` (no più "3 draft"), `report-writer (progetto)` (6 skill), `Brief consultant` (input = intent.md), nuovi termini brief (intent.md, brief_write/graph/layout.md, fix_analysis_brief.md). **Solo dopo che la pipeline è built e il pilota passa.**
- [ ] 8.2 Rimuovere 3 skill vecchie (`report-deep-draft`, `report-visual-draft`, `report-final-draft`) dopo che compose-and-review è complete + pilota OK.
- [ ] 8.3 Aggiornare `personal/skills/ROUTING.md`: sostituire 3 vecchie skill con 6 nuove (trigger keyword + path + model tier).
- [ ] 8.4 Commit tutto: `update: report-writer pipeline redesign (6 skill, SSOT placeholder)`.
