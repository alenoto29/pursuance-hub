---
name: paid-daily-update
description: Aggiorna end-to-end la dashboard paid EDL Francia — classifica gli export appena scaricati, genera il manifest, gira la pipeline, rigenera l'HTML e deploya su Cloudflare Pages. Trigger "aggiorna la dash paid", "/paid-daily-update". Alessandro scarica e basta, la skill fa il resto.
---

# paid-daily-update

## Intent

Alessandro scarica gli export dei tre tool (Apple Ads, Google Ads, AppsFlyer) in
`~/Downloads` e dice il trigger. Da lì fino
all'URL Cloudflare aggiornato non tocca più niente.

Sostituisce il runbook manuale che stava in `paid-daily/CLAUDE.md`: rinominare i
file a mano, scrivere il manifest a mano, ricopiare l'output e riapplicare il badge
con tre patch testuali. Tutto quello è sparito.

Non copre `paid-profitability/` (progetto sorello, ragiona per coorte) e non
inventa dati: se un export manca, si ferma.

## Gotchas

- **Export recenti non contengono tutto lo storico.** Il classifier non fa merge:
  prima di sovrascrivere il manifest seguire [incremental-refresh.md](references/incremental-refresh.md)
  se le finestre sono parziali, Meta è in pausa o Downloads contiene più run.
- **Daily report non significa Partners completo.** Un report AppsFlyer con install
  ma senza eventi/ricavi non può sostituire il Partners giornaliero, anche se più recente.
- **Device impressions non è Total impressions.** Play può offrire Device/User:
  usare Device nella serie dedicata, preservare Total storico, non sommare utenti o
  dispositivi unici tra traffic source. Week/Month di Device misura device-days.

- **Il file rinominato perde la finestra.** `af_partners_period` non ha colonne
  data: la sua finestra vive solo nel nome del download. Se Alessandro lo rinomina,
  la skill non può recuperarla → chiedere e passare `--partners-window START:END`.
  Mai dedurla da un altro export: sposta silenziosamente `cost_per_credit_used`.
- **Google esporta per campagna, non per account.** Il grafico time-series non ha
  colonna campagna: con un filtro attivo esce un file che sembra account-level e copre
  una campagna sola. Successo il 2026-08-10: un export filtrato su `EDL- IOS` ha fatto
  sparire `EDL- Playstore` dalla dashboard senza che niente lo dichiarasse. Da qui i sei
  file Google, tre per piattaforma, con la **stessa finestra**: il classifier abbina i
  grafici alla piattaforma confrontando i totali col report campagne, e un grafico che
  non combacia viene rifiutato.
- **Due coppie di file sono indistinguibili dall'header.** Gli install giornalieri
  iOS/Android e i due raw export condividono lo schema. Li separa il contenuto
  (`Apple Search Ads` vs `googleadwords_int`; `Event Name` = `install` vs eventi).
  Se il contenuto non basta → chiedere, mai tirare a indovinare.
- **Eventi e revenue manuali sono obsolete dal 2026-08-03.** L'export Apple raggiunge
  `date_end` da solo e il partners report giornaliero copre eventi e ricavi. `manual_cost`
  porta il CSV giornaliero Meta iOS nella forma canonica, con provenienza esplicita.
- **Google Ads può comparire nell'export install iOS.** Apple + Google nello stesso widget
  identifica l'app iOS, non un export all-platform. Apple rende la piattaforma univoca;
  Google senza Apple identifica Android.
- **Il partners giornaliero sostituisce in blocco gli altri strati di eventi**, non li
  affianca: sommarlo al raw export o alle trascrizioni conterebbe due volte gli stessi
  utenti e mischierebbe activity date con attribution date.
- **Il fuso del partners report è un'impostazione dell'app**, non del dialogo di export:
  oggi iOS è Europe/Paris e Android UTC. Non è risolvibile riscaricando.
- **Le finestre di periodo disallineate non sono un dettaglio.** Se partners report
  e Google campaign report coprono range diversi, i loro totali non sono
  confrontabili: lo script stampa `WARNING`, va riportato ad Alessandro.
- **Il gate Access non è opzionale.** Un `HTTP 200` su dominio o URL tecnico
  significa dashboard pubblica: non dichiarare il link condivisibile.
- **Nel repo solo aggregati.** Qualsiasi export con una colonna identificativa
  (email, nome, indirizzo, AppsFlyer ID) vive in `~/paid-daily-exports/`, mai nel
  repo. `privacy_scan()` difende gli output, non gli input.
- **BigQuery inventory è required dal 2026-08-25.** Il CSV resta fuori dal repo e
  alimenta i conteggi product-wide e la riconciliazione degli estimated credit used.
- **Google `Conversions` non sono install.** Su Android includono anche le in-app
  actions. Il parser usa `Installs` o l'intero implicito da `Cost / Install`; il
  classifier riconcilia il totale col report campagne e blocca un mismatch.
- **Le store impression hanno nomi precisi.** Google Play `Total impressions` e App
  Store `Impressions` sono accettate; install clicks, visitors e page views non sono
  sostituti. Dal 2026-08-25 Play, App Store, Meta native e BigQuery inventory sono required.
- **BigQuery inventory è una snapshot history.** Deduplicare per `id`: created sul primo
  `created_at`, signed sul primo `status=finalized` usando `updated_at`. Mai esportare ID.
- **La pagina coorte è uno snapshot statico.** `static/cohort.html` è mantenuto a
  mano e copiato senza trasformazioni in `outputs/cohort.html` durante il render.
- **Bozze senza owner non sono inventory create.** Dal 2026-10-19 BigQuery ha ~100/giorno
  draft con `owner_id` NULL: il parser le esclude da created (anche per campagna). Se un
  giorno una di queste viene finalizzata, il parser si ferma (`without owner_id`): chiedere.
  Regressione: `test_product_inventory_skips_never_owned_drafts_in_created`.
  La data dello snapshot deve restare visibile: non presentarla come aggiornata
  insieme alla dashboard giornaliera.

## Runtime Rules

1. Non rinominare mai gli export: la classificazione è per contenuto, i nomi
   servono a leggere le finestre.
2. Manca una sorgente richiesta anche negli archivi autorizzati → fermarsi e nominarla.
   Distinguere una sorgente assente da una serie storica con copertura dichiarata.
3. Ambiguità irrisolta → chiedere ad Alessandro. Mai scegliere in silenzio.
4. `run_date` = oggi, `date_end` = ieri, salvo istruzione esplicita.
5. Export raw e file con PII non entrano nel repo, in nessun caso.
6. Deploy solo sul progetto Pages esistente `paid-daily-edl-fr`, branch `main`.
   Niente progetti nuovi, niente modifiche alle policy Access.
7. Dopo il deploy verificare `302` verso `cloudflareaccess.com` su **entrambi**
   gli URL (dominio stabile e URL tecnico del deployment).
8. Non committare `.tmp/`, `outputs/`, `.wrangler/` né gli export.

## Test Prompt

> Ho scaricato tutto, aggiorna la dash paid

Atteso: report di classificazione 17/17 fonti core, manifest scritto, test verdi, pipeline
completa, deploy delle tre pagine, sei `302`, riepilogo col delta contro il run precedente.

> Caso incrementale: ho scaricato agosto–ieri, Meta è in pausa e Play offre Device
> impressions. Atteso: storico preservato fuori dalle nuove finestre, Partners
> completo selezionato, Meta storica dichiarata, Device distinto da Total, nessun
> raddoppio di eventi/dispositivi e slide PPC coerente con il nuovo run.

## Input

Gli export in `~/Downloads`, scaricati secondo
[`references/export-checklist.md`](references/export-checklist.md) — 17 fonti core, nomi
originali. Periodo `2026-05-01 → ieri` per Apple e Google, `2026-06-29 → ieri` per
AppsFlyer (prima non misurava: `appsflyer_start` nel config difende la distinzione).
Se Alessandro sceglie le finestre dei download, non chiedere di riesportare tutto:
seguire [aggiornamento incrementale](references/incremental-refresh.md).
Device impressions Play è una sorgente aggiuntiva distinta, se disponibile.

## Workflow

### 1. Classificare e generare il manifest

Verificare prima se è un run incrementale; salvare il manifest precedente prima di
sovrascriverlo e seguire [incremental-refresh.md](references/incremental-refresh.md).

```bash
cd work/growth/paid-daily
python3 skills/paid-daily-update/scripts/classify_exports.py --from ~/Downloads
```

Lo script riconosce ogni CSV dalla firma, archivia in
`~/paid-daily-exports/<oggi>/` coi nomi canonici e scrive
`.tmp/manifest.local.json`.

Esce `1` e non scrive niente se manca una sorgente richiesta o se resta
un'ambiguità. In quel caso: riportare ad Alessandro **quale** file manca o quale
coppia non si distingue, e fermarsi.

Leggere l'output: `[skip]` = export scaricato ma non usato dalla pipeline (normale),
`[????]` = file non riconosciuto (segnalarlo, potrebbe essere un export nuovo),
`WARNING` sulle finestre = da riportare.

### 2. Test e pipeline

```bash
python3 -m pytest tests/
python3 run_all.py --config .tmp/manifest.local.json
```

Test rossi → fermarsi. La pipeline deve arrivare a `stage_render: ok` e produrre
`outputs/dashboard.html` col badge già dentro (`<p class='updated'>`) e
`outputs/cohort.html` identico allo snapshot statico versionato.

### 3. Deploy

```bash
mkdir -p .tmp/cloudflare-upload
cp outputs/dashboard.html .tmp/cloudflare-upload/index.html
cp outputs/cohort.html .tmp/cloudflare-upload/cohort.html
cp outputs/funnel-by-source.html .tmp/cloudflare-upload/funnel-by-source.html
diff -q outputs/dashboard.html .tmp/cloudflare-upload/index.html   # deve essere identico
diff -q outputs/cohort.html .tmp/cloudflare-upload/cohort.html     # deve essere identico
diff -q outputs/funnel-by-source.html .tmp/cloudflare-upload/funnel-by-source.html
npx --yes wrangler@latest pages deploy .tmp/cloudflare-upload \
  --project-name paid-daily-edl-fr --branch main
```

Il badge sta nel generatore: la copia di upload è **identica** all'output. Se il
diff non è vuoto, qualcosa ha patchato la staging copy — indagare, non deployare.

### 4. Gate Access

```bash
curl -sSI --max-time 15 https://paid-daily-edl-fr.pages.dev/
curl -sSI --max-time 15 https://paid-daily-edl-fr.pages.dev/cohort.html
curl -sSI --max-time 15 https://paid-daily-edl-fr.pages.dev/funnel-by-source.html
curl -sSI --max-time 15 https://<deployment-id>.paid-daily-edl-fr.pages.dev/
curl -sSI --max-time 15 https://<deployment-id>.paid-daily-edl-fr.pages.dev/cohort.html
curl -sSI --max-time 15 https://<deployment-id>.paid-daily-edl-fr.pages.dev/funnel-by-source.html
```

Tutti e sei `HTTP 302` con `Location` verso `cloudflareaccess.com`. Un `200` è un
blocco: non condividere il link.

### 5. Riepilogo

```bash
python3 skills/paid-daily-update/scripts/run_delta.py
```

Riportare ad Alessandro: URL stabile, giorni nuovi, valori cambiati su giorni già
esistenti (Apple settla lo spend in ritardo, è atteso), e se il run ha usato una
delle tre sorgenti manuali obsolete.

## Output

- `~/paid-daily-exports/<oggi>/` — export archiviati coi nomi canonici
- `.tmp/manifest.local.json` — manifest generato
- `outputs/dashboard.html`, `daily_latest.csv`, `daily_<run-date>.csv`,
  `period_campaign.csv`, `daily_latest.json`, `cohort.html`
- deploy live su `https://paid-daily-edl-fr.pages.dev/`
- riepilogo in chat con il delta

## QA Gates

| Gate | Come si verifica |
|---|---|
| 17/17 sorgenti richieste | report dello script, nessun `[MISS]` |
| Google separato per piattaforma | un `google_campaign_period_ios` e un `_android`, con la campagna attesa dentro |
| Nessuna ambiguità aperta | nessun `[ASK ]` nel report |
| Finestre allineate | nessun `WARNING` sulle finestre, o riportato |
| Test verdi | `pytest` esce `0` |
| Badge nel generatore | `<p class='updated'>` presente in `outputs/dashboard.html` |
| Snapshot coorte esplicito | data visibile + dichiarazione “not refreshed daily” in `outputs/cohort.html` |
| Upload = output | tutti e tre i `diff -q` vuoti |
| Access attivo | `302` sulle tre pagine, per dominio stabile e URL tecnico |
| Repo pulito | `git status --short` senza export, `.tmp/`, `outputs/` |

## Configurazione Cloudflare da preservare

- Pages project `paid-daily-edl-fr`, production branch `main`
- Applicazioni Access: `paid-daily-edl-fr.pages.dev` e `*.paid-daily-edl-fr.pages.dev`
- Policy `Paid Daily viewers`, identity provider One-time PIN
- L'allowlist vive in Cloudflare ed è la fonte autorevole: non duplicarla qui

Le impostazioni Access persistono tra i deploy: un run normale non richiede click
nella dashboard Cloudflare.
