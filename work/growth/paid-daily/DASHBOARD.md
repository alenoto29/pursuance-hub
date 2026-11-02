# Paid EDL dashboard — memoria canonica

**Ultimo audit completo:** 2026-10-06

**Mercato:** Francia · iOS + Android · EUR

**Dashboard live:** `paid-daily-edl-fr.pages.dev` dietro Cloudflare Access
**Regola:** leggere questo file prima di qualsiasi modifica alla dashboard o ai suoi dati.

Fonte: dialogo diretto con Alessandro del 2026-08-25, codice e output della pipeline
verificati nello stesso giorno. Le definizioni delle piattaforme sono confermate dalle
documentazioni ufficiali linkate sotto.

## Obiettivo

Una dashboard operativa e spiegabile per capire cosa è successo nell'acquisizione App
EDL, giorno per giorno. Deve consentire ad Alessandro di risalire da ogni numero alla sua
fonte e formula. Non misura causalità, incrementality o profittabilità di coorte e non
emette verdetti `scale/test/hold`.

## Aggiornamento 2026-09-07

Dati giornalieri fino al 6 settembre. Nuovi export sostituiscono le finestre coperte,
conservando lo storico delle sorgenti precedenti fuori da esse. Partners Android
completo selezionato: il report acquisition daily senza eventi non è una fonte per
registrazioni/ricavi. Meta resta in pausa (confermato da Alessandro), storico conservato.

Play Device impressions entra come reach distinta, con componenti traffic source
separate; mai sommate come totale univoco. Device copre fino al 1° settembre.
Week/Month = device-days. Total impressions
storico resta disponibile fino al 21 agosto, App Store impression fino al 5 settembre.
Le pagine statiche coorte/funnel mantengono le rispettive date di snapshot.

La procedura per finestre parziali è in
`skills/paid-daily-update/references/incremental-refresh.md`. Il classifier non
implementa il merge storico: serve uno script deterministico con report per run.

## Aggiornamento 2026-10-06 — dati fino al 4 ottobre

Run del **6 ottobre**, dati fino al **4 ottobre incluso**. Pipeline e riconciliazione
Daily/funnel/coorte passate; **833 righe**, zero duplicati. Tre pagine pubblicate
su `a31477af.paid-daily-edl-fr.pages.dev` e dominio stabile, con sei redirect Access 302.

Google iOS è **invariato su richiesta esplicita dell'utente**: sorgenti native
archiviate fino al 20 settembre, campagna in pausa dal 18. Il report aggregato
successivo rettifica gli install da 147 a 150 sulla finestra dal 1 agosto; l'utente
accetta che i tre install non siano applicati. Non inventare date o misure dopo la
copertura conservata e non promuovere gli install AF tardivi a delivery nativa.

Correzioni implementate e verificate (104 test + browser Day/Week/Month/mobile):

- Apple supporta tutti gli export campagna daily; weekly e ad-group sono rifiutati.
  Campagne confermate: `EDL - Search Results` e `EDL - max click`.
- Una riga source-only di attribution non aggiunge install autorevoli quando il
  totale nativo è già presente su altre righe dello stesso source/day.
  Paid usa solo delivery nativa: se manca, `installs=None` e AF rimane attribution.
  Anche i 10 install Meta storici AF non sono presentati come delivery nativa.
- `appsflyer_sdk_test_int` esclusa su autorizzazione diretta dell'utente; Meta resta
  in pausa e la storia nativa/manuale non viene eliminata.
- Copertura eventi per metrica e piattaforma. Purchase assente da settembre resta
  unknown, anche se registrazioni/credit used sono misurati. Il costo registrazione
  usa la finestra dichiarata; ROI grafico/tabella usa i medesimi giorni revenue coperti.
- Crediti fuori catalogo/aggregati ambigui restano unknown, mai zero acquistato.
- Con utenti BigQuery, coorte/funnel sono generati dal medesimo run Daily e cutoff.
  Source funnel deriva da `daily_rows`; BQ true cohort è pooled senza attribution key.
  I bridge account spiegano le differenze fra product-wide e popolazione eleggibile.
  D7/D30 usa denominatori con follow-up sufficiente, senza proiettare contatori AF
  activity-date come se fossero coorti. Senza utenti BQ resta il fallback statico.
- L'utente conferma un acquisto €4,99 il 2 settembre e uno il 13 settembre: €9,98
  app-wide, piattaforma/source ancora non assegnate. Gli export AF recenti hanno
  revenue zero e non contengono colonne af_purchase. Mostrare la riconciliazione
  separata, senza aggiungere ricavi/eventi a source o ROI attribuiti.
- Nuovo App Store copre il 4 ottobre; Play Device termina al 2 ottobre. Play Total
  storico fino al 21 agosto resta distinto e non viene sostituito con Device.

BigQuery: dataset confermato dall'utente `souscritoo-1343.edl_tables`. Il nuovo
export inventory contiene 1.993 snapshot (1.471 ID), esattamente il controllo SQL;
utenti 1.574 snapshot (1.137 ID). La pipeline conserva anche gli snapshot degli
archivi precedenti. Lo schema non espone tabelle pagamento né attribution key;
`signatories.signed_at` è firma individuale, non inventory completato: manteniamo
la proxy `updated_at` del primo stato finalized con il relativo limite.

Checkpoint locali: `.tmp/audit-2026-10-06/` (audit, note e browser) e
`.tmp/refresh-2026-10-06/merge_refresh.py --keep-google-ios` (eccezione autorizzata;
senza flag resta il gate sui file iOS nuovi). QA numerica e browser in
`verify-run-results.json` e `browser-verify-results.json`.
Fonte: audit del codice/export e conferme dirette dell'utente il 6 ottobre.

Totali BQ al cutoff, riconciliati fra pagine: **1.449 inventory create, 586 firmate,
307 primi owner firmatari**. Popolazione coorte eleggibile: 1.031 registrati e 293
firmatari. Gli esclusi sono esplicitati nel bridge; D7 203/918, D30 192/698.
Il modello credit used riconcilia 478 signed BQ sulla finestra 24 luglio–4 ottobre,
contro 466 osservati AF. Queste stime non sono attribution user-level.

## Aggiornamento 2026-10-22 — costo per inventory per campagna

Spec chiusa con Alessandro (grill 2026-10-22). Nuova sezione Daily **Cost per inventory
by campaign**, sotto il pannello costi inventory. Fonte: colonne AppsFlyer di
`souscritoo-1343.edl_tables.preprocessed_edl_users` (`af_id, af_status, af_media_source,
af_campaign, af_install_time`), popolate di fatto dal **21 ottobre 2026** (1–19 ott: 3
utenti su 253 con af_id; 21 ott: 8 su 9). Valori osservati: `googleadwords_int` /
`EDL- Playstore`, `Apple Search Ads` / `EDL - max click` e `EDL - FR - Discovery`, Organic.

- Owner con `af_campaign` → **tutti** i suoi inventory. `cost / created` e `cost / signed`
  su activity date contro lo spend nativo degli stessi giorni. Niente coorte install (fase 2).
- Prima del 21 ottobre: `not_available`, mai 0, mai mescolato col modello per quota install.
- Apple = spend nativo campagna × giorno. Google = spend piattaforma × giorno assegnato
  alla campagna solo se il report campagne che copre il giorno ne mostra **una** con spend;
  altrimenti `None` + `multi_campaign_unsplit`. Google iOS e Meta in pausa.
- Join nomi via `campaign_key()` + alias, niente fuzzy: nome non riconosciuto →
  `campaign_unmatched`. `EDL - FR - Discovery` richiede il suo export Apple daily.
- Organic e `af_status` nullo in tabella separata, senza costo. Badge `af_id coverage`
  (% nuovi utenti con af_id nel range, product-wide), warning sotto l'80%.
- Privacy: af_id solo testato per presenza in ingest; nessun ID utente/device esce
  da `parse_campaign_attribution()`.

Stato al 22 ottobre: l'export users del 14 ottobre non ha colonne `af_*` e i dati finiscono
al 13 → la sezione mostra `not_available`. Serve riesportare users con la query in
`references/input-contracts.md` § Attribution AppsFlyer e un run con `date_end` ≥ 21 ottobre.
Test: `tests/test_campaign_inventory.py` (12). Fonte: dialogo con Alessandro e schema BQ
verificato il 2026-10-22.

## Stato verificato al 2026-08-25 (storico)

L'ultimo output locale è stato generato il 25 agosto con dati fino al 23 agosto, ultimo
giorno comune affidabile delle fonti core. Meta e BigQuery contengono anche il 24, ma non
vengono mostrati finché Apple/AppsFlyer non chiudono lo stesso giorno.

- 279 righe dopo la pulizia di 8 sentinel AppsFlyer; chiave analitica senza duplicati.
- Nessun valore negativo, click superiore alle impression o utenti unici superiori agli
  eventi.
- 58 test verdi dopo l'integrazione degli estimated credit used.
- Ultimi 30 giorni dell'output: €1.773,01 spend paid, 797 paid install, Paid CPI €2,22,
  124 inventory firmati e 76 utenti alla prima firma storica BigQuery. I due costi
  risultano quindi €14,30/signed inventory e €23,33/first-time signed user con tutte le
  source attive.
- Apple Ads, Google Ads e Meta iOS hanno spend, impression e click giornalieri nativi.
  Meta install resta `not_available`; il residuo Android del 29 luglio resta manuale.
- Google Play `Total impressions` è disponibile dal 27 maggio al 21 agosto. Il totale
  giornaliero somma `Google Play explore` + `Paid and direct`; 22–23 agosto restano gap.
- App Store `Impressions` è disponibile dal 26 maggio al 23 agosto.
- BigQuery inventory è disponibile fino al 23 agosto nel dashboard: 765 inventory create,
  236 signed e 150 owner alla prima firma complessivi; negli ultimi 30 giorni sono 295
  create, 124 signed e 76 owner alla prima firma.
- AppsFlyer Partners daily copre eventi e ricavi paid + organic su activity date.
- I due widget `credit_used` coprono 27 luglio–25 agosto. Sulla finestra comune con
  BigQuery fino al 23 agosto: 111 eventi osservati contro 117 inventory signed; il
  confronto misura una copertura del 94,9%, ma le source AppsFlyer non vengono usate per
  l'attribuzione modellata. Tutti i 117 inventory signed vengono ripartiti per quota
  install autorevole, con Meta esclusa.
- Timezone non allineati: Apple/Google/widget AppsFlyer in UTC; Partners iOS in
  Europe/Paris e Android in UTC. La pipeline dichiara il mismatch e non sposta le righe.

## Source of truth

| Metrica | Fonte autorevole | Stato / limite |
|---|---|---|
| Apple spend, impression, click, install | Apple Ads campaign daily export | disponibile, campagna × giorno |
| Google spend, impression, click | Google Ads native export | disponibile, piattaforma × giorno; non campagna × giorno |
| Google install | `Installs` nativo; se assente, intero ricostruito da `Cost / Cost per Install` | riconciliato col totale `Installs` del report campagne; **mai** usare `Conversions` |
| Meta spend/impression/click | Meta Ads Manager native daily export | disponibile su iOS dal 29 luglio; righe device aggregate a campagna × giorno; Android contiene un residuo manuale dichiarato |
| Meta install | Meta Ads Manager | non disponibile: `Results` ha indicator vuoto e non viene interpretato |
| Google Play impression | Play Console → Statistics → `Total impressions` | disponibile fino al 21 agosto; somma delle componenti traffic-source |
| App Store impression | App Store Connect Analytics → Impressions | disponibile fino al 4 ottobre; Play Device separato fino al 2 ottobre |
| Install attribuiti | AppsFlyer widget daily installs | disponibile; Partners daily è fallback esplicito |
| Registrazioni, inventory, purchase, ricavi | AppsFlyer Partners daily | paid + organic, activity date |
| Credit used osservati | AppsFlyer widget source × activity date | solo controllo di copertura contro BigQuery; le source non entrano nel modello |
| Inventory create/signed e first-time signed users | BigQuery `bq_inventories` | inventory deduplicate per ID; owner contato una volta sulla prima firma; nessuna attribution source/platform |
| Organic | AppsFlyer | nessuna controparte nativa |
| Campagna AppsFlyer per utente/owner | BigQuery `preprocessed_edl_users.af_*` | dal 2026-10-21; prima `not_available`; solo aggregati per giorno × campagna |
| Crediti Product/BI, origine credito, ruolo | Product/BI | fuori pipeline; AppsFlyer sottostima e non distingue welcome/referral/purchased |

Riferimenti ufficiali per le store impression:

- Google Play definisce `Total impressions` come tutte le volte in cui l'app è stata vista
  su Google Play e consente l'export CSV dalla pagina Statistics:
  <https://support.google.com/googleplay/android-developer/answer/139628>
- Apple offre impression, product-page views e taps tramite App Store Connect Analytics e
  Analytics Reports API:
  <https://developer.apple.com/help/app-store-connect-analytics/overview/analytics-reports-api/>

## Formule da non confondere

- I filtri Source sono multi-select senza modificatori da tastiera: con tutte le source
  attive, il primo click ne isola una; i click successivi aggiungono o rimuovono source.
  Ricliccare l'unica source rimasta ripristina tutte.

- `Paid CPI = spend paid / install nativi paid`. Sotto 3 install il dashboard lo nasconde.
- `Cost / registration = spend paid / registration users paid`, sulla sola finestra in
  cui le registrazioni AppsFlyer sono misurate. Risponde ai filtri data, source e platform;
  Week/Month dividono le somme del periodo, non medie giornaliere.
- `Cost / signed inventory = spend paid / inventories_signed`.
- `Cost / first-time signed user = spend paid / first_time_signed_users`.
- Un `owner_id` entra in `first_time_signed_users` una sola volta sull'intera storia, nel
  giorno del suo primo inventory con `status=finalized`. Firme successive dello stesso
  owner non aumentano mai il denominatore.
- Le due metriche costi usano solo la finestra coperta dagli inventory BigQuery.
- Per entrambi i costi, numeratore e denominatori ignorano i filtri source/platform: senza
  attribution BigQuery, dividere il costo di un canale per inventory totali sarebbe falso.
  Restano attivi solo data e grana. Nella tabella per source i rapporti compaiono solo
  nella riga Total e restano invariati quando si isola un canale o una piattaforma.
- `Install → inventory conversion = daily-unique inventory users / AppsFlyer installs`:
  stessa base di attribuzione, non install nativi.
- `ROI activity = (paid revenue + Organic revenue - paid spend) / paid spend`. Non è ROI
  di coorte né incrementality; revenue è gross e non include fee, refund, tax o costi variabili.
- `None` significa non misurato; `0` significa misurato zero. Non convertirli mai.
- `Inventory created` = un ID contato una volta sulla sua data `created_at` più antica.
- `Inventory signed` = un ID contato una volta sul primo snapshot `status=finalized`,
  usando il relativo `updated_at`. `signing` non significa firma completata; una successiva
  cancellazione non elimina l'evento storico.
- `First-time signed user` = un `owner_id` contato una volta sulla più antica firma
  `finalized` tra tutti i suoi inventory, usando il relativo `updated_at`.
  Fonte: dialogo diretto con Alessandro, confermato il 2026-08-25.
- Created/signed sono totali product-wide: rispondono al range e alla grana, ma non ai
  filtri source/platform perché il file BigQuery non contiene una attribution key.
- Nel grafico costi inventory non esiste un join utente→install: una firma entra nel
  giorno del primo snapshot `finalized` (`updated_at`) e viene confrontata con lo spend
  dello stesso bucket Day/Week/Month. Non viene riportata alla data di installazione.
- `Cost per modeled credit used` è una metrica separata e filtrabile. Sulla finestra
  comune AppsFlyer–BigQuery, ripartisce l'intero totale degli inventory signed BigQuery
  sulle celle giorno × piattaforma × source in proporzione agli install autorevoli. La
  source del `credit_used` AppsFlyer non entra nell'attribuzione: serve solo a misurare la
  copertura complessiva. Meta e `user_referral` ricevono stima zero. Le quote frazionarie
  non vengono arrotondate prima del rapporto; il profilo giornaliero modellato segue gli
  install, non l'activity date osservata dei credit used. Il pannello calcola e mostra il
  rapporto solo per le source paid; Organic ed email restano fuori dal grafico.

- `Cost / created inventory by campaign = spend nativo campagna / inventory create degli owner
  attribuiti a quella campagna`; `Cost / signed inventory by campaign` idem sul primo
  snapshot `finalized`. Somma di range (Source e Grain non si applicano), Platform sì;
  numeratore e denominatore solo sui giorni campagna con spend misurato.

## File che contano

| File | Responsabilità |
|---|---|
| `DASHBOARD.md` | questa memoria: obiettivi, verità, stato e regole |
| `paid_daily.py` | parser, join, formule, output e shell HTML |
| `dashboard.js` | filtri, aggregazioni e grafici browser |
| `cohort_report.py` | funnel dallo stesso daily_rows + coorti BQ e bridge popolazioni al cutoff |
| `references/input-contracts.md` | schema e autorità degli input |
| `references/output-schema.md` | colonne e semantica degli output |
| `skills/paid-daily-update/SKILL.md` | download → classify → test → pipeline → deploy → Access gate |
  Esclusi gli inventory senza `owner_id` in nessuno snapshot: dal 2026-10-19 arrivano
  ~100/giorno bozze mai finalizzate senza owner (probabile integrazione AppPro → EDL, non
  confermata). Non sono create da utenti: escluse anche dal costo per campagna. Deciso da
  Alessandro il 2026-11-02, allineato alla slide PPC weekly.
| `tests/test_pipeline.py` | regressioni numeriche, privacy e HTML |
| `tests/test_campaign_inventory.py` | attribution BQ per campagna: ingest, join spend, runtime JS |

`outputs/`, `.tmp/`, `.wrangler/` ed export sono locali e gitignored. Non editare mai
`outputs/dashboard.html`: si rigenera. `outputs/index.html` è un alias identico
per la navigazione locale delle tre pagine. `static/cohort.html` e
`static/funnel-by-source.html` restano solo fallback legacy quando manca product_users;
nel run corrente le due pagine sono generate dal medesimo cutoff della Daily.

## Protocollo per ogni modifica

1. Leggere questo file, `references/input-contracts.md` e il test vicino alla metrica.
2. Definire grana, numeratore, denominatore, finestra, source of truth e significato di
   `None`/`0` prima del codice.
3. Aggiornare parser/analisi in `paid_daily.py`, runtime in `dashboard.js`; mai l'output.
4. Aggiungere un test che fallisce sul bug o sulla nuova semantica.
5. Eseguire `python3 -m pytest tests/` e la pipeline completa col manifest locale.
6. Verificare HTML bilanciato, desktop/mobile, tooltip, filtri e privacy scan.
7. Aggiornare questo file se cambia una fonte, formula, copertura o limitazione.
8. Deploy solo tramite la skill; verificare i quattro redirect Cloudflare Access `302`.

## Debito aperto, in ordine

1. Estendere Google Play `Total impressions` oltre il 21 agosto nel prossimo refresh.
2. Aggiungere Meta install solo quando l'export espone un result indicator non ambiguo.
3. Automatizzare l'export BigQuery inventory e confermare il timezone dei timestamp.
4. Allineare il timezone Partners Android a Europe/Paris.
5. Collegare Product/BI per origine credito e ruolo; fino ad allora
   `credit_used` AppsFlyer è un osservato parziale.
6. Costo per inventory per campagna: riesportare users con colonne `af_*`; fase 2 =
   coorte install (`af_install_time`); adset/keyword dipendono da data engineering.
