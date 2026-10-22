# Schema di output

## `daily_latest.csv` — grana giorno × piattaforma × canale × campagna

| Gruppo | Campi |
|---|---|
| Chiave | `date`, `platform`, `channel_display`, `campaign_key`, `campaign_name`, `media_source_raw` |
| Stato | `is_paid`, `availability` (`available` / `no_activity` / `not_available`), `cost_grain` (`campaign_day` / `account_day`) |
| Delivery nativa | `spend_eur`, `impressions`, `clicks`, `installs_native` |
| Install | `installs` (conteggio autorevole), `installs_source` (`native` / `appsflyer` / `none`) |
| Attribuzione | `installs_af`, `install_gap_pct` |
| Eventi | `<evento>_events` e `<evento>_users` per `af_complete_registration`, `credit_used`, `af_purchase` |
| Ricavi | `revenue_eur`, `purchased_credits` |
| Derivate | `cpi_eur` (su `installs`), `cpi_attributed_eur` (su `installs_af`), `cost_per_<evento>_eur`, `cost_per_credit_used_user_eur`, `revenue_per_install_eur`, `roas_daily_activity` |
| Qualità | `flags` (lista separata da `;`) |

`campaign_key` = ID campagna se presente, altrimenti nome normalizzato (casefold + spazi collassati), altrimenti `__no_campaign__`.

## `period_campaign.csv` — grana campagna sulla finestra del partners report

Stessa logica, più: `native_spend_eur` (spend nativo sommato sulla finestra), `cost_appsflyer_side_eur` e `cost_delta_vs_native_pct` (quanto il costo dichiarato da AppsFlyer diverge dal nativo), `campaign_variants` (le grafie fuse), `cost_per_credit_used_eur` (su eventi) e `cost_per_credit_used_user_eur` (su utenti unici), `roas_period`.

## Distinzioni che il CSV deve mantenere

- `None` (cella vuota) = non misurato. `0` = misurato zero. Non sono la stessa cosa e nessuna colonna li fonde.
- In righe AF senza campagna con delivery nativa già su altre righe dello stesso
  source/day, `installs_source=native_total_elsewhere` e `installs=None`: il totale
  autorevole non somma delivery e attribuzione due volte.
- Paid senza misura nativa: `installs_source=native_not_available`, `installs=None`.
  `installs_af` resta disponibile come attribution; nessun fallback nel CPI paid.
- `no_activity` = l'export copriva quel giorno e non è successo niente. `not_available` = l'export non c'era.
- Le colonne `_users` sono uniche **dentro il giorno**: non si sommano tra giorni. Ogni totale di periodo va ricalcolato dalle righe sorgente.
- Le soglie di suppressione dei rapporti valgono solo nel dashboard: CSV e JSON conservano sempre il valore calcolato.

## Derivate interattive del dashboard

Queste metriche vengono ricalcolate nel browser sul filtro e sulla granularità selezionati. Non aggiungono né rinominano colonne nei CSV/JSON.

- **Granularità:** Day usa la data; Week usa settimane ISO lunedì-domenica; Month usa mesi di calendario. I bucket ai bordi del range possono essere parziali e vengono dichiarati nel tooltip.
- **Funnel users:** usa `installs_af` per gli install e le colonne `<evento>_users` per registrazioni, inventory users e credit purchasers. Dentro la finestra misurata, una riga evento assente è uno zero misurato: Day mantiene quindi la serie continua e Week/Month sommano i conteggi giornalieri includendo gli zeri. Gli utenti restano unici nel giorno, non deduplicati tra giorni. Fuori dalla finestra il valore resta `None`.
- **Inventory Product/BI:** `inventories_created` e `inventories_signed` arrivano da
  `product_inventory_rows`. Day mostra il conteggio; Week/Month sommano i conteggi
  giornalieri includendo gli zeri misurati. Sono product-wide e ignorano filtri source/platform.
- **Cost per registration:** `somma spend paid / somma registration users paid` sulla
  finestra in cui le registrazioni AppsFlyer sono misurate. Risponde a data, Platform e
  Source. Week/Month ricalcolano il rapporto sui totali del bucket.
- **Install → inventory drop:** `1 - credit_used_users / installs_af`, espresso in percentuale. Il denominatore resta AppsFlyer per mantenere la stessa base degli eventi; il tooltip mostra entrambi i conteggi.
- **Cost per signed inventory:** `somma spend paid / somma inventories_signed` sulla
  finestra coperta da BigQuery. Ogni inventory entra una volta sulla prima data `finalized`.
  Il rapporto confronta spend e firme nello stesso bucket temporale; non riporta la firma
  alla data in cui il relativo owner ha installato l'app.
- **Cost per first-time signed user:** `somma spend paid / somma first_time_signed_users`.
  BigQuery conta ogni `owner_id` una sola volta, sulla prima data `finalized` tra tutti i
  suoi inventory. Poiché non esiste una chiave di attribution, entrambi i rapporti ignorano
  source/platform sia al numeratore sia al denominatore; seguono solo data e grana. Sono
  valorizzati solo sulla riga Total della tabella per source.
- **Cost per modeled credit used:** sulla finestra comune dei due widget AppsFlyer e
  BigQuery, distribuisce l'intero totale `signed BigQuery` sulle celle giorno × piattaforma
  × source in proporzione agli install autorevoli. `credit_used_observed` resta nel JSON
  solo per il controllo di copertura; la source AppsFlyer non influenza
  `credit_used_estimated`. Meta e `user_referral` hanno stima zero. Il rapporto usa lo
  spend paid e i credit modellati della slice attiva; risponde a data, grana, Platform e
  Source, ma solo per i canali paid. Organic ed email non entrano nel pannello. La
  distribuzione giornaliera segue gli install.
- **Impressions:** Apple/Google/Meta vengono dalle righe native paid; Google Play/App Store da `store_impression_rows`, dataset separato perché ha grana store × giorno. Le due componenti traffic-source del Play export vengono sommate in un unico `Total impressions` giornaliero. Una serie assente non viene disegnata.
- **ROI:** la visualizzazione usa paid spend al denominatore e somma paid revenue + Organic revenue al numeratore: `(paid revenue + Organic revenue - paid spend) / paid spend`. `revenue = 0` produce `-1.0`; revenue non misurata produce `None`. Week/Month ricalcolano il rapporto sui giorni coperti, marcando la copertura parziale. Il pannello mostra tre barre EUR e una sola linea ROI, in unità (`3.4`, non `340%`).
- **AppsFlyer attribution coverage:** solo righe paid, `installs_af / installs_native * 100`. È ponderata sui totali del bucket, non limitata al 100%, e resta `None` se il denominatore è zero o assente. Il pannello mostra install nativi e attribuiti come barre giornaliere e la coverage come unica linea.
- La linea coverage confronta solo source × piattaforma × giorno con native
  misurati; le barre AF conservano anche attribution senza misura nativa comparabile.
- **Source summary table:** aggrega le stesse righe filtrate per `channel_display`, più un totale. `user_referral` resta nei CSV/JSON ma non viene incluso nel payload del dashboard condiviso finché la source non è definita.

## `daily_latest.json`

Le stesse righe più: `store_impression_rows` (giorno × store),
`product_inventory_rows` (giorno product-wide, conteggi created/signed e
`first_time_signed_users`), `estimated_credit_rows` (osservato per audit, install usati
come peso e totale modellato per giorno × piattaforma × source),
`estimated_credit_summary` (finestra, copertura e riconciliazione), `coverage`
(quale metrica è misurabile a quale grana e perché no), `limits` (i vincoli di lettura,
in forma leggibile da macchina), `lineage` (file, sha256, righe, timezone dichiarato),
`counters` (duplicati, righe fuori scope), `notes` (es. `timezone_mismatch`).

## Costo per inventory per campagna (2026-10-22)

`daily_latest.json` contiene anche:

- `campaign_inventory_rows`: grana giorno × `kind` × `campaign_key`, solo dentro la finestra
  `[campaign_attribution_start, min(fine export users/inventory, date_end)]`. Campi `date`,
  `kind` (`campaign` / `organic` / `unattributed` / `unmatched`), `platform`
  (`unknown` fuori da `campaign`), `channel_display`, `media_source_raw`, `campaign_key`,
  `campaign_name`, `spend_eur`, `attributed_users`, `inventories_created`,
  `inventories_signed`, `flags`. Dentro la finestra i conteggi assenti sono zero misurati;
  `spend_eur=None` = spend non misurato o non separabile, mai 0.
- `campaign_inventory_summary`: `status`, `reason`, `attribution_start`, `window`,
  `coverage_rows` (`date`, `new_users`, `new_users_with_af_id`, product-wide).

`attributed_users` = utenti registrati quel giorno (`created_at` più antico) con quel gruppo
AppsFlyer. Inventory: created sul `created_at` più antico, signed sul primo snapshot
`finalized` (`updated_at`), attribuiti all'owner. Nessun CSV dedicato.

Flag: `campaign_unmatched` (nome AF senza chiave nativa), `multi_campaign_unsplit` (più
campagne Google con spend nel report che copre il giorno: spend `None`),
`campaign_report_not_available` (nessun report campagne Google copre il giorno),
`google_platform_spend_single_campaign` (spend piattaforma × giorno assegnato all'unica
campagna con spend), `campaign_spend_not_available` (campagna nativa senza spend quel giorno).

Dashboard: tabella campagna × (spend, attributed users, created, signed, €/created,
€/signed) sul range ritagliato alla finestra, filtrata per Platform; Source e Grain non si
applicano (totali di range). I rapporti usano solo righe con spend misurato. Organic,
unattributed e unmatched in tabella separata senza costo, senza filtro Platform. Badge
`af_id coverage` = `new_users_with_af_id / new_users` sul range, product-wide, warning sotto 80%.

## Garanzie di privacy

Gli output sono aggregati. Ogni file scritto passa `privacy_scan`, che blocca il run se trova `AppsFlyer ID`, `customer user id`, `IDFA`, `IDFV`, `advertising id`, `android id`, `IMEI`, `ip address` o un indirizzo email. I record user-level restano nei checkpoint locali `.tmp/`, mai negli output.

## Coverage e report sincronizzati (2026-10-06)

`metric_coverage[platform][metric]` espone `windows` (unione di intervalli inclusivi)
e `basis`. Grafici, costo registrazione e report source usano queste finestre; una
metrica assente non diventa zero attraverso la copertura di un'altra metrica.
`confirmed_purchase_rows` resta una riconciliazione app-wide a data/provenienza,
senza source o piattaforma inventate e senza modificarne il ROI attribuito.

Con `product_users`, il render genera `cohort.html` e `funnel-by-source.html` dal
medesimo run e cutoff della Daily. Il JSON `report-data` è aggregate-only: include
totali product-wide, esclusioni account, coorti osservate D7/D30 e funnel source
ottenuto da `daily_rows`. D7/D30 usano soltanto registrati con follow-up sufficiente.
Il filtro account produce una popolazione eleggibile distinta, con bridge numerico
verso tutte le firme storiche. Nessun vero tasso BQ per source senza attribution key.
In assenza di utenti BQ resta il fallback statico legacy, con data snapshot esplicita.

`source_reuse_notes` dichiara nell'HTML eventuali eccezioni autorizzate di copertura.
Il run 6 ottobre conserva Google iOS invariato e non alloca le tre rettifiche del
report nuovo. `outputs/index.html` è byte-identico a dashboard.html per i link locali.
