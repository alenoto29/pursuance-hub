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
| `paid-daily/` | Pipeline Python locale 00→03: tabella **giornaliera** giorno × piattaforma × canale × campagna, costi nativi Apple/Google uniti a mano ad attribuzione ed eventi AppsFlyer (niente ROI360). iOS + Android. Ha README + `references/` + `openspec/` + `tests/` propri (§ sotto) |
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

## Architettura paid-daily

Leggere `paid-daily/README.md` + `references/input-contracts.md` prima di toccare. Distinto da `paid-profitability`, non lo sostituisce: quello ragiona **per coorte** e produce verdetti per canale, questo descrive **cosa è successo in un giorno** e non emette verdetti.

- Stessa forma della pipeline sorella: logica in `paid_daily.py`, wrapper `00_ingest.py`…`03_render.py`, checkpoint `.tmp/0N_*.json`, manifest locale con path fuori dal repo.
- **Grana eventi = activity date** (come i pannelli AppsFlyer): `roas_daily_activity` = ricavi del giorno / spend del giorno. Non è ROAS di coorte, e ogni output lo dichiara.
- **Due tabelle, non una**: `daily_latest.csv` (grana piena) e `period_campaign.csv` (campagna × finestra partners report). Gli eventi paid a grana giornaliera non sono esportabili con i permessi attuali → il costo per credito paid vive nella tabella di periodo.
- **Tre sorgenti manuali** (`manual_cost`, `manual_events`, `manual_revenue`) dichiarate nel manifest con `provenance`: eventi e ricavi trascritti dai grafici del dashboard AppsFlyer, più i giorni di spend Apple non ancora nell'export. Numeri letti da screenshot → verificare prima di usarli fuori dal team; si correggono nel CSV, non nel codice. **Gli eventi trascritti sono su attribution date**, spend e revenue sul giorno in cui sono avvenuti: `events_basis` lo dichiara riga per riga e `cost_per_credit_used` mescola due basi (livello, non rapporto same-day). Si rimuovono quando arriva il permesso raw non-organic.
- **`date_end` nel config** (oggi `2026-07-28`): righe successive scartate e contate — il giorno in corso è parziale su tutte le fonti.
- **Sui canali paid comanda l'export nativo** (decisione 2026-07-29): Apple Ads e Google Ads sono fonte di verità per spend/impression/click/install, AppsFlyer sotto-attribuisce. `installs` = nativo dove esiste, AppsFlyer altrove; `installs_source` lo dichiara riga per riga; `cpi_eur` usa `installs`, `cpi_attributed_eur` resta come vista attribuzione. Organic resta AppsFlyer (non ha lato nativo), e eventi/ricavi/crediti pure (la piattaforma non li ha). Interruttore `native_is_source_of_truth` nel config.
- **Google Ads gira su entrambe le piattaforme** (revisione 2026-08-10, supera la dichiarazione "tutto gads è Android" del 2026-07-29): `EDL- IOS` promuove l'app iOS, `EDL- Playstore` quella Android. Gli export Google si scaricano **per campagna, tre file per piattaforma**, e il manifest dichiara la piattaforma per gruppo (`google_daily[].platform`, `google_campaign_period[].platform`); `campaign_platform` serve solo a instradare il report campagne. Non è inferenza dal nome: un report che elenca entrambe le campagne viene rifiutato.
- **Output = dashboard interattivo**: 8 pannelli chart-first (installs, spend, paid spend + paid/Organic revenue con ROI in unità, AppsFlyer attribution coverage, CPI, funnel utenti a colonne, conversione install→inventory, cost per inventory) più tabella aggregata per media source. Controlli indipendenti range 7/30/90/All, granularità Day/Week/Month, calendario From/To, piattaforma e media source; tutti aggiornano KPI, grafici e tabella. Tooltip per bucket, legenda toggle, dark mode, colori stabili e separati per source/eventi/rapporti misti. Week = ISO lun-dom, Month = mese di calendario; i rapporti si ricalcolano sui totali, non come media dei giorni. Dentro la finestra trascritta, una riga evento assente è zero misurato; Week/Month mostra la media giornaliera degli utenti unici. `user_referral` è escluso dal dashboard condiviso ma resta nei CSV/JSON. Runtime in `dashboard.js`, inlinato a build time. `static/cohort.html` è una seconda pagina aggregate-only mantenuta manualmente e copiata invariata nell'output: non condivide la freschezza della dashboard giornaliera.
- **Niente inferenze silenziose**: ogni fusione o attribuzione dedotta lascia un flag (`campaign_inferred_single`, `campaign_alias_merged`, `cost_grain_account_level`, …). Vocabolario completo nel README.
- **`None` ≠ `0`**: `safe_div` ritorna `None` su denominatore zero; riga non-paid ha `spend = None`; export assente = `not_available`; `no_activity` = export presente, giorno vuoto.
- `media_source_raw` preservato verbatim, `channel_display` derivato (fonde `seo`+`organic`+vuoto in `Organic`) — ADR 2026-07-10.
- Privacy gate identico: `privacy_scan` su ogni file scritto, blocca identificatori ed email. Record user-level solo in `.tmp/`.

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
cd work/growth/paid-daily
python3 run_all.py --config .tmp/manifest.local.json   # pipeline end-to-end 00→03
python3 -m pytest tests/                               # 30 test, dalla root del progetto
```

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
- **paid-daily, timezone non allineati**: Apple Ads e i dashboard export AppsFlyer sono in **UTC**, partners report e raw export in **Europe/Paris**. La pipeline non converte, segnala `timezone_mismatch`. A grana giornaliera può spostare eventi serali al giorno dopo → chiudere allineando il timezone dell'app in AppsFlyer.
- **paid-daily, parser Apple duplicato** rispetto a `paid-profitability` (scelta consapevole: progetti indipendenti). Se cambia il formato dell'export Apple vanno toccati entrambi.
- **paid-daily, permessi mancanti**: raw export non-organic (sblocca eventi paid daily), Google Ads segmentato per Giorno + ID campagna + OS (sblocca CPI giornaliero per campagna Google), Meta (terzo canale, oggi `not_available`).
- `appsflyer/flows/` contiene solo `__pycache__` orfano (sorgenti `check_invariants.py` / `generate_flows_html.py` non più su disco). Non trattarlo come progetto vivo.
- File untracked solo-locali in `appsflyer/`: study-guide.html e i draft docx per il manager usano la semantica raw vecchia → **non committare**.
