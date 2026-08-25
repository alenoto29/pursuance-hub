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

## Stato verificato

L'ultimo output locale è stato generato il 24 agosto con dati fino al 23 agosto. Al triage
del 25 agosto è quindi indietro di un giorno chiuso e va aggiornato prima di essere usato
come fotografia corrente.

- 279 righe dopo la pulizia di 8 sentinel AppsFlyer; chiave analitica senza duplicati.
- Nessun valore negativo, click superiore alle impression o utenti unici superiori agli
  eventi.
- 51 test verdi dopo i fix del triage.
- Ultimi 30 giorni dell'output: €1.772,95 spend paid, 797 paid install, Paid CPI €2,22,
  83 inventory unit e 62 daily-unique inventory users. I due costi risultano quindi
  €21,36/unità e €28,60/daily-unique user con tutte le source attive.
- Apple Ads e Google Ads hanno spend, impression, click e delivery giornalieri.
- Meta ha solo spend: impression, click e install nativi sono `not_available`.
- Google Play: il file presente in Downloads contiene **Unique user install clicks**, non
  impression. Non entra nel grafico.
- App Store: le impression sono esportabili da App Store Connect Analytics, ma il file non
  è stato fornito.
- AppsFlyer Partners daily copre eventi e ricavi paid + organic su activity date.
- Timezone non allineati: Apple/Google/widget AppsFlyer in UTC; Partners iOS in
  Europe/Paris e Android in UTC. La pipeline dichiara il mismatch e non sposta le righe.

## Source of truth

| Metrica | Fonte autorevole | Stato / limite |
|---|---|---|
| Apple spend, impression, click, install | Apple Ads campaign daily export | disponibile, campagna × giorno |
| Google spend, impression, click | Google Ads native export | disponibile, piattaforma × giorno; non campagna × giorno |
| Google install | `Installs` nativo; se assente, intero ricostruito da `Cost / Cost per Install` | riconciliato col totale `Installs` del report campagne; **mai** usare `Conversions` |
| Meta spend | Meta Ads Manager, file manuale con provenienza | disponibile; Android contiene un residuo manuale dichiarato |
| Meta impression/click/install | Meta Ads Manager | non disponibile nel file corrente |
| Google Play impression | Play Console → Statistics → `Total impressions` | non disponibile; install clicks/visitors non sono sostituti |
| App Store impression | App Store Connect Analytics → Impressions | esportabile, non ancora fornita |
| Install attribuiti | AppsFlyer widget daily installs | disponibile; Partners daily è fallback esplicito |
| Registrazioni, inventory, purchase, ricavi | AppsFlyer Partners daily | paid + organic, activity date |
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

- `Paid CPI = spend paid / install nativi paid`. Sotto 3 install il dashboard lo nasconde.
- `Cost / inventory unit = spend paid / credit_used_events`.
- `Cost / daily-unique inventory user = spend paid / credit_used_users`.
- Gli unique users sono unici **nel singolo giorno**. Su 7/30/90 giorni il denominatore è
  la somma dei daily uniques, non persone deduplicate sull'intero periodo.
- Le due metriche inventory usano solo la finestra coperta dagli eventi. Se lo spend
  selezionato esce dalla copertura, il totale è `—`, non un rapporto parziale.
- Con più source attive, il numeratore è lo spend delle source paid attive e il denominatore
  include le inventory di tutte le source attive, Organic compreso. Isolare una source dal
  filtro produce il costo attribuito a quella source.
- `Install → inventory conversion = daily-unique inventory users / AppsFlyer installs`:
  stessa base di attribuzione, non install nativi.
- `ROI activity = (paid revenue + Organic revenue - paid spend) / paid spend`. Non è ROI
  di coorte né incrementality; revenue è gross e non include fee, refund, tax o costi variabili.
- `None` significa non misurato; `0` significa misurato zero. Non convertirli mai.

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

1. Scaricare e validare il report **Total impressions** da Google Play Statistics.
2. Scaricare e validare **Impressions** da App Store Connect Analytics.
3. Sostituire il Meta spend-only con export giornaliero contenente impression, click e
   install nativi.
4. Allineare il timezone Partners Android a Europe/Paris.
5. Collegare Product/BI per inventari reali, origine credito e ruolo; fino ad allora
   `credit_used` AppsFlyer è un osservato parziale.
