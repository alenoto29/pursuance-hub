# Flusso Apple Search Ads × iOS — deterministico quasi pieno (caso migliore iOS)

> Spec sorgente: `specs/03-asa-ios.md` · Doc madre: [attribution-a-to-z.md](../attribution-a-to-z.md)
> Tipo attribution: deterministico quasi pieno

## TL;DR

- Caso migliore su iOS: attribution deterministica quasi piena via **AdServices token**, ANCHE senza ATT (Apple attribuisce se stessa). Questo resta il canale primario per ASA.
- Uno step in meno: niente redirect store, niente OneLink — il "click" avviene dentro l'App Store, click e store visit coincidono.
- **Aggiornamento 2025**: dal 10 apr 2025 Apple Ads manda ANCHE postback SKAN (ingeriti da AppsFlyer). Quindi NON è più "zero SKAN": la maggior parte degli install ASA resta deterministica via AdServices, ma esiste una quota SKAN complementare (dove AdServices non copre / per parità con gli altri network). La riga user-level ASA resta deterministica; la quota SKAN vive nel modello aggregato come per gli altri canali.
- Cieco sul ritorno: non esiste una "CAPI di Apple" — il bidding si decide su ROAS warehouse, non su un feed di segnale automatico.
- Riga warehouse iOS MA deterministica (`media_source = Apple Search Ads` + campaign popolati): la prova che "iOS = buio" dipende dal canale, non dal sistema operativo.

## Viaggio dati (spina dorsale)

| # | Step | Cosa succede | ID in gioco | Dove lo vedi | Config richiesta |
|---|------|--------------|-------------|--------------|------------------|
| 1 | Tap sull'ad (niente redirect: sei GIÀ nello store) | User cerca nell'App Store → ad in cima ai risultati → tap. Non c'è click ID esterno, non c'è redirect, non c'è OneLink: il "click" avviene dentro l'ecosistema Apple. Per questo lo scenario ha uno step in meno: click e store visit coincidono. | nessuno esterno | Apple Ads console (tap/impression) | — |
| 2 | Install + primo open + AdServices token (attribution) | Al primo open l'SDK AppsFlyer interroga il framework **AdServices** di Apple → riceve un attribution token → mandato all'API di attribution Apple → risposta: payload con `campaignId`, `adGroupId`, `keywordId`, `conversionType` (download/redownload). Deterministico e **ATT NON richiesto** (privilegio strutturale di ASA). Attenzione ai nomi leggibili: il payload porta gli **ID** (campaign/adgroup/keyword), NON sempre i **nomi**; keyword e campaign name arrivano via **Apple Ads Cost API** (integrazione cost) e possono arrivare in ritardo. Asterisco granularità: con ATT granted payload "detailed", senza resta "standard" — a granularità keyword fine i dettagli possono degradare [DA VERIFICARE: lista esatta campi standard vs detailed payload 2026 — fonte: Apple Ads AdServices docs; owner: Alessandro; rivedere prima dell'implementazione keyword-level]. | `AdServices token`, `appsflyer_id`, `campaignId`/`adGroupId`/`keywordId` | AppsFlyer dashboard (`media_source = Apple Search Ads`), campaign/adgroup/keyword user-level | SDK AppsFlyer con supporto AdServices (versioni moderne: automatico); Apple Ads Cost API per i nomi keyword/campaign; NIENTE da configurare lato ATT per l'attribution base |
| 3 | SKAN: quota complementare (dal 2025) | AdServices resta il canale primario e deterministico. Ma dal 10 apr 2025 Apple Ads manda ANCHE postback SKAN, ingeriti da AppsFlyer → esiste una quota SKAN complementare (copertura dove AdServices non arriva). Conseguenza warehouse: la parte deterministica (maggioranza) resta user-level; la quota SKAN entra nel modello aggregato (§8 gap allocation) come per gli altri canali, mai come riga-persona. | SKAN postback (quota complementare) | Report SKAN AppsFlyer (per la quota SKAN) | Secondary postback endpoint per la quota SKAN (come 04/05); il grosso non richiede config SKAN |
| 4 | setCustomerUserId (la colla) | Identico agli altri scenari: `setCustomerUserId(user_id)` al login/signup backend → da qui `appsflyer_id ⇄ customer_user_id` viaggiano insieme in ogni evento e nel raw export. Failure mode portante (vedi sotto). | `appsflyer_id ⇄ customer_user_id` | — | Rimando: [a-to-z §3](../attribution-a-to-z.md) (tabella ID) + [§7](../attribution-a-to-z.md) (join) |
| 5 | Eventi in-app | Eventi di valore → AppsFlyer, user-level (attribution già risolta). Nessun forwarding "di ottimizzazione" verso Apple paragonabile a Google/Meta: Apple Ads non ha un event-based optimization engine equivalente [DA VERIFICARE: stato ottimizzazione conversion-based Apple Ads 2026 — fonte: Apple Ads help; owner: Alessandro; rivedere a pianificazione bidding]. | `appsflyer_id`, `customer_user_id`, eventi | AppsFlyer in-app events per `media_source = Apple Search Ads` | — |
| 6 | Contratto firmato | Backend, come sempre: `user_id`, valore €, offerta, data firma. PII resta interna. | `user_id`, €, offerta | Backend interno | — |
| 7 | S2S ritorno (QUI la differenza grossa) | **Non esiste una "CAPI di Apple"**: niente hashed PII da rimandare, niente EMQ, niente offline conversion import. Il loop di ritorno è: warehouse → ROAS per keyword/campagna → **decisioni di bidding** (manuali o via Apple Ads API) su keyword/adgroup. Il "ritorno" è umano/strategico, non un feed di segnale automatico. (a) AppsFlyer S2S `contratto_firmato` comunque: alimenta cohort LTV per `media_source = Apple Search Ads`. | `appsflyer_id`, `customer_user_id`, revenue, keyword | Apple Ads console (spend/tap per keyword) + warehouse (€ reali per keyword) | Apple Ads ↔ AppsFlyer integration per cost data (spend per campagna → ROAS in cohort report) |
| 8 | Warehouse (riga finale) | AppsFlyer raw export → BigQuery: riga join con `appsflyer_id ⇄ customer_user_id` via bridge (§7). Caratteristica riconoscibile: iOS MA deterministico — `media_source_raw = Apple Search Ads` popolato, keyword-level. È la prova che "iOS = buio" è falso: dipende dal canale. ASA è anche il canale naturale per il **brand** su iOS (difesa brand search nello store) → occhio cannibalizzazione organico (stesso tema di 06-organic). | `appsflyer_id`, `customer_user_id`, `media_source`, campaign, keyword | BigQuery (join finale) | AppsFlyer raw data export → BigQuery attivo |

Riga esempio (stile [a-to-z §7](../attribution-a-to-z.md)):

`af-733 | paolo_03 | Apple Search Ads | brand_fr | ios | 48€ | determ. (AdServices)`

La riconosci: `media_source_raw = Apple Search Ads` + keyword-level popolati, `os = ios`, `tipo = determ. (AdServices)`. Nessun record aggregato (SKAN) porta identità.

## Failure modes

> ⚠️ **SDK vecchio senza AdServices** — si perde l'attribution deterministica → ASA finisce in organic. Sintomo: spend ASA > 0 ma install ASA ≈ 0 in AppsFlyer. Fix: SDK AppsFlyer con supporto AdServices (versioni moderne, automatico).

> ⚠️ **Identity capture mancante** — senza né `setCustomerUserId(user_id)` né la cattura di `getAppsFlyerUID()` salvata dal backend, l'identity bridge resta vuoto → contratto non collegabile all'install nel warehouse. NB: `setCustomerUserId` marca solo gli eventi **dalla chiamata in poi** (non retro-arricchisce l'install); il retro-collegamento install→utente è compito del bridge first-party. Fix: chiamare `setCustomerUserId(user_id)` al login/signup e/o salvare la relazione `appsflyer_id → user_id` dal backend. ([a-to-z §7](../attribution-a-to-z.md) bridge, [§12](../attribution-a-to-z.md))

> ⚠️ **Cost data non collegata** — hai install e contratti ma non ROAS per keyword, e i nomi keyword/campaign mancano (arrivano via Cost API). Fix: Apple Ads ↔ AppsFlyer integration per cost data (spend + nomi per campagna → ROAS in cohort report).

## Differenze vs 04-gads-ios (contrasto, non gemello)

- ASA: deterministico senza ATT (AdServices primario); Google iOS: misto determ+SKAN.
- ASA: SKAN complementare dal 2025 (minoranza, la maggioranza resta deterministica); Google iOS: SKAN centrale.
- ASA: no S2S di ritorno automatico; Google iOS: Enhanced Conversions/offline + CV mapping.
- Take: su iOS il mix canale CAMBIA la qualità di misura — ASA è l'unico posto dove compri iOS user-level quasi pieno.

## Riga BigQuery finale

`af-733 | paolo_03 | Apple Search Ads | brand_fr | ios | 48€ | determ. (AdServices)`

Riconoscibile per: `media_source_raw = Apple Search Ads` + keyword-level popolati, `os = ios`, `tipo = determ. (AdServices)`. iOS MA deterministico. La quota SKAN complementare (dal 2025) vive nel modello aggregato ([a-to-z §8](../attribution-a-to-z.md)), mai come riga-persona.

## [SOLO scenari iOS paid] Appendice view-through

ASA search results = click-driven; i formati Today tab / product page hanno impression ma l'attribution resta AdServices-based. [DA VERIFICARE meccanica view-through ASA — fonte: Apple Ads help / AppsFlyer Apple Ads integration; owner: Alessandro; rivedere se si comprano formati non-search].

## Rimandi

- [a-to-z §3](../attribution-a-to-z.md) (AdServices token in tabella ID), [§4](../attribution-a-to-z.md) (matrice: ASA riga migliore iOS), [§6](../attribution-a-to-z.md) (flusso completo), [§7](../attribution-a-to-z.md) (riga paolo_03), [§12](../attribution-a-to-z.md) (errori ricorrenti).
- Slice & gap allocation: la maggioranza ASA è deterministica user-level; la quota SKAN complementare segue [a-to-z §8](../attribution-a-to-z.md) come gli altri canali.
- Spec sorgente: `specs/03-asa-ios.md`.