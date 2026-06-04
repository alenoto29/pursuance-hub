## 1. Scaffolding progetto

- [x] 1.1 Creare `work/new-off-page/OFFPAGE-SKILLS/PR/report-writer/` con `CLAUDE.md` (entry point: contesto + pipeline 3 stage + link al brief advisor + iron rule "numeri da tool, mai LLM")
- [x] 1.2 Creare struttura dir: `skills/`, `tools/`, `references/`, `<TOPIC>/` (working dir per-topic con `.tmp/`, `feedback/`, `charts/`)
- [x] 1.3 Aggiungere `report-writer` alla tabella progetti in CLAUDE.md root + 3 skill in `personal/skills/ROUTING.md` (trigger keyword → skill + path + model tier)
- [x] 1.4 Dichiarare deps: `python-docx`, `matplotlib` (requirements.txt locale o nota in CLAUDE.md)

## 2. Tool condivisi (deterministici, no LLM)

- [x] 2.1 `tools/00_validate_brief.py` — valida contratto `brief.md` (Topic framing, Angle A/B, tabella 10 analisi, Recommended combo); risolve il pick (angolo + ids); STOP su brief malformato
- [x] 2.2 `tools/feeds/` — framework adapter (base.py contratto + cache `.tmp/feeds/` + fail-soft + registry) + adapter di riferimento `local_arera.py` (serie reale da snapshot locali). Adapter per-feed restanti = pilot-driven
- [x] 2.3 `tools/compute.py` — metodi feasible MVP (descriptive, pct_change, event-study CAR, correlation, pass-through, lead-lag, cross-country) via stdlib `statistics`; hard (GARCH/structural-break/synthetic) → `[DA CALCOLARE]`
- [x] 2.4 `tools/docx_writer.py` — costruisce il `.docx` (struttura report + numeri integrati + embed PNG + appendice opzionale) via `python-docx` + `has_appendix()`
- [x] 2.5 `tools/charts.py` — genera PNG matplotlib branded (line/bar/scatter) SOLO da numeri calcolati; sidecar CSV/JSON in `<TOPIC>/charts/`
- [x] 2.6 `references/brand.py` — palette/font papernest centralizzati (da `work/design-system/design_tokens.css`); usato da `charts.py`
- [x] 2.7 `references/report_guidelines.md` — contratto editoriale del writer (struttura docx 8 sezioni, lunghezza 800-1200, tono giornalistico non accademico, no data dumping/gergo/tabelle grezze, chiusura contatto+licenza Teresa Monaco). Cablato nelle 3 SKILL.md. TODO residuo: grounding su report papernest.it/report/ reale

## 3. Skill stage 3 — report-deep-draft

- [x] 3.1 Scrivere `skills/report-deep-draft/SKILL.md` (Intent → Gotchas → Runtime Rules → Test Prompt → Input → Workflow → Output → QA Gates), model tier opus-xhigh
- [x] 3.2 Workflow: valida brief + pick → fetch feed → compute numeri → Opus scrive narrativa attorno ai numeri veri → `draft1.docx` (no grafici) + appendice domande/commenti
- [x] 3.3 Output Contract: `<TOPIC>/draft1.docx` + trascrizione verbatim risposte Alessandro → `<TOPIC>/feedback/draft1.md`
- [x] 3.4 QA gates: nessun numero da LLM (solo tool) · `[DA CALCOLARE]` su analisi infeasible mai numero finto · appendice presente · brief validato pre-start

## 4. Skill stage 4 — report-visual-draft

- [x] 4.1 Scrivere `skills/report-visual-draft/SKILL.md` (struttura skill standard), model tier opus-xhigh
- [x] 4.2 Workflow: legge `draft1.docx` + `feedback/draft1.md` (STOP se manca) → applica feedback → genera grafici branded da numeri calcolati → embed → gate `italian-proofreader` → `draft2.docx` + appendice aggiornata
- [x] 4.3 Output Contract: `<TOPIC>/draft2.docx` (+ sidecar `charts/`) + trascrizione → `<TOPIC>/feedback/draft2.md`
- [x] 4.4 QA gates: grafici solo da numeri calcolati (no numeri nuovi) · proofreader passato · appendice presente

## 5. Skill stage 5 — report-final-draft

- [x] 5.1 Scrivere `skills/report-final-draft/SKILL.md` (struttura skill standard)
- [x] 5.2 Workflow: legge `draft2.docx` + `feedback/draft2.md` (STOP se manca) → applica commenti finali → rimuove appendice → gate `italian-proofreader` finale → `report-final.docx`
- [x] 5.3 QA gates: deliverable senza appendice · nessun `[DA CALCOLARE]` residuo non accettato · ogni numero tracciabile a tool · proofreader finale passato

## 6. Validazione end-to-end (pilota)

- [ ] 6.1 Scegliere un brief reale esistente come TOPIC pilota (candidato: `war-energy` o `poverta-energetica` da papers-references) + il pick (angolo + 3-4 analisi) — DECISIONE ALESSANDRO
- [ ] 6.2 Eseguire stage 3→4→5 sul pilota (richiede `pip install matplotlib` + gate umani interattivi); verificare numeri tracciabili
- [ ] 6.3 Popolare le Gotchas delle 3 SKILL.md con cosa si è rotto/ambiguo nel pilota (feedback loop spec-driven)
- [x] 6.4 Aggiornare `papers-references/CLAUDE.md` § Stato: stage-3 writer ora = progetto `report-writer` (infra + 3 skill built; pilot end-to-end pending)
