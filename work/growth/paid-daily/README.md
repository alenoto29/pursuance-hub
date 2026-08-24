# paid-daily

Tabella giornaliera paid per l'app EDL Francia: costi nativi Apple Ads / Google Ads uniti a mano con attribuzione ed eventi AppsFlyer. Esiste perché AppsFlyer non ingerisce i costi (niente ROI360), quindi spend e attribuzione vivono in due tool diversi.

Non sostituisce `../paid-profitability/`: quello ragiona per **coorte** e produce un verdetto per canale (`scale/test/hold`). Questo descrive **cosa è successo in un giorno** e non emette verdetti.

## Comandi

```bash
cd work/growth/paid-daily
python3 run_all.py --config .tmp/manifest.local.json    # pipeline 00 -> 03
python3 00_ingest.py --config .tmp/manifest.local.json  # singolo stage (legge il .tmp/ precedente)
python3 -m pytest tests/                                # 30 test, dalla root del progetto
```

`.tmp/manifest.local.json` è una copia di `config.example.json` con path assoluti agli export **fuori dal repo**. Non committare né il manifest né gli export. `outputs/` è gitignored.

## Output

| File | Cos'è |
|---|---|
| `outputs/daily_latest.csv` | grana piena: giorno × piattaforma × canale × campagna |
| `outputs/daily_<run-date>.csv` | snapshot datato: serve a vedere se un giorno passato è cambiato tra due run |
| `outputs/period_campaign.csv` | grana campagna sulla finestra del partners report — **l'unico posto dove i costi per credito paid esistono oggi** |
| `outputs/daily_latest.json` | stesse righe + lineage, counter, coverage, limiti |
| `outputs/dashboard.html` | pagina standalone e **interattiva**, zero asset esterni: 8 pannelli chart-first + KPI + tabella per media source |
| `outputs/cohort.html` | copia invariata dello snapshot statico BigQuery `static/cohort.html`, collegata dalla dashboard ma non aggiornata dai dati giornalieri |

Il dashboard è chart-first. Range 7/30/90/All, granularità Day/Week/Month, calendario From/To inclusivo, piattaforma All/iOS/Android e filtro media source riscalano **tutto** insieme: KPI, grafici e tabella. Un click isola la source; un secondo click sulla stessa ripristina tutte; Shift-click combina più source. Le settimane sono ISO lunedì-domenica, i mesi sono di calendario e i periodi incompleti restano visibili come `partial`. Tooltip, legenda toggle e dark mode restano invariati. I colori sono semantici e stabili: una palette per media source, una separata per gli stage del funnel e viola Papernest per i rapporti misti. La tabella visibile aggrega per media source; i CSV restano il livello di dettaglio. Sorgente del runtime: `dashboard.js`, inlinato nell'HTML a build time.

Metriche e visualizzazioni dashboard-only:

- `Paid CPI` sostituisce l'ambiguo `Blended CPI`: è il costo totale delle media source paid attive diviso i loro install nativi. Sotto 3 install resta nascosto.
- `Users by funnel stage` usa colonne raggruppate per install AppsFlyer, registrazioni, inventory users (`credit_used_users`) e credit purchasers. Dentro la finestra coperta dalla trascrizione manuale, una riga evento assente è uno **zero misurato**; Week/Month mostrano la media giornaliera includendo questi zeri, perché gli utenti unici giornalieri non sono sommabili con sicurezza tra date.
- `Install → inventory conversion` è una linea separata: `inventory unique users / AppsFlyer installs`. Usa utenti unici, quindi due inventory dello stesso utente nello stesso giorno contano uno.
- `Cost per inventory` è il costo delle media source paid attive diviso gli inventory users osservati di **tutte** le source attive, incluse le inventory Organic gratuite, sulla stessa activity-date window. Se il range selezionato esce dalla copertura inventory, il totale aggregato è `—`: lo spend non viene mischiato con un denominatore non misurato. Le colonne tecniche restano `credit_used_*` e `cost_per_credit_used_eur`.
- `Spend, revenue & ROI` mostra come barre EUR paid spend, paid revenue e Organic revenue. L'unica linea è `ROI = (paid revenue + Organic revenue - paid spend) / paid spend`: può scendere sotto zero e resta vuota fuori dalla copertura revenue. Il dashboard lo mostra in unità (`3.4`, non `340%`). È activity-date ROI, non cohort ROI.
- `AppsFlyer attribution coverage` è paid-only e combina barre per install nativi e install attribuiti AppsFlyer con un'unica linea percentuale: `installs_af / installs_native * 100`. Week/Month ricalcolano il rapporto sui totali, non mediano le percentuali; valori oltre 100% non vengono nascosti.
- `Performance by media source` è la tabella visibile, sincronizzata con i filtri: una riga per source attiva più il totale. `user_referral` è escluso solo dal dashboard condiviso finché la sua semantica non viene chiarita; resta negli output analitici.

## Semantica che i test difendono

- `safe_div` ritorna `None` su denominatore zero o mancante — **mai 0**.
- `num()` mappa `N/A`, `--`, vuoto → `None`; `num0()` esiste solo per le griglie native dove un vuoto è uno zero misurato.
- Una riga non-paid ha `spend_eur = None` (non c'è costo ≠ costo zero) e tutte le metriche di costo a `None`.
- `media_source_raw` è preservato verbatim; `channel_display` è derivato e fonde `seo` + `organic` + vuoto in `Organic` (ADR 2026-07-10: mai falsificare il raw).
- Le media source AppsFlyer `internal` e `1` sono escluse come righe prima dell'analisi; il valore raw non viene riscritto. `user_referral` resta invece esclusa solo dalla dashboard condivisa.
- Ogni inferenza lascia un flag: niente accade in silenzio.

## Grana degli eventi: perché ci sono due tabelle

La tabella daily usa la **data dell'evento** (activity date), come i pannelli AppsFlyer. Quindi `roas_daily_activity` = ricavi accaduti quel giorno / spend di quel giorno: i compratori erano stati acquisiti in giorni diversi. **Non è un ROAS di coorte** e non va letto come ritorno di quella spesa.

Gli eventi paid a grana giornaliera oggi **non sono esportabili** (vedi Permessi). La tabella `period_campaign.csv` copre quel buco: campagna × finestra del partners report, con `credit_used`, registrazioni, acquisti, ricavi e `cost_per_credit_used_eur`.

## Fonti manuali (trascrizione)

Tre sorgenti sono inserite a mano, dichiarate nel manifest con la loro `provenance` e taggate riga per riga negli output:

| Sorgente | Cosa contiene | Flag sulle righe |
|---|---|---|
| `manual_cost` | costo Meta iOS dal CSV giornaliero Ads Manager + dato Android riportato | `cost_from_manual_source` + flag di provenienza |
| `manual_events` | utenti unici per giorno/sorgente/evento, **trascritti dai grafici del dashboard AppsFlyer** | `events_transcribed_attribution_date` |
| `manual_revenue` | ricavi dei giorni successivi alla finestra dell'export raw | `revenue_transcribed` |

**Attenzione a due cose:**

1. **Sono numeri letti da uno screenshot**, non da un export. Vanno verificati contro l'UI prima di usarli in un documento che esce dal team. Il file sta in `<export-dir>/manual_events.csv`: si corregge lì e si rilancia la pipeline, non si tocca il codice.
2. **Basi temporali diverse.** I grafici degli eventi sono su **attribution date** (il giorno in cui l'utente è stato acquisito), mentre spend e revenue sono sul giorno in cui sono avvenuti. Quindi `cost_per_credit_used` mette al numeratore e al denominatore due basi diverse: si legge come livello, non come rapporto dello stesso giorno. Ogni riga porta `events_basis` per non lasciare il dubbio.

Quando arriverà il permesso di export raw non-organic, queste tre sorgenti si tolgono dal manifest e tutto torna su base activity date, senza modifiche al codice.

## Taglio temporale

`date_end` nel config (oggi `2026-07-28`): le righe con data successiva vengono scartate e contate in `counters.rows_after_date_end`. Serve perché il giorno in corso è sempre parziale su tutte le fonti.

## Gerarchia delle fonti: sui paid comanda il nativo

Deciso 2026-07-29. Su Apple Ads e Google Ads l'export della piattaforma è **la fonte di verità** per spend, impression, click e install: AppsFlyer li sotto-attribuisce. Quindi:

- `installs` = conteggio autorevole → nativo dove la piattaforma ha riportato qualcosa, AppsFlyer dove no. `installs_source` (`native` / `appsflyer` / `none`) dice sempre quale è stato usato.
- `cpi_eur` e `revenue_per_install_eur` usano `installs`. `cpi_attributed_eur` resta accanto come vista attribuzione.
- `installs_native` e `installs_af` restano entrambe in colonna: il grafico `AppsFlyer attribution coverage` mostra quale quota percentuale degli install nativi è visibile in AppsFlyer.
- **Organic non ha lato nativo** → resta AppsFlyer, per costruzione.
- Eventi, ricavi e crediti non esistono lato piattaforma: quelli restano AppsFlyer, unica fonte disponibile.

Interruttore: `native_is_source_of_truth` nel config (default `true`). Effetto sui dati attuali: install paid 295 (nativo) contro 60 (attribuito) sull'intero periodo — l'ordine di grandezza dello scarto è il motivo della decisione.

## Google Ads = Android

Deciso 2026-07-29: tutto il traffico gads arriva da Android. È una **dichiarazione nel config** (`sources.google_daily.platform`, `campaign_platform`), non un'inferenza della pipeline — inclusa la campagna `EDL- IOS`, che resta mappata ad android finché la dichiarazione non cambia. Se un giorno gads porterà iOS, si cambia il config, non il codice.

## Vocabolario dei flag

| Flag | Significato |
|---|---|
| `campaign_inferred_single` | l'export AppsFlyer non ha la dimensione campagna; quel giorno c'era **una sola** campagna paid nota su quel canale/piattaforma e le due righe sono state unite |
| `attribution_campaign_not_available` | stesso buco, ma la campagna non era univoca → riga separata, nessuna fusione |
| `cost_without_attribution` | spesa dentro la finestra di export attribuzione, zero install attribuiti |
| `outside_attribution_export_window` | spesa in un giorno che l'export attribuzione non copre proprio — buco di copertura, non mismatch |
| `attribution_without_cost` | install attribuiti senza riga di costo |
| `cost_grain_account_level` | spend giornaliero disponibile solo a livello account (Google) |
| `platform_ambiguous` | riga di costo senza piattaforma dichiarata |
| `install_gap_high` | `|install_gap_pct| > soglia` (default 0.25) |
| `cost_not_settled` | giorno entro `cost_settlement_delay_days` → spesa ancora rivedibile |
| `catalogue_mismatch` | prezzo fuori catalogo (4,99 = 1 credito, 19,99 = 5): ricavo preservato, crediti `None` |
| `events_daily_not_available` | nessun evento misurabile su quella riga |
| `events_from_raw_export` / `installs_from_raw_export` | valori presi dall'export raw user-level |
| `campaign_alias_merged` | AppsFlyer riportava la stessa campagna sia per ID sia per nome; le righe sono state unite |
| `appsflyer_cost_differs_from_native` | il costo che AppsFlyer dichiara diverge da quello nativo di oltre il 5% |

## Permessi mancanti — cosa sbloccherebbe cosa

| Serve | Sblocca |
|---|---|
| Export raw / cohort AppsFlyer **non-organic** | eventi e ricavi paid a grana giornaliera → `cost_per_credit_used` per giorno e campagna |
| Google Ads: report Campagne con segmentazione **Giorno** + colonna ID campagna + segmento app/OS | CPI e spend giornalieri per campagna Google, oggi solo account-level |
| Meta: integrazione collegata + export costi | il terzo canale, oggi assente (`not_available`, non zero) |
| Product/BI: `credit_used` con `edl_id`, `credit_origin`, `role` | copertura reale dei crediti (AppsFlyer sottostima) e distinzione welcome / referral / purchased |

## Gotchas

- `python3 tests/test_pipeline.py` **fallisce** (`ModuleNotFoundError`): i test importano il modulo dalla root del progetto. Usare `python3 -m pytest tests/`.
- I test riscrivono i propri checkpoint in `tests/fixtures/.tmp/`, non in `.tmp/`: un run reale non viene sovrascritto.
- **Timezone non allineati**: Apple e i dashboard export sono in UTC, partners report e raw export in Europe/Paris. La pipeline **non converte** — segnala `timezone_mismatch` nelle note. A grana giornaliera questo può spostare eventi serali al giorno dopo: da chiudere allineando il timezone dell'app in AppsFlyer.
- Apple `Installs (Total)` è delivery nativa, gli install AppsFlyer sono attribuzione: differiscono legittimamente, `install_gap_pct` serve a guardare, non a riconciliare a forza.
- Google riporta `Conversions`, non install: finiscono in `installs_native` ma non sono la stessa cosa.
- Il parser Apple è **duplicato** rispetto a `paid-profitability/` (scelta consapevole: progetti indipendenti). Se Apple cambia il formato dell'export, vanno toccati entrambi.
- Le colonne uniche giornaliere non si sommano tra giorni: qualunque totale di periodo va ricalcolato dalle righe.
