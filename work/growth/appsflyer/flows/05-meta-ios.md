# Flusso Meta × iOS — misto determ+SKAN, SKAN-dipendente

> Spec sorgente: `specs/05-meta-ios.md` · Doc madre: [attribution-a-to-z.md](../attribution-a-to-z.md)
> Tipo attribution: misto determ+SKAN (slice deterministico + slice SKAN aggregato + modeled)

## TL;DR

- Lo scenario più difficile dei 6: SKAN-dipendenza ALTA, finestra 7d click / 1d view rigida, ciclo contratto energia che la supera spesso.
- Stesso muro iOS di 04 (no install referrer → `fbclid` non attraversa lo store), ma con quota deterministico più piccola (ATT granted + match Meta) e view-through che pesa molto (feed/reel) → più buio user-level del gemello Google.
- Dentro Meta: Advantage+ = modeling aggressivo → numeri Ads Manager fortemente modellati e ≠ da AppsFlyer by design. La verità contratti per campagna Meta iOS vive nel warehouse, NON in Ads Manager.
- Il ritorno verso Meta è CAPI + PII hashed: è qui che il vantaggio PII papernest (sempre disponibili, servono per il contratto) si esprime al massimo ([a-to-z §3](../attribution-a-to-z.md)). EMQ score = termometro del match.
- Riga warehouse mista come 04 ma con quota NULL più alta (meno determ) → gap allocation pesa di più. Riga determ esempio: `meta | it_gas_adv+ | ios | determ. (PII/deeplink)` — riga lucia_02 in [a-to-z §7](../attribution-a-to-z.md).

## Viaggio dati (spina dorsale)

| # | Step | Cosa succede | ID in gioco | Dove lo vedi | Config richiesta |
|---|------|--------------|-------------|--------------|------------------|
| 1 | Click (o view) | Click su ad in FB/IG feed/reel/stories → `fbclid`. View-through pesa molto (feed/reel: 1d view) — vedi appendice. Per il web iOS Meta usa AEM (Aggregated Event Measurement); per il flusso APP il regime è SKAN-centrico. AEM citato come contesto, non protagonista qui [DA VERIFICARE: perimetro AEM app vs web 2026]. | `fbclid` (+ `fbp`/`fbc` lato Pixel) | Meta Ads console (click/impression) | Nessuna a questo step (`fbclid` è automatico) |
| 2 | App Store: stesso muro di 04 | `fbclid` non attraversa lo store (no install referrer iOS). Buco strutturale identico a 04 — non riderivare, vedi [04 step 2](04-gads-ios.md) e [a-to-z §1](../attribution-a-to-z.md). | nessuno (muore qui) | — | Niente da fare — limite piattaforma |
| 3 | Install + primo open | `appsflyer_id` nasce. IDFA solo con doppio consenso (ATT nell'app + segnale lato Meta) → quota determ piccola. | `appsflyer_id`, IDFA (se ATT granted entrambi i lati) | AppsFlyer dashboard (install) | ATT prompt design (timing/copy influenzano opt-in rate — leva reale) |
| 4 | Attribution: lo SPLIT (cuore) | Il traffico si spacca in slice. **(1) Deterministico (piccolo)**: ATT granted + match Meta; deep link dove esiste. **(2) SKAN**: postback Apple → Meta; copia ad AppsFlyer via secondary endpoint (identico a 04). **(3) Dentro Meta**: Advantage+ = modeling aggressivo; numeri Ads Manager fortemente modellati. Dipendenza SKAN ALTA ([a-to-z §5](../attribution-a-to-z.md)): AEO/Advantage+ sensibile a CV mapping e soglia privacy. Dove lo vedi: AppsFlyer (slice determ user-level + report SKAN), Ads Manager (numeri modellati, ≠ by design). | `appsflyer_id`, IDFA (determ), SKAN postback (slice 2) | AppsFlyer dashboard (slice determ user-level; SKAN in report separato); Ads Manager (numeri modellati) | SSOT ON; secondary postback endpoint; SKAN 4 lato Meta |
| 5 | SKAN conversionValue (più critico che in 04) | Meta ottimizza AEO/value su CV → schema CV mal fatto = delivery peggiora DAVVERO (non solo reporting). Lo schema CV è per-APP, non per-network: lo stesso mapping 6 bit serve Google e Meta insieme → progettato una volta, bene, per entrambi (decisione condivisa con 04). Eventi precoci nel CV: "bolletta caricata"/"preventivo" ([a-to-z §10](../attribution-a-to-z.md)). 3° postback (8-35gg) = contratto entro 35gg visibile almeno `coarse=high`. | SKAN CV (6 bit) | Report SKAN AppsFlyer | CV schema configurato (trappola #1), coordinato con 04 |
| 6 | setCustomerUserId | Colla, identico. Stesso punto di 04: install→contratto è sempre user-level nostro. | `appsflyer_id ⇄ customer_user_id` | — | Rimando: [a-to-z §3](../attribution-a-to-z.md) + [§7](../attribution-a-to-z.md) |
| 7 | Eventi in-app + il problema finestra (SPECIFICO papernest) | Finestra Meta 7d click / 1d view vs ciclo ricerca→firma contratto energia che spesso la supera ([a-to-z §10](../attribution-a-to-z.md)). Fix vincolato: evento intermedio precoce ad alto valore DENTRO la finestra → è il segnale su cui Meta ottimizza; il contratto arriva dopo via CAPI ma spesso fuori attribuzione Meta. Conseguenza pratica: dentro Ads Manager il contratto può NON comparire mai — la verità contratti per campagna Meta iOS vive nel warehouse (determ + skan_modeled), non in Ads Manager. | `appsflyer_id`, `customer_user_id`, €, offerta | AppsFlyer in-app events; backend interno | Evento intermedio precoce ad alto valore dentro finestra ([a-to-z §10](../attribution-a-to-z.md)) |
| 8 | S2S ritorno | (a) AppsFlyer S2S contratto → SSOT/LTV. (b) **Meta CAPI**: contratto come evento server con hashed email/phone + external_id + event_id. Vantaggio PII papernest al massimo qui ([a-to-z §3](../attribution-a-to-z.md)). EMQ da monitorare in Events Manager. (c) Dedup `event_id` Pixel⇄CAPI se il funnel tocca anche web. Scegliere quali eventi mandare anche se fuori finestra (servono comunque al modeling Meta [DA VERIFICARE: uso Meta di eventi out-of-window 2026]). | `appsflyer_id`, `customer_user_id`, hashed PII, `event_id` | AppsFlyer S2S → SSOT/LTV; Events Manager (EMQ); Meta CAPI | CAPI, hashing, event_id, EMQ; eventi out-of-window al modeling |
| 9 | Warehouse + gap allocation | Righe miste come 04. Esempio determ: `af-912 | lucia_02 | meta | it_gas_adv+ | ios | 55€ | determ. (PII/deeplink)` ([a-to-z §7](../attribution-a-to-z.md)). Quota NULL attesa più alta che su Google (meno determ) → gap allocation pesa di più. Meccanica in [a-to-z §8](../attribution-a-to-z.md), non riderivare. | `appsflyer_id`, `customer_user_id`, `media_source` (determ) / NULL (SKAN) | BigQuery (join finale) | AppsFlyer raw data export → BigQuery; export report SKAN aggregato |

## Failure modes

> ⚠️ **CV schema non configurato** — qui è doppio danno: reporting cieco E delivery Advantage+ peggiora (ottimizza su segnale vuoto). Sintomo: postback con CV vuoto + campagne che non trovano volume. Fix: configurare CV schema in AppsFlyer (Conversion Studio o equivalente), SKAN 4 lato Meta, coordinato con 04.

> ⚠️ **Soglia privacy SKAN** — campagne piccole → Apple nasconde source o manda solo coarse → bucket `unknown`, non forzare ([a-to-z §8](../attribution-a-to-z.md) gotchas). Meta soffre di più per la granularità campagne. Sintomo: traffico disperso in `unknown`. Fix: non forzare, accettare aggregato.

> ⚠️ **event_id mancante** — doppio conteggio (identico a 02): Pixel e CAPI contano la stessa conversione 2×. Sintomo: totale conversioni > reale. Fix: `event_id` condiviso Pixel⇄CAPI ([a-to-z §12](../attribution-a-to-z.md)).

> ⚠️ **EMQ basso** — match contratti basso → modeling Meta sottostima → bid scendono su campagne che in realtà convertono. Sintomo: Events Manager EMQ basso, CPA Ads Manager che sale su buone campagne. Fix: più PII hashed via CAPI (email/phone/external_id), monitora EMQ in Events Manager.

> ⚠️ **Leggere Ads Manager come verità contratti** — per iOS Meta è la lettura più sbagliata di tutte (finestra + modeling): verità = warehouse. Sintomo: "Meta dice N contratti", warehouse ne dice M (spesso M>N o distribuito diverso). Fix: riconcilia nel warehouse (determ + skan_modeled), mai Ads Manager come fonte contratti ([a-to-z §12](../attribution-a-to-z.md)).

> ⚠️ **setCustomerUserId mancante** — `appsflyer_id` e `user_id` scollegati per sempre → tratto install→contratto invisibile nel join. Fix: `setCustomerUserId(user_id)` al login/signup backend. ([a-to-z §12](../attribution-a-to-z.md))

## Differenze vs gemello (04-gads-ios)

- Dipendenza SKAN: ALTA vs media ([a-to-z §5](../attribution-a-to-z.md)).
- Finestra: 7d click / 1d view rigida vs data-driven → problema ciclo lungo più acuto qui.
- Ritorno: CAPI + PII (più adatto a papernest app) vs `gclid`/Enhanced Conversions (web-centrico).
- View-through: pesa molto di più (feed/reel).
- Quota determ più piccola → gap allocation più importante.

## Riga BigQuery finale

Riga determ (PII/deeplink):
`af-912 | lucia_02 | meta | it_gas_adv+ | ios | 55€ | determ. (PII/deeplink)` ([a-to-z §7](../attribution-a-to-z.md), riga lucia_02)

Riga NULL (slice SKAN):
`af-518 | anna_04 | NULL | NULL | ios | 62€ | slice SKAN`

Le riconosci: coesistenza di righe popolate (`media_source = meta`, `os = ios`, `tipo = determ. (PII/deeplink)`) e righe NULL (`media_source` + `campaign` vuoti, `os = ios`, `tipo = slice SKAN`). Quota NULL più alta che in 04 → gap allocation è il recupero principale, mai user-level ([a-to-z §8](../attribution-a-to-z.md)).

## [SOLO scenari iOS misti] Slice & gap allocation

- Come 04 ma con NULL share più alta (meno determ: ATT granted + match Meta = fetta piccola).
- Peso CV nell'allocazione particolarmente utile qui: campagne Advantage+ con CV alto vs basso divergono molto (esempio numerico in [a-to-z §8](../attribution-a-to-z.md)).
- Flag `attribution_type='skan_modeled'`, SEMPRE separata dal deterministico — meccanica e gotchas (lag, soglia, coorte) in [a-to-z §8](../attribution-a-to-z.md), non riderivare.

## [SOLO scenari iOS paid] Appendice view-through

- 1d view Meta: impression senza click → nessun ID → solo SKAN view-through + modeling Meta. Quota rilevante del reported Meta può essere view-through modellato: altro motivo per non leggere Ads Manager come verità.
- Incrementality (geo holdout) = unico giudice del valore reale del view-through ([a-to-z §2](../attribution-a-to-z.md)).

## Rimandi

- [a-to-z §1](../attribution-a-to-z.md) (ATT opt-in), [§3](../attribution-a-to-z.md) (PII vantaggio), [§4](../attribution-a-to-z.md) (matrice), [§5](../attribution-a-to-z.md) (Google vs Meta), [§8](../attribution-a-to-z.md) (gap allocation), [§9](../attribution-a-to-z.md) (SKAN meccanica), [§10](../attribution-a-to-z.md) (ciclo lungo — sezione scritta per questo scenario).
- Spec sorgente: `specs/05-meta-ios.md`. Gemello: [04-gads-ios.md](04-gads-ios.md).