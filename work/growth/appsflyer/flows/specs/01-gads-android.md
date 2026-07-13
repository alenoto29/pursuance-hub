# SPEC 01 — Google Ads × Android

Meta:
- OS: Android · Canale: Google Ads (Search, YouTube, Display, App Campaign/UAC)
- Tipo attribution: **deterministico pieno** (caso base, il più semplice dei 6)
- Gemello: 02-meta-android (stessa spina, dettagli diversi)
- Output file: `flows/01-gads-android.md`

## Fatti vincolati — viaggio dati

### Step 1 — Click
- User clicca ad su Google Search / YouTube / rete Display / Play Store (App Campaign).
- Google genera `gclid` (auto-tagging attivo) + campaign params.
- Google è SRN: il click-level raw resta dentro Google, non viene passato all'MMP come stream. Ma su Android c'è il ponte del referrer (step 2) che rende il flusso deterministico comunque.
- Dove lo vedi: Google Ads (click riportati), nient'altro ancora.
- Config: auto-tagging ON nell'account Google Ads (senza gclid tutto il ritorno offline di step 8 muore).

### Step 2 — Play Store (il ponte che iOS non ha)
- Redirect al Play Store. La **Play Install Referrer API** trasporta il referrer (gclid + campaign info) OLTRE l'install: il payload sopravvive e l'app lo legge al primo open.
- Questo è il motivo per cui Android è deterministico e iOS no: App Store non ha equivalente.
- Dove lo vedi: nessuna UI — meccanica invisibile, la vedi solo nell'esito (attribution step 4).
- Config: nessuna specifica (referrer Google è in chiaro, no decryption key — differenza vs Meta).

### Step 3 — Install + primo open
- AppsFlyer SDK: genera `appsflyer_id` (nasce QUI, primo open), legge GAID (disponibile di default, revocabile dall'utente nelle impostazioni Android) + install referrer.
- Dove lo vedi: AppsFlyer dashboard (install in near real-time), raw data export.
- Config: SDK AppsFlyer integrato + inizializzato al primo open.
- Nota futuro: Google Privacy Sandbox for Android punta a deprecare GAID nel tempo — non ancora operativo come rottura [DA VERIFICARE stato 2026 se serve data].

### Step 4 — Attribution (decisione)
- AppsFlyer matcha: install referrer (deterministico, priorità massima) → GAID match vs click self-reported Google → fallback probabilistico.
- Esito tipico qui: match referrer → `media_source = googleadwords_int` (nome storico integrazione), campaign, adset, user-level pieno.
- Dove lo vedi: AppsFlyer dashboard (Overview per aggregati, raw data / Export Data per user-level).
- Config: integrazione partner AppsFlyer ↔ Google Ads attiva (link customer ID; abilita anche cost data per ROAS).

### Step 5 — setCustomerUserId (la colla)
- Al login/signup backend: `setCustomerUserId(user_id)` → da qui `appsflyer_id ⇄ customer_user_id` viaggiano insieme in ogni evento e nel raw export.
- Rimando: a-to-z §3 (tabella ID) + §7 (join).
- Failure mode PORTANTE (vedi sotto).

### Step 6 — Eventi in-app
- Eventi di valore: `af_complete_registration`, `facture_chargee`, `devis_genere` (naming reale da definire col team — [DA VERIFICARE naming eventi papernest]).
- SDK → AppsFlyer → forwarding a Google via integrazione: le App Campaign ottimizzano su questi eventi (tROAS/tCPA), non solo su install.
- Dove lo vedi: AppsFlyer in-app events dashboard; Google Ads (conversioni importate/eventi app).
- Config: mapping eventi nella partner integration (quali eventi forwardare a Google + con che nome conversione).

### Step 7 — Contratto firmato
- Backend: user_id, valore €, offerta, data firma. PII resta interna.
- AppsFlyer non lo sa finché non glielo mandi (step 8).

### Step 8 — S2S ritorno (dove i gemelli divergono di più)
- (a) **AppsFlyer S2S event** `contratto_firmato` con appsflyer_id + customer_user_id + revenue → alimenta cohort LTV e SSOT.
- (b) **Google offline conversion import**: contratto caricato con `gclid` + timestamp del click originale → Google impara che quel click è finito in contratto (Search/YouTube). Per le App Campaign il segnale principale resta l'evento in-app forwardato (a), il gclid upload copre soprattutto flussi web/Search. [DA VERIFICARE: canale esatto Enhanced Conversions for Leads vs offline conversion import per il caso app-first papernest]
- Dove lo vedi: Google Ads → conversioni (colonna conv. importate); AppsFlyer cohort report.
- Config: offline conversion import attivo in Google Ads; pipeline backend → upload (batch o API).

### Step 9 — Warehouse (riga finale)
- Riga BigQuery esempio (stile a-to-z §7): `af-847 | marco_01 | googleadwords_int | fr_elec_search | android | 40€ | determ.`
- Caratteristica riconoscibile: install attribuito → media_source e campaign popolati dall'export (report non-organic; il raw dei non attribuiti può essere vuoto — si normalizza a `organic` in colonna derivata, a-to-z §7). Su Android il problema gap allocation non esiste.
- Config: AppsFlyer raw data export → BigQuery attivo.

## Failure modes

1. **Identity capture mancante** (né `setCustomerUserId` né cattura `getAppsFlyerUID()` dal backend) → identity bridge vuoto → contratto non collegabile all'install nel warehouse. NB: `setCustomerUserId` marca solo gli eventi dalla chiamata in poi; il retro-collegamento install→utente è compito del bridge first-party. (a-to-z §7 bridge, §12)
2. **Auto-tagging OFF** → niente gclid → offline conversion import impossibile → Google ottimizza cieco sul valore reale.
3. **Eventi non forwardati a Google** → App Campaign ottimizza su install anziché su valore → traffico basso-intent.

## Differenze vs gemello (02-meta-android)

- Referrer Google = in chiaro; referrer Meta = criptato (serve decryption key da Business Manager).
- Ritorno: Google = offline conversions con gclid; Meta = CAPI con hashed PII + event_id dedup + EMQ.
- Nessun equivalente Google del rischio doppio conteggio Pixel⇄CAPI (dedup Google è su gclid).

## View-through

Non applicabile come appendice separata (Android deterministico; view-through Google su Android esiste ma minore — data-driven attribution lo pesa dentro Google. Menzione in 1 frase, non sezione).

## Rimandi doc madre

- a-to-z §3 (ID), §5 (Google vs Meta), §6 (flusso completo), §7 (join), §12 (errori).
