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
| Derivate | `cpi_eur` (su `installs`), `cpi_attributed_eur` (su `installs_af`), `cost_per_<evento>_eur`, `revenue_per_install_eur`, `roas_daily_activity` |
| Qualità | `flags` (lista separata da `;`) |

`campaign_key` = ID campagna se presente, altrimenti nome normalizzato (casefold + spazi collassati), altrimenti `__no_campaign__`.

## `period_campaign.csv` — grana campagna sulla finestra del partners report

Stessa logica, più: `native_spend_eur` (spend nativo sommato sulla finestra), `cost_appsflyer_side_eur` e `cost_delta_vs_native_pct` (quanto il costo dichiarato da AppsFlyer diverge dal nativo), `campaign_variants` (le grafie fuse), `cost_per_credit_used_eur` (su eventi) e `cost_per_credit_used_user_eur` (su utenti unici), `roas_period`.

## Distinzioni che il CSV deve mantenere

- `None` (cella vuota) = non misurato. `0` = misurato zero. Non sono la stessa cosa e nessuna colonna li fonde.
- `no_activity` = l'export copriva quel giorno e non è successo niente. `not_available` = l'export non c'era.
- Le colonne `_users` sono uniche **dentro il giorno**: non si sommano tra giorni. Ogni totale di periodo va ricalcolato dalle righe sorgente.
- Le soglie di suppressione dei rapporti valgono solo nel dashboard: CSV e JSON conservano sempre il valore calcolato.

## `daily_latest.json`

Le stesse righe più: `coverage` (quale metrica è misurabile a quale grana e perché no), `limits` (i vincoli di lettura, in forma leggibile da macchina), `lineage` (file, sha256, righe, timezone dichiarato), `counters` (duplicati, righe fuori scope), `notes` (es. `timezone_mismatch`).

## Garanzie di privacy

Gli output sono aggregati. Ogni file scritto passa `privacy_scan`, che blocca il run se trova `AppsFlyer ID`, `customer user id`, `IDFA`, `IDFV`, `advertising id`, `android id`, `IMEI`, `ip address` o un indirizzo email. I record user-level restano nei checkpoint locali `.tmp/`, mai negli output.
