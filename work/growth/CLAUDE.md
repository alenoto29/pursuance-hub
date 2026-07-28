# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Guida per lavorare in `work/growth/`. Il CLAUDE.md della root resta valido: questo aggiunge solo il contesto locale.

## Cos'è questa cartella

Lavoro del ruolo **growth** (da lug 2026, prima SEO). Focus: acquisizione paid mobile app + misurazione. Niente SEO qui — quello sta in `work/seo/`.

**Mercato: FRANCIA.** Tutto il lavoro app/attribution/paid in questa cartella è per papernest FR, non IT. Contraddice il default "mercato italiano" della root — non correggerlo, è voluto. Naming campagne negli esempi: `fr_elec_search`, `fr_gaz_adv+`, `brand_fr`, `fr_elec_meta`. Verticali: électricité / gaz / facture / devis. **La prosa resta in italiano** (lingua di lavoro), solo esempi e mercato sono FR.

## Struttura

| Path | Cos'è |
|---|---|
| `appsflyer/` | Docs attribution AppsFlyer: `appsflyer-attribution-recap-colleague.md` (recap canale-per-canale, come si aggancia af_id → ppn_id), `meeting-prodotto-checklist.md` (i 3 punti che dipendono da Prodotto/Dev: SDK, consent EEA/DMA, SKAdNetwork, setCustomerUserId) |
| `appsflyer/Appsflyer_docs/` | Generatori DOCX/SVG in Node (`build_*.js` + `node_modules` committati, dep `docx`). Ogni doc per il manager ha il suo script versionato (`build_report3b.js`, `build_combined3.js`, …): per rigenerare un .docx si edita lo script, non il .docx. `node build_recap.js` dalla cartella |
| `appsflyer/export/` | Export CSV AppsFlyer grezzi — **gitignored** (`.gitignore:40`), user-level, restano locali |
| `paid-profitability/` | Pipeline Python locale 00→03 su profittabilità paid iOS FR (§ sotto). Ha README + `references/` + `openspec/` propri |
| `ppc_weekly/` | Report settimanale PPC ("Executive Summary Growth — App EDL"): slide HTML standalone 960×540 (`@page`, CSS inline, niente asset esterni) + PPTX + PNG per settimana (W29, W30…). Nessuno script di build versionato: la slide nuova si fa copiando l'HTML della settimana prima |
| `outputs/` | Deliverable condivisi (`growth-tracking-touchpoint.pptx`) — **gitignored** dalla regola globale `outputs/` (`.gitignore:85`) |

## Architettura paid-profitability

Leggere `paid-profitability/README.md` + `references/input-contracts.md` + `references/output-schema.md` prima di toccare. In sintesi:

- **Tutta la logica sta in `paid_profitability.py`** (~200 righe, stdlib-only salvo openpyxl). `00_ingest.py` … `03_render.py` sono wrapper da 4 righe che chiamano `stage_ingest/normalize/analyze/render`. Modificare la logica lì, non nei wrapper.
- **Checkpoint**: ogni stage scrive `.tmp/0N_*.json` e legge quello precedente. `.tmp/` non è committata → se manca, rieseguire da `00`.
- **Config**: `--config` punta a un manifest locale (`.tmp/manifest.local.json`, copia di `config.example.json`) con path assoluti agli export **fuori dal repo**. Mai committare path assoluti o il manifest.
- **Semantica dei "vuoti"** (portante, i test la difendono): `safe_div` ritorna `None` su denominatore 0 — mai 0. `not_available` = export non fornito ≠ performance zero. `measurement_blocked` = manca un contratto di misura (oggi `credit_used`). Ladder di `verdict()`: `not_available` → `measurement_blocked` → `hold` → `test` → `scale`.
- **Ruolo mai inferito**: `agency|landlord|b2c` arrivano solo da Product/BI, tutto il resto è `unknown`. Vietato dedurre il ruolo da campagna/keyword/creative/comportamento.
- **Canali** normalizzati da `channel()` su Media Source → `Apple Ads | Google App Campaigns | Meta`; il resto viene scartato. Cohort filtrata a **iOS + Country Code FR** e a `reliable_tracking_start`.
- **Privacy gate**: `privacy_scan()` gira su ogni file in `outputs/` a fine render e solleva `InputError` se trova stringhe tipo `AppsFlyer ID`, `IDFA`, `advertising id`, `ip address`. Non aggirarlo — è il motivo per cui gli output sono aggregate-only.
- **Catalogo acquisti**: EUR 4.99 = 1 credito, 19.99 = 5. Prezzo fuori catalogo → ricavo preservato, crediti `None` + `catalogue_mismatch` (mai indovinare).

## Stato corrente (2026-07-27)

Setup tracking AppsFlyer quasi chiuso:

- ✅ Integrazioni collegate lato dashboard AppsFlyer: **Google Ads, Apple Ads**. SDK e mapping utente lato app coperti dalla checklist prodotto.
- ⏳ **Meta**: unica integrazione ancora da collegare.
- ⏳ **Google Ads**: campagne in attesa di approvazione. Finché non approvano, niente traffico → niente dati.
- ⏳ **Secondo check end-to-end**: appena il traffico arriva, verificare che install/eventi/attribuzione risalgano davvero in AppsFlyer (Live Event Viewer, non solo config). È il gate: il primo check è "configurato", questo è "funziona".

Prossimi passi, **solo dopo** che il collegamento è completo e verificato:
1. Creare campagne in Google Ads.
2. Creare creative in Meta.

Non anticipare 1 e 2 finché il secondo check non è passato: campagne su tracking rotto = spend senza attribuzione.

## Regole di lavoro qui

- **Non ri-derivare le conclusioni EEA** (Google ODM inattivo, ICM non copre iOS EEA): valgono per la Francia come per l'Italia. Sono già chiuse.
- **Consent EEA/DMA è il punto critico**: senza consent signals inoltrati all'SDK, le integrazioni collegate girano a vuoto. Se un dubbio tocca l'attribuzione, controlla prima quello.
- **Modello dati** → ADR `vault/decisions/2026-07-10_appsflyer-warehouse-4-object-model.md` (4 oggetti; osservato mai sulla stessa riga dello stimato). Revisione 2026-07-13: `media_source_raw` si preserva as-is anche vuoto/NULL, `media_source_normalized = COALESCE(NULLIF(raw,''),'organic')` è derivata, le invarianti testano il normalized. **Mai falsificare il raw.**
- L'ADR è ancora **Proposta**: il quiz gate vale per schema/ticket BigQuery, non blocca gli smoke test SDK.
- **Doc per il manager** (Celeste Principi, Google Docs): dire **"database"**, MAI "warehouse" (bocciato in 2 round). Il doc all-channels segue lo schema 9 step "from our slide" — non rinumerare gli step.
- Workflow round di commenti: export .docx da Google Docs → estrarre commenti da `word/comments.xml` → rispondere **inline nel testo** (non con commenti di risposta) → nuova versione `-vN.docx` pulita in Downloads.

## Comandi

```bash
cd work/growth/paid-profitability
python3 run_all.py --config .tmp/manifest.local.json   # pipeline end-to-end 00→03
python3 00_ingest.py --config .tmp/manifest.local.json # singolo stage (legge il .tmp/ precedente)
python3 -m pytest tests/                               # 8 test, dalla root del progetto
python3 -m pytest tests/test_pipeline.py::PipelineUnitTests::test_zero_denominator_is_not_zero -v
```

Gli export sorgente stanno **fuori dal repo**; `.tmp/` sono checkpoint locali non committati.

## Gotchas

- `python3 tests/test_pipeline.py` **fallisce** (`ModuleNotFoundError: paid_profitability`): i test importano il modulo dalla root del progetto. Usare `python3 -m pytest tests/` da `paid-profitability/`.
- Workbook Apple → richiede `openpyxl` (unica dep non-stdlib) e il foglio esatto `Export report - Manual`; senza, `InputError`.
- `credit_used` e i dati Product/BI (role, outcomes) non arrivano ancora → la profittabilità full-funnel resta `measurement_blocked`. È atteso, non un bug da fixare.
- Apple `Installs (Total)` è una metrica di delivery nativa; il denominatore delle coorti sono i **paid install AppsFlyer**. I due numeri differiscono legittimamente — non riconciliarli a forza.
- **Niente in `work/growth/` è versionato a parte docs e codice**: `paid-profitability/outputs/`, `work/growth/outputs/` e `appsflyer/export/` sono tutti gitignored. Non contarci per la sync tra i 2 laptop — sono rigenerabili in locale.
- `appsflyer/flows/` contiene solo `__pycache__` orfano (sorgenti `check_invariants.py` / `generate_flows_html.py` non più su disco). Non trattarlo come progetto vivo.
- File untracked solo-locali in `appsflyer/`: study-guide.html e i draft docx per il manager usano la semantica raw vecchia → **non committare**.
