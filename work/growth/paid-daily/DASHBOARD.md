# Paid EDL dashboard — memoria canonica

**Ultimo triage completo:** 2026-08-25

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
| App Store impression | App Store Connect Analytics → Impressions | disponibile fino al 23 agosto |
| Install attribuiti | AppsFlyer widget daily installs | disponibile; Partners daily è fallback esplicito |
| Registrazioni, inventory, purchase, ricavi | AppsFlyer Partners daily | paid + organic, activity date |
| Credit used osservati | AppsFlyer widget source × activity date | solo controllo di copertura contro BigQuery; le source non entrano nel modello |
| Inventory create/signed e first-time signed users | BigQuery `bq_inventories` | inventory deduplicate per ID; owner contato una volta sulla prima firma; nessuna attribution source/platform |
| Organic | AppsFlyer | nessuna controparte nativa |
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

## File che contano

| File | Responsabilità |
|---|---|
| `DASHBOARD.md` | questa memoria: obiettivi, verità, stato e regole |
| `paid_daily.py` | parser, join, formule, output e shell HTML |
| `dashboard.js` | filtri, aggregazioni e grafici browser |
| `references/input-contracts.md` | schema e autorità degli input |
| `references/output-schema.md` | colonne e semantica degli output |
| `skills/paid-daily-update/SKILL.md` | download → classify → test → pipeline → deploy → Access gate |
| `tests/test_pipeline.py` | regressioni numeriche, privacy e HTML |

`outputs/`, `.tmp/`, `.wrangler/` ed export sono locali e gitignored. Non editare mai
`outputs/dashboard.html`: si rigenera. `static/cohort.html` e
`static/funnel-by-source.html` sono pagine separate e non condividono automaticamente la
freschezza della dashboard giornaliera.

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
