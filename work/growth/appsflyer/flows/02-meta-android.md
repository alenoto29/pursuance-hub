# Flusso Meta × Android — deterministico pieno (con referrer criptato)

> Spec sorgente: `specs/02-meta-android.md` · Doc madre: [attribution-a-to-z.md](../attribution-a-to-z.md)
> Tipo attribution: deterministico pieno

## TL;DR

- Stessa ossatura di 01-gads-android (Android = referrer → match deterministico), con un gradino in più: il referrer Meta è **criptato**, serve la **decryption key** in AppsFlyer↔Meta partner integration.
- Con key: attribution click-level via referrer, granularità piena. Senza key: si degrada a self-report Meta (match GAID via claim), granularità e affidabilità peggiori — è il failure mode portante di questo scenario.
- Cieco su: doppio conteggio Pixel⇄CAPI se `event_id` mancante (ROAS gonfiato dentro Meta), EMQ basso (sottostima conversioni → ottimizzazione peggiora), `setCustomerUserId` mancante (join warehouse muore).
- Nessun problema di gap allocation: install attribuito → `media_source` popolato dall'export (come 01).
- View-through pesa più di Google (feed/reel) anche su Android: Meta attribuisce 1d view oltre al click.

## Viaggio dati (spina dorsale)

| # | Step | Cosa succede | ID in gioco | Dove lo vedi | Config richiesta |
|---|------|--------------|-------------|--------------|------------------|
| 1 | Click | User clicca ad in FB/IG (feed, reel, stories, Audience Network). Meta genera `fbclid`; `fbp`/`fbc` sono cookie Pixel (rilevanti sul web, meno nel flusso app puro — contesto, vedi [a-to-z §5](../attribution-a-to-z.md)). Meta = SRN: click-level raw resta dentro Meta. Su Android il ponte è il referrer criptato (step 2). | `fbclid` + `fbp`/`fbc` | Meta Ads Manager (click) | Nessuna a questo step |
| 2 | Play Store (referrer criptato — LA differenza vs Google) | Meta inserisce nel Play Install Referrer un payload **criptato** con i dati click-level. AppsFlyer lo decripta SOLO se hai configurato la **decryption key** (si genera in Meta app settings / Business Manager) dentro la partner integration AppsFlyer↔Meta. Con key: attribution deterministica click-level via referrer. Senza key: si degrada a self-report Meta (match GAID via claim Meta, granularità peggiore). | referrer criptato | Esito in AppsFlyer (step 4); key si gestisce in Meta app settings + AppsFlyer partner config | **Decryption key installata** — il gradino che Google non ha |
| 3 | Install + primo open | Identico a 01: `appsflyer_id` nasce (primo open), GAID letto (disponibile di default, revocabile), referrer letto e decriptato. | `appsflyer_id`, GAID, install referrer | AppsFlyer dashboard (install near real-time), raw data export | SDK AppsFlyer integrato + inizializzato al primo open |
| 4 | Attribution (decisione) | Priorità: referrer Meta decriptato (deterministico) → GAID match su claim self-report Meta → probabilistico. Esito: `media_source = Facebook Ads` (o naming integrazione corrente `[DA VERIFICARE: naming esatto media_source Meta in raw export — fonte: AppsFlyer Meta integration doc + raw export reale; owner: Alessandro; trigger: prima di scrivere query BigQuery su media_source Meta]`), campaign/adset/ad user-level. | `appsflyer_id`, `fbclid`, GAID | AppsFlyer dashboard + raw export | Partner integration AppsFlyer↔Meta attiva (+ cost data; richiede anche accettazione Advanced Mobile Measurement ToS di Meta per il user-level `[DA VERIFICARE: stato AMM (Advanced Mobile Measurement) ToS Meta 2026 — fonte: Meta Business ToS + AppsFlyer Meta integration doc; owner: Alessandro; trigger: attivazione user-level Meta su Android]`) |
| 5 | setCustomerUserId (la colla) | Identico a 01: al login/signup backend `setCustomerUserId(user_id)` → `appsflyer_id ⇄ customer_user_id` viaggiano insieme in ogni evento e nel raw export. | `appsflyer_id ⇄ customer_user_id` | — | Rimando: [a-to-z §3](../attribution-a-to-z.md) (tabella ID) + [§7](../attribution-a-to-z.md) (join). Failure mode portante identica a 01 (vedi sotto) |
| 6 | Eventi in-app | Eventi → AppsFlyer → forwarding a Meta (App Events). Meta li usa per ottimizzare delivery (Advantage+ app campaigns). **Dedup `event_id`**: se lo stesso evento arriva a Meta da due vie (es. SDK Meta/Pixel E CAPI/forwarding), senza `event_id` identico sulle due copie Meta conta doppio ([a-to-z §5](../attribution-a-to-z.md)). **EMQ (Event Match Quality)**: score /10 in Events Manager — sale con più match key (hashed email/phone, external_id). Monitorarlo = igiene di base. | `appsflyer_id`, `customer_user_id`, eventi | Meta Events Manager (eventi ricevuti + EMQ); AppsFlyer in-app events | Mapping eventi nella partner integration; `event_id` coerente cross-via; advanced matching (hashed PII) attivo |
| 7 | Contratto firmato | Identico a 01: backend-only finché non parte il ritorno. user_id, valore €, offerta, data firma. PII resta interna. AppsFlyer non lo sa finché non glielo mandi (step 8). | `user_id`, €, offerta | Backend interno | — |
| 8 | S2S ritorno (dove i gemelli divergono di più) | (a) **AppsFlyer S2S event** `contratto_firmato` con `appsflyer_id` + `customer_user_id` + revenue → alimenta cohort LTV e SSOT — identico a 01. (b) **Meta CAPI**: contratto come evento server (offline/CRM conversion) con hashed email/phone + `external_id` + `event_id`. Match via PII (vantaggio papernest: PII sempre presente, [a-to-z §3](../attribution-a-to-z.md)). EMQ alto = match rate alto. Finestra attribuzione Meta: 7d click / 1d view — contratto oltre finestra non viene attribuito da Meta anche se lo mandi → serve l'evento precoce (step 6) come segnale di ottimizzazione. Su Android il problema è meno grave che su iOS (l'attribution user-level VOSTRA nel warehouse resta comunque completa via referrer), ma il segnale di ottimizzazione dentro Meta ne soffre uguale. | `appsflyer_id`, `customer_user_id`, hashed PII, `external_id`, `event_id`, revenue | Events Manager (evento ricevuto, match rate); Ads Manager (conversioni attribuite) | CAPI setup (gateway o integrazione diretta backend), hashing PII, `event_id`, monitoraggio EMQ |
| 9 | Warehouse (riga finale) | AppsFlyer raw export → BigQuery: riga join con `appsflyer_id ⇄ customer_user_id`. Caratteristica riconoscibile: `media_source` popolato, no gap allocation (come 01). | `appsflyer_id`, `customer_user_id`, `media_source`, campaign | BigQuery (join finale) | AppsFlyer raw data export → BigQuery attivo |

Riga esempio (stile [a-to-z §7](../attribution-a-to-z.md)):

`af-291 | giulia_05 | Facebook Ads | fr_elec_adv+ | android | 45€ | determ.`

La riconosci: `media_source = Facebook Ads` e campaign popolati, `os=android`, `tipo=determ.`.

## Failure modes

> ⚠️ **Decryption key mancante** — si perde il click-level referrer → attribution degrada a self-report → granularità e affidabilità peggiori. Sintomo: quota alta di install Meta con dettaglio campagna povero. Fix: generare e installare la decryption key in Meta app settings + partner integration AppsFlyer↔Meta.

> ⚠️ **event_id mancante/incoerente** — doppio conteggio Pixel⇄CAPI → ROAS gonfiato dentro Meta. Fix: `event_id` identico sulle due copie dell'evento (SDK Meta/Pixel e CAPI/forwarding). ([a-to-z §5](../attribution-a-to-z.md))

> ⚠️ **EMQ basso** — poche match key (niente hashed email/phone/external_id) → match rate contratti basso → Meta sottostima le conversioni → ottimizzazione peggiora. Fix: advanced matching attivo, inviare più match key possibile, monitorare EMQ /10 in Events Manager.

> ⚠️ **Identity capture mancante** — senza né `setCustomerUserId(user_id)` né la cattura di `getAppsFlyerUID()` salvata dal backend, l'identity bridge resta vuoto → contratto non collegabile all'install nel warehouse. NB: `setCustomerUserId` marca solo gli eventi **dalla chiamata in poi** (non retro-arricchisce l'install); il retro-collegamento install→utente è compito del bridge first-party. Fix: chiamare `setCustomerUserId(user_id)` al login/signup e/o salvare la relazione `appsflyer_id → user_id` dal backend. ([a-to-z §7](../attribution-a-to-z.md) bridge, [§12](../attribution-a-to-z.md))

## Differenze vs gemello (01-gads-android)

- Referrer criptato + decryption key (Google: referrer in chiaro, no key).
- Ritorno via CAPI + hashed PII + `event_id` dedup + EMQ (Google: `gclid` + offline conversion import).
- Finestra corta 7d click / 1d view esplicita (Google: data-driven, meno rigida) — il contratto oltre finestra non è attribuito da Meta, serve evento precoce come segnale di ottimizzazione.
- View-through pesa di più (feed/reel) anche su Android: Meta attribuisce 1d view (impression senza click) oltre al click, dove Google su Android lo pesa dentro la data-driven attribution.
- Rischio doppio conteggio Pixel⇄CAPI assente in Google (dedup Google è su `gclid`).

## Riga BigQuery finale

`af-291 | giulia_05 | Facebook Ads | fr_elec_adv+ | android | 45€ | determ.`

Riconoscibile per: `media_source` popolato dall'export (install attribuito → report non-organic), `os = android`, `tipo = determ.`. Su Android il problema gap allocation non esiste — niente quota unattributed da allocare statisticamente (vedi [a-to-z §8](../attribution-a-to-z.md) per la meccanica, non applicabile qui).

## Rimandi

- [a-to-z §3](../attribution-a-to-z.md) (ID), [§5](../attribution-a-to-z.md) (Google vs Meta — cuore di questo scenario), [§6](../attribution-a-to-z.md) (flusso completo), [§7](../attribution-a-to-z.md) (join), [§12](../attribution-a-to-z.md) (errori).
- View-through: non applicabile come appendice separata (Android deterministico); Meta su Android attribuisce anche 1d view (impression senza click) → nel raw AppsFlyer arriva come attributed touch type = impression `[DA VERIFICARE: campo esatto attributed touch type view-through in raw AppsFlyer — fonte: AppsFlyer raw data export schema; owner: Alessandro; trigger: analisi view-through in BigQuery]`. Menzione breve, non sezione lunga (lo spec lo esclude esplicitamente).
- Spec sorgente: `specs/02-meta-android.md`.