# Checklist export — paid-daily

Cosa scaricare per aggiornare la dashboard. **17 fonti obbligatorie**: 13 acquisition/event
core, 3 delivery/store-impression e 1 BigQuery inventory. Zero CSV scritti a mano.

Revisione 2026-08-10: Google va scaricato **per piattaforma**, tre file per iOS e tre per
Android — un export non filtrato non separa le due campagne, uno filtrato male ne fa
sparire una intera senza che nulla lo dichiari.

Revisione 2026-08-03: il partners report giornaliero ha sostituito sei export e tutte e tre
le sorgenti manuali. La lista precedente ne chiedeva 13, di cui 3 trascritti a mano.

Per update con finestre recenti, storico già archiviato o Meta in pausa, leggere
[incremental-refresh.md](incremental-refresh.md). Non serve riesportare tutto lo
storico se le sorgenti precedenti sono disponibili.

## Tre regole

1. **Non rinominare niente.** I nomi di download portano finestra, timezone e app id: sono
   l'unico posto dove quelle informazioni esistono.
2. **Periodo per gruppo** — non è più uno solo:
   - Apple Ads, Google Ads → `2026-05-01 → ieri` (Google: la stessa finestra su tutti e sei i file)
   - AppsFlyer → `2026-06-29 → ieri` (prima non misurava; chiedere maggio produrrebbe
     giorni a zero finto)
3. **Scarica in una sessione sola.** Google ristabilisce i costi a posteriori: due export
   presi a giorni di distanza si contraddicono sullo stesso giorno.

Butta tutto in `~/Downloads` e invoca la skill. Riconosce ogni file dal contenuto, archivia
in `~/paid-daily-exports/<oggi>/` e scrive il manifest.

## Apple Ads — 1 file

| # | Dove | Nota |
|---|---|---|
| 1 | Campagna `EDL - Search Results` → Report **per data** → CSV | livello **campagna**, non ad group |

Il report di ad group apre con la stessa riga `Campaign:` ma copre un solo ad group: la
skill lo riconosce e lo rifiuta. Apple settla lo spend con qualche giorno di ritardo — ora
l'export recupera i giorni arretrati da solo, non serve più trascriverli.

## Google Ads — 6 file (3 per piattaforma)

Filtra su **una campagna alla volta** — `EDL- IOS` per iOS, `EDL- Playstore` per Android —
e per ciascuna scarica questi tre:

| # | Dove | Come lo riconosco |
|---|---|---|
| 2, 5 | Campagne → grafico time-series → export | ha `Clicks`, **non** ha `Impr.` |
| 3, 6 | Stesso grafico, metriche cambiate → export | ha `Cost` **e** `Impr.` |
| 4, 7 | Report Campagne → export | riga 1 = `Campaign report`, **una sola campagna** |

Due export dello stesso grafico perché Google non dà click e impression insieme. Le altre
colonne possono variare liberamente: va bene anche un export con le sole `Date, Clicks`.

**Stessa finestra per tutti e sei.** I due grafici non dicono da soli a quale piattaforma
appartengono: la skill li abbina confrontando i loro totali con quelli del report campagne.
Finestre diverse fra grafico e report rompono il confronto e il file viene rifiutato.

Un report che elenca **entrambe** le campagne è account-level: viene rifiutato, perché lo
spend delle due piattaforme non sarebbe separabile.

## AppsFlyer — 6 file

| # | Dove | Nota |
|---|---|---|
| 5 | Dashboard → widget colonne `Media source × Date × Installs`, filtro **iOS** | |
| 6 | Stesso widget, filtro **Android** | |
| 7 | Report → Partners, segmentato per **Giorno**, app **iOS** | |
| 8 | Report → Partners, segmentato per **Giorno**, app **Android** | |
| 9 | Dashboard → widget `Media source × Date × credit_used`, metrica **event count**, filtro **iOS** | non unique users |
| 10 | Stesso widget, filtro **Android** | non unique users |

I file 7 e 8 sono il cuore del contratto nuovo: `Date × Media Source × Campaign` con
installs, utenti unici per evento e ricavi. Coprono paid **e** organic.

I file 9 e 10 alimentano il controllo di copertura del `Cost per modeled credit used`:
il totale osservato resta separato, ma le source AppsFlyer non entrano nell'attribuzione.
L'intero totale degli inventory signed BigQuery viene ripartito per quota install; Meta e
`user_referral` ricevono stima zero.

Tre trappole che la skill intercetta:

- **Non scaricare la versione install senza filtro piattaforma.** Stesso header dei filtrati,
  ma i totali sono la somma dei due (visto: 220 + 306 = 526). Viene rifiutata.
- **iOS e Android si distinguono dal contenuto**, non dall'header: il file iOS contiene
  `Apple Search Ads`, l'Android `googleadwords_int`. Se in un periodo nessun canale paid ha
  traffico, la skill te lo chiede.
- **Timezone**: nel partners report il fuso è un'impostazione **dell'app** in AppsFlyer, non
  del dialogo di export. Oggi iOS è `Europe/Paris` e Android `UTC`: la pipeline lo dichiara
  e alza `timezone_mismatch`. Costa ~2% del volume che scivola di un giorno. Si chiude
  allineando il fuso dell'app Android nelle settings AppsFlyer.

## Impression + inventory Product/BI — 4 file

| Fonte | Export corretto | Stato |
|---|---|---|
| Google Play Console | Statistics → `Total impressions`, oppure `Device impressions` se è la metrica disponibile → CSV giornaliero | Total e Device restano serie distinte. Le componenti Total sono additive; quelle Device restano separate per traffic source. `User impressions` non è un alias |
| App Store Connect | Analytics → `Impressions` → export giornaliero | il preambolo Name/Start/End è accettato |
| Meta Ads Manager | breakdown giornaliero + `Impression device`, spend, impression, link click | device aggregati a campagna × giorno; `Results` non vale come install senza indicator |
| BigQuery | export snapshot inventories con `id, owner_id, status, deleted, created_at, updated_at, processingDate` | resta fuori dal repo; ID usati solo per deduplica locale |
| BigQuery users | `SELECT DISTINCT id, email, role, created_at, updated_at, deleted_at, unlimited, processingDate, af_id, af_status, af_media_source, af_campaign, af_install_time, af_attribution_received_at FROM souscritoo-1343.edl_tables.preprocessed_edl_users` | fuori dal repo (PII + af_id device); senza colonne `af_*` la vista costo per inventory per campagna resta `not_available` |

I quattro sample sono stati validati il 25 agosto e sono required come sorgenti (anche
storiche, con copertura dichiarata e riuso autorizzato). Device Play è una sorgente
aggiuntiva, non sostituisce silenziosamente lo storico Total. Il classifier si ferma
se ne manca uno. Un file store che termina prima di `date_end` resta `STALE`: la serie
mostra un gap, non uno zero inventato.

## Non serve più

Erano nella lista fino al 2026-08-02, ora sono opzionali o inutili. Se li scarichi la skill
li segna `[opt ]` o `[skip]` e prosegue.

| Cosa | Perché non serve |
|---|---|
| `manual_apple_cost.csv` | l'export Apple arriva a `date_end` da solo |
| `manual_events.csv` | partners giornaliero, `<evento> (Unique users)` |
| `manual_revenue.csv` | partners giornaliero, `Total Revenue` |
| partners report di **periodo** | superato dal giornaliero |
| raw export organic (installs + eventi) | il partners giornaliero copre anche l'organic |
| spline `af_purchase` per data | era un cross-check |
| widget tabella `Media source × Campaign`, barre assisted installs | mai entrati nella pipeline |

## Se manca qualcosa

La skill **si ferma e ti dice quale file manca**. Non gira su dati parziali: una dashboard
senza `google_daily` mostra Android senza spend e sembra corretta.

Segnala inoltre, senza bloccare: export che si fermano prima di ieri (`STALE`), i due Google
di vintage diverso (`CONFLICT`), file dalla grana sbagliata (`[BAD ]`) ed export nuovi che
riconosce ma non sono ancora collegati alla pipeline (`[NEW ]`).
