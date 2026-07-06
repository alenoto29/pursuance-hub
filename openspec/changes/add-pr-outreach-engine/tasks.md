# Tasks — PR outreach engine

## 1. Setup standalone + DR snapshot
- [x] 1.1 Creare layout `work/seo/new-off-page/OFFPAGE-SKILLS/PR/{data,skills/journalist-finder/{tools,references}}`
- [x] 1.2 `tools/00_build_dr_lookup.py`: legge `../outreach-publishers/dashboard/data.json`, estrae IT `domain→dr` → `data/dr_lookup.json` (105 domini IT)
- [x] 1.3 Eseguire 00 → tutti i domini della CSV NUCLEARE presenti tranne renewablematter.eu (non nel DB IT)
- [x] 1.4 `PR/CLAUDE.MD` popolato: entry point, pipeline, regole, link ADR + CONTEXT

## 2. Seed list testate IT
- [x] 2.1 `data/seed_publishers_it.json`: 22 generaliste + 8 verticali energia + 2 below-floor flaggati
- [x] 2.2 Gate umano Alessandro: seed list greenlit ("proceed")

## 3. Tool deterministici (Python, no LLM)
- [x] 3.1 `tools/01_scoring.py`: target_score 0–100, pesi 35/25/20/10/10, config da plan
- [x] 3.2 `tools/02_email_patterns.py`: tier B pattern, valida RFC, non inventa
- [x] 3.3 `tools/03_write_csv.py`: CSV locked A–K + col R, dedup email+nome, idempotente
- [x] 3.4 `tools/04_qa_gate.py`: blocca Example Article vuoto, score<floor, tier B/C senza confirmed=false, email non in evidenze, colonne A–K spostate
- [x] 3.5 `tests/run_tests.py`: 18 test deterministici, 18/18 pass

## 4. Spec di esecuzione (SKILL.md per Sonnet)
- [x] 4.1 `skills/journalist-finder/SKILL.md` formato canonico
- [x] 4.2 `references/topic_plan_schema.md`
- [x] 4.3 `references/email_tiers.md`
- [x] 4.4 Gotcha critica: MAI inventare email; tier B confirmed=false; Sonnet produce solo candidates.json

## 5. Piano per-topic NUCLEARE (Opus)
- [x] 5.1 Angle raccolto: "nucleare generale in Italia legato all'energia"
- [x] 5.2 `NUCLEARE/PLAN/nucleare_plan.json` (topic_core, espansione, 23 seed, weights, thresholds, email hints, publisher_email_domain override)

## 6. Run pilota NUCLEARE (Sonnet)
- [x] 6.1 FASE 2 discovery → `NUCLEARE/.tmp/candidates.json` (13 candidati)
- [x] 6.2 FASE 3 scoring+dedup → 13 sopra-soglia, why_in_target generato
- [x] 6.3 FASE 4 gate on-topic + prosa colonna J
- [x] 6.4 FASE 5 write CSV (+13 righe) + QA gate exit 0 ✓
- [ ] 6.5 Validazione umana: Alessandro rivede CSV, conferma email tier A, riempie DR mancanti da Ahrefs (greenreport.it, affaritaliani.it, editorialedomani.it, startmag.it, nextville.it, open.online) ← GATE UMANO PENDENTE

## 7. Feedback loop
- [x] 7.1 Gotcha "Sonnet non lancia write_csv" aggiunta a SKILL.md (nata da run pilota)
- [ ] 7.2 Commit: fatto in questa sessione dopo task 6.5
