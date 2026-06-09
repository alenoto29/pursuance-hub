# PUN Deep v2 — Kickoff prompt

- **Data**: 2026-06-09
- **Tipo**: prompt di kickoff (da incollare in una chat nuova di Claude Code, root repo)
- **Contesto**: decisione del 2026-06-09 — evolvere `work/pun-forecast/` (v1 daily, 16/16 test verdi) in un modello PUN "deep": orario, feature esogene, baseline rigorose, quantili. Budget: zero (solo dati pubblici free + compute locale).
- **Perché funziona**: contiene stato reale verificato della v1, i 4 salti già decisi, le fonti dati gratuite, i criteri di successo numerici e i vincoli di metodo (walk-forward, no leakage). La chat nuova non deve ri-scoprire niente.

---

## Prompt (copia da qui in giù)

Obiettivo: evolvere `work/pun-forecast/` da v1 a **v2 "deep"** — modello di previsione PUN fatto bene, budget zero (nessuna API a pagamento, training locale). Decisione presa il 2026-06-09, non ri-discuterla.

### Stato attuale (verificato 2026-06-09, non ri-auditare)
- v1 funzionante: PUN **daily average**, orizzonte 30gg, pipeline `00_fetch_pun.py → 01_build_features.py → 02_train_forecast.py → 03_export.py` orchestrata da `run_all.py`, output `dashboard.json` + `dashboard.html`.
- Modelli v1: Model A (Prophet/SARIMAX) + Model B (GradientBoostingRegressor sklearn, n_estimators=200, max_depth=5). Feature solo calendario + lag_30 + lag_365 + roll_30. Nessuna feature esogena.
- Dati: GME Esiti MGP, zip annuali XML in `data/raw/zips` (gitignored), parser `lib/gme_parse.py`, serie in `data/raw/pun_daily.csv`.
- Test: 16/16 PASS dentro `.venv` del progetto (`.venv/bin/python -m pytest tests/ -q`). `prophet` è in requirements.txt da oggi. Se `.venv` manca su questa macchina: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`.
- Design v1 + decisioni locked: `docs/superpowers/specs/2026-06-05-pun-forecast-design.md` e `plans/2026-06-05-pun-forecast.md` — leggerli PRIMA di toccare codice.
- Backtest v1: holdout 90gg, 3 finestre (config.yaml).

### I 4 salti della v2 (decisi, in quest'ordine logico)
1. **Granularità oraria.** Target nuovo: 24 prezzi orari day-ahead (+ aggregato daily per i report). Il parser GME ha già i dati orari — oggi vengono mediati a daily in ingest: conservare entrambe le serie.
2. **Feature esogene (qui si gioca l'80% del miglioramento):**
   - **Gas PSV/MGP-GAS** (GME, pubblico): prezzo gas spot, lag 1-7gg — driver #1 del PUN.
   - **ENTSO-E Transparency API** (free, registrazione gratuita per token): load IT actual+forecast, generazione per fonte (solare/eolico/idro), prezzi zonali, flussi frontiera.
   - **Open-Meteo** (free, senza chiave): storico + forecast 16gg di temperatura (→ domanda), vento e radiazione (→ rinnovabili).
   - **Terna Transparency** (free): ridondanza/verifica load.
   - **Calendario italiano vero**: festivi, ponti, Ferragosto, ora legale (lib `holidays` o lista statica).
3. **Baseline spietate + walk-forward.** Tre baseline sempre nel report metriche: persistence (valore di ieri stessa ora), seasonal-naive (stessa ora 7gg fa), rolling mean 7gg. Backtest SOLO walk-forward espandente o sliding (MAI random split: leakage temporale). Metriche: MAE, RMSE, MAPE per orizzonte (h+1 day-ahead vs trend 30gg, separati).
4. **Quantili, non punti.** LightGBM quantile (p10/p50/p90) o GradientBoosting con loss='quantile' se si resta su sklearn. La dashboard mostra banda, non linea secca.

### Vincoli (non negoziabili)
- **Budget zero**: nessuna API a pagamento, nessuna GPU cloud. Tutto gira su Mac locale dentro `.venv` del progetto.
- **Convenzioni repo**: pipeline a prefissi numerici, `.tmp/` per checkpoint, `config.yaml` per soglie/path, test accanto al codice, commit `add|update|fix: ...`, push a fine sessione.
- **Spec-driven**: questa è una feature grossa → passare da **OpenSpec** (`/opsx:propose` o skill `openspec`, flusso propose → apply → archive) PRIMA di scrivere codice. La proposal deve coprire i 4 salti + nuove fonti dati.
- **Niente numeri inventati**: ogni claim di accuracy viene dal backtest, mai stimato a mano.
- **v1 resta funzionante** durante la migrazione: non rompere `run_all.py` daily finché la v2 oraria non passa i suoi test (i 16 test esistenti devono restare verdi o essere migrati esplicitamente).
- Fetch nuovi dati: incrementale + cache in `data/raw/` (gitignored), warn-skip su giorni mancanti (pattern v1), retry/backoff su API esterne.

### Criteri di successo v2 (numerici)
- Day-ahead orario: LightGBM/GBM con esogene batte seasonal-naive di **≥15-20% MAE** sul walk-forward. Sotto quella soglia il modello non si pubblica — lo dice il numero.
- Coverage banda p10-p90 sul backtest: 75-85% (se è 95%+ la banda è inutile, se è 50% è bugiarda).
- Aspettativa onesta dichiarata in dashboard: MAPE ~5-12% in regime calmo, peggio negli shock; orizzonte 30gg = solo trend + banda larga.
- Pipeline end-to-end riproducibile da zero su macchina pulita: `venv + pip install + run_all.py` senza interventi manuali.

### Primi passi suggeriti per questa chat
1. Leggere `work/pun-forecast/docs/superpowers/specs/2026-06-05-pun-forecast-design.md` + `config.yaml` + `lib/` (ingest, features, model_b, backtest).
2. OpenSpec proposal per la v2 (i 4 salti, schema dati nuovo, piano migrazione daily→hourly).
3. Spike tecnico sui dati PRIMA del modello: verificare che dagli zip GME esca la serie oraria pulita (festivi, cambio ora legale = giorni da 23/25 ore — gestirli esplicitamente) e che ENTSO-E/Open-Meteo/PSV si scarichino davvero free. Il fetch è il rischio #1, non il modello.
4. Solo dopo: feature engineering → baseline → modello → quantili, con backtest a ogni step.

Nota limiti: se ci si avvicina al limite della sessione, fermarsi e produrre un prompt di continuazione esaustivo (regola §0 del CLAUDE.md root).
