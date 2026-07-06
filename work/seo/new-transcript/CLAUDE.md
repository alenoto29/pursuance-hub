# new-transcript

Pipeline analisi pain point da transcript centralino Papernest. Input: 1936 transcript CSV. Output: dashboard HTML.

## Entry points
- Spec: `../../docs/superpowers/specs/2026-05-27-new-transcript-call-analysis-design.md`
- Plan: `../../docs/superpowers/plans/2026-05-27-new-transcript-call-analysis.md`

## Pipeline (eseguire in ordine)
1. `python3 scripts/00_load_split.py` → manifest + raw transcripts (1936 file)
2. `python3 scripts/01_prep_for_deepseek.py` → genera INSTRUCTIONS_FOR_DEEPSEEK.md + prompt template
3. [DeepSeek V4 Flash via bash loop deterministico, overnight] → riempie `data/01_cleaned/`
4. `python3 scripts/99_check_errors.py` → verifica coverage >=95%
5. `python3 scripts/02_extract_painpoints.py --dry-run`
6. `python3 scripts/02_extract_painpoints.py --sample-only=50` (QA gate)
7. Eseguire via 2 subagent paralleli:
   - Agent A: `python3 scripts/02_extract_painpoints.py --filter=convert`
   - Agent B: `python3 scripts/02_extract_painpoints.py --filter=no_convert`
8. QA gate manuale (10 painpoint random)
8b. [Opzionale drawer brief] `python3 scripts/02b_extract_call_briefs_minimax.py --sample-only 50 --workers 2` → QA, poi `python3 scripts/02b_extract_call_briefs_minimax.py --workers 6` (`minimax-m3:cloud`, output `data/02_call_briefs/`)
9. `python3 scripts/03_cluster_topics.py`
10. QA gate manuale (top 20 cluster label)
11. `python3 scripts/04_aggregate.py`
12. `python3 scripts/05_dashboard.py`
13. Apri `output/dashboard.html`

## Analisi numero-verde papernest (step 02c, opzionale)

Domanda: perche i transcript da pagine papernest.it `/numero-verde/` non convertono.
Target: 881 no_convert (gate coverage >=95%) + 200 convert control group. Esecuzione M3 via `INSTRUCTIONS_FOR_MINIMAX_M3_NV.md`.

1. `python3 scripts/02c_extract_nv_minimax.py --sample-only 50 --workers 2` → QA manuale 5 JSON
2. `python3 scripts/02c_extract_nv_minimax.py --workers 6` (resumable; ri-eseguire se fail > 0)
3. `python3 scripts/06_nv_aggregate.py` → `data/06_nv_pivot.json` (exit 1 se gate 95% FAIL)
4. `python3 scripts/07_nv_dashboard.py` → `output/nv_dashboard.html` (Sankey aspettativa→stage→blocker)
5. Claude legge il pivot e scrive `output/nv_report.md`
6. `python3 scripts/08_nv_reader.py` → `output/nv_reader.html` (lettore reader-first master-detail: una collega legge ogni chiamata NV per capire cosa voleva la persona e perché non ha convertito. Filtri esito/blocco/motivo/fornitore/recuperabilità + ricerca, sommario+citazioni+transcript per chiamata, label in italiano. Deterministico, no LLM, distinto da `07_nv_dashboard.py` che resta charts/Sankey)

## Smoke test
`python3 scripts/run_smoke.py` — end-to-end su 30 sample, <5 min.

## Gotchas
- `client_e > 0.75` = converti (NON binario). 293 convert / 1643 no_convert su 1936.
- URL parser fallisce su edge case → `fornitore="unknown"`, no crash, log only.
- Transcript >20k char → chunked in step 02.
- Call brief 02b usa solo transcript gia puliti in `data/01_cleaned/`; se 65 cleaned mancano, li salta e resta sul target >=95%.
- ANTHROPIC_API_KEY richiesta in env per step 02/03.
- bash loop DeepSeek V4 Flash overnight: laptop attaccato a corrente, no sleep, lasciar girare.
- M3 `think=False` + `format=schema` a volte restituisce output vuoto, deterministico (temperature 0 → retry identici inutili). Fix in 02c: terzo tentativo con `think=True` + `num_predict=2500`.

## Test
`pytest tests/` — unit test puri, no LLM live.
