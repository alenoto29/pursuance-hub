# Flusso Google Ads × Android — deterministico pieno (caso base)

> Spec sorgente: `specs/01-gads-android.md` · Doc madre: [attribution-a-to-z.md](../attribution-a-to-z.md)
> Tipo attribution: deterministico pieno

## TL;DR

- Caso base, il più semplice dei 6: Android ha il ponte Play Install Referrer che iOS non ha → match deterministico pieno.
- Google è SRN (click-level raw resta dentro Google), ma il referrer trasporta `gclid` + campaign info oltre l'install → AppsFlyer attribuisce deterministicamente.
- Nessun problema di gap allocation: install attribuito → report non-organic con `media_source` e `campaign` popolati dall'export.
- Cieco solo se: auto-tagging OFF (muore offline import), `setCustomerUserId` mancante (muore join warehouse), eventi non forwardati a Google (App Campaign ottimizza su install).

## Viaggio dati (spina dorsale)

| # | Step | Cosa succede | ID in gioco | Dove lo vedi | Config richiesta |
|---|------|--------------|-------------|--------------|------------------|
| 1 | Click | User clicca ad su Google Search / YouTube / rete Display / Play Store (App Campaign). Google genera `gclid` (auto-tagging) + campaign params. Google = SRN: click-level raw resta dentro Google, non passato all'MMP come stream. Su Android il ponte referrer (step 2) rende il flusso deterministico comunque. | `gclid` + campaign params | Google Ads (click riportati) | Auto-tagging ON nell'account Google Ads (senza gclid muore il ritorno offline di step 8) |
| 2 | Play Store (il ponte che iOS non ha) | Redirect al Play Store. La **Play Install Referrer API** trasporta il referrer (`gclid` + campaign info) OLTRE l'install: il payload sopravvive e l'app lo legge al primo open. Questo è il motivo per cui Android è deterministico e iOS no (App Store non ha equivalente). | referrer (gclid + campaign) | Nessuna UI — meccanica invisibile, la vedi solo nell'esito (step 4) | Nessuna specifica (referrer Google in chiaro, no decryption key) |
| 3 | Install + primo open | AppsFlyer SDK genera `appsflyer_id` (nasce qui, primo open), legge GAID (disponibile di default, revocabile dall'utente) + install referrer. | `appsflyer_id`, GAID, install referrer | AppsFlyer dashboard (install near real-time), raw data export | SDK AppsFlyer integrato + inizializzato al primo open. Nota futuro: Google Privacy Sandbox for Android punta a deprecare GAID nel tempo — non ancora operativo come rottura `[DA VERIFICARE: stato deprecazione GAID via Google Privacy Sandbox for Android — fonte: Google Privacy Sandbox timeline + AppsFlyer Android privacy doc; owner: Alessandro; trigger: se/quando i match GAID Android iniziano a degradare]` |
| 4 | Attribution (decisione) | AppsFlyer matcha: install referrer (deterministico, priorità massima) → GAID match vs click self-reported Google → fallback probabilistico. Esito tipico: match referrer → `media_source = googleadwords_int` (nome storico integrazione), campaign, adset, user-level pieno. | `appsflyer_id`, `gclid`, GAID | AppsFlyer dashboard (Overview aggregati, raw data / Export Data per user-level) | Integrazione partner AppsFlyer ↔ Google Ads attiva (link customer ID; abilita cost data per ROAS) |
| 5 | setCustomerUserId (la colla) | Al login/signup backend: `setCustomerUserId(user_id)` → da qui `appsflyer_id ⇄ customer_user_id` viaggiano insieme in ogni evento e nel raw export. | `appsflyer_id ⇄ customer_user_id` | — | Rimando: [a-to-z §3](../attribution-a-to-z.md) (tabella ID) + [§7](../attribution-a-to-z.md) (join). Failure mode portante (vedi sotto) |
| 6 | Eventi in-app | Eventi di valore: `af_complete_registration`, `facture_chargee`, `devis_genere` (naming reale da definire col team — `[DA VERIFICARE: naming eventi papernest FR (af_complete_registration, facture_chargee, devis_genere) — fonte: team growth/dev papernest FR; owner: Alessandro; trigger: prima del mapping eventi nella partner integration]`). SDK → AppsFlyer → forwarding a Google via integrazione: le App Campaign ottimizzano su questi eventi (tROAS/tCPA), non solo su install. | `appsflyer_id`, `customer_user_id`, eventi | AppsFlyer in-app events dashboard; Google Ads (conversioni importate/eventi app) | Mapping eventi nella partner integration (quali eventi forwardare a Google + con che nome conversione) |
| 7 | Contratto firmato | Backend: user_id, valore €, offerta, data firma. PII resta interna. AppsFlyer non lo sa finché non glielo mandi (step 8). | `user_id`, €, offerta | Backend interno | — |
| 8 | S2S ritorno (dove i gemelli divergono di più) | (a) **AppsFlyer S2S event** `contratto_firmato` con `appsflyer_id` + `customer_user_id` + revenue → alimenta cohort LTV e SSOT. (b) **Google offline conversion import**: contratto caricato con `gclid` + timestamp del click originale → Google impara che quel click è finito in contratto (Search/YouTube). Per le App Campaign il segnale principale resta l'evento in-app forwardato (a), il gclid upload copre soprattutto flussi web/Search. `[DA VERIFICARE: canale esatto Enhanced Conversions for Leads vs offline conversion import per il caso app-first papernest — fonte: Google Ads help (Enhanced Conversions for Leads / offline conversion import); owner: Alessandro; trigger: setup del ritorno S2S verso Google]` | `appsflyer_id`, `customer_user_id`, `gclid`, revenue | Google Ads → conversioni (colonna conv. importate); AppsFlyer cohort report | Offline conversion import attivo in Google Ads; pipeline backend → upload (batch o API) |
| 9 | Warehouse (riga finale) | AppsFlyer raw export → BigQuery: riga join con `appsflyer_id ⇄ customer_user_id`. Caratteristica riconoscibile: install attribuito → `media_source` e campaign popolati dall'export (report non-organic). Su Android il problema gap allocation non esiste. | `appsflyer_id`, `customer_user_id`, `media_source`, campaign | BigQuery (join finale) | AppsFlyer raw data export → BigQuery attivo |

Riga esempio (stile [a-to-z §7](../attribution-a-to-z.md)):

`af-847 | marco_01 | googleadwords_int | fr_elec_search | android | 40€ | determ.`

La riconosci: `media_source = googleadwords_int` e campaign popolati, os=android, tipo=determ.

## Failure modes

> ⚠️ **Identity capture mancante** — senza né `setCustomerUserId(user_id)` né la cattura di `getAppsFlyerUID()` salvata dal backend, l'identity bridge resta vuoto → contratto non collegabile all'install nel warehouse. NB: `setCustomerUserId` marca solo gli eventi **dalla chiamata in poi** (non retro-arricchisce l'install); il retro-collegamento install→utente è compito del bridge first-party. Fix: chiamare `setCustomerUserId(user_id)` al login/signup e/o salvare la relazione `appsflyer_id → user_id` dal backend. ([a-to-z §7](../attribution-a-to-z.md) bridge, [§12](../attribution-a-to-z.md))

> ⚠️ **Auto-tagging OFF** — niente `gclid` → offline conversion import impossibile → Google ottimizza cieco sul valore reale. Fix: auto-tagging ON nell'account Google Ads.

> ⚠️ **Eventi non forwardati a Google** — App Campaign ottimizza su install anziché su valore → traffico basso-intent. Fix: mapping eventi nella partner integration (quali eventi forwardare a Google + con che nome conversione).

## Differenze vs gemello (02-meta-android)

- Referrer Google = in chiaro; referrer Meta = criptato (serve decryption key da Business Manager).
- Ritorno: Google = offline conversions con `gclid`; Meta = CAPI con hashed PII + `event_id` dedup + EMQ.
- Nessun equivalente Google del rischio doppio conteggio Pixel⇄CAPI (dedup Google è su `gclid`).

## Riga BigQuery finale

`af-847 | marco_01 | googleadwords_int | fr_elec_search | android | 40€ | determ.`

Riconoscibile per: `media_source` e campaign popolati dall'export (install attribuito → report non-organic), `os = android`, `tipo = determ.`. Su Android il problema gap allocation non esiste — niente quota unattributed da allocare statisticamente (vedi [a-to-z §8](../attribution-a-to-z.md) per la meccanica, non applicabile qui).

## Rimandi

- [a-to-z §3](../attribution-a-to-z.md) (ID), [§5](../attribution-a-to-z.md) (Google vs Meta), [§6](../attribution-a-to-z.md) (flusso completo), [§7](../attribution-a-to-z.md) (join), [§12](../attribution-a-to-z.md) (errori).
- View-through: non applicabile come appendice separata (Android deterministico); view-through Google su Android esiste ma minore — data-driven attribution lo pesa dentro Google.
- Spec sorgente: `specs/01-gads-android.md`.