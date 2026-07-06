## 1. Backend: schema + upsert con dedup

- [x] 1.1 Ispezionare schema tabella giornalisti in `outreach-publishers/backend/` e risolvere le Open Questions del design → ZERO migrazione: riusa `email UNIQUE` + `created_at` + `enrichment_source`
- [ ] 1.2 ~~Migrazione colonne~~ ELIMINATA (riusa schema esistente, vedi 1.1)
- [x] 1.3 Nuovo endpoint `POST /api/journalists/enrich`: dedup email OR nome+cognome, **skip** se presente (no UPDATE), set `enrichment_source='journalist-finder'`, audit log
- [x] 1.4 Test: nuovo inserito + source, email skip, nome+cognome skip, re-run idempotente, bad rows → errors (6/6 pass, `tests/test_enrich.py`). NOTA: conftest condiviso ha bug pre-esistente (due migration 004 collidono su schema_version) → test reso self-contained da schema.sql
- [ ] 1.5 Deploy backend su Fly.io dopo verde test [GATE: azione prod outward-facing, attende OK Alessandro]

## 2. journalist-finder: output unificato

- [x] 2.1 Esteso pipeline: nuovo `tools/05_push_dashboard.py` (POST /api/journalists/enrich), step 6 in SKILL.md + PR CLAUDE.md
- [x] 2.2 18 test journalist-finder verdi (skill in-place, nessun move)
- [x] 2.3 Dry-run verificato (22 candidati parsati da NUCLEARE). Push reale contro prod richiede deploy (gate 1.5)

## 3. Skill 1 outreach-hub

- [x] 3.1 Skill `outreach-hub` creata in `work/seo/new-off-page/outreach-engine/skills/` (struttura fissa Intent/Gotchas/Runtime Rules/Workflow/Output/QA)
- [x] 3.2 Daily-enrich: itera su `PR/<TOPIC>/`, delega a journalist-finder, confluisce nel DB dashboard (documentato in Workflow)
- [x] 3.3 Trigger `espandi il database di PR` manuale, no cron (documentato in Gotchas + Runtime Rules)
- [x] 3.4 Test Prompt happy-path + stress (idempotenza, topic nuovo→skill 3, principi-only) nella SKILL

## 4. Dashboard: tab contatti auto-aggiunti

- [x] 4.1 Nessun endpoint nuovo: `/api/export/json` ritorna già `enrichment_source` + `created_at` → filtro client-side
- [x] 4.2 Tab "Auto-aggiunti" (`dashboard/index.html`): nome, publisher, email, mercato, data aggiunta; nessuno stato outreach
- [x] 4.3 `renderAutoAdded()` filtra `enrichment_source==='journalist-finder'` → curati a mano esclusi

## 5. Routing + docs + contract check

- [x] 5.1 Registrate 3 skill peer in `personal/skills/ROUTING.md` (righe 13, 13a, 13b) + fix path stale riga 13
- [x] 5.2 Aggiornati CLAUDE.md `outreach-engine/`, `PR/`, `outreach-publishers/`
- [x] 5.3 Contract check: le 3 nuove route passano; i 9 FAIL sono falsi-positivi pre-esistenti (backtick non-path: `xy`/`init`/`@fission-ai/openspec`, path `~/`) + `outreach_data` (data.json) — non regressioni del nostro change
- [x] 5.4 CONTEXT.md (**Suite outreach**) + ADR 2026-06-01 riconciliati con l'impl finale (enrichment_source + created_at, endpoint /enrich, zero migrazione)
