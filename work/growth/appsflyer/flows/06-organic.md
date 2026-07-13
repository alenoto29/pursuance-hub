# Flusso Organic × App Store / Play Store — residuale (bucket di default)

> Spec sorgente: `specs/06-organic.md` · Doc madre: [attribution-a-to-z.md](../attribution-a-to-z.md)
> Tipo attribution: residuale — organic non è misurato, è ciò che resta

## TL;DR

- Organic non è una misurazione positiva: è il **bucket di default** di AppsFlyer. Niente match dentro le lookback window → `media_source = organic`. Contiene vera discovery store + WOM, MA ANCHE tutti i fallimenti di attribution degli scenari paid (SDK ASA rotto, referrer perso) → organic che cresce può = marketing che funziona O tracking che si rompe.
- Nessun click ID, nessun ritorno S2S verso un engine, nessuna finestra. Attribution per esclusione, non per match. Config non si "attiva": igiene = config corretta degli ALTRI canali (ogni fix altrui pulisce organic).
- Il bivio OneLink è l'unico punto di CONFIG: badge store con link nudo → organic; badge con OneLink taggato → owned media (`website`/`seo`) → SEO misurabile come canale. Senza questo tagging il lavoro SEO→app è invisibile nel funnel app.
- Stesso identico tratto install→contratto→warehouse del paid: `setCustomerUserId` è la colla e non distingue paid/organic. L'utente organico ha viaggio user-level first-party completo.
- Organic = **baseline per incrementality**: il geo holdout confronta "cosa succede all'organico quando spengo il paid" ([a-to-z §2](../attribution-a-to-z.md)).

## Viaggio dati (spina dorsale)

| # | Step | Cosa succede | ID in gioco | Dove lo vedi | Config richiesta |
|---|------|--------------|-------------|--------------|------------------|
| 1 | Discovery (niente click ad) | Tre porte d'ingresso: (1) ricerca store diretta ("papernest"/"facture" in App Store/Play Store) — nessun touchpoint tracciabile a monte; (2) SEO/sito web → pagina papernest → badge "Scarica l'app" (qui si apre il bivio step 1b); (3) word of mouth/diretto — zero segnale. | nessuno a monte | — | Nessuna |
| 1b | Bivio OneLink (unico punto di CONFIG) | Badge store con link "nudo" → install finisce in **organic**: perdi la distinzione "SEO ha portato questo install". Badge con **OneLink taggato** → AppsFlyer attribuisce a **owned media** → SEO misurabile come canale. Parametri OneLink corretti: **`pid`** (media source, es. `pid=seo`) e **`c`** (campaign) — sono i parametri nativi AppsFlyer, NON "UTM" generici (gli UTM servono a GA, non guidano l'attribution AppsFlyer). Azione team: taggare con OneLink (`pid`/`c`) TUTTI i touchpoint owned (sito, email, QR code, social organico) così organic resta pulito = solo vera discovery store + WOM. Nota SEO: senza questo tagging il lavoro SEO→app è invisibile nel funnel app. | OneLink `pid`/`c` (se taggato) | AppsFlyer dashboard (`media_source = seo`/`website` vs `organic`) | OneLink tagging (`pid`/`c`) di tutti i touchpoint owned |
| 2 | Store | Visita store senza referrer/parametri (porte 1 e 3; la porta 2 taggata diventa owned, esce da questo scenario). | nessuno | — | Nessuna |
| 3 | Install + primo open | `appsflyer_id` nasce come sempre. Nessun referrer (Android), nessun token ASA, nessun click da matchare. | `appsflyer_id` | AppsFlyer dashboard (install) | Nessuna |
| 4 | Attribution: il residuo | AppsFlyer cerca match dentro le lookback window (click/impression dei canali integrati) → **nessun match** → bucket **Organic** (così in dashboard; nel raw export i campi attribution restano vuoti → `media_source_normalized = 'organic'`, [a-to-z §7](../attribution-a-to-z.md)). Organic = bucket di default, non misurazione positiva: contiene vera discovery, WOM, ma anche TUTTI i fallimenti di attribution degli altri scenari (SDK ASA rotto → ASA finisce qui; referrer perso → idem). Organic che cresce può = marketing che funziona O tracking che si rompe. Config: nessuna per "attivare" organic; igiene = config corretta degli ALTRI canali (ogni fix altrui pulisce organic). | `appsflyer_id`, `media_source = organic` | AppsFlyer dashboard (`media_source = organic`) | Nessuna diretta; igiene = config corretta degli altri canali |
| 5 | setCustomerUserId | Identico: la colla funziona per l'organico ESATTAMENTE come per il paid. L'utente organico ha il viaggio install→contratto user-level completo — è tutto first-party nostro. | `appsflyer_id ⇄ customer_user_id` | — | `setCustomerUserId(user_id)` al login/signup backend |
| 6-7 | Eventi in-app + contratto | Standard, user-level pieno. Signup, facture chargée, devis, contratto firmato (backend: user_id, valore €, offerta, PII). | `appsflyer_id`, `customer_user_id`, €, offerta | AppsFlyer in-app events; backend interno | Nessuna specifica |
| 8 | S2S ritorno: nessun engine da alimentare | Nessuna piattaforma a cui rimandare (non c'è ad account dietro). (a) AppsFlyer S2S contratto comunque → cohort LTV organic (benchmark qualità: LTV organic vs paid per canale = domanda ricorrente del management). | `appsflyer_id`, `customer_user_id` | AppsFlyer S2S → SSOT/cohort LTV organic | AppsFlyer S2S |
| 9 | Warehouse: la baseline | Riga esempio: `af-104 \| sara_06 \| organic \| — \| ios \| 51€ \| organic` (colonna mostrata = `media_source_normalized`; nel raw export organico i campi attribution sono vuoti). NB: `campaign` vuoto è NORMALE (l'organico non ha campagna). Attenzione al punto sottile: nel modello a 4 oggetti (§7) `media_source_normalized = 'organic'` contiene SIA il vero organico SIA il paid iOS non riconosciuto — **indistinguibili a livello riga**. La quota "in realtà paid" dentro l'organic si stima solo nel mart aggregato (§8), mai riclassificando la riga-persona. Valore strategico: organic = baseline per incrementality ([a-to-z §2](../attribution-a-to-z.md)) — il geo holdout confronta "cosa succede all'organico quando spengo il paid". | `appsflyer_id`, `customer_user_id`, `media_source_normalized = organic` (raw vuoto), `campaign` vuoto | BigQuery (fact user-level, §7) | AppsFlyer raw data export → BigQuery |

## Failure modes

> ⚠️ **Cannibalizzazione brand** — user organico (già deciso) clicca brand ad (ASA brand / Google brand) → contato paid → paid sovrastimato, organic sottostimato. Rilevabile solo con incrementality ([a-to-z §4](../attribution-a-to-z.md) riga SEO). Sintomo: paid brand performa "troppo bene" vs organic che cala. Fix: incrementality (geo holdout) per separare, non report platform.

> ⚠️ **Link owned non taggati** — SEO/email/QR finiscono in organic → lavoro SEO invisibile, organic gonfio. Sintomo: organic share alto non spiegato dalla brand search. Fix: taggare con OneLink tutti i touchpoint owned (sito, email, QR code, social organico) → diventano `media_source = website`/`seo`.

> ⚠️ **Tracking rotto altrove** — organic cresce artificialmente (assorbe i fallimenti degli altri scenari). Sintomo da monitorare: salto di organic share concomitante a un cambio SDK/config. Fix: indagare il canale rotto (SDK ASA, referrer Android), ogni fix altrui pulisce organic.

> ⚠️ **Identity capture mancante** — identico sempre, ma per organic è l'UNICO collegamento esistente (non c'è nemmeno un report piattaforma di riserva). Senza né `setCustomerUserId(user_id)` né la cattura di `getAppsFlyerUID()` dal backend, l'identity bridge resta vuoto. NB: `setCustomerUserId` marca solo gli eventi dalla chiamata in poi; il retro-collegamento install→utente è compito del bridge first-party ([a-to-z §7](../attribution-a-to-z.md)). Sintomo: install organici senza legame contratto nel warehouse. Fix: `setCustomerUserId(user_id)` al login/signup e/o salvare `appsflyer_id → user_id` dal backend.

## Differenze vs scenari paid

- Nessun click ID, nessun ritorno S2S engine, nessuna finestra.
- Attribution per esclusione, non per match.
- Ma stesso identico tratto install→contratto→warehouse: la colla (`setCustomerUserId`) non distingue paid/organic.

## Riga BigQuery finale

`af-104 | sara_06 | organic | — | ios | 51€ | organic` ([a-to-z §7](../attribution-a-to-z.md) per la struttura a 4 oggetti)

La riconosci: `media_source_normalized = 'organic'` (nel raw export organico i campi attribution sono vuoti — la normalizzazione è il COALESCE dichiarato, [a-to-z §7](../attribution-a-to-z.md)), `campaign` vuoto (l'organico non ha campagna), `tipo = organic`. Punto chiave del modello a 4 oggetti: questa stessa riga `organic` può essere vero organico O paid iOS non riconosciuto — a livello riga sono indistinguibili; la quota paid si stima solo nel mart (§8). Organic = baseline per incrementality ([a-to-z §2](../attribution-a-to-z.md)).

## Rimandi

- [a-to-z §2](../attribution-a-to-z.md) (incrementality — organic come baseline), [§4](../attribution-a-to-z.md) (riga SEO/organico + cannibalizzazione), [§7](../attribution-a-to-z.md) (warehouse join).
- Spec sorgente: `specs/06-organic.md`. Contrasto: tutti i paid (01-05).