# Contratti di input

Ogni sorgente è dichiarata nel manifest (`--config`) con path assoluto fuori dal repo. Una sorgente assente è `not_available`, mai zero. Colonne richieste mancanti → `InputError` al primo stage, prima che venga prodotto un numero.

| Sorgente | Chiave manifest | Colonne richieste | Dove si prende |
|---|---|---|---|
| Apple Ads, giornaliero per campagna | `apple_daily.path` | preambolo `Campaign: <nome> (ID: <id>)` + header `Period Start, Spend, Impressions, Taps, Installs (Total)` | Apple Ads → Campagna → Report per data (CSV). ID e nome campagna vengono letti dal preambolo, non da una colonna |
| Google Ads, giornaliero | `google_daily.paths[]` + `platform` | `Date` + almeno una tra `Cost`, `Impr.`, `Clicks`, `Conversions` | grafico time-series della schermata Campagne → export. **Account-level**: nessuna colonna campagna |
| Google Ads, campagne (periodo) | `google_campaign_period.path` + `window` | `Campaign status, Campaign, Cost, Installs, Conversions` | report Campagne. Le righe `Total: …` vengono scartate |
| AppsFlyer install giornalieri | `af_daily_installs[].path` + `platform` | `Media source, Date, Installs appsflyer` | dashboard AppsFlyer → widget colonne → export. **Un file per piattaforma**: la piattaforma non è nel file, la dichiari nel manifest |
| AppsFlyer partners report **giornaliero** | `af_partners_daily[].path` + `platform` + `timezone` | `Date, Media Source (pid), Campaign (c), Installs` + `<evento> (Unique users)` / `(Event counter)` + `Total Revenue` | Report → Partners con segmentazione **Giorno**. **Un file per piattaforma**: la piattaforma sta nel manifest, l'app id nel nome del download la dichiara |
| AppsFlyer partners report (periodo) | `af_partners_period.path` + `window` | `Media Source (pid), Campaign (c), Installs` + `<evento> (Unique users)` / `(Event counter)` / `(Sales in EUR)` | Report → Partners. Totali di periodo, nessuna colonna data. **Superato dal giornaliero**: opzionale |
| AppsFlyer af_purchase giornaliero | `af_daily_purchase_count.path` | `Date` + una colonna contenente `af_purchase` | dashboard → widget spline. Usato solo come cross-check, non entra nel join |
| AppsFlyer raw installs / eventi | `af_raw_installs[]`, `af_raw_events[]` | `Install Time, Media Source, Platform, Country Code, AppsFlyer ID` (+ `Event Time, Event Name, Event Revenue EUR` per gli eventi) | export raw. Con i permessi attuali copre **solo organic** |

## Autorità delle fonti

Sui canali paid l'export della piattaforma vince su AppsFlyer per **spend, impression, click e install**: è la fonte che misura la delivery, mentre AppsFlyer misura l'attribuzione e la sotto-conta. AppsFlyer resta l'unica fonte per **eventi, ricavi e crediti**, che la piattaforma non ha, e per l'**organic**, che non ha lato nativo. Ogni riga dichiara `installs_source`; l'interruttore è `native_is_source_of_truth` nel config.

## Eventi e ricavi: da dove arrivano (revisione 2026-08-03)

Il partners report giornaliero è la fonte di eventi e ricavi. Quando è presente **sostituisce
in blocco** gli altri due strati — raw export e trascrizione manuale — invece di affiancarli:
sommarli conterebbe due volte gli stessi utenti e mischierebbe due basi temporali.

Le sue righe stanno su **activity date**, come il resto della tabella. Verificato contro
l'export dashboard activity-days: 197 contro 200 registrazioni su cinque settimane, con
scarti giornalieri di ±1-2 che si alternano di segno — è lo scarto di fuso tra i due file
piattaforma, non una base diversa. Le trascrizioni che sostituisce stavano invece su
attribution date, quindi con questo cambio `cost_per_credit_used` smette di mescolare basi.

Le tre sorgenti manuali (`manual_cost`, `manual_events`, `manual_revenue`) restano supportate
ma sono **obsolete**: l'export Apple raggiunge ormai `date_end` da solo, e il partners
giornaliero copre eventi e ricavi. Nessun run nuovo dovrebbe averne bisogno.

## `appsflyer_start`

Data dichiarata (oggi `2026-06-29`, primo install registrato) prima della quale AppsFlyer non misurava. Le righe
precedenti escono con install attribuiti ed eventi a `None` e flag `before_appsflyer_start`:
sono **assenza di misura**, non giorni a zero. Lo spend nativo di quei giorni resta, perché
Apple li misurava eccome. Senza questa dichiarazione un export chiesto da maggio disegnerebbe
due mesi di zeri veri sulla dashboard.

## Regole trasversali

- **Piattaforma dichiarata, mai inferita.** Apple è marcata `ios` dal parser; per Google e per gli export AppsFlyer la piattaforma sta nel manifest. Nessuna regex sul nome campagna: una rinomina sposterebbe lo spend in silenzio.
- **Alias campagna.** AppsFlyer riporta la stessa campagna Apple sia come ID (`2143765178`) sia come nome (`EDL - Search Results`). L'alias viene costruito automaticamente dal preambolo Apple; `campaign_aliases` nel manifest serve per i casi che restano.
- **Timezone.** Ogni sorgente dichiara il proprio `timezone` nel manifest a scopo di verità, non di conversione. Se divergono, la pipeline emette `timezone_mismatch` nelle note e lascia le righe dove sono.
- **Valuta.** Solo EUR; un manifest con un'altra valuta si ferma con `InputError`.
- **Deduplica.** File con hash identico vengono saltati e contati. I record raw sono deduplicati su `(AppsFlyer ID, Event Time, Event Name, Event Revenue EUR)` — la data da sola scarterebbe eventi legittimi ripetuti nello stesso giorno.
- **Scope.** `scope.countries` (default `FR`) e `scope.platforms` (`ios`, `android`) filtrano solo i record raw user-level; le righe fuori scope sono contate, non nascoste.
- **Catalogo acquisti.** EUR 4,99 = 1 credito, 19,99 = 5. Un prezzo fuori catalogo preserva il ricavo, mette i crediti a `None` e alza `catalogue_mismatch`: mai indovinare.
