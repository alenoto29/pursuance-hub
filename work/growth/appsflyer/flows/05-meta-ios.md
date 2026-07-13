# Flusso Meta × iOS — misto determ+SKAN, SKAN-dipendente

> Spec sorgente: `specs/05-meta-ios.md` · Doc madre: [attribution-a-to-z.md](../attribution-a-to-z.md)
> Tipo attribution: misto determ+SKAN (slice deterministico + slice SKAN aggregato + modeled)

## TL;DR

- Lo scenario più difficile dei 6: SKAN-dipendenza ALTA, finestra 7d click / 1d view rigida, ciclo contrat énergie che la supera spesso.
- Stesso muro iOS di 04 (no install referrer → `fbclid` non attraversa lo store), ma con quota deterministico più piccola (ATT granted + match Meta) e view-through che pesa molto (feed/reel) → più buio user-level del gemello Google.
- Tre vie di misura per l'app iOS Meta, non due: (1) slice deterministico (ATT + PII), (2) SKAN aggregato, (3) **AEM** (Aggregate Event Measurement) — attribuisce install ed eventi in-app anche senza IDFA, con claim probabilistici click/view, finestra 24h, se attivo **Advanced Data Sharing**. AEM è una via reale, non "roba web".
- Dentro Meta: Advantage+ = modeling aggressivo → numeri Ads Manager fortemente modellati e ≠ da AppsFlyer by design. La verità contratti per campagna Meta iOS vive nel warehouse, NON in Ads Manager.
- Il ritorno verso Meta è CAPI + PII hashed: è qui che il vantaggio PII papernest (sempre disponibili, servono per il contratto) si esprime al massimo ([a-to-z §3](../attribution-a-to-z.md)). EMQ score = termometro del match.
- Warehouse a 4 oggetti come 04, ma quota `unattributed` più alta (meno determ) → il mart aggregato pesa di più. Riga determ esempio: `meta | fr_gaz_adv+ | ios | determ. (PII/deeplink)` — riga lucia_02 in [a-to-z §7](../attribution-a-to-z.md).

## Viaggio dati (spina dorsale)

| # | Step | Cosa succede | ID in gioco | Dove lo vedi | Config richiesta |
|---|------|--------------|-------------|--------------|------------------|
| 1 | Click (o view) | Click su ad in FB/IG feed/reel/stories → `fbclid`. View-through pesa molto (feed/reel: 1d view) — vedi appendice. Per l'app iOS Meta la misura ha tre vie: slice deterministico (ATT+PII), SKAN aggregato e **AEM** (Aggregate Event Measurement for App Promotion) — AEM attribuisce install ed eventi in-app anche senza IDFA con claim probabilistici, non è solo web. Perimetro AEM app dettagliato allo step 4 [DA VERIFICARE: disponibilità AEM/Advanced Data Sharing in EEA sotto DMA e consent mode Meta — fonte: AppsFlyer Meta AEM doc + Meta business help; owner: Alessandro; trigger: prima di attivare Advanced Data Sharing per FR]. | `fbclid` (+ `fbp`/`fbc` lato Pixel) | Meta Ads console (click/impression) | Nessuna a questo step (`fbclid` è automatico) |
| 2 | App Store: stesso muro di 04 | `fbclid` non attraversa lo store (no install referrer iOS). Buco strutturale identico a 04 — non riderivare, vedi [04 step 2](04-gads-ios.md) e [a-to-z §1](../attribution-a-to-z.md). | nessuno (muore qui) | — | Niente da fare — limite piattaforma |
| 3 | Install + primo open | `appsflyer_id` nasce. IDFA solo con doppio consenso (ATT nell'app + segnale lato Meta) → quota determ piccola. | `appsflyer_id`, IDFA (se ATT granted entrambi i lati) | AppsFlyer dashboard (install) | ATT prompt design (timing/copy influenzano opt-in rate — leva reale) |
| 4 | Attribution: lo SPLIT (cuore) | Il traffico si spacca. **(1) Deterministico (piccolo)**: ATT granted + match Meta; deep link dove esiste. **(2) SKAN**: postback Apple, interoperati con Meta; copia ad AppsFlyer. **(3) AEM** (Aggregate Event Measurement for App Promotion): attribuisce install ed eventi in-app anche senza IDFA, claim probabilistici click/view, finestra 24h — **richiede Advanced Data Sharing** attivo (con ADS off, solo device con IDFA). **(4) Dentro Meta**: Advantage+ = modeling aggressivo; numeri Ads Manager fortemente modellati. Dipendenza SKAN ALTA ([a-to-z §5](../attribution-a-to-z.md)): AEO/Advantage+ sensibile a CV mapping e soglia privacy. Dove lo vedi: AppsFlyer (slice determ user-level + report SKAN/AEM aggregati), Ads Manager (numeri modellati, ≠ by design). | `appsflyer_id`, IDFA (determ), SKAN postback + AEM (aggregati) | AppsFlyer dashboard (slice determ user-level; SKAN/AEM in report separato); Ads Manager (numeri modellati) | SSOT ON; SKAN interoperability Meta (non solo endpoint: autorizzazione + schema CV condiviso); Advanced Data Sharing per AEM |
| 5 | SKAN conversionValue (più critico che in 04) | Meta ottimizza AEO/value su CV → schema CV mal fatto = delivery peggiora DAVVERO (non solo reporting). Lo schema CV è per-APP, non per-network: lo stesso mapping 6 bit serve Google e Meta insieme → progettato una volta, bene, per entrambi (decisione condivisa con 04). Eventi precoci nel CV: "facture chargée"/"devis" ([a-to-z §10](../attribution-a-to-z.md)). Il 3° postback (finestra 8-35gg) è la sola chance di vedere il contratto lungo via SKAN, ma **non è garantito**: fino a 3 postback, i tier bassi mandano solo il primo, il `coarse` può essere omesso, `high` è il nostro mapping (non un esito automatico) e l'arrivo può ritardare fino a 144h ([a-to-z §9](../attribution-a-to-z.md)). Progettare il CV assumendo che spesso il 3° manchi. | SKAN CV (6 bit) | Report SKAN AppsFlyer | CV schema configurato (trappola #1), coordinato con 04 |
| 6 | setCustomerUserId | Colla, identico. Stesso punto di 04: install→contratto è sempre user-level nostro. | `appsflyer_id ⇄ customer_user_id` | — | Rimando: [a-to-z §3](../attribution-a-to-z.md) + [§7](../attribution-a-to-z.md) |
| 7 | Eventi in-app + il problema finestra (SPECIFICO papernest) | Finestra Meta 7d click / 1d view vs ciclo ricerca→firma contrat énergie che spesso la supera ([a-to-z §10](../attribution-a-to-z.md)). Fix vincolato: evento intermedio precoce ad alto valore DENTRO la finestra → è il segnale su cui Meta ottimizza; il contratto arriva dopo via CAPI ma spesso fuori attribuzione Meta. Conseguenza pratica: dentro Ads Manager il contratto può NON comparire mai — la verità contratti per campagna Meta iOS vive nel warehouse (determ + skan_modeled), non in Ads Manager. | `appsflyer_id`, `customer_user_id`, €, offerta | AppsFlyer in-app events; backend interno | Evento intermedio precoce ad alto valore dentro finestra ([a-to-z §10](../attribution-a-to-z.md)) |
| 8 | S2S ritorno | (a) AppsFlyer S2S contratto → SSOT/LTV. (b) **Meta CAPI**: contratto come evento server con hashed email/phone + external_id + event_id. Vantaggio PII papernest al massimo qui ([a-to-z §3](../attribution-a-to-z.md)). EMQ da monitorare in Events Manager. (c) Dedup `event_id` Pixel⇄CAPI vale per il funnel **web** (Pixel+CAPI sullo stesso evento). Per gli **app event mobile** invece Meta NON deduplica automaticamente le copie che arrivano da SDK Facebook e da postback AppsFlyer → **evitare la doppia via** (mandare l'evento app da una sola sorgente), non affidarsi a un dedup che lì non c'è. Scegliere quali eventi mandare anche se fuori finestra (servono comunque al modeling Meta [DA VERIFICARE: uso Meta di eventi out-of-window 2026 — fonte: Meta CAPI/AEO docs; owner: Alessandro; trigger: setup CAPI]). | `appsflyer_id`, `customer_user_id`, hashed PII, `event_id` | AppsFlyer S2S → SSOT/LTV; Events Manager (EMQ); Meta CAPI | CAPI, hashing, event_id (web); sorgente unica per app event; EMQ; eventi out-of-window al modeling |
| 9 | Warehouse (4 oggetti) + gap allocation | Fact user-level come 04: riga determ popolata `af-912 | lucia_02 | meta | fr_gaz_adv+ | ios | 55€ | determ. (PII/deeplink)` ([a-to-z §7](../attribution-a-to-z.md)); install non riconosciuti → raw vuoto (report organico) normalizzato a `organic`, `unattributed`. Quota `unattributed` più alta che su Google (meno determ) → il mart aggregato pesa di più. SKAN/AEM → fact aggregata, mai riga-persona. Meccanica in [a-to-z §8](../attribution-a-to-z.md), non riderivare. | `appsflyer_id`, `customer_user_id`, `media_source_raw` (user-level); SKAN/AEM → fact aggregata | BigQuery (4 oggetti, §7) | AppsFlyer raw data export → BigQuery; export report SKAN/AEM aggregato |

## Failure modes

> ⚠️ **CV schema non configurato** — qui è doppio danno: reporting cieco E delivery Advantage+ peggiora (ottimizza su segnale vuoto). Sintomo: postback con CV vuoto + campagne che non trovano volume. Fix: configurare CV schema in AppsFlyer (Conversion Studio o equivalente), SKAN 4 lato Meta, coordinato con 04.

> ⚠️ **Soglia privacy SKAN** — campagne piccole → Apple nasconde source o manda solo coarse → bucket `unknown`, non forzare ([a-to-z §8](../attribution-a-to-z.md) gotchas). Meta soffre di più per la granularità campagne. Sintomo: traffico disperso in `unknown`. Fix: non forzare, accettare aggregato.

> ⚠️ **Doppio conteggio eventi** — due casi distinti. **Web** (Pixel+CAPI stesso evento): `event_id` condiviso deduplica. **App event mobile** (SDK Facebook + postback AppsFlyer): Meta NON deduplica automaticamente → mandare l'app event da UNA sola sorgente, non affidarsi al dedup. Sintomo: totale conversioni > reale. Fix: `event_id` sul web; sorgente unica per gli app event ([a-to-z §12](../attribution-a-to-z.md)).

> ⚠️ **EMQ basso** — match contratti basso → modeling Meta sottostima → bid scendono su campagne che in realtà convertono. Sintomo: Events Manager EMQ basso, CPA Ads Manager che sale su buone campagne. Fix: più PII hashed via CAPI (email/phone/external_id), monitora EMQ in Events Manager.

> ⚠️ **Leggere Ads Manager come verità contratti** — per iOS Meta è la lettura più sbagliata di tutte (finestra + modeling): verità = warehouse. Sintomo: "Meta dice N contratti", warehouse ne dice M (spesso M>N o distribuito diverso). Fix: riconcilia nel warehouse (determ + skan_modeled), mai Ads Manager come fonte contratti ([a-to-z §12](../attribution-a-to-z.md)).

> ⚠️ **Identity capture mancante** — senza né `setCustomerUserId(user_id)` né la cattura di `getAppsFlyerUID()` salvata dal backend, l'identity bridge resta vuoto → tratto install→contratto non ricostruibile nel join. NB: `setCustomerUserId` marca solo gli eventi **dalla chiamata in poi** (non retro-arricchisce l'install); il retro-collegamento è compito del bridge first-party. Fix: `setCustomerUserId(user_id)` al login/signup e/o salvare `appsflyer_id → user_id` dal backend. ([a-to-z §7](../attribution-a-to-z.md) bridge, [§12](../attribution-a-to-z.md))

## Differenze vs gemello (04-gads-ios)

- Dipendenza SKAN: ALTA vs media ([a-to-z §5](../attribution-a-to-z.md)).
- Finestra: 7d click / 1d view rigida vs data-driven → problema ciclo lungo più acuto qui.
- Ritorno: CAPI + PII (più adatto a papernest app) vs `gclid`/Enhanced Conversions (web-centrico).
- View-through: pesa molto di più (feed/reel).
- Quota determ più piccola → il mart aggregato pesa di più.
- Via in più: AEM app (probabilistico senza IDFA) che su Google iOS non ha equivalente diretto.

## Riga BigQuery finale (fact user-level, §7)

Riga determ (install riconosciuto):
`af-912 | lucia_02 | meta | fr_gaz_adv+ | ios | 55€ | determ. (PII/deeplink)` ([a-to-z §7](../attribution-a-to-z.md), riga lucia_02)

Riga install NON riconosciuto:
`af-518 | anna_04 | organic | — | ios | 62€ | unattributed`

Le riconosci: la colonna mostrata è `media_source_normalized`, **sempre valorizzata** (`meta` se riconosciuto, `organic` se no) — il raw sottostante può essere vuoto (report organico) e si preserva così com'è ([a-to-z §7](../attribution-a-to-z.md)). Per af-518 osserviamo chi/quando/firma; la campagna Meta di provenienza è **stima aggregata** nel mart (§8, `skan_modeled`), mai scritta sulla riga. Quota `unattributed` più alta che in 04 → il mart pesa di più. Nessuna riga-persona con `media_source_normalized` NULL né `tipo = slice SKAN`: SKAN/AEM sono aggregati e senza identità.

## [SOLO scenari iOS misti] Slice & gap allocation

- Come 04 ma con quota `unattributed` più alta (meno determ: ATT granted + match Meta = fetta piccola).
- Peso CV nell'allocazione particolarmente utile qui: campagne Advantage+ con CV alto vs basso divergono molto (esempio numerico in [a-to-z §8](../attribution-a-to-z.md)).
- Output nel mart, flag `attribution_type='skan_modeled'`, SEMPRE separato dal deterministico e MAI joinato a una persona — meccanica e gotchas (lag, soglia, coorte) in [a-to-z §8](../attribution-a-to-z.md), non riderivare.

## [SOLO scenari iOS paid] Appendice view-through

- 1d view Meta: impression senza click → nessun ID → solo SKAN view-through + modeling Meta. Quota rilevante del reported Meta può essere view-through modellato: altro motivo per non leggere Ads Manager come verità.
- Incrementality (geo holdout) = unico giudice del valore reale del view-through ([a-to-z §2](../attribution-a-to-z.md)).

## Rimandi

- [a-to-z §1](../attribution-a-to-z.md) (ATT opt-in), [§3](../attribution-a-to-z.md) (PII vantaggio), [§4](../attribution-a-to-z.md) (matrice), [§5](../attribution-a-to-z.md) (Google vs Meta), [§8](../attribution-a-to-z.md) (gap allocation), [§9](../attribution-a-to-z.md) (SKAN meccanica), [§10](../attribution-a-to-z.md) (ciclo lungo — sezione scritta per questo scenario).
- Spec sorgente: `specs/05-meta-ios.md`. Gemello: [04-gads-ios.md](04-gads-ios.md).