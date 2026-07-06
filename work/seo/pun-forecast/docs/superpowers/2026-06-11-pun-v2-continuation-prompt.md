# Prompt continuazione PUN v2 — 2026-06-11 (da incollare in chat nuova)

Progetto: `work/seo/pun-forecast/` — v2 in implementazione su branch `feature/pun-v2` (OpenSpec `add-pun-forecast-v2`, 33/41 task fatti il 2026-06-10). Design LOCKATO — NON ri-discutere: ADR `vault/decisions/2026-06-10_pun-v2-weekly-product-honest-backtest.md` + CONTEXT.md § "Lingua — PUN forecast" + `openspec/changes/add-pun-forecast-v2/design.md` (D1-D9 con motivazioni).

LEGGI PRIMA: report sessione `work/seo/pun-forecast/docs/superpowers/2026-06-10-pun-v2-build-report.html` + `openspec/changes/add-pun-forecast-v2/tasks.md` (checkbox = stato vero) + `git log --oneline -8` sul branch.

STATO: 58 test verdi (16 v1 + 42 v2). Layer completi: fetch GME (lib/gme_fetch, lib/canonical), exog (lib/fetch_gas, lib/fetch_meteo, 01_fetch_exog), matrice direct-horizon (lib/matrix, 02_build_features), quantile+CQR (lib/model_q), walk-forward+gate (lib/backtest_v2), archivio (lib/archive), 03_train_forecast, 04_export, dashboard.html nuova. Dati reali: PUN 38.927 ore 2022→2026-06-10 (gaps=0 dups=0), gas completo, meteo forecast 16g ok.

PROBLEMA APERTO #1 — meteo training: Open-Meteo Previous Runs ha risposto 429 su tutte le call annuali (21 variabili × anno pesano >>1 nel rate limit free). Patch già fatta (throttle 3s + retry 65s in lib/fetch_meteo.py), rilanciata in background a fine sessione — verificare se `data/raw/meteo/prev_*.json` esistono (3 città × 5 anni = 15 file attesi). Se mancano: rilanciare `python3 01_fetch_exog.py` (cache incrementale, riparte da dove era); se 429 persiste, spezzare le call per semestre in fetch_previous_runs_year (start/end param) o aspettare reset orario. POI rigenerare matrice: `python3 02_build_features.py`.

PROBLEMA APERTO #2 — walk-forward reale: `03_train_forecast.py && 04_export.py` lanciati in background a fine sessione (52 origini × retrain, ~10 min). Verificare `.tmp/backtest_v2.json` (gate verdict + coverage) e `data/forecasts/2026-06-10.json`. Se non esistono → rilanciare. NB: il run di stasera era SENZA meteo training (NaN) — dopo il fix #1 va rilanciato comunque per il backtest vero.

TASK RIMANENTI in ordine (tasks.md gruppi 8-10):
1. (10.1 coda) Meteo backfill + matrice rigenerata — vedi #1
2. (10.2) Backtest completo: run expanding (default) + run `v2.train_window: rolling_3y` in config.yaml; confrontare MAE per orizzonte; gate deve PASSare su tutti gli orizzonti (soglie in config `v2.gate_thresholds`); coverage calibrata in 75-85%. Se gate FAIL → riportarlo onestamente in dashboard, NON abbassare le soglie (decisione umana di Alessandro)
3. (10.3) Prima previsione reale: 03 la emette già; committare `data/forecasts/<origine>.json` (è il prodotto, eccezione gitignore già attiva e testata)
4. (9.1-9.2) `tests/MIGRATION.md`: tabella 16 test v1 → port/adapt/retire con ragione (i 16 girano ancora; la classificazione formale manca)
5. (8.1) Renumber finale in UN commit: eliminare script v1 (`01_build_features.py`, `02_train_forecast.py`, `03_export.py` + `lib/features.py`, `lib/run_forecast.py`, `lib/export.py`, `lib/ingest.py` se non più referenziati — VERIFICARE imports prima), riscrivere `run_all.py` → 00/01/02/03/04 v2, suite verde
6. (9.3 + 10.4) Merge-prep: delete `model_b.py` + `test_model_b.py` + `test_model_a` scope trend-only; merge `feature/pun-v2` → main; rollback = revert singolo del merge
7. (8.3) Post-merge: riga pun-forecast in CLAUDE.md root (pipeline v2 5 step + prodotto settimanale) + paths in `docs/superpowers/`

GOTCHA SESSIONE (non perderle):
- lightgbm su macOS: serve `brew install libomp` (fatto su questo laptop; annotato in requirements.txt). Fallback sklearn testato ma DEGRADED.
- `Ora` GME posizionale, MAI wall-clock; test DST già scritti (test_canonical.py).
- Zip 2026 contengono MGPPrezzi15.xml → filtrati per nome (test esiste).
- Gas: decimali PUNTO; lag minimo 2g con warn su staler (gas_value_for_origin).
- Lag PUN partono da origine−1 (spec); il daily dell'origine è noto dall'asta D−1 → eventuale `lag_0d` è tuning futuro, NON richiesto.
- Calibrazione/coverage su triplette DAILY (prodotto); orario solo diagnostica.
- Archivio: 7 triplette, niente actuals, idempotente pre-commit, immutabile post-commit.
- baselines: persistence = valore giorno-origine (noto, onesto).
- v2 config in `config.yaml` sezione `v2:`; ENTSO-E solo commento placeholder, NESSUN codice fetch in v2 (test `test_no_entsoe_anywhere` lo verifica). AGGIORNAMENTO 2026-06-10 sera: token ENTSO-E RICEVUTO (salvato in `work/seo/pun-forecast/entsoe.env`, gitignored). Integrazione = spike separato POST-merge v2 (design.md § future): validare fetch load/generation-forecast IT prima di estendere `01_fetch_exog`. NON toccare in questa sessione.

VINCOLI: budget zero, `.venv` del progetto, v1 resta verde su main fino al merge, commit prefisso add|update|fix|docs, push a fine sessione. Esecuzione su Opus/Sonnet. Regola §0 CLAUDE.md: vicino al limite 5h → stop + prompt continuazione esaustivo.
