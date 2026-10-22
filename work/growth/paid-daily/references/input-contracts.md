# Contratti di input

Ogni sorgente è dichiarata nel manifest (`--config`) con path assoluto fuori dal repo. Una sorgente assente è `not_available`, mai zero. Colonne richieste mancanti → `InputError` al primo stage, prima che venga prodotto un numero.

| Sorgente | Chiave manifest | Colonne richieste | Dove si prende |
|---|---|---|---|
| Apple Ads, giornaliero per campagna | `apple_daily[]` con `path` (singolo dict legacy accettato) | preambolo `Campaign: <nome> (ID: <id>)` + header `Period Start, Period Final, Spend, Impressions, Taps, Installs (Total)` | un export per campagna; `Period Start = Period Final`, report weekly/ad-group rifiutati |
| Google Ads, giornaliero | `google_daily[]` = gruppi `paths[]` + `platform` | `Date` + almeno una tra `Cost`, `Impr.`, `Clicks`, `Installs`, `Cost / Install` | grafico time-series della schermata Campagne → export, **un gruppo per piattaforma**. `Conversions` non è un alias di install: include in-app actions |
| Google Ads, campagne (periodo) | `google_campaign_period[]` = `path` + `window` + `platform` | `Campaign status, Campaign, Cost, Installs, Conversions` | report Campagne, **uno per piattaforma**. Le righe `Total: …` vengono scartate |
| Meta Ads, giornaliero | `meta_daily[]` = `path` + `platform` + `timezone` | `Reporting starts, Reporting ends, Campaign name, Impression device, Amount spent (EUR), Impressions, Link clicks` | Ads Manager → export giornaliero. Le righe device vengono aggregate a campagna × giorno; `Results` non è install senza un indicator esplicito |
| AppsFlyer install giornalieri | `af_daily_installs[].path` + `platform` | `Media source, Date` + `Installs appsflyer` oppure `Installs ssot` | dashboard AppsFlyer → widget colonne → export. **Un file per piattaforma**: la piattaforma non è nel file, la dichiari nel manifest |
| AppsFlyer credit used giornalieri | `af_credit_used[].path` + `platform` | `Media source, Date, Count activity days appsflyer credit_used` | widget AppsFlyer con breakdown source × activity date e metrica event count. **Un file per piattaforma**; non usare unique users. Alimenta il controllo di copertura complessivo, non l'attribuzione source del modello |
| AppsFlyer partners report **giornaliero** | `af_partners_daily[].path` + `platform` + `timezone` | `Date, Media Source (pid), Campaign (c), Installs` + `<evento> (Unique users)` / `(Event counter)` + `Total Revenue` | Report → Partners con segmentazione **Giorno**. **Un file per piattaforma**: la piattaforma sta nel manifest, l'app id nel nome del download la dichiara |
| AppsFlyer partners report (periodo) | `af_partners_period.path` + `window` | `Media Source (pid), Campaign (c), Installs` + `<evento> (Unique users)` / `(Event counter)` / `(Sales in EUR)` | Report → Partners. Totali di periodo, nessuna colonna data. **Superato dal giornaliero**: opzionale |
| AppsFlyer af_purchase giornaliero | `af_daily_purchase_count.path` | `Date` + una colonna contenente `af_purchase` | dashboard → widget spline. Usato solo come cross-check, non entra nel join |
| AppsFlyer raw installs / eventi | `af_raw_installs[]`, `af_raw_events[]` | `Install Time, Media Source, Platform, Country Code, AppsFlyer ID` (+ `Event Time, Event Name, Event Revenue EUR` per gli eventi) | export raw. Con i permessi attuali copre **solo organic** |
| Costo manuale temporaneo | `manual_cost.path` | `date, channel, platform, campaign_id, campaign_name, spend_eur` + `flags` opzionale | Solo quando il costo nativo non è esportabile. La piattaforma è dichiarata riga per riga; le stime devono avere un flag esplicito |
| Impression store, giornaliere | `store_impressions[]` = `path` + `source` + `platform` + `timezone` | `Date` + `Total impressions`, componenti `Total impressions (Per interval, Daily): …` o `Impressions` | Play Console Statistics (`Google Play Store`, Android) / App Store Connect Analytics (`App Store`, iOS). Le componenti Play traffic-source vengono sommate; click, visitor e page view non sono alias |
| Reach Google Play, giornaliera | `google_play_device_impressions.path` + `timezone` | `Date` + componenti `Device impressions (Per interval, Daily): …` | Play Console Statistics. Dispositivi unici per giorno e traffic source, serie separata dalle impression totali. Componenti non sommate; Week/Month = somma delle misure giornaliere (device-days), non unici di periodo |
| Inventory Product/BI | `product_inventories.path` + `timezone` | `id, owner_id, status, deleted, created_at, updated_at, processingDate` | BigQuery export snapshot. Gli ID servono solo alla deduplica locale e non raggiungono output/dashboard |
| Utenti Product/BI per coorti | `product_users.path` | `id, email, created_at, updated_at, deleted_at, unlimited, role, processingDate` + **opzionali** `af_id, af_status, af_media_source, af_campaign, af_install_time` (`af_attribution_received_at` accettata, non usata) | storia snapshot completa da `souscritoo-1343.edl_tables.preprocessed_edl_users`; solo aggregati negli output. Senza le colonne `af_*` la vista per campagna è `not_available` (nessun crash) |

## Autorità delle fonti

Sui canali paid l'export della piattaforma vince su AppsFlyer per **spend, impression, click e install**: è la fonte che misura la delivery, mentre AppsFlyer misura l'attribuzione e la sotto-conta. AppsFlyer resta l'unica fonte per **eventi e ricavi** e per l'**organic**, che non ha lato nativo. Per il `credit_used` modellato, BigQuery fornisce il totale autorevole tramite gli inventory signed; AppsFlyer serve solo al controllo di copertura e le sue source non entrano nella ripartizione. Ogni riga dichiara `installs_source`; l'interruttore è `native_is_source_of_truth` nel config.

Con l'interruttore nativo attivo, paid senza misura nativa ha `installs=None`:
`installs_af` resta attribution, non una sostituzione della delivery. Il riuso
Google iOS autorizzato al 6 ottobre conserva i native fino al 20 settembre; i tre
install rettificati nel report successivo non vengono applicati né datati a mano.

### Google: install non è conversion

Il grafico giornaliero può esporre `Conversions` ma non `Installs`. Su Android il totale
osservato è 661 conversioni = 605 install + 56 in-app actions: usare `Conversions` come
install sovrastima la delivery. La pipeline usa `Installs` quando presente; altrimenti
ricava l'intero implicito da `Cost / Cost per Install`, aggiunge
`installs_derived_from_cost_per_install` e il classifier lo riconcilia con il totale
`Installs` del report campagne. Un mismatch blocca l'update.

## Eventi e ricavi: da dove arrivano (revisione 2026-08-03)

Il partners report giornaliero è la fonte di eventi e ricavi. Quando è presente **sostituisce
in blocco** gli altri due strati — raw export e trascrizione manuale — invece di affiancarli:
sommarli conterebbe due volte gli stessi utenti e mischierebbe due basi temporali.

Le sue righe stanno su **activity date**, come il resto della tabella. Verificato contro
l'export dashboard activity-days: 197 contro 200 registrazioni su cinque settimane, con
scarti giornalieri di ±1-2 che si alternano di segno — è lo scarto di fuso tra i due file
piattaforma, non una base diversa. Le trascrizioni che sostituisce stavano invece su
attribution date, quindi con questo cambio `cost_per_credit_used` smette di mescolare basi.

Le trascrizioni `manual_events` e `manual_revenue` sono **obsolete**: il partners giornaliero
copre eventi e ricavi. Meta iOS entra ora dall'export nativo; eventuali righe manuali sulla
stessa data × piattaforma vengono scartate. Il residuo Android resta un valore manuale dichiarato.

## Inventory Product/BI (revisione 2026-08-25)

L'export BigQuery è una storia di snapshot: uno stesso `id` compare più volte mentre passa
da `draft` a `signing` a `finalized`. `inventory created` usa il `created_at` più antico per
ID. `inventory signed` usa il primo snapshot `finalized` e il suo `updated_at`; `signing`
non è firma completata. Una successiva cancellazione non cancella un evento storico già
avvenuto. Gli output contengono solo conteggi giornalieri e mai `id`/`owner_id`.

## Install attribuiti: da quale export (revisione 2026-08-24)

Il widget `af_daily_installs` è la fonte autorevole per gli install attribuiti AppsFlyer. È il
report che espone Google Ads anche sull'app iOS; il Partners daily può riportare zero sulla stessa
source pur portando correttamente eventi e ricavi. Dove il widget non ha una riga per
data × piattaforma × source, il Partners daily resta fallback esplicito
(`installs_from_partners_daily_fallback`). Gli install nativi Google/Apple restano comunque la
source of truth per delivery; `installs_af` misura soltanto la quota attribuita.

## Google per piattaforma (revisione 2026-08-10)

Il grafico time-series di Google non ha colonna campagna, quindi con un filtro campagna
attivo esce un file che sembra account-level ma copre una campagna sola. È già successo:
un export filtrato su `EDL- IOS` ha fatto sparire dalla dashboard tutta `EDL- Playstore`,
e i totali sembravano corretti perché nessuna colonna dichiarava cosa mancava.

Da qui la forma nuova: **sei file, tre per piattaforma** — due grafici e il report campagne.
La piattaforma la dichiara il gruppo nel manifest. I due grafici non portano dentro di sé
niente che dica quale piattaforma sono, quindi il classifier li abbina confrontando i loro
totali `Cost`, `Clicks` e `Impr.` con quelli del report campagne della stessa finestra:
è aritmetica verificabile, non una regex sul nome file. Un grafico che non combacia con
nessun report è un download vecchio e viene rifiutato, mai usato a metà.

Il report campagne finisce nel gruppo della piattaforma dichiarata in `campaign_platform`
per le campagne che elenca. Un report che ne elenca di entrambe le piattaforme è
account-level: viene rifiutato, perché lo spend non sarebbe separabile.

Questo supera la dichiarazione del 2026-07-29 «tutto il traffico Google Ads è Android»:
`EDL- IOS` promuove l'app iOS, `EDL- Playstore` quella Android.

## `appsflyer_start`

Data dichiarata (oggi `2026-06-29`, primo install registrato) prima della quale AppsFlyer non misurava. Le righe
precedenti escono con install attribuiti ed eventi a `None` e flag `before_appsflyer_start`:
sono **assenza di misura**, non giorni a zero. Lo spend nativo di quei giorni resta, perché
Apple li misurava eccome. Senza questa dichiarazione un export chiesto da maggio disegnerebbe
due mesi di zeri veri sulla dashboard.

## Regole trasversali

- **Piattaforma dichiarata, mai inferita.** Apple è marcata `ios` dal parser; per Google e per gli export AppsFlyer la piattaforma sta nel manifest, un gruppo per piattaforma. Nessuna regex sul nome campagna: `campaign_platform` è una mappa dichiarata, e serve solo a capire quale report appartiene a quale gruppo — una rinomina fa fermare il classifier, non sposta lo spend in silenzio.
- **Alias campagna.** AppsFlyer riporta la stessa campagna Apple sia come ID (`2143765178`) sia come nome (`EDL - Search Results`). L'alias viene costruito automaticamente dal preambolo Apple; `campaign_aliases` nel manifest serve per i casi che restano.
- **Timezone.** Ogni sorgente dichiara il proprio `timezone` nel manifest a scopo di verità, non di conversione. Se divergono, la pipeline emette `timezone_mismatch` nelle note e lascia le righe dove sono.
- **Valuta.** Solo EUR; un manifest con un'altra valuta si ferma con `InputError`.
- **Deduplica.** File con hash identico vengono saltati e contati. I record raw sono deduplicati su `(AppsFlyer ID, Event Time, Event Name, Event Revenue EUR)` — la data da sola scarterebbe eventi legittimi ripetuti nello stesso giorno.
- **Scope.** `scope.countries` (default `FR`) e `scope.platforms` (`ios`, `android`) filtrano solo i record raw user-level; le righe fuori scope sono contate, non nascoste.
- **Media source escluse.** Le righe AppsFlyer con `media_source_raw` pari a `internal` o `1` vengono escluse prima dell'analisi e contate in `excluded_media_source_rows`; il valore raw resta preservato e non viene mai riscritto. L'esclusione vale per CSV, JSON e dashboard.
- **Catalogo acquisti.** EUR 4,99 = 1 credito, 19,99 = 5. Un prezzo fuori catalogo preserva il ricavo, mette i crediti a `None` e alza `catalogue_mismatch`: mai indovinare.

## Google Play reach (revisione 2026-09-07)

`Device impressions` conta i dispositivi unici esposti per giorno; `User impressions`
conta gli utenti unici, `Total impressions` le visualizzazioni. Sono metriche distinte.
Il CSV Device entra in `google_play_device_impressions`, con pannello dedicato; lo
storico Total resta in `store_impressions`. Non sommare traffic source Device: non
esiste una chiave per deduplicare chi compare in entrambe. Aggregare più giorni
produce device-days, non dispositivi unici settimanali/mensili.

Fonte: [Google Play Console, definizioni delle metriche](https://support.google.com/googleplay/android-developer/answer/139628).

## Integrità refresh multi-campagna (2026-10-06)

- Apple: file più recente per campaign ID, mai per sola chiave Apple globale.
- Partners preserva la campagna dichiarata; i widget source-only non vengono divisi
  arbitrariamente tra campagne. Se il totale nativo è già disponibile per source ×
  piattaforma × giorno, una riga separata AF conserva `installs_af` ma `installs=None`.
- `appsflyer_sdk_test_int` è esclusa, su conferma diretta dell'utente, come `internal`/`1`.
- `af_partners_daily[].metric_windows` dichiara intervalli ISO inclusivi per evento
  e `revenue_eur`. `[]` = non misurato; una colonna storica mantenuta nel CSV unito
  non rende disponibili gli acquisti nelle finestre nuove prive della metrica.
- `confirmed_purchases` contiene solo transazioni aggregate confermate dall'utente
  (`date`, `revenue_eur`, provenienza e attribution status). Le transazioni non
  assegnate restano app-wide e separate da revenue/eventi attribuiti e ROI AppsFlyer.
- Fonte inventory: `souscritoo-1343.edl_tables.preprocessed_edl_inspection_reports`.
  Preservare tutti gli stati e snapshot storici. La prima firma si deduplica prima
  di applicare il cutoff eventi; una registrazione vecchia può firmare nel nuovo range.

## Attribution AppsFlyer in BigQuery (revisione 2026-10-22)

`preprocessed_edl_users` espone `af_id, af_status, af_media_source, af_campaign,
af_install_time, af_attribution_received_at`, popolati di fatto dal **2026-10-21**
(prima copertura af_id ~1%). Il manifest può dichiarare `campaign_attribution_start`
(default `2026-10-21`); prima di quella data la vista per campagna è `not_available`,
mai zero, e non si mescola con il modello per quota install.

- Ogni utente prende i valori `af_*` del suo snapshot attribuito più recente
  (`processingDate`, poi `updated_at`). `af_status` vuoto = nessuna attribution.
- `af_id` è un identificativo device: viene solo testato per presenza, in ingest. Né
  `af_id` né `id`/`owner_id` raggiungono checkpoint successivi o output.
- Owner assente dallo storico utenti → riga "No AppsFlyer attribution".
- Join nomi: `campaign_key(None, af_campaign, aliases)` contro le chiavi native (ID Apple
  via alias dal preambolo, nomi Google da `campaign_platform`/report campagne). Nessun
  fuzzy matching: senza match → riga `unmatched` + flag `campaign_unmatched`.

Query di export (storia completa, solo duplicati esatti rimossi):

```sql
SELECT DISTINCT
  id, email, role, created_at, updated_at, deleted_at, unlimited, processingDate,
  af_id, af_status, af_media_source, af_campaign, af_install_time, af_attribution_received_at
FROM `souscritoo-1343.edl_tables.preprocessed_edl_users`;
```
