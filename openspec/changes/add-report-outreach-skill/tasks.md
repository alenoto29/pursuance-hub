# Tasks: add-report-outreach-skill

> Rivisto post grill-me 2026-06-12. Pre-flight ridotto: Hunter (Free 50/100) e Ahrefs (endpoint pubblico free) già verificati live.

## 1. Scaffold skill + dati

- [x] 1.1 Creare `OFFPAGE-SKILLS/PR/skills/report-outreach/` (SKILL.md stub anatomia skill-builder, `tools/`, `config/`, `tests/`)
- [x] 1.2 `config/weights.json` v1 (D4: topic_correlation 45, authority 20, recency 15, history 20 con neutro 10; `cooldown_default`=30, `cooldown_responder`=30; gap threshold 10; tier C cap 3; hunter budget 20; `weights_version`)
- [x] 1.3 Verificare campi API dashboard (`contact_count`, `last_contacted`, `response_status`, `expertise_tags`, `journalist_topics`) esposti in lettura; altrimenti export dedicato read-only
- [x] 1.4 `tools/00_fetch_dashboard.py`: query API → pre-filtro tag/topic → shortlist 30-40 → `.tmp/dashboard_shortlist.json`

## 2. Plan + discovery (evidenze simmetriche)

- [x] 2.1 Template plan + prompt Sonnet: legge `report.docx` + topic + angle → `plan.json` (topic_core espanso, `headline_hooks`, pesi override, run_date) — riusare `topic_plan_schema.md`
- [x] 2.2 **Gate umano 1**: review plan (topic_core/hooks) prima di discovery — eseguito su pilota NUCLEARE 2026-06-12, plan approvato
- [x] 2.3 Adattare journalist-finder: evidenze articoli ANCHE per la shortlist dashboard (stesso formato candidates.json), discovery nuovi target 25-30 → `.tmp/candidates.json` unificato

## 3. Scoring unificato (TDD: test prima)

- [x] 3.1 Test fixture: candidati sintetici dashboard+discovery con casi cooldown, relationship, neutro, dedup, tie-break DR, evidenze simmetriche
- [x] 3.2 `tools/01_unified_scoring.py`: dedup pre-scoring (email + nome normalizzato+dominio, vince dashboard) → score 0-100 (D4) → `.tmp/scored.json` con breakdown; byte-identical su re-run
- [x] 3.3 `tools/02_select_mix.py`: top ~25 quota soft 50/50, swap entro gap 10, log deviazioni + `thin_pool` warning → `.tmp/selected.json`
- [x] 3.4 Test pass (stile `journalist-finder/tests/run_tests.py`)

## 4. Risoluzione contatti

- [x] 4.1 `tools/03_resolve_emails.py`: domain-search-first per dominio → email-finder sui rimasti → verifier su tutto (D5); cache `.tmp/hunter_cache.json`; budget gate 20; rimpiazzo a cascata su `no_email` (D8); quota residua nel run log
- [x] 4.2 `tools/04_resolve_dr.py`: `dr_lookup.json` → endpoint pubblico Ahrefs free (1 req/s) → writeback nel lookup → vuoto su failure (D6)
- [x] 4.3 Test con cache/API mock (no chiamate reali nei test)

## 5. Output + QA + loop

- [x] 5.1 `tools/05_write_csv.py`: CSV finale (name, domain, dr, email, email_tier, confirmed, source, score, weights_version, why_picked da template D12) + run log JSON
- [x] 5.2 `tools/06_qa_gate.py`: exit non-zero su duplicati, cooldown violato, tier C > cap, patterned senza verifier, row count fuori 20-30; warning `unrecorded_sends` dal CSV precedente
- [x] 5.3 `tools/07_push_dashboard.py`: writeback nuovi contatti via `/api/journalists/enrich`, `enrichment_source=report-outreach`
- [x] 5.4 `tools/08_mark_sent.py`: post-conferma invio → `last_contacted` + `contact_count` via API, campagna = nome report, idempotente (D9)

## 6. SKILL.md + orchestrazione

- [x] 6.1 SKILL.md completo (Intent → Gotchas → Runtime Rules → Test Prompt → Input → Workflow con i 2 gate → Output Contract → QA Gates) via skill-builder
- [x] 6.2 Registrare route in `personal/skills/ROUTING.md` (trigger + tier: sonnet per plan/discovery, python per il resto)

## 7. Eval + tuning (D11)

- [x] 7.1 Run pilota su NUCLEARE → smoke check vs CSV NUCLEARE esistente: overlap totale 27% MA spiegato (vecchio CSV mai pushato al DB → slot dashboard non sovrapponibili per costruzione; discovery-only 5/11 = 45%). 3 bug trovati e fixati: dedup email-first, PR_ROOT off-by-one, pattern hints jf non tradotti + publisher_email_domain ignorato
- [ ] 7.2 Review riga-per-riga Alessandro (keep / drop+perché / manca-X) → `tests/eval/golden_nucleare.json`; i "perché" → Gotchas
- [x] 7.3 `tests/eval/run_eval.py`: overlap@25 + posizione media dei keep, report per weights_version
- [ ] 7.4 Run su report reale nuovo (output report-writer), budget Hunter limitato; `08_mark_sent` dopo invio vero
- [ ] 7.5 Tuning pesi SOLO se eval migliora; weights.json v2 committato con motivazione
- [x] 7.6 Aggiornare Gotchas SKILL.md con fallimenti del pilota (feedback loop) — 4 Gotchas aggiunte 2026-06-12 (tag coarse, dedup nome+dominio, hint pattern, smoke per sorgente)
