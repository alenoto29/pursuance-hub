# Flusso Google Ads × iOS — misto determ+SKAN

> Spec sorgente: `specs/04-gads-ios.md` · Doc madre: [attribution-a-to-z.md](../attribution-a-to-z.md)
> Tipo attribution: misto determ+SKAN (slice deterministico + slice SKAN aggregato + modeled)

## TL;DR

- Lo scenario che GENERA tutto il resto: iOS non ha install referrer API → il `gclid` NON attraversa l'App Store. Il click ID muore alla porta dello store. Questo buco strutturale produce lo split determ/SKAN/modeled e la gap allocation.
- Forte sullo slice deterministico (ATT granted + IDFA match, ~13-35% opt-in) e su SKAN aggregato (campagna-level via secondary postback endpoint); cieco user-level sul resto.
- Mai una vista unica user-level completa: AppsFlyer (slice 1-2 + report SKAN separato) e Google Ads (suoi numeri modellati) dicono numeri diversi by design.
- Il ritorno verso Google è più povero che su Android (gclid non esiste post-store): offline conversion import copre solo flussi web; per traffico app si accetta il segnale debole e si compensa con incrementality.
- Riga warehouse mista: determ popolata (`google_ads | it_luce_search | ios | determ.`) + riga NULL (`NULL | NULL | ios | slice SKAN`) — riga anna_04 in [a-to-z §7](../attribution-a-to-z.md).

## Viaggio dati (spina dorsale)

| # | Step | Cosa succede | ID in gioco | Dove lo vedi | Config richiesta |
|---|------|--------------|-------------|--------------|------------------|
| 1 | Click | Click su YouTube/Search/Display (in app Google o web mobile). `gclid` generato come su Android. MA: serve solo finché sei nel mondo web/Google — vedi step 2. | `gclid` | Google Ads console (click/impression) | Auto-tagging Google attivo |
| 2 | App Store: il muro | **iOS non ha install referrer API**: il `gclid` NON attraversa lo store. Qualunque parametro click muore alla porta, salvo percorsi speciali (deep link se app già installata = non è install flow). È IL buco strutturale che genera SKAN + gap allocation. | nessuno (muore qui) | — | Niente da fare — limite piattaforma, si aggira con gli step seguenti |
| 3 | Install + primo open | `appsflyer_id` nasce. IDFA disponibile SOLO se ATT opt-in (~13-35%, [a-to-z §1](../attribution-a-to-z.md)). | `appsflyer_id`, IDFA (se ATT) | AppsFlyer dashboard (install) | ATT prompt design (timing/copy influenzano opt-in rate — leva reale) |
| 4 | Attribution: lo SPLIT (cuore) | Il traffico si spacca in slice — ogni install cade in UNO di questi. **(1) Deterministico**: ATT granted entrambi i lati → IDFA match con click Google; deep link/deferred deep link via OneLink — per Google raro nel flusso standard (il click lo gestisce Google, non passa da OneLink) [DA VERIFICARE: casi reali OneLink su traffico Google]. **(2) Probabilistico AppsFlyer**: modeling su segnali tipo IP/user agent, consent-dependent — quota e affidabilità variabili [DA VERIFICARE policy probabilistic AppsFlyer × Google 2026]. **(3) SKAN aggregato**: Apple manda postback SKAN a Google (ad network registrato); copia postback ad AppsFlyer se configurato il secondary endpoint (`NSAdvertisingAttributionReportEndpoint` in Info.plist → appsflyer). Campagna-level, mai user. **(4) Dentro Google**: modeled conversions proprie (search intent + first-party graph Google) — numeri Ads Manager ≠ numeri AppsFlyer by design. Dipendenza SKAN Google = MEDIA ([a-to-z §5](../attribution-a-to-z.md)): compensa con i suoi dati. | `appsflyer_id`, IDFA (determ), SKAN postback (slice 3) | AppsFlyer dashboard (slice 1-2 user-level; SKAN in report SKAN separato); Google Ads (suoi numeri modellati); MAI vista unica user-level completa | SKAN 4 attivo lato Google; secondary postback endpoint; SSOT AppsFlyer ON (dedup determ vs SKAN — [a-to-z §4](../attribution-a-to-z.md) correzione chiave) |
| 5 | SKAN conversionValue | Il postback SKAN porta il CV: mapping 6 bit NOSTRO su eventi precoci ("signup", "bolletta caricata", "preventivo") — [a-to-z §9](../attribution-a-to-z.md). 3 postback SKAN 4: 0-2gg fine / 3-7gg coarse / 8-35gg coarse. Il 3° è oro per ciclo contratto ([a-to-z §9](../attribution-a-to-z.md)). | SKAN CV (6 bit) | Report SKAN AppsFlyer | **CV schema configurato in AppsFlyer** (Conversion Studio o equivalente) — trappola #1 se manca: postback con CV vuoto |
| 6 | setCustomerUserId | Colla, identico. Nota iOS: la colla funziona SEMPRE per il tratto install→contratto (roba nostra, non serve consenso ad-tracking) — quello che può mancare è il tratto click→install, non il resto. | `appsflyer_id ⇄ customer_user_id` | — | Rimando: [a-to-z §3](../attribution-a-to-z.md) + [§7](../attribution-a-to-z.md) |
| 7 | Eventi in-app + contratto | Eventi user-level dentro AppsFlyer normalmente (il buio è a monte, non qui). Contratto firmato → backend. | `appsflyer_id`, `customer_user_id`, €, offerta | AppsFlyer in-app events; backend interno | — |
| 8 | S2S ritorno | (a) AppsFlyer S2S contratto → SSOT/LTV. (b) Verso Google: **limitato**. Il `gclid` per flusso app-install iOS non esiste post-store → offline conversion import con gclid copre solo flussi web (Search → sito → app o lead web). Per traffico app: eventi forwarded (slice determ) + SKAN CV. Enhanced Conversions (hashed PII) lato web parallelo [DA VERIFICARE: opzioni 2026 Google per app-first iOS senza gclid — on-device measurement?]. Il segnale a Google resta più povero che su Android: accettarlo e compensare con incrementality ([a-to-z §2](../attribution-a-to-z.md)). | `appsflyer_id`, `customer_user_id`, revenue | AppsFlyer S2S → SSOT/LTV; Google Ads (offline conv web, Enhanced Conv web) | Enhanced Conversions web; offline conversion import (flusso web) |
| 9 | Warehouse + gap allocation | Righe miste: determ (`google_ads | it_luce_search | ios | determ.`) + righe NULL (`NULL | NULL | ios | slice SKAN`) — riga anna_04 in [a-to-z §7](../attribution-a-to-z.md). Gap allocation: campagna×giorno, peso CV, flag `skan_modeled` — meccanica in [a-to-z §8](../attribution-a-to-z.md), NON riderivare. | `appsflyer_id`, `customer_user_id`, `media_source` (determ) / NULL (SKAN) | BigQuery (join finale) | AppsFlyer raw data export → BigQuery; export report SKAN aggregato |

## Failure modes

> ⚠️ **CV schema non configurato / fermo a SKAN 2** — trappola #1 ([a-to-z §9](../attribution-a-to-z.md)): paghi il segnale, non lo leggi. Sintomo: postback arrivano con CV vuoto → gap allocation senza peso qualità. Fix: configurare CV schema in AppsFlyer (Conversion Studio o equivalente), SKAN 4 attivo.

> ⚠️ **Secondary postback endpoint mancante** — AppsFlyer non vede i postback SKAN → SSOT incompleta, gap allocation impossibile (non conosci il totale SKAN per campagna). Sintomo: install in Google Ads non rintracciabili in AppsFlyer. Fix: `NSAdvertisingAttributionReportEndpoint` in Info.plist → appsflyer.

> ⚠️ **SSOT off / doppio conteggio determ+SKAN** — install contati 2× (una user-level, una nel report SKAN). Sintomo: totale install > reale. Fix: SSOT AppsFlyer ON (dedup determ vs SKAN).

> ⚠️ **setCustomerUserId mancante** — `appsflyer_id` e `user_id` scollegati per sempre → tratto install→contratto invisibile nel join. Fix: `setCustomerUserId(user_id)` al login/signup backend. ([a-to-z §12](../attribution-a-to-z.md))

> ⚠️ **Confronto ingenuo Ads Manager vs AppsFlyer** — numeri diversi by design (modeled vs misurato): non è un bug, è il motivo per cui si riconcilia nel warehouse. Sintomo: "Google dice 100, AppsFlyer dice 60". Fix: non confrontare a user-level — riconcilia nel warehouse ([a-to-z §12](../attribution-a-to-z.md)).

## Differenze vs gemello (05-meta-ios)

- Dipendenza SKAN: Google MEDIA (compensa con search intent + first-party), Meta ALTA ([a-to-z §5](../attribution-a-to-z.md)).
- Ritorno: Google `gclid`/Enhanced Conversions (web-centrico), Meta CAPI (PII-centrico, più adatto al caso papernest app).
- Finestra: Google data-driven; Meta 7d click rigida → problema ciclo lungo più acuto su Meta.

## Riga BigQuery finale

Riga determ:
`af-266 | dario_07 | google_ads | it_luce_search | ios | 40€ | determ.` (utente iOS con ATT granted o deep link — NON confondere con marco_01 di [a-to-z §7](../attribution-a-to-z.md), che è il caso Android)

Riga NULL (slice SKAN):
`af-518 | anna_04 | NULL | NULL | ios | 62€ | slice SKAN` ([a-to-z §7](../attribution-a-to-z.md), riga anna_04)

Le riconosci: coesistenza nello stesso scenario di righe popolate (`media_source = google_ads`, `os = ios`, `tipo = determ.`) e righe NULL (`media_source` + `campaign` vuoti, `os = ios`, `tipo = slice SKAN`). La riga NULL = buco iOS: contratto visibile (nostro), campagna no → recupero via gap allocation ([a-to-z §8](../attribution-a-to-z.md)), mai user-level.

## [SOLO scenari iOS misti] Slice & gap allocation

- Ripartizione: quota determ dipende da ATT opt-in (13-35%) + deep link; il resto è SKAN/NULL.
- Allocazione NULL: rimando secco a [a-to-z §8](../attribution-a-to-z.md) (gap proporzionale + peso CV + gotchas lag/soglia/coorte). Flag `attribution_type='skan_modeled'`, SEMPRE separata dal deterministico.

## [SOLO scenari iOS paid] Appendice view-through

- Impression YouTube/Display senza click: nessun click ID, nessun token → quasi buio totale ([a-to-z §4](../attribution-a-to-z.md) ultima riga). Solo SKAN view-through (se configurato lato Google) e modeling interno Google. Trattare come "non misurabile user-level, solo aggregato/incrementality".

## Rimandi

- [a-to-z §1](../attribution-a-to-z.md) (ATT opt-in), [§4](../attribution-a-to-z.md) (matrice + correzione "iOS ≠ solo volumi"), [§5](../attribution-a-to-z.md) (Google vs Meta), [§7](../attribution-a-to-z.md) (riga anna_04), [§8](../attribution-a-to-z.md) (gap allocation), [§9](../attribution-a-to-z.md) (SKAN meccanica), [§12](../attribution-a-to-z.md) (errori ricorrenti).
- Spec sorgente: `specs/04-gads-ios.md`.