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

**Task triage (reflex, non un tool da invocare).** Inizio di ogni task non banale: scorri gli assi, dichiara ad Alessandro quali scattano + quali stage farai, lui pone veto. Task piccolo = nessun asse scatta = procedi diretto (niente cerimonia). Serve a non perdere pezzi da idea → merge senza appesantire i task piccoli.

| Asse | Scatta se | Stage che richiede |
|---|---|---|
| Unfamiliarità | area codebase / dominio nuovo | blindspot pass, `graphify query`, reference-by-source |
| Ambiguità | "lo riconosco quando lo vedo" | prototipo varianti, `/opsx:explore`, interview 1-Q/volta |
| Reversibilità | difficile da annullare | ADR (`vault/decisions/`), grill-with-docs, plan |
| Orizzonte | > 5 step / lungo | openspec, subagent freschi, `.tmp/` |
| Blast radius | tocca off-page/spec/ROUTING | contract-checks `run_all.py` |
| Comprensione | "tra 3 settimane non ricordo perché" | **quiz** ↓ |
| Deviazione | pivot mid-task probabile | **impl-notes** ↓ |

Tre stage nuovi (gli altri esistono già altrove nel repo):
- **blindspot pass**: prima di operare in area/dominio nuovo, Claude mappa gli unknown unknowns rilevanti (storia, pattern esistenti, potholes, cosa Alessandro non sa di non sapere) e li spiega — serve a promptare meglio, non a produrre output.
- **impl-notes**: su task lungo, tieni `implementation-notes.md` throwaway; ogni deviazione dal piano → logga sotto "Deviations" (motivo + opzione conservativa scelta), prosegui. ≠ Gotcha (quello è post-hoc su fallimento *ricorrente*; questo è il log della sessione corrente).
- **quiz**: fine change non banale, pre-commit → report breve (HTML/MD throwaway, non committare) di cosa/perché è cambiato + quiz per Alessandro. Scopo = trasferire a lui la comprensione del diff (è SEO, non senior eng; 2 laptop + gap settimane = codice "suo" che non sa spiegare). Non è un gate automatico — è per lui.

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

Alessandro, 24 anni, Growth @ Papernest (Barcellona, mercato italiano; assunto a tempo indeterminato giugno 2026; ex SEO Specialist & Digital Marketing, spostato a growth lug 2026).
Stack: VS Code + Claude Code (Max), HTML/CSS puro, WordPress (ppn-deal, ppn-cta, ppn-callout), Ahrefs, GSC.
Lingua: italiano per comunicazione, inglese per codice e termini tecnici.

## Cosa è questo repo

Hub centralizzato per lavoro e progetti personali. Accessibile da 2 laptop via GitHub (`git pull` automatico via hook `SessionStart`).

```
work/seo/       → progetti Papernest SEO/tool + skills/ condivise (contract-checks, input-sanitizer, arera-comparator, seo-audit, internal-linking) — era work/ root fino al 2026-07-06
work/growth/    → nuovo ruolo growth (da lug 2026): appsflyer/ (docs attribution + recap collega)
personal/       → skills/ riutilizzabili, tools/ (memory-mcp), extra/, dashboard/ (graphify viz HTML), evals/ (model-routing harness), health-hub/ (GRILL_LOG.md), agents/, context/, Sanfilippo/, 29/
study/          → formazione (Python, architettura) — entry point PIANO.md per corso
vault/          → output salvati (prompts/, workflows/, outputs/, decisions/ = ADR)
graphify-out/   → knowledge graph backbone (graph.json, graph.html, wiki/) — vedi § Knowledge graph
pursuance/      → scratch output LLM esterni (kimi, deepseek). Non operativi.
jarvis/         → launcher mattutino (script `jarvis`/`radio`/`coffee` + `startup.json` + `dashboard/`) — vedi § Jarvis launcher
find-job/       → job-hunt personale (LinkedIn positioning + draft). Entry point `positioning-lock.md` (locked via grill-me 2026-07-01): i draft DEVONO rispettarlo — no metriche inventate, no numeri papernest specifici
```

Note root-level: `skills-overview.html` = visualization generata (non operativo); `page-checker/` = audit tool pagine papernest.it (readability + heading + internal-link), autocontenuto dal 2026-06: script in `page-checker/Script pyton/` (`compute_gulpease.py` indice Gulpease target 55-70, `preprocess_link_pool.py` genera `references/link_pool.json` da CSV — eseguire prima di audit link, `score_headings.py`), regole audit in `page-checker/references/` (internal-linking, spam-detection, pattern italiani), output audit in `page-checker/scratch/` (HTML/MD/JSON throwaway, non committare; qui vive `extract_article_audit.py`). Subdir: `split-audit/` = audit a 2 stadi (pillar text-only su Ollama → `claims.json` → fact-check Opus/Sonnet, vedi README locale); `benchmark/` = prompt set benchmark open model (Kimi/GLM/MiniMax, README + REPORT_CONTRACT.md); `input/`, `URL-da-check/`, `Altro/` = input/draft. Copia portabile in `work/seo/team-kit/page-checker/`. Root `scratch/` = script throwaway; `argos_sportelli.csv`, `email_finder_batch.csv` = input/output throwaway; `openrouter.env` + `hunter.env` (root) = API key (gitignored via `*.env`). Non modificare senza richiesta esplicita.

`AGENTS.md` (root) = symlink a CLAUDE.md per tool agent non-Claude (Codex/Copilot/Gemini). Sync automatico, niente azione richiesta.

## Prima cosa a inizio sessione

0. **Memoria** già auto-caricata da `~/.claude/projects/-<cwd-slashified>/memory/MEMORY.md`. Recall fatti, ma verifica contro stato corrente prima di agire (memoria può essere stale).
1. Task su progetto specifico → verificare non sia in [`work/seo/PROJECTS_INACTIVE.md`](work/seo/PROJECTS_INACTIVE.md), poi leggere CLAUDE.md locale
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

Di progetto → `{progetto}/skills/`. Riutilizzabili → `personal/skills/`. Condivise work → `work/seo/skills/`. Per creare/migliorare → `personal/skills/skill-builder/SKILL.md`. Lista canonica = `personal/skills/ROUTING.md` (niente duplicati qui).

Skill condivise attive in `work/seo/skills/`: `contract-checks`, `input-sanitizer`, `seo-audit`, `arera-comparator`, `internal-linking`, `papernest-italian-final-check` (proofreading italiano pre-pubblicazione su HTML/URL papernest, 2 fasi con gate umano: analisi preliminare + `Grill me` → `.italian-final.html|.txt` + report. Solo lingua, MAI dati/prezzi/link/markup).

### Routing skill

Invocazione: `/skill-name` in chat, oppure tool `Skill` con nome esatto da `personal/skills/ROUTING.md`.

**Skill globali (fuori repo)**: alcune skill instradate vivono in `~/.claude/skills/`, non nel repo — `grill-with-docs`, `graphify`, `whale-offpage-seo`, `offer-page-generator`, `prompt-optimizer`. Cercarle nel repo (grep/find) non le trova: invocare per nome col tool `Skill`. NB: `offer-page-generator` ha anche una pipeline locale in `work/seo/spec_offerte_ready/skill_offerta.md` (la skill globale orchestra, il file locale è la spec di progetto). NB2: `prompt-optimizer` canonico = repo `personal/skills/prompt-optimizer/` (ROUTING riga 1). Sul laptop alenoto29 non esiste copia globale (verificato 2026-06-09); se su un altro laptop esiste `~/.claude/skills/prompt-optimizer/`, sostituirla con symlink al repo. NB3: due skill "grill" distinte — `grill-with-docs` (globale, riga 16 ROUTING: intervista + scrive `CONTEXT.md`/ADR inline) vs `grill-me` (repo-local `personal/skills/grill-me/`, riga 16a: pure interview, NON scrive doc; usata da report-writer per lock focus insights). Non confondere.

Route ad alto vincolo (per le altre consultare ROUTING.md — fonte autorevole, niente duplicati qui):
- HTML/CSS papernest → **ppn-design-system** (gate obbligatorio, leggere `work/seo/design-system/CLAUDE.md` prima)
- "genera scheda offerta" → **offer-page-generator** (pipeline obbligatoria)
- Task `study/python/` → **exercise-reviewer** (MAI scrivere codice per Alessandro)
- "openspec" / "proponi una change" / spec-driven → **openspec** (CLI wrapper, flusso propose→apply→archive)
- Task specifico di un progetto → leggere CLAUDE.md del progetto

## Progetti — leggere SEMPRE l'entry point locale prima di operare

**Registro completo (~50 progetti) → [`work/seo/PROJECTS.md`](work/seo/PROJECTS.md)** — consultare per qualunque progetto non listato qui sotto. Inattivi → [`work/seo/PROJECTS_INACTIVE.md`](work/seo/PROJECTS_INACTIVE.md).

Solo i progetti ad alto traffico / gate-critical sono inline qui (path frequenti + dipendenze condivise). Per tutti gli altri → tabella completa.

| Progetto | Path | Entry point / nota |
|---|---|---|
| scheda-offerta | `work/seo/scheda-offerta/` | CLAUDE.md — pipeline schede offerta (vedi skill offer-page-generator) |
| spec_offerte_ready | `work/seo/spec_offerte_ready/` | CLAUDE.md — spec offer-page + `references/link_pool.md` |
| design-system | `work/seo/design-system/` | CLAUDE.md — **gate HTML/CSS obbligatorio** (ppn-design-system) |
| new-off-page | `work/seo/new-off-page/` | gruppo off-page: `outreach-publishers/` (**LIVE** https://papernest-outreach.fly.dev, Flask+SQLite) + `outreach-engine/` + `OFFPAGE-SKILLS/` (WHALE + PR). Dettaglio sub-progetti → PROJECTS.md |
| arera | `work/seo/arera/` | CLAUDE.md — snapshot ARERA `YYYY-MM-DD`, fonte dati condivisa (costanti/compara_podi leggono qui) |
| costanti | `work/seo/costanti/` | CLAUDE.md — parser deterministici `lib/`, riusati da compara_podi/best_offers |
| pun-forecast | `work/seo/pun-forecast/` | pipeline PUN v2 settimanale, refresh daily AUTOMATICO via launchd (/pun-update per run manuali). `run_all.py` + `tests/`. Dettaglio → PROJECTS.md |
| serp-ranking | `work/seo/serp-ranking/` | CLAUDE.md — rank tracker google.it settimanale, `/ranking-report`. `run.py` + Serper.dev |
| fix-revamp-acq | `work/seo/fix-revamp-acq/` | CLAUDE.md + skill obbligatoria `skills/fix-revamp-page-updater/SKILL.md` |
| fornitori-vert | `work/seo/pag-verticali-offerte/fornitori-vert/` | CLAUDE.md + skill `skills/generate-supplier-page/` |
| conversion-harness | `work/seo/conversion-harness/` | CLAUDE.md — harness funnel bolletta → offerta consigliata → lead Ops, motore deterministico su JSON/CSV normalizzati ("i numeri non li decide un LLM"); test `python3 tests/test_harness.py`. Subdir `landing/` = bundle Gutenberg `switch-funnel.html` (vincolo: zero `$` nel file — vedi `landing/README.md`) |

Nota husk demoliti 2026-06-09: top-level `work/seo/outreach-publishers/` e `work/seo/outreach-engine/` rimossi (scrape ora in `work/seo/new-off-page/outreach-publishers/.tmp/dse/`). Path vecchi sopravvivono solo in ADR storici + `skills-overview.html`. Grafo graphify canonical (backbone) in `graphify-out/` root; NB: `work/seo/graphify-out/` esiste ancora ma è solo cache/artefatti derivati (`cache/` + `converted/`, rigenerabili) — non il grafo canonical, non committare come fonte.

**Regola WIP**: qualsiasi `*.html` sciolto nella root `work/seo/` = draft throwaway finché non ha un entry point — verificare contenuto prima di trattarlo come progetto. Lista corrente dei loose draft → PROJECTS.md.

## Setup

Python 3.9+ (macchine correnti 3.14.x, Flask/scraping compatibili). macOS richiede `--break-system-packages` per `pip install` globale (PEP 668) — preferire venv.

```bash
python3 -c "import xlsxwriter, lxml, httpx, bs4, requests; print('OK')"   # solo se script li usa
python3 -c "import graphify" 2>/dev/null && echo "graphify OK" || echo "MISSING: pip install graphifyy"
```

`requirements.txt` per-progetto (autorevoli): `work/seo/sentiment-energia/`, `work/seo/recensioni-sentiment/`, `work/seo/new-off-page/outreach-publishers/backend/`, `work/seo/x or Y/`. Altre deps → CLAUDE.md locale.

### Gotchas comuni

- `ModuleNotFoundError` → controlla `requirements.txt` locale, usa venv (`python3 -m venv .venv && source .venv/bin/activate`)
- `pip install` su macOS → richiede `--break-system-packages` per global, meglio venv
- `import graphify` fallisce → pacchetto si chiama `graphifyy` (doppia y), non `graphify`
- Path con spazio (`work/seo/x or Y/`) → SEMPRE quotare: `cd "work/seo/x or Y/"`
- `.tmp/` mancante in pipeline → rieseguire step precedente, non è committata
- Snapshot ARERA date legacy `DD-M-YYYY` → auto-normalizzato a `YYYY-MM-DD` da pre-flight (ADR 2026-05-19)

## Dipendenze cross-progetto

Routing skill → **`personal/skills/ROUTING.md`** (trigger keyword → skill + path + model tier consigliato: `opus-xhigh / sonnet / haiku`). Consultare prima di "quale skill usare". Evidenza dietro i tier → `personal/evals/model-routing/` (eval harness work-shaped, non benchmark generici: `RUNBOOK.md`, `TASK_FAMILIES.md`, `cases/`, `results/`). Re-run quando cambiano modelli/prompt/workflow.

- **Internal linking papernest.it** → fonte autorevole [`work/seo/internal-linking-database.md`](work/seo/internal-linking-database.md) (auto-generato da SF crawl, vedi ADR 2026-05-26). Consultare PRIMA di scegliere link interni in qualsiasi skill che genera contenuti papernest.it
- `work/seo/off-page/` usa `work/seo/spec_offerte_ready/references/link_pool.md` per link interni
- `work/seo/spec_offerte_ready/` produce Differentiation Report per schede offerta
- `work/seo/team-kit/` = copia portabile Design System + skill condivise
- `work/seo/skills/arera-comparator/` opera su snapshot in `work/seo/arera/`
- `work/seo/costanti/` legge snapshot ARERA da `work/seo/arera/[date]/` (formato canonical `YYYY-MM-DD`, es. `2026-05-18`; legacy `DD-M-YYYY` auto-normalizzato dalla pipeline pre-flight, vedi ADR `2026-05-19_costanti-snapshot-date-yyyymmdd.md`) per CSV WP costanti (fuori repo)
- `work/seo/compara_podi/build_best_offers.py` riusa i parser deterministici `work/seo/costanti/lib` (`load_snapshot`) + snapshot `work/seo/arera/[date]/` come fonte ARERA unica. Stima mensile = metodologia pagine podio (luce `kWh*200 + quota_fissa/12`, gas `Smc*80 + quota_fissa/12`)
- `work/seo/new-off-page/outreach-publishers/` — backend Flask+SQLite LIVE su Fly.io. Stack `flask`+`gunicorn`+`orjson`+`Flask-Compress`+`brotli`. Perf: orjson+compress+etag+batched audit (commit `e1470c5`). `work/seo/new-off-page/outreach-engine/` userà API invece di `data.json` (refactor Fase 5)
- `work/seo/new-off-page/OFFPAGE-SKILLS/PR/` — engine outreach topic-driven, distinto da `outreach-publishers` (DB contatti noti): PR SCOPRE giornalisti nuovi. Legge `data.json` per `dr_lookup.json` (tie-breaker DR). Pilot per topic in subdir `NUCLEARE/`, `CHAMPIONS/`, `CONDIZIONATORI/` (+ `FRA/` = articolo-report PDF self-contained, non discovery — vedi tabella progetti)
- `work/seo/fix-revamp-acq/a2a/` — ex `work/seo/a2a-seo-audit/` (migrato 2026-05-28). Output SERP audit 2026-05-05 (21 keyword, 4 nuove pagine). Snapshot riusabile da off-page/x-or-y

## Testing & Contract Check

Nessun test runner globale: ogni gruppo di test vive accanto al codice che valida.

**Ordine raccomandato** prima di pipeline cross-progetto:
1. `run_all.py` di contract-checks (sotto) — blocca early se input rotti
2. Test del progetto specifico → CLAUDE.md locale
3. Esegui pipeline

**Contract checks** (`work/seo/skills/contract-checks/`) — eseguire prima di pipeline su dati cross-progetto:

```bash
python3 work/seo/skills/contract-checks/run_all.py              # tutti i check
python3 work/seo/skills/contract-checks/check_link_pool.py      # link_pool.md
python3 work/seo/skills/contract-checks/check_outreach_data.py  # data.json
python3 work/seo/skills/contract-checks/check_page_registry.py  # page_registry.md
python3 work/seo/skills/contract-checks/check_routing.py        # ROUTING.md
```

**Gate pre-commit (portante)**: `run_all.py` esce `1` su FAIL (commit bloccato) / `0` su WARN (passa con avviso). Enforcement via hook versionato `.githooks/pre-commit` — attivare 1 volta per laptop: `git config core.hooksPath .githooks` (verifica: `git config core.hooksPath` deve stampare `.githooks`; se punta a `.git/hooks` il gate è disattivo). Bypass d'emergenza: `git commit --no-verify`. Semantica FAIL/WARN → `CONTEXT.md` § "Contract check". Vedi `.githooks/README.md`.

**Regression test** dopo modifiche al codice relativo:

```bash
python3 work/seo/skills/input-sanitizer/tests/run_tests.py      # 8 sample (7 malicious + 1 clean)
```

**Backend outreach-publishers** — dev locale + test:

```bash
cd work/seo/new-off-page/outreach-publishers/backend
pip install -r requirements.txt
python3 app.py                                              # dev server
python3 -m pytest tests/                                    # test suite (se presente)
```

**pun-forecast** — pipeline + test suite:

```bash
cd work/seo/pun-forecast
python3 run_all.py                                          # pipeline end-to-end (genera dashboard.json)
python3 -m pytest tests/                                    # test suite completa
python3 -m http.server                                      # serve dashboard.html
```

Test per-progetto → CLAUDE.md locale. Niente CI: i test girano in locale a discrezione di chi modifica.

**Singolo test** (debug mirato): `python3 -m pytest path/to/test_file.py::test_name -v`. Senza `pytest` installato, gli harness custom (`run_tests.py`, `run_smoke.py`) girano per-file: `python3 work/seo/skills/input-sanitizer/tests/run_tests.py`.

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
- `config.yaml` per path/soglie/default (es. `work/seo/costanti/config.yaml`). Non `.env` per variabili non segrete.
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
