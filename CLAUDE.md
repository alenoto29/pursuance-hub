# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## GUIDELINES FOR AGENTS
Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 0. Limits

**Never hit the 5hr limit.**

Once you hit the 97% of 5hrs limit, STOP and give me a prompt to paste in another chat with Claude to continue working.
The next chat has access to the whole repo. Be precise, exhaustive, and make sure we are NOT losing any information during this process.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.

## Chi lavora qui

Alessandro, 24 anni, SEO Specialist & Digital Marketing @ Papernest (Barcellona, mercato italiano; assunto a tempo indeterminato giugno 2026).
Stack: VS Code + Claude Code (Max), HTML/CSS puro, WordPress (ppn-deal, ppn-cta, ppn-callout), Ahrefs, GSC.
Lingua: italiano per comunicazione, inglese per codice e termini tecnici.

## Cosa è questo repo

Hub centralizzato per lavoro e progetti personali. Accessibile da 2 laptop via GitHub (`git pull` automatico via hook `SessionStart`).

```
work/           → progetti Papernest/SEO/tool + skills/ condivise (contract-checks, input-sanitizer, arera-comparator, seo-audit, internal-linking)
personal/       → skills/ riutilizzabili, tools/ (memory-mcp), extra/, dashboard/ (graphify viz HTML), evals/ (model-routing harness), health-hub/ (GRILL_LOG.md), agents/, context/, Sanfilippo/, 29/
study/          → formazione (Python, architettura) — entry point PIANO.md per corso
vault/          → output salvati (prompts/, workflows/, outputs/, decisions/ = ADR)
graphify-out/   → knowledge graph backbone (graph.json, graph.html, wiki/) — vedi § Knowledge graph
pursuance/      → scratch output LLM esterni (kimi, deepseek). Non operativi.
jarvis/         → launcher mattutino (script `jarvis`/`radio`/`coffee` + `startup.json` + `dashboard/`) — vedi § Jarvis launcher
```

Note root-level: `skills-overview.html` = visualization generata (non operativo); `page-checker/` = audit tool pagine papernest.it (readability + heading + internal-link), autocontenuto dal 2026-06: script in `page-checker/Script pyton/` (`compute_gulpease.py` indice Gulpease target 55-70, `preprocess_link_pool.py` genera `references/link_pool.json` da CSV — eseguire prima di audit link, `score_headings.py`), regole audit in `page-checker/references/` (internal-linking, spam-detection, pattern italiani), output audit in `page-checker/scratch/` (HTML/MD/JSON throwaway, non committare; qui vive `extract_article_audit.py`). Subdir: `split-audit/` = audit a 2 stadi (pillar text-only su Ollama → `claims.json` → fact-check Opus/Sonnet, vedi README locale); `benchmark/` = prompt set benchmark open model (Kimi/GLM/MiniMax, README + REPORT_CONTRACT.md); `input/`, `URL-da-check/`, `Altro/` = input/draft. Copia portabile in `work/team-kit/page-checker/`. Root `scratch/` = script throwaway; `argos_sportelli.csv`, `email_finder_batch.csv` = input/output throwaway; `openrouter.env` + `hunter.env` (root) = API key (gitignored via `*.env`). Non modificare senza richiesta esplicita.

`AGENTS.md` (root) = symlink a CLAUDE.md per tool agent non-Claude (Codex/Copilot/Gemini). Sync automatico, niente azione richiesta.

## Prima cosa a inizio sessione

0. **Memoria** già auto-caricata da `~/.claude/projects/-<cwd-slashified>/memory/MEMORY.md`. Recall fatti, ma verifica contro stato corrente prima di agire (memoria può essere stale).
1. Task su progetto specifico → verificare non sia in [`work/PROJECTS_INACTIVE.md`](work/PROJECTS_INACTIVE.md), poi leggere CLAUDE.md locale
1a. Termine ambiguo / dominio (fornitore, scheda, podio, sibling, ...) → consultare **[`CONTEXT.md`](CONTEXT.md)** (glossario autorevole)
1b. Decisione hard-to-reverse già presa → cercare in **[`vault/decisions/`](vault/decisions/)** prima di proporre alternative
2. Quale skill invocare → consultare **[`personal/skills/ROUTING.md`](personal/skills/ROUTING.md)** (fonte autorevole)
3. Comandi **solo se servono** (non preventivamente):
   - Verifica deps Python globali → solo se script le importa (§ Setup)
   - Contract check cross-progetto → **eseguire PRIMA di pipeline** che tocca `off-page/`, `spec_offerte_ready/`, `new-off-page/outreach-publishers/`, `new-off-page/outreach-engine/`, `personal/skills/ROUTING.md` (§ Testing & Contract Check)

## Architettura: spec-driven

Skill = SPEC eseguibile (markdown struttura fissa: `Intent → Gotchas → Runtime Rules (max 8) → Test Prompt → Input → Workflow → Output → QA Gates`). Tool = script Python deterministico. Skill = cartella (può contenere `scripts/`, `references/`, `examples/`, `assets/`, `data/`).

- **Gotchas** obbligatorie. Feedback loop: `fallimento → Gotcha update → fix → commit insieme`
- **Output Contract** obbligatorio tra skill in pipeline (template `personal/skills/skill-builder/SKILL.md § Anatomia`)
- **Orchestrazione L4**: Pipeline (sequenziale + `.tmp/`), Fan-out (parallelo → merge), Gate (approvazione umana)

### Tre meccanismi spec — non confondere

| Meccanismo | Cosa specifica | Dove | Quando |
|---|---|---|---|
| **Skill** | COME eseguire un task ripetibile | `*/skills/*/SKILL.md` | crea/modifica → **skill-builder** |
| **ADR** | Decisione hard-to-reverse già presa | `vault/decisions/YYYY-MM-DD_*.md` | scelta architetturale → **grill-with-docs** |
| **OpenSpec change** | COSA costruire (proposal + specs + tasks) prima di codice | `<progetto>/openspec/changes/<nome>/` | feature spec-driven → skill **openspec** |

**OpenSpec**: CLI `@fission-ai/openspec` (globale `~/.local/bin`, v1.3.1). Flusso `propose → apply → archive`. `openspec init` è **per-progetto** (genera slash `/opsx:*` + scaffold `openspec/`). Hub root già inizializzato (`openspec/` presente). Skill `personal/skills/openspec/SKILL.md` guida la CLI; route 18a in ROUTING.md. NON per skill interne (→ skill-builder) né ADR (→ vault). Sorgente CLI clonato in `personal/OpenSpec/` (repo `.git` proprio, gitignored — non committare).

### Dove vivono le skill

Di progetto → `{progetto}/skills/`. Riutilizzabili → `personal/skills/`. Condivise work → `work/skills/`. Per creare/migliorare → `personal/skills/skill-builder/SKILL.md`. Lista canonica = `personal/skills/ROUTING.md` (niente duplicati qui).

Skill condivise attive in `work/skills/`: `contract-checks`, `input-sanitizer`, `seo-audit`, `arera-comparator`, `internal-linking`, `papernest-italian-final-check` (proofreading italiano pre-pubblicazione su HTML/URL papernest, 2 fasi con gate umano: analisi preliminare + `Grill me` → `.italian-final.html|.txt` + report. Solo lingua, MAI dati/prezzi/link/markup).

### Routing skill

Invocazione: `/skill-name` in chat, oppure tool `Skill` con nome esatto da `personal/skills/ROUTING.md`.

**Skill globali (fuori repo)**: alcune skill instradate vivono in `~/.claude/skills/`, non nel repo — `grill-with-docs`, `graphify`, `whale-offpage-seo`, `offer-page-generator`, `prompt-optimizer`. Cercarle nel repo (grep/find) non le trova: invocare per nome col tool `Skill`. NB: `offer-page-generator` ha anche una pipeline locale in `work/spec_offerte_ready/skill_offerta.md` (la skill globale orchestra, il file locale è la spec di progetto). NB2: `prompt-optimizer` canonico = repo `personal/skills/prompt-optimizer/` (ROUTING riga 1). Sul laptop alenoto29 non esiste copia globale (verificato 2026-06-09); se su un altro laptop esiste `~/.claude/skills/prompt-optimizer/`, sostituirla con symlink al repo. NB3: due skill "grill" distinte — `grill-with-docs` (globale, riga 16 ROUTING: intervista + scrive `CONTEXT.md`/ADR inline) vs `grill-me` (repo-local `personal/skills/grill-me/`, riga 16a: pure interview, NON scrive doc; usata da report-writer per lock focus insights). Non confondere.

Route ad alto vincolo (per le altre consultare ROUTING.md — fonte autorevole, niente duplicati qui):
- HTML/CSS papernest → **ppn-design-system** (gate obbligatorio, leggere `work/design-system/CLAUDE.md` prima)
- "genera scheda offerta" → **offer-page-generator** (pipeline obbligatoria)
- Task `study/python/` → **exercise-reviewer** (MAI scrivere codice per Alessandro)
- "openspec" / "proponi una change" / spec-driven → **openspec** (CLI wrapper, flusso propose→apply→archive)
- Task specifico di un progetto → leggere CLAUDE.md del progetto

## Progetti — leggere SEMPRE l'entry point locale prima di operare

| Progetto | Path | Entry point |
|---|---|---|
| scheda-offerta | `work/scheda-offerta/` | CLAUDE.md |
| spec_offerte_ready | `work/spec_offerte_ready/` | CLAUDE.md |
| off-page | `work/off-page/` | CLAUDE.md |
| design-system | `work/design-system/` (gate HTML/CSS) | CLAUDE.md |
| ux-guidelines | `work/ux-guidelines/` | CLAUDE.md (pillar 3 design system: corpus UX comportamentale esterno, crawl+distill da lawsofux/uidesign.tips/uxgoodpatterns → `ux-principles.json` source of truth, `graph/` derivato graphify, export team-kit. Consumo advisory-only via gate `ppn-design-system` (Stage-0 goal → tag recall → Opus goal-match), MAI blocca. NON RAG/vector DB. OpenSpec `add-ux-guidelines-rag`) |
| **new-off-page** | `work/new-off-page/` | — (gruppo off-page: contiene `outreach-publishers/`, `outreach-engine/`, e `OFFPAGE-SKILLS/` = repo skill team off-page con `WHALE/` + `PR/` [`PR/` annida `papers-references/` + `report-writer/`, oltre a `NUCLEARE/ CHAMPIONS/ CONDIZIONATORI/ FRA/ skills/{journalist-finder,report-outreach}/`]) |
| outreach-publishers | `work/new-off-page/outreach-publishers/` (**LIVE** https://papernest-outreach.fly.dev — `backend/` Flask+SQLite API, `dashboard/` frontend, `skills/outreach-planner/`) | CLAUDE.md + `backend/README.md` |

Nota: i husk top-level `work/outreach-publishers/` e `work/outreach-engine/` sono stati demoliti il 2026-06-09 (lo scrape `.tmp/dse/` vive ora nel canonical `work/new-off-page/outreach-publishers/.tmp/dse/`). Riferimenti ai path vecchi sopravvivono in ADR `2026-03-15_outreach-publishers-stack-*` e `skills-overview.html` (storici, non operativi). Il grafo graphify canonical (backbone) vive in `graphify-out/` root. NB: `work/graphify-out/` esiste ancora ma è solo cache/artefatti derivati (`cache/` + `converted/`, rigenerabili) — non il grafo canonical, non committare come fonte.
| outreach-engine | `work/new-off-page/outreach-engine/` | CLAUDE.md |
| PR | `work/new-off-page/OFFPAGE-SKILLS/PR/` | CLAUDE.MD (engine outreach topic-driven: scopre giornalisti IT nuovi per topic report → CSV locked. Opus pianifica 1×/topic, Sonnet discovery via `skills/journalist-finder/`, Python scoring/QA. Pilot per topic: NUCLEARE, CHAMPIONS, CONDIZIONATORI; `FRA/` è diverso — articolo-report PDF "simulazione bollette" generato in-house via `build_report_pdf.py` (deliverable diretto per redazioni IT, NON journalist-discovery). Email tier A/B/C col R, MAI inventare. Skill `skills/report-outreach/` (route 13d ROUTING) = skill PRINCIPALE outreach per report: da `report.docx + topic + angle` → CSV ~25 giornalisti ~50/50 DB dashboard + discovery, scoring deterministico unificato 0-100, Hunter.io domain-search-first, DR via Ahrefs free, why_picked + writeback DB + mark-sent. OpenSpec `add-report-outreach-skill`. ADR `vault/decisions/2026-05-29_pr-outreach-engine-standalone-free.md`) |
| WHALE | `work/new-off-page/OFFPAGE-SKILLS/WHALE/` | — (dashboard off-page IT: xlsx DB publishers + `tools/build_whale_dashboard_data.py`. `build_*.py` = generatori DOCX one-off per articoli specifici, richiedono `python-docx`. `build_ddl_nucleare_docx.py` = generatore DOCX articolo DDL Nucleare approvato Camera) |
| BNB-MARE-VS-CASA-CITTA | `work/new-off-page/OFFPAGE-SKILLS/PR/BNB-MARE-VS-CASA-CITTA/` | — (topic PR: Airbnb mare vs casa città. `INPUT/` = CSV giornalisti; `PLAN/` = piano discovery JSON. Stesso workflow PR engine degli altri topic — vedi riga PR sopra) |
| papers-references | `work/new-off-page/OFFPAGE-SKILLS/PR/papers-references/` | CLAUDE.md (report consultant engine: topic energia → harvest paper free-API → brief 2 angoli + 10 analisi feasible per top-tier IT. **Trigger**: `report-brief <topic> [\| angle: <x>]` → leggere CLAUDE.md locale ed eseguire workflow. NON inventare numeri, solo suggerire analisi) |
| report-writer | `work/new-off-page/OFFPAGE-SKILLS/PR/report-writer/` | CLAUDE.md (stage 3-5 pipeline report off-page: consuma Brief consultant + pick → Report `.docx` in 3 draft con gate umano. **Trigger**: `report-draft <topic> [\| angle: <x> \| analyses: <ids>]`. 3 skill: `report-deep-draft` (numeri da tool deterministici, MAI LLM) → `report-visual-draft` (grafici matplotlib + italian-proofreader) → `report-final-draft` (deliverable pulito). OpenSpec `openspec/changes/add-report-writer-pipeline/`) |
| arera | `work/arera/` | CLAUDE.md |
| costanti | `work/costanti/` | CLAUDE.md |
| x-or-y | `work/x or Y/` (path con spazio — quotare: `cd "work/x or Y/"`) | CLAUDE.md + README.md (SPEC/CURRENT_STATE/DEPLOY_CHECKLIST rimossi) |
| seo-dashboard | `work/seo-dashboard/` | README.md (dashboard SEO team HTML locale: `index.html` + `ingest/` + `data/` + `serve.sh`, mix Grafana/Strapi) |
| seo-audit | `work/skills/seo-audit/` | CLAUDE.md |
| audit | `work/audit/` | CLAUDE.md |
| cta-analysis | `work/cta-analysis/` | CLAUDE.md |
| sentiment-energia | `work/sentiment-energia/` | CLAUDE.md |
| recensioni-sentiment | `work/recensioni-sentiment/` | CLAUDE.md + SPEC.md |
| pag-verticali-offerte | `work/pag-verticali-offerte/` | CLAUDE.md (root + `offerte-vert/` + `fornitori-vert/`) |
| fornitori-vert | `work/pag-verticali-offerte/fornitori-vert/` | CLAUDE.md + skill `skills/generate-supplier-page/` (Phase A+B+C+D done, pilot A2A 4 sibling 16/16 PASS, Eni next). Spec+plan in `docs/superpowers/` (2026-05-06) |
| entity | `work/entity/` | CLAUDE.md (step 2: pipeline v2 + viz drill-down, 418/419 fornitori, scripts `00_parse_export` → `03_viz`). Spec+plan in `docs/superpowers/specs/2026-05-15-*`. **Limit-guard**: avvisare prima di task pesanti — Alessandro su Pro (non Max) |
| operating-system | `work/operating-system/` | CLAUDE.md (**privato — NON condividere con collega**). Digital acquisition cluster OS: rituale mattutino, night-run Ollama+DeepSeek in `night-runs/<date>/`, cluster status A2A→Eni→... Paper trail decisioni in `vault/YYYY-MM-DD_decision-<slug>.md` |
| compara_podi | `work/compara_podi/` | — (8 subdir podi: `offerte-luce`, `offerte-gas`, `offerte-luce-gas`, `offerte-green`, `offerte-6kw`, `offerte-seconda-casa`, `offerte-luce-piu-convenienti-mercato-libero`, `offerte-gas-mercato-libero-convenienti` — naviga. `build_best_offers.py` genera `best_offers_<date>.html`: top 20 offerte × 8 bucket, riusa parser `work/costanti/lib` + snapshot `work/arera/`) |
| voltura-podio | `work/voltura-podio/` | — (one-off: `voltura_podio.html`, podio offerte tema voltura. HTML self-contained → gate ppn-design-system) |
| papernest-blocks | `work/papernest-blocks/` | CLAUDE.md |
| components-library | `work/components-library/` | — (libreria componenti riusabili estratti da export WP papernest.it: pipeline `00_split_export` (input `work/nrj0export-09-06.csv` → `pages/<slug>.html`) → `01_scan_candidates` (`candidates_report.md`: shortcode `ppn-*` + pattern raw-HTML) → `02_extract_components` (selezione in `picks.json` → `components/<id>/`) → `03_preview` (`preview.html`: raw inline, ppn come code+link donor). Deterministico, exit 1 su slug collision) |
| team-kit | `work/team-kit/` | CLAUDE.md |
| high-energy-funnel | `work/high-energy-funnel/` | SPEC.md + README.md |
| octopus-energy-offerte | `work/octopus-energy-offerte/` | CLAUDE.md (one-off pagina offerte fornitore, prezzi hardcoded — ADR `vault/decisions/2026-05-21_octopus-offerte-one-off-hardcoded-prices.md`. NON skill, NON dentro `fornitori-vert/`) |
| distributori-tool | `work/distributori-tool/` | README.md (widget statico: cerca distributore luce/gas per Comune/CAP, dati da ARERA xlsx. `build_data.py` rigenera `data/distributors.json`; `build_gutenberg.py` genera blocco WP self-contained; `build_apps_script.py` genera variante Google Sheets-embedded (`apps-script/Code.gs` + HTML `Index`, legge 2 Sheet live luce/gas — setup `APPS_SCRIPT_SETUP.md`). Dev: `python3 -m http.server 8765`. No chiamate esterne a runtime nel widget statico) |
| landing-risparmio | `work/landing-risparmio/` | CLAUDE.md (landing "Check-up Bollette": quiz + tool visivi + confronto fornitori) |
| conversion-harness | `work/conversion-harness/` | CLAUDE.md + SPEC.md (harness deterministico funnel conversione bolletta→OCR→analisi→offerta→lead per Ops, canale landing embed papernest.it. Motore core su JSON/CSV normalizzati, MAI numeri da LLM; OCR/LLM/email/n8n = adapter sostituibili; confidence gate ≥0.90 sui campi critici → fallback. Entry: `SPEC.md` → `docs/adr/2026-06-26-initial-architecture.md` → `schemas/*.schema.json`. Run: `python3 scripts/run_harness.py --bill … --offers … --lead … --out … --lead-out …`; test `python3 tests/test_harness.py`. `scripts/normalize_ops_offers.py` normalizza catalogo offerte Ops) |
| lead-gen | `work/lead-gen/` | CLAUDE.md + SPEC.md + SETUP_GUIDE.md (B2B lead generation engine) |
| sentiment_insta | `work/sentiment_insta/` | CLAUDE.md + SPEC.md (health insurance sentiment analysis agent) |
| transcript | `work/transcript/` | CLAUDE.md (multi-agent pipeline su ~200 call center papernest → pattern IVR; `multi_agent_*_pipeline.py`) |
| new-transcript | `work/new-transcript/` | CLAUDE.md + spec/plan `docs/superpowers/{specs,plans}/2026-05-27-new-transcript-call-analysis*`. Pipeline pain-point su 1936 transcript CSV (293 convert / 1643 no_convert) → dashboard HTML. Step `00_load_split` → `05_dashboard`, DeepSeek V4 Flash overnight via bash loop. Smoke: `python3 scripts/run_smoke.py`. Gotcha: `client_e > 0.75` = converti (non binario). Branch opzionale numero-verde: `02c_extract_nv_minimax` (MiniMax M3 locale, vedi `INSTRUCTIONS_FOR_MINIMAX_M3_NV.md`) → `06_nv_aggregate` (gate coverage 95%) → `07_nv_dashboard` (Sankey) — dettagli CLAUDE.md locale |
| fix-revamp-acq | `work/fix-revamp-acq/` | CLAUDE.md + skill obbligatoria `skills/fix-revamp-page-updater/SKILL.md`. Fix pagine fornitori energia (HTML locali) post-audit. Subdir `a2a/` (ex `a2a-seo-audit/`, migrato 2026-05-28) + `edison/` |
| cmo-onboarding | `work/cmo-onboarding/` | CLAUDE.md (materiali onboarding Claude Cowork/Code spec-driven) |
| revamp | `work/revamp/` | — (revamp pagine acquisition papernest HTML: `business/` = offerte-business B2B (`business_intro.html` + `business_testo.html`, goal contatto, catalogo Iren/Engie/Magis, podio split Fisso/Indicizz + lever UX da grafo, ADR 2026-06-19); `codice_fra.html` = wizard widget operazioni; CSV ARERA ops overview. HTML/CSS → gate ppn-design-system) |
| serp-ranking | `work/serp-ranking/` | CLAUDE.md (weekly google.it rank tracker per papernest.it: `run.py` → Serper.dev gl=it/hl=it → top-20 + rank vero papernest a 100 → snapshot immutabile `data/runs/<date>.json` → `dashboard.html` self-contained. Slash `/ranking-report` route 24 ROUTING. Key in gitignored `serper.env`, paginazione 2-10 crediti/kw (~$0.60/mo). OpenSpec `add-serp-ranking-report`) |
| pun-forecast | `work/pun-forecast/` | — (pipeline PUN v2, prodotto settimanale: `run_all.py` orchestra `00_fetch_pun` → `01_fetch_exog` → `02_build_features` → `03_train_forecast` → `04_export` → `dashboard.html`. 7 triplette daily p10/p50/p90, LightGBM quantile + CQR, walk-forward 52 origini `rolling_3y`, gate vs seasonal-naive, archivio committato `data/forecasts/<origine>.json` (immutabile post-commit). Exog: gas+meteo+calendario + ENTSO-E adottato 2026-06-10 (MAE medio −1,3%, D+1 −9,3%; `lib/fetch_entsoe.py`, flag `v2.entsoe_features`, token gitignored in `docs/superpowers/entsoe.env`, spec `openspec/changes/add-pun-entsoe-exog/`); recency weights hl=365 adottati 2026-06-11 (MAE medio −3,05%, spec `recency-weighted-training`) + holiday features estese adottate (marginale, −0,09%, spec `holiday-extended-features`). Deps `.venv` + `brew install libomp`. **Refresh giornaliero**: slash `/pun-update` (skill `skills/pun-update/SKILL.md`, route 25 ROUTING) → `.venv/bin/python run_all.py` + auto commit+push snapshot; gate FAIL vs naive → STOP (non pubblica regressione), mai overwrite origin committato. ADR `vault/decisions/2026-06-10_pun-v2-weekly-product-honest-backtest.md`, spec `openspec/changes/add-pun-forecast-v2/`, test in `tests/` (61), nessun CLAUDE.md locale) |
| ux-guidelines | `work/ux-guidelines/` | CLAUDE.md (Pillar 3 del component-guideline system: teoria UX comportamentale esterna crawl+distill in corpus curato `ux-principles.json` = source of truth, **NON** RAG/vector DB. Graph derivato via graphify in `graph/`, export → team-kit, surfaced advisory-only dal gate `ppn-design-system` (mai blocca). Pipeline `crawl_distill/` crawl 1-hop cached → distill Sonnet hash-gated. Deps `.venv` + crawl4ai + `playwright install chromium`. OpenSpec `add-ux-guidelines-rag` (completo 2026-06-18, da archiviare)) |
| voltura-podio | `work/voltura-podio/` | — (one-off `voltura_podio.html`: podio classifica offerte voltura luce custom, podio + modal ARERA, no `ppn-podium` nativo, scoring mix vantaggio+recensioni, placeholder `[DA COMPILARE]`, build 2026-06-23. HTML/CSS → gate ppn-design-system) |
| 29 | `personal/29/` | CLAUDE.md |
| june-sprint | `personal/june-sprint/` | PLAN.md (piano locked via grill-with-docs 2026-06-14 da Trello board "JUNE SPRINT". 2 deliverable: **(1)** arricchire corso `study/lipari-complex26/` — box "Vai più a fondo" per-capitolo (concept-deepeners) + 1 box "Companion / prep & hands-on" a livello index; enrich-only, niente nuovo corso, match CSS esistente, iniezione chirurgica. **(2)** short book PERSONALE → `short-book/book.html` (HTML self-contained, ~7 capitoli, prosa italiana + quote inglesi verbatim, da 5 transcript video in `short-book/transcripts/1..5.md` + 5 saggi Substack). YouTube NON fetchabile, transcript forniti a mano) |
| study/* | `study/` | — (`python/` ha skill `exercise-reviewer`; `architettura/PIANO.md` = corso 4 settimane architettura spec-driven, materiali giornalieri in `materiali/giorno-01..10` + `indice-corso.html`; `lipari-complex26/` = pre-corso ML interattivo Lipari Complex26 2026-06-28, HTML gated con quiz + progress localStorage) |

Progetti inattivi → [`work/PROJECTS_INACTIVE.md`](work/PROJECTS_INACTIVE.md)

WIP/scratch in `work/` senza entry point (HTML statici o draft, non trattare come progetti strutturati): `ai-seo-course/`, `comparatore-fashion/`, `energy-comparator-lab/`, `tools-brainstorming/`, `context/` (vuoto), `workflows/` (vuoto), `ueueue/` (HTML draft), `test.html`, `istat-2026-brief.html`, `war-room-action-plan-analysis.html` + `simulatore-banche-lipari.html` (analisi strategica acquisition IT + simulatore banche con bridge Lipari, 2026-06-26). Verificare contenuto prima di operare.

## Setup

Python 3.9+ (macchina corrente 3.14.3, Flask/scraping compatibili). macOS richiede `--break-system-packages` per `pip install` globale (PEP 668) — preferire venv.

```bash
python3 -c "import xlsxwriter, lxml, httpx, bs4, requests; print('OK')"   # solo se script li usa
python3 -c "import graphify" 2>/dev/null && echo "graphify OK" || echo "MISSING: pip install graphifyy"
```

`requirements.txt` per-progetto (autorevoli): `work/sentiment-energia/`, `work/recensioni-sentiment/`, `work/new-off-page/outreach-publishers/backend/`, `work/x or Y/`. Altre deps → CLAUDE.md locale.

### Gotchas comuni

- `ModuleNotFoundError` → controlla `requirements.txt` locale, usa venv (`python3 -m venv .venv && source .venv/bin/activate`)
- `pip install` su macOS → richiede `--break-system-packages` per global, meglio venv
- `import graphify` fallisce → pacchetto si chiama `graphifyy` (doppia y), non `graphify`
- Path con spazio (`work/x or Y/`) → SEMPRE quotare: `cd "work/x or Y/"`
- `.tmp/` mancante in pipeline → rieseguire step precedente, non è committata
- Snapshot ARERA date legacy `DD-M-YYYY` → auto-normalizzato a `YYYY-MM-DD` da pre-flight (ADR 2026-05-19)

## Dipendenze cross-progetto

Routing skill → **`personal/skills/ROUTING.md`** (trigger keyword → skill + path + model tier consigliato: `opus-xhigh / sonnet / haiku`). Consultare prima di "quale skill usare". Evidenza dietro i tier → `personal/evals/model-routing/` (eval harness work-shaped, non benchmark generici: `RUNBOOK.md`, `TASK_FAMILIES.md`, `cases/`, `results/`). Re-run quando cambiano modelli/prompt/workflow.

- **Internal linking papernest.it** → fonte autorevole [`work/internal-linking-database.md`](work/internal-linking-database.md) (auto-generato da SF crawl, vedi ADR 2026-05-26). Consultare PRIMA di scegliere link interni in qualsiasi skill che genera contenuti papernest.it
- `work/off-page/` usa `work/spec_offerte_ready/references/link_pool.md` per link interni
- `work/spec_offerte_ready/` produce Differentiation Report per schede offerta
- `work/team-kit/` = copia portabile Design System + skill condivise
- `work/skills/arera-comparator/` opera su snapshot in `work/arera/`
- `work/costanti/` legge snapshot ARERA da `work/arera/[date]/` (formato canonical `YYYY-MM-DD`, es. `2026-05-18`; legacy `DD-M-YYYY` auto-normalizzato dalla pipeline pre-flight, vedi ADR `2026-05-19_costanti-snapshot-date-yyyymmdd.md`) per CSV WP costanti (fuori repo)
- `work/compara_podi/build_best_offers.py` riusa i parser deterministici `work/costanti/lib` (`load_snapshot`) + snapshot `work/arera/[date]/` come fonte ARERA unica. Stima mensile = metodologia pagine podio (luce `kWh*200 + quota_fissa/12`, gas `Smc*80 + quota_fissa/12`)
- `work/new-off-page/outreach-publishers/` — backend Flask+SQLite LIVE su Fly.io. Stack `flask`+`gunicorn`+`orjson`+`Flask-Compress`+`brotli`. Perf: orjson+compress+etag+batched audit (commit `e1470c5`). `work/new-off-page/outreach-engine/` userà API invece di `data.json` (refactor Fase 5)
- `work/new-off-page/OFFPAGE-SKILLS/PR/` — engine outreach topic-driven, distinto da `outreach-publishers` (DB contatti noti): PR SCOPRE giornalisti nuovi. Legge `data.json` per `dr_lookup.json` (tie-breaker DR). Pilot per topic in subdir `NUCLEARE/`, `CHAMPIONS/`, `CONDIZIONATORI/` (+ `FRA/` = articolo-report PDF self-contained, non discovery — vedi tabella progetti)
- `work/fix-revamp-acq/a2a/` — ex `work/a2a-seo-audit/` (migrato 2026-05-28). Output SERP audit 2026-05-05 (21 keyword, 4 nuove pagine). Snapshot riusabile da off-page/x-or-y

## Testing & Contract Check

Nessun test runner globale: ogni gruppo di test vive accanto al codice che valida.

**Ordine raccomandato** prima di pipeline cross-progetto:
1. `run_all.py` di contract-checks (sotto) — blocca early se input rotti
2. Test del progetto specifico → CLAUDE.md locale
3. Esegui pipeline

**Contract checks** (`work/skills/contract-checks/`) — eseguire prima di pipeline su dati cross-progetto:

```bash
python3 work/skills/contract-checks/run_all.py              # tutti i check
python3 work/skills/contract-checks/check_link_pool.py      # link_pool.md
python3 work/skills/contract-checks/check_outreach_data.py  # data.json
python3 work/skills/contract-checks/check_page_registry.py  # page_registry.md
python3 work/skills/contract-checks/check_routing.py        # ROUTING.md
```

**Gate pre-commit (portante)**: `run_all.py` esce `1` su FAIL (commit bloccato) / `0` su WARN (passa con avviso). Enforcement via hook versionato `.githooks/pre-commit` — attivare 1 volta per laptop: `git config core.hooksPath .githooks`. Bypass d'emergenza: `git commit --no-verify`. Semantica FAIL/WARN → `CONTEXT.md` § "Contract check". Vedi `.githooks/README.md`.

**Regression test** dopo modifiche al codice relativo:

```bash
python3 work/skills/input-sanitizer/tests/run_tests.py      # 8 sample (7 malicious + 1 clean)
```

**Backend outreach-publishers** — dev locale + test:

```bash
cd work/new-off-page/outreach-publishers/backend
pip install -r requirements.txt
python3 app.py                                              # dev server
python3 -m pytest tests/                                    # test suite (se presente)
```

**pun-forecast** — pipeline + test suite:

```bash
cd work/pun-forecast
python3 run_all.py                                          # pipeline end-to-end (genera dashboard.json)
python3 -m pytest tests/                                    # test suite completa
python3 -m http.server                                      # serve dashboard.html
```

Test per-progetto → CLAUDE.md locale. Niente CI: i test girano in locale a discrezione di chi modifica.

**Singolo test** (debug mirato): `python3 -m pytest path/to/test_file.py::test_name -v`. Senza `pytest` installato, gli harness custom (`run_tests.py`, `run_smoke.py`) girano per-file: `python3 work/skills/input-sanitizer/tests/run_tests.py`.

**Lint/format**: nessun tool configurato nel repo (no ruff/flake8/black/pre-commit). Match lo stile del file adiacente; non introdurre linter senza richiesta esplicita.

## Convenzioni

### Git
- `git pull` automatico via hook `SessionStart` (configurato in `~/.claude/settings.json`, macchina-specifico — non in repo) — non rieseguirlo manualmente
- Commit in inglese, prefisso obbligatorio: `add | update | fix | refactor | remove | docs` + `: description`
- `.tmp/`, `__pycache__/`, `.env`, `.claude/`, `.mcp.json`, `.DS_Store`, `*.zip` → non committare (vedi `.gitignore`)

### Multi-PC sync (2 laptop via GitHub)
**Sempre commit + push prima di chiudere il laptop**. Mai lavoro non-pushato.

```bash
# Fine sessione (obbligatorio):
git status && git add -A && git commit -m "update: <cosa>" && git pull --rebase origin main && git push origin main
```

Inizio sessione altro PC: hook `SessionStart` fa `git pull` automatico (verifica `git status` → "up to date"; se hook fallisce → `git pull --rebase origin main`).

Anti-disastro: mai modificare stesso file da 2 PC senza push intermedio. WIP > 1 sessione → branch dedicato (`git checkout -b feature/xxx`). Mai `git push --force` su `main`.

### Pipeline & checkpoint
- `.tmp/` = checkpoint tra step pipeline. Non committata, cancellabile. Se manca → rieseguire step precedente.
- Pipeline script → prefisso numerico per ordine (`00_demo.py` → `09_reflect.py`). Padding minimo 2 cifre.
- Pipeline > 5 step o context-heavy → subagent freschi (Agent tool) per step singoli. Parent orchestra (output N → input N+1). Permette fan-out parallelo.
- `config.yaml` per path/soglie/default (es. `work/costanti/config.yaml`). Non `.env` per variabili non segrete.
- Singolo step standalone: `python3 NN_step.py` dalla dir del progetto (legge `.tmp/` step precedente). Se `.tmp/` manca → rieseguire da `00_*`. Orchestratore end-to-end di solito `run_all.py`.

### Rules → [`docs/RULES.md`](docs/RULES.md)
Leggere quando task tocca: output pipeline/skill, file untrusted (XML/CSV/HTML/PDF/RTF), modifiche a CLAUDE.md, memoria persistente, pipeline > 5 step.

### Vault
Naming: `YYYY-MM-DD_nome-descrittivo.md`. Header: data, tipo, contesto, perché funziona. Suggerire proattivamente quando output merita salvataggio.

## Contesto aggiuntivo

- `contesto_iniziale.md` nella root contiene il profilo dettagliato di Alessandro (competenze, gap, dinamiche di team). Versione canonica, nessuna copia altrove.
- `personal/come-funziona-il-mio-sistema.md` — spiegazione non-tecnica di come funziona il sistema skill-driven (utile per onboarding o condivisione esterna).
- Memoria persistente auto-gestita da Claude: `~/.claude/projects/-<cwd-slashified>/memory/` (index in `MEMORY.md`, sempre caricato a inizio sessione). Path machine-specific (segue lo username del laptop): `-Users-alenoto29-pursuance-hub/memory/` o `-Users-alessandro-noto-pursuance-hub/memory/`. Path legacy da Desktop: `-Users-alessandro-noto-Desktop-pursuance-hub/memory/` (ancora presente, contiene storia precedente al trasferimento del repo in home).

## Jarvis launcher (jarvis/)

Launcher mattutino. Script risolvono i path da `BASH_SOURCE` (CWD-independent). Config condivisa in `jarvis/startup.json` (committata, propagata tra i 2 laptop — `terminal.path` vuoto apposta per fallback alla root; non hardcodare path assoluti).

- `jarvis/jarvis` → dashboard + tab Chrome + radio + terminale + rassegna mattutina (background, `disown`)
- `jarvis/radio` → solo radio (URL da `startup.json`)
- `jarvis/coffee` → rassegna HTML headless (skill morning-coffee, cached 1×/giorno). Sub-skill `whale-press` (in `personal/skills/morning-coffee/whale-press/`) filtra articoli energia IT ultimi 48h per opportunità outreach whale — distinta da `energy-press` (quella è competitive intelligence)

Slash command `/jarvis /radio /coffee` = skill in `personal/skills/{jarvis,radio,coffee}/` (routes 20-22 in ROUTING.md). Sono **machine-specific**: vivono in `~/.claude/skills/` (fuori repo), vanno registrati 1 volta per laptop con `bash jarvis/install-commands.sh` poi riavvio sessione. Setup completo → `jarvis/SETUP.md`.

## Knowledge graph (graphify-out/)

Quando esiste `graphify-out/graph.json`:

1. Prima di rispondere su architettura/codebase → leggere `graphify-out/GRAPH_REPORT.md` (god nodes + community). Se `wiki/index.md` esiste → navigarlo invece di letture raw a tappeto.
2. Cross-module "X relates to Y" → `graphify query "..."` / `graphify path "A" "B"` / `graphify explain "..."` (traversa edge EXTRACTED+INFERRED, meglio di grep). Letture raw solo se Alessandro lo chiede.
3. Dopo modifiche al codice → `graphify update .` (AST-only, no API cost). Se `GRAPH_REPORT.md` > 30 giorni + file nuovi → segnalare stale.
4. Se `graph.json` non esiste → procedere normale (non costruire senza richiesta).

Build del grafo → [`docs/GRAPH_BUILD.md`](docs/GRAPH_BUILD.md). Trigger: "crea il grafo" / "build the graph". Scope backbone deciso 2026-04-13 — non ri-discutere.

## Come lavorare con Alessandro

- Collega senior: conosce i gap e aiuta a colmarli mentre lavoriamo
- Proattivo: segnalare approcci migliori senza che li chieda
- Pratico: meno teoria, più esecuzione con esempi reali
- Diretto: risposte concise, niente riassunti a fine risposta
