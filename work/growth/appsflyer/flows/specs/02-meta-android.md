# SPEC 02 — Meta × Android

Meta:
- OS: Android · Canale: Meta (Facebook/Instagram feed, reel, stories, Audience Network)
- Tipo attribution: **deterministico pieno** (con un gradino in più: referrer criptato)
- Gemello: 01-gads-android
- Output file: `flows/02-meta-android.md`

## Fatti vincolati — viaggio dati

### Step 1 — Click
- User clicca ad in FB/IG. Meta genera `fbclid`; `fbp`/`fbc` sono cookie Pixel (rilevanti sul web, meno nel flusso app puro — citarli come contesto, rimando a-to-z §5).
- Meta è SRN: click-level raw resta dentro Meta. Su Android il ponte è il referrer criptato (step 2).
- Dove lo vedi: Meta Ads Manager (click).
- Config: nessuna a questo step.

### Step 2 — Play Store (referrer criptato — LA differenza vs Google)
- Meta inserisce nel Play Install Referrer un payload **criptato** con i dati click-level.
- AppsFlyer lo decripta SOLO se hai configurato la **decryption key** (si genera in Meta: app settings / Business Manager) dentro la partner integration AppsFlyer↔Meta.
- Con key: attribution deterministica click-level via referrer. Senza key: si degrada a self-report Meta (match GAID via claim Meta, granularità peggiore).
- Dove lo vedi: esito in AppsFlyer (step 4); la key si gestisce in Meta app settings + AppsFlyer partner config.
- Config: **decryption key installata** — il gradino che Google non ha.

### Step 3 — Install + primo open
- Identico a 01: `appsflyer_id` nasce, GAID letto, referrer letto (e decriptato).
- Config: SDK AppsFlyer.

### Step 4 — Attribution
- Priorità: referrer Meta decriptato (deterministico) → GAID match su claim self-report Meta → probabilistico.
- Esito: `media_source = Facebook Ads` (o naming integrazione corrente [DA VERIFICARE naming esatto media_source Meta in raw export]), campaign/adset/ad user-level.
- Dove lo vedi: AppsFlyer dashboard + raw export.
- Config: partner integration AppsFlyer↔Meta attiva (+ cost data; richiede anche accettazione Advanced Mobile Measurement ToS di Meta per il user-level [DA VERIFICARE stato AMM ToS 2026]).

### Step 5 — setCustomerUserId
- Identico a 01 (colla, a-to-z §3/§7). Failure mode portante identico.

### Step 6 — Eventi in-app
- Eventi → AppsFlyer → forwarding a Meta (App Events). Meta li usa per ottimizzare delivery (Advantage+ app campaigns).
- **Dedup `event_id`**: se lo stesso evento arriva a Meta da due vie (es. SDK Meta/Pixel E CAPI/forwarding), senza `event_id` identico sulle due copie Meta conta doppio. (a-to-z §5)
- **EMQ (Event Match Quality)**: score /10 in Events Manager — sale con più match key (hashed email/phone, external_id). Monitorarlo = igiene di base.
- Dove lo vedi: Meta Events Manager (eventi ricevuti + EMQ); AppsFlyer in-app events.
- Config: mapping eventi in partner integration; event_id coerente cross-via; advanced matching (hashed PII) attivo.

### Step 7 — Contratto firmato
- Identico a 01: backend-only finché non parte il ritorno.

### Step 8 — S2S ritorno
- (a) AppsFlyer S2S `contratto_firmato` (cohort LTV, SSOT) — identico a 01.
- (b) **Meta CAPI**: contratto come evento server (offline/CRM conversion) con hashed email/phone + `external_id` + `event_id`. Match via PII (vantaggio papernest: PII sempre presente, a-to-z §3). EMQ alto = match rate alto.
- Finestra attribuzione Meta: 7d click / 1d view — contratto oltre finestra non viene attribuito da Meta anche se lo mandi → serve l'evento precoce (step 6) come segnale di ottimizzazione. Su Android il problema è meno grave che su iOS (l'attribution user-level VOSTRA nel warehouse resta comunque completa via referrer), ma il segnale di ottimizzazione dentro Meta ne soffre uguale.
- Dove lo vedi: Events Manager (evento ricevuto, match rate); Ads Manager (conversioni attribuite).
- Config: CAPI setup (gateway o integrazione diretta backend), hashing PII, event_id, monitoraggio EMQ.

### Step 9 — Warehouse
- Riga esempio: `af-291 | giulia_05 | Facebook Ads | fr_elec_adv+ | android | 45€ | determ.`
- media_source popolato, no gap allocation (come 01).

## Failure modes

1. **Decryption key mancante** → si perde il click-level referrer → attribution degradata a self-report → granularità e affidabilità peggiori. Sintomo: quota alta di install Meta con dettaglio campagna povero.
2. **event_id mancante/incoerente** → doppio conteggio Pixel⇄CAPI → ROAS gonfiato dentro Meta.
3. **EMQ basso** (poche match key) → match rate contratti basso → Meta sottostima le conversioni → ottimizzazione peggiora.
4. **setCustomerUserId mancante** → identico a 01.

## Differenze vs gemello (01-gads-android)

- Referrer criptato + decryption key (Google: in chiaro).
- Ritorno via CAPI + hashed PII + event_id + EMQ (Google: gclid + offline import).
- Finestra corta 7d click/1d view esplicita (Google: data-driven, meno rigida).
- View-through pesa di più (feed/reel) anche su Android.

## View-through

Menzione breve: su Android Meta attribuisce anche 1d view (impression senza click) — nel raw AppsFlyer arriva come attributed touch type = impression [DA VERIFICARE campo esatto]. Non sezione lunga.

## Rimandi doc madre

- a-to-z §3, §5 (tabella Google vs Meta — cuore di questo scenario), §6, §7, §12.
