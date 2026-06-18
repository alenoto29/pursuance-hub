# Tasks: optimize-report-outreach-discovery

> Lockato grill-me 2026-06-16. Vincolo: gratis assoluto, Claude Code locale, no backend, provato prima dell'handover team. Segue il piano a 5 step di Alessandro.

## 1. Build harvester + discovery URLs-only + guard (step 1)

- [x] 1.1 `requirements.txt` skill: `crawl4ai` + `playwright`; documentare `playwright install` in SKILL.md (setup one-time per laptop, per handover team)
- [x] 1.2 `tools/00c_harvest.py`: input `.tmp/urls.json` → crawl4ai (modo HTTP per statiche, browser fallback) → estrazione byline/data/titolo/url (schema CSS dove disponibile, BM25 trim) → `.tmp/raw_candidates.json` compatto; cache disco; URL non parsabile → drop + log, MAI inventare
- [x] 1.3 Prompt discovery riscritto URLs-only: WebSearch per shortlist dashboard (articoli recenti per contatto) + discovery aperta (topic_core + seed_publishers) → `.tmp/urls.json` (solo url + meta minimo, nessun body)
- [x] 1.4 Orchestrazione: spawn subagent discovery con tool allowlist **`[WebSearch, Write]`** (no WebFetch) — guard strutturale D5
- [x] 1.5 Judge subagent (step `complete`): legge `raw_candidates.json` → on_topic/in_headline/authority/dedup/email-hints → `.tmp/candidates.json` (schema invariato discovery_brief). Default Sonnet
- [x] 1.6 Smoke 1 report end-to-end (es. finale-champions-league): provare guard + harvester + cache + schema candidates.json valido per `01`
      → PASS 2026-06-16: discovery 70 tool calls tutti WebSearch/Write (0 WebFetch, guard D5 tenuta);
      00c_harvest 89 fetched / 19 dropped legittimi (2 Cloudflare, 17 no-byline) / 29 candidates,
      HTML mai in contesto; complete 29 candidates; 01→06 exit 0, QA PASS 25 righe.
      Fix smoke: plan subagent metteva un dominio blacklist in seed_publishers → plan.md ora lo vieta.

## 2. Eval 12 run (step 2)

- [x] 2.1 Adattare `eval/orchestrate.py`: nuovo path (WebSearch URLs-only → 00c_harvest → judge) al posto del vecchio fetch in-context; cost capture per stage invariato
      → orchestrate.py non esisteva (run manuali). Adattato l'harness reale: run_spec.json scenari
      S/H (judge unica variabile, D10) + golden_scenario; make_prompts.py rende `discovery` (1.x);
      record_cost.py stage plan/discovery/harvest($0)/complete + overlap@25 + cost_ceiling_ok;
      PLAN.md riscritto col nuovo flow. Validato offline (build_dashboard + overlap A-vs-A=1.0).
- [x] 2.2 Run 6 report × {judge=Sonnet, judge=Haiku} = 12 run; `03 --mock` + `04 --mock` (isolare la discovery, niente quota Hunter/Ahrefs)
      → DONE 2026-06-18: S+H 12/12 run completati. Eval mock pipeline: 01→mock_dr_gate→02→mock_resolve→05→06.
        S (judge=sonnet): 3/6 QA PASS (ventilatore-vs-ac 21r, guerra-prezzi 25r, finale-champions 25r); 3 FAIL thin_pool (consumo 16r, condizionatori-spagna 18r, bnb-mare 18r). Overlap@25 range 0.0–0.44.
        H (judge=haiku): 2/6 QA PASS (finale-champions 25r, guerra-prezzi 25r); 4 FAIL. Haiku produce discovery candidates con first_name/last_name/on_topic VUOTI → mock_resolve dropa. Overlap@25 range 0.2–0.44.
        Findings: (1) overlap@25 ben sotto 0.8 target su tutti i run — discovery nuova trova giornalisti diversi dal golden A (vecchio flow in-context); (2) haiku non adatto come judge discovery; (3) thin_pool su report TOP con pochi articoli scraped. Dashboard: eval/dashboard.html (25 run).
        Note tecnica: tools 03/04 non hanno --mock flag; eval usa eval/mock_dr_gate.py + eval/mock_resolve.py come stand-in.
- [x] 2.3 Golden = output scenario A esistente; calcolare overlap@25 per ogni run (riusare `tests/eval/run_eval.py`)
      → overlap@25 per-persona (nome+dominio) automatizzato in record_cost.py:overlap_at_25, golden = runs/A/<slug>. Verificato A-vs-A = 1.0 (18/18, 25/25).
- [x] 2.4 `eval/dashboard.html`: aggiungere colonne overlap@25, costo/stage, judge model; scatter cost×quality
      → build_dashboard.py: colonna overlap@25 (verde ≥0,8), judge model, total$ flag su ceiling, avg overlap per scenario; tollerante stage vecchio `fetch`/nuovo `discovery`.

## 3. Finetuning = review qualitativa umana (step 3)

- [ ] 3.1 Alessandro legge TUTTI i 12 output + why_picked → critiche concrete per pick
- [ ] 3.2 Tradurre ogni critica in un cambio: blacklist add / seed RSS add / tweak query WebSearch / tighten prompt judge / fix why_picked / schema CSS publisher / crawl4ai BM25 threshold
- [ ] 3.3 Aggiornare Gotchas SKILL.md per ogni fallimento ricorrente (pattern repo `fallimento → Gotcha → fix → commit`)

## 4. Re-eval (step 4)

- [ ] 4.1 Re-run i report affetti dai cambi
- [ ] 4.2 Verificare quality bar per ogni report: QA PASS + overlap@25 ≥ 0,8 + rating ≥ A−0,5 + costo ≤ $0,50/report
- [ ] 4.3 Lock judge model (Haiku se tiene la bar, altrimenti Sonnet); committare `weights`/prompt/config finali
- [ ] 4.4 Gate umano: Alessandro conferma "soddisfatto" su tutti i 12 (metriche + giudizio)

## 5. Deploy (step 5)

- [ ] 5.1 Riscrivere FASE 3 in SKILL.md Workflow: discovery URLs-only → 00c_harvest → judge; aggiornare ordine tool e diagramma
- [ ] 5.2 Gotcha nuova SKILL.md: "WebFetch vietato in discovery — l'harvester (00c) è l'unico path di fetch; il subagent discovery ha allowlist [WebSearch, Write]"
- [ ] 5.3 Documentare setup deps (crawl4ai + playwright install) per il team off-page
- [ ] 5.4 Aggiornare `tests/run_tests.py` se cambia il contratto urls.json/raw_candidates.json (i test 01→08 restano)
- [ ] 5.5 Rimuovere/archiviare il vecchio path fetch in-context (resta in git history per rollback)
- [ ] 5.6 `openspec archive optimize-report-outreach-discovery` dopo deploy + handover confermato

## Out of scope (phase 2)
- [ ] (phase 2) Article-evidence corpus cache (#5) — solo se il volume lo giustifica
