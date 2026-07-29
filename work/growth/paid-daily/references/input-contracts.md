# Contratti di input

Ogni sorgente è dichiarata nel manifest (`--config`) con path assoluto fuori dal repo. Una sorgente assente è `not_available`, mai zero. Colonne richieste mancanti → `InputError` al primo stage, prima che venga prodotto un numero.

| Sorgente | Chiave manifest | Colonne richieste | Dove si prende |
|---|---|---|---|
| Apple Ads, giornaliero per campagna | `apple_daily.path` | preambolo `Campaign: <nome> (ID: <id>)` + header `Period Start, Spend, Impressions, Taps, Installs (Total)` | Apple Ads → Campagna → Report per data (CSV). ID e nome campagna vengono letti dal preambolo, non da una colonna |
| Google Ads, giornaliero | `google_daily.paths[]` + `platform` | `Date` + almeno una tra `Cost`, `Impr.`, `Clicks`, `Conversions` | grafico time-series della schermata Campagne → export. **Account-level**: nessuna colonna campagna |
| Google Ads, campagne (periodo) | `google_campaign_period.path` + `window` | `Campaign status, Campaign, Cost, Installs, Conversions` | report Campagne. Le righe `Total: …` vengono scartate |
| AppsFlyer install giornalieri | `af_daily_installs[].path` + `platform` | `Media source, Date, Installs appsflyer` | dashboard AppsFlyer → widget colonne → export. **Un file per piattaforma**: la piattaforma non è nel file, la dichiari nel manifest |
| AppsFlyer partners report | `af_partners_period.path` + `window` | `Media Source (pid), Campaign (c), Installs` + `<evento> (Unique users)` / `(Event counter)` / `(Sales in EUR)` | Report → Partners. Totali di periodo, nessuna colonna data |
| AppsFlyer af_purchase giornaliero | `af_daily_purchase_count.path` | `Date` + una colonna contenente `af_purchase` | dashboard → widget spline. Usato solo come cross-check, non entra nel join |
| AppsFlyer raw installs / eventi | `af_raw_installs[]`, `af_raw_events[]` | `Install Time, Media Source, Platform, Country Code, AppsFlyer ID` (+ `Event Time, Event Name, Event Revenue EUR` per gli eventi) | export raw. Con i permessi attuali copre **solo organic** |

## Autorità delle fonti

Sui canali paid l'export della piattaforma vince su AppsFlyer per **spend, impression, click e install**: è la fonte che misura la delivery, mentre AppsFlyer misura l'attribuzione e la sotto-conta. AppsFlyer resta l'unica fonte per **eventi, ricavi e crediti**, che la piattaforma non ha, e per l'**organic**, che non ha lato nativo. Ogni riga dichiara `installs_source`; l'interruttore è `native_is_source_of_truth` nel config.

## Regole trasversali

- **Piattaforma dichiarata, mai inferita.** Apple è marcata `ios` dal parser; per Google e per gli export AppsFlyer la piattaforma sta nel manifest. Nessuna regex sul nome campagna: una rinomina sposterebbe lo spend in silenzio.
- **Alias campagna.** AppsFlyer riporta la stessa campagna Apple sia come ID (`2143765178`) sia come nome (`EDL - Search Results`). L'alias viene costruito automaticamente dal preambolo Apple; `campaign_aliases` nel manifest serve per i casi che restano.
- **Timezone.** Ogni sorgente dichiara il proprio `timezone` nel manifest a scopo di verità, non di conversione. Se divergono, la pipeline emette `timezone_mismatch` nelle note e lascia le righe dove sono.
- **Valuta.** Solo EUR; un manifest con un'altra valuta si ferma con `InputError`.
- **Deduplica.** File con hash identico vengono saltati e contati. I record raw sono deduplicati su `(AppsFlyer ID, Event Time, Event Name, Event Revenue EUR)` — la data da sola scarterebbe eventi legittimi ripetuti nello stesso giorno.
- **Scope.** `scope.countries` (default `FR`) e `scope.platforms` (`ios`, `android`) filtrano solo i record raw user-level; le righe fuori scope sono contate, non nascoste.
- **Catalogo acquisti.** EUR 4,99 = 1 credito, 19,99 = 5. Un prezzo fuori catalogo preserva il ricavo, mette i crediti a `None` e alza `catalogue_mismatch`: mai indovinare.
