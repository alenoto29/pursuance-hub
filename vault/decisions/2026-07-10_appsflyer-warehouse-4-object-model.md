# AppsFlyer warehouse — modello a 4 oggetti (osservato vs modellato)

- **Data**: 2026-07-10
- **Stato**: **Proposta** — diventa Accettata dopo il quiz finale di comprensione (gate: la distinzione osservato / arricchimento deterministico / stima aggregata deve passare senza ambiguità)
- **Tipo**: modello dati warehouse attribution — reversibile ma ad alto costo di propagazione (7 documenti + futura implementazione BigQuery)
- **Contesto**: review feedback 2026-07-10 su `work/growth/appsflyer/` (target: papernest **Francia**). Il §7 di `attribution-a-to-z.md` mostrava una riga impossibile `af-518 | anna_04 | NULL | NULL | slice SKAN`: i report SKAN sono aggregati e non contengono identità (né `appsflyer_id`, né CUID, né user id), e l'export raw AppsFlyer non produce mai `media_source = NULL` (install non attribuito = letteralmente `organic`).
- **Perché funziona**: separa nettamente le tre cose che il modello a tabella unica confondeva — dato osservato user-level, arricchimento deterministico first-party, stima aggregata.

## I 4 oggetti

| # | Oggetto | Grain | Contiene | Vietato |
|---|---|---|---|---|
| 1 | **fact user-level AppsFlyer** | evento (install, in-app) | solo dati osservati dal raw export: `appsflyer_id`, `media_source_raw`, `campaign_raw`, `attribution_observed_status` (derivata, regola dichiarata), `customer_user_id` se presente nella riga export | qualunque valore modellato; `media_source = NULL` |
| 2 | **identity bridge first-party** | relazione `appsflyer_id ⇄ user_id` | `origine` (`cuid_sdk` \| `backend_capture` \| `s2s`), `valid_from` (e `valid_to` se serve) | assumere 1:1 |
| 3 | **fact SKAN aggregata** | campagna × giorno (postback report SKAN/AAK) | volumi install, distribuzione conversionValue, coarse | **qualunque identità** |
| 4 | **mart di riconciliazione** | aggregato dichiarato (campagna × giorno/coorte) | gap allocation, `attribution_type = 'skan_modeled'` | scrivere una campagna dentro la riga di una persona |

## Regole chiave

- `media_source_raw` = valore export AppsFlyer così com'è. Install non attribuito → `'organic'`. `NULL` non esiste a monte.
- `attribution_observed_status` = colonna derivata (`attributed` / `unattributed`), regola dichiarata: `media_source_raw = 'organic'` → `unattributed`. NON usare `unattributed` come media source: non è una media source.
- Organico vero vs paid non riconosciuto: **indistinguibile a livello riga, per costruzione**. La quota paid dentro gli unattributed si stima SOLO nel mart (via gap SKAN aggregato).
- **CUID non retroattivo**: `setCustomerUserId()` marca solo gli eventi successivi alla chiamata; l'install non viene retro-arricchito da AppsFlyer. Il retro-collegamento dell'install è **deterministico via bridge** (backend cattura `getAppsFlyerUID()` e salva la relazione), senza sostenere che AppsFlyer abbia modificato il raw.
- Bridge = **temporale, potenzialmente M:N**: un utente può avere più install/device; un device può vedere più account.

## Invarianti bloccanti (valgono per i doc E per l'implementazione BigQuery)

1. Nessun record SKAN contiene `appsflyer_id`, CUID o user id.
2. Nessuna riga user-level usa `media_source = NULL`.
3. Nessuna campagna modellata viene assegnata a una persona.
4. Ogni output modellato dichiara grain aggregato e `attribution_type = 'skan_modeled'`.
5. Ogni spiegazione del CUID distingue raw non retroattivo e join deterministico via identity bridge.

## Alternative scartate

- **Tabella unica con riga "slice SKAN"** (modello originale): impossibile — mescola identità user-level e dato aggregato che non la possiede.
- **`media_source_normalized = 'unattributed'`**: unattributed non è una media source; ricrea l'ambiguità organico reale vs paid non riconosciuto dentro una colonna che sembra osservata.
- **Lookup 1:1 `appsflyer_id → user_id`**: rompe su multi-device / multi-account; serve bridge temporale con origine.

## Riferimenti

- Doc madre: `work/growth/appsflyer/attribution-a-to-z.md` §7 (modello) + §8 (gap allocation — meccanica invariata, cambia solo la rappresentazione).
- Fonti verifica 2026-07-10: AppsFlyer CUID (non retroattività), bulletin Apple Ads SKAN (apr 2025), Meta AEM app promotion, Google ODM/ICM non attivi in EEA.
