# Flusso Apple Search Ads × iOS — deterministico quasi pieno (caso migliore iOS)

> Spec sorgente: `specs/03-asa-ios.md` · Doc madre: [attribution-a-to-z.md](../attribution-a-to-z.md)
> Tipo attribution: deterministico quasi pieno

## TL;DR

- Caso migliore su iOS: attribution deterministica quasi piena via **AdServices token**, ANCHE senza ATT (Apple attribuisce se stessa).
- Uno step in meno: niente redirect store, niente OneLink — il "click" avviene dentro l'App Store, click e store visit coincidono.
- Niente SKAN, niente conversionValue, niente soglia privacy per questo canale → gli install ASA NON entrano nel gap SKAN.
- Cieco sul ritorno: non esiste una "CAPI di Apple" — il bidding si decide su ROAS warehouse, non su un feed di segnale automatico.
- Riga warehouse iOS MA deterministica (`media_source` + keyword-level popolati): la prova che "iOS = buio" dipende dal canale, non dal sistema operativo.

## Viaggio dati (spina dorsale)

| # | Step | Cosa succede | ID in gioco | Dove lo vedi | Config richiesta |
|---|------|--------------|-------------|--------------|------------------|
| 1 | Tap sull'ad (niente redirect: sei GIÀ nello store) | User cerca nell'App Store → ad in cima ai risultati → tap. Non c'è click ID esterno, non c'è redirect, non c'è OneLink: il "click" avviene dentro l'ecosistema Apple. Per questo lo scenario ha uno step in meno: click e store visit coincidono. | nessuno esterno | Apple Ads console (tap/impression) | — |
| 2 | Install + primo open + AdServices token (attribution) | Al primo open l'SDK AppsFlyer interroga il framework **AdServices** di Apple → riceve un attribution token → mandato all'API di attribution Apple → risposta: payload con `campaignId`, `adGroupId`, `keywordId`, `conversionType` (download/redownload). Deterministico e **ATT NON richiesto** (privilegio strutturale di ASA). Asterisco granularità: con ATT granted payload "detailed", senza resta "standard" — a granularità keyword fine i dettagli possono degradare [DA VERIFICARE: lista esatta campi standard vs detailed payload 2026]. Il token ha finestra di validità limitata per il claim [DA VERIFICARE durata esatta]. | `AdServices token`, `appsflyer_id`, `campaignId`/`adGroupId`/`keywordId` | AppsFlyer dashboard (`media_source = asa`), campaign/adgroup/keyword user-level | SDK AppsFlyer con supporto AdServices (versioni moderne: automatico); NIENTE da configurare lato ATT per l'attribution base |
| 3 | SKAN: NON in gioco | SKAN serve agli ad network per install attribuiti da app terze; ASA usa AdServices, canale proprio Apple. Niente postback SKAN, niente conversionValue, niente soglia privacy per questo canale. Conseguenza warehouse: gli install ASA NON entrano nel gap SKAN — sono quasi tutti deterministici. | — | — | — |
| 4 | setCustomerUserId (la colla) | Identico agli altri scenari: `setCustomerUserId(user_id)` al login/signup backend → da qui `appsflyer_id ⇄ customer_user_id` viaggiano insieme in ogni evento e nel raw export. Failure mode portante (vedi sotto). | `appsflyer_id ⇄ customer_user_id` | — | Rimando: [a-to-z §3](../attribution-a-to-z.md) (tabella ID) + [§7](../attribution-a-to-z.md) (join) |
| 5 | Eventi in-app | Eventi di valore → AppsFlyer, user-level (attribution già risolta). Nessun forwarding "di ottimizzazione" verso Apple paragonabile a Google/Meta: Apple Ads non ha un event-based optimization engine equivalente [DA VERIFICARE: stato ottimizzazione conversion-based Apple Ads 2026]. | `appsflyer_id`, `customer_user_id`, eventi | AppsFlyer in-app events per `media_source = asa` | — |
| 6 | Contratto firmato | Backend, come sempre: `user_id`, valore €, offerta, data firma. PII resta interna. | `user_id`, €, offerta | Backend interno | — |
| 7 | S2S ritorno (QUI la differenza grossa) | **Non esiste una "CAPI di Apple"**: niente hashed PII da rimandare, niente EMQ, niente offline conversion import. Il loop di ritorno è: warehouse → ROAS per keyword/campagna → **decisioni di bidding** (manuali o via Apple Ads API) su keyword/adgroup. Il "ritorno" è umano/strategico, non un feed di segnale automatico. (a) AppsFlyer S2S `contratto_firmato` comunque: alimenta cohort LTV per `media_source = asa`. | `appsflyer_id`, `customer_user_id`, revenue, keyword | Apple Ads console (spend/tap per keyword) + warehouse (€ reali per keyword) | Apple Ads ↔ AppsFlyer integration per cost data (spend per campagna → ROAS in cohort report) |
| 8 | Warehouse (riga finale) | AppsFlyer raw export → BigQuery: riga join con `appsflyer_id ⇄ customer_user_id`. Caratteristica riconoscibile: iOS MA deterministico — `media_source` popolato, keyword-level. È la prova che "iOS = buio" è falso: dipende dal canale. ASA è anche il canale naturale per il **brand** su iOS (difesa brand search nello store) → occhio cannibalizzazione organico (stesso tema di 06-organic). | `appsflyer_id`, `customer_user_id`, `media_source`, campaign, keyword | BigQuery (join finale) | AppsFlyer raw data export → BigQuery attivo |

Riga esempio (stile [a-to-z §7](../attribution-a-to-z.md)):

`af-733 | paolo_03 | asa | brand_it | ios | 48€ | determ. (AdServices)`

La riconosci: `media_source = asa` + keyword-level popolati, `os = ios`, `tipo = determ. (AdServices)`. Niente NULL.

## Failure modes

> ⚠️ **SDK vecchio senza AdServices** — si perde l'attribution deterministica → ASA finisce in organic. Sintomo: spend ASA > 0 ma install ASA ≈ 0 in AppsFlyer. Fix: SDK AppsFlyer con supporto AdServices (versioni moderne, automatico).

> ⚠️ **setCustomerUserId mancante** — `appsflyer_id` e `user_id` scollegati per sempre → contratto invisibile nel join → warehouse cieco. Fix: chiamare `setCustomerUserId(user_id)` al login/signup backend. ([a-to-z §12](../attribution-a-to-z.md))

> ⚠️ **Cost data non collegata** — hai install e contratti ma non ROAS per keyword → bidding cieco. Fix: Apple Ads ↔ AppsFlyer integration per cost data (spend per campagna → ROAS in cohort report).

## Differenze vs 04-gads-ios (contrasto, non gemello)

- ASA: deterministico senza ATT; Google iOS: misto determ+SKAN.
- ASA: no SKAN, no CV, no soglia privacy; Google iOS: SKAN centrale.
- ASA: no S2S di ritorno; Google iOS: Enhanced Conversions/offline + CV mapping.
- Take: su iOS il mix canale CAMBIA la qualità di misura — ASA è l'unico posto dove compri iOS user-level quasi pieno.

## Riga BigQuery finale

`af-733 | paolo_03 | asa | brand_it | ios | 48€ | determ. (AdServices)`

Riconoscibile per: `media_source = asa` + keyword-level popolati (mai NULL), `os = ios`, `tipo = determ. (AdServices)`. iOS MA deterministico — non entra nel gap SKAN, quindi [a-to-z §8](../attribution-a-to-z.md) (allocazione NULL) non si applica a questo canale.

## [SOLO scenari iOS paid] Appendice view-through

ASA search results = click-driven; i formati Today tab / product page hanno impression ma l'attribution resta AdServices-based. [DA VERIFICARE meccanica view-through ASA].

## Rimandi

- [a-to-z §3](../attribution-a-to-z.md) (AdServices token in tabella ID), [§4](../attribution-a-to-z.md) (matrice: ASA riga migliore iOS), [§6](../attribution-a-to-z.md) (flusso completo), [§7](../attribution-a-to-z.md) (riga paolo_03), [§12](../attribution-a-to-z.md) (errori ricorrenti).
- Slice & gap allocation: non applicabile (ASA non è scenario misto; install non entrano nel gap SKAN).
- Spec sorgente: `specs/03-asa-ios.md`.