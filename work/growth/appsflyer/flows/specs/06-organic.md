# SPEC 06 — Organic × App Store / Play Store

Meta:
- OS: entrambi · Canale: nessuno — discovery organica (ricerca store diretta, word of mouth, SEO web → store)
- Tipo attribution: **residuale** — organic non è misurato, è ciò che resta
- Gemello: nessuno; contrasto = tutti i paid (organic è il denominatore comune)
- Output file: `flows/06-organic.md`

## Fatti vincolati — viaggio dati

### Step 1 — Discovery (niente click ad)
Tre porte d'ingresso principali:
1. **Ricerca store diretta** ("papernest" / "facture" in App Store/Play Store) — nessun touchpoint tracciabile a monte.
2. **SEO / sito web** → pagina papernest → badge "Scarica l'app". QUI c'è una scelta strategica (step 1b).
3. **Word of mouth / diretto** — zero segnale.

### Step 1b — Il bivio OneLink (unico punto di CONFIG dello scenario)
- Badge store con link "nudo" (link diretto store) → install finisce in **organic**: perdi la distinzione "SEO ha portato questo install".
- Badge store con **OneLink taggato** (UTM/campaign params) → AppsFlyer attribuisce a **owned media** (es. media_source = website / seo) → SEO diventa misurabile come canale.
- Azione team: taggare con OneLink TUTTI i touchpoint owned (sito, email, QR code, social organico) — così "organic" resta pulito = solo vera discovery store + WOM.
- Nota SEO (mestiere di Alessandro): senza questo tagging il lavoro SEO→app è invisibile nel funnel app.

### Step 2 — Store
- Visita store senza referrer/parametri (per la porta 1 e 3; la porta 2 taggata diventa owned, esce da questo scenario).

### Step 3 — Install + primo open
- `appsflyer_id` nasce come sempre. Nessun referrer (Android), nessun token ASA, nessun click da matchare.

### Step 4 — Attribution: il residuo
- AppsFlyer cerca match dentro le lookback window (click/impression dei canali integrati) → **nessun match** → `media_source = organic`.
- Concetto chiave: **organic = bucket di default**, non misurazione positiva. Contiene: vera discovery, WOM, ma anche TUTTI i fallimenti di attribution degli altri scenari (SDK ASA rotto → ASA finisce qui; referrer perso → idem). Organic che cresce può = marketing che funziona O tracking che si rompe.
- Dove lo vedi: AppsFlyer dashboard, media_source organic.
- Config: nessuna per "attivare" organic; igiene = config corretta degli ALTRI canali (ogni fix altrui pulisce organic).

### Step 5 — setCustomerUserId
- Identico: la colla funziona per l'organico ESATTAMENTE come per il paid. Punto importante: **l'utente organico ha il viaggio install→contratto user-level completo** — è tutto first-party nostro.

### Step 6-7 — Eventi in-app + contratto
- Standard, user-level pieno.

### Step 8 — S2S ritorno: nessun engine da alimentare
- Nessuna piattaforma a cui rimandare (non c'è ad account dietro).
- (a) AppsFlyer S2S contratto comunque → cohort LTV organic (benchmark qualità: LTV organic vs paid per canale = domanda ricorrente del management).

### Step 9 — Warehouse: la baseline
- Riga esempio: `af-104 | sara_06 | organic | — | ios | 51€ | organic` (colonna media_source mostrata = `media_source_normalized`; nel raw export organico i campi attribution sono vuoti — COALESCE dichiarato, a-to-z §7).
- NB: `campaign` vuota qui è NORMALE (l'organico non ha campagna). Vero organico e paid non riconosciuto restano indistinguibili a livello riga — la quota paid si stima solo nel mart aggregato (a-to-z §8), mai riclassificando la riga-persona.
- Valore strategico: organic = **baseline per incrementality** (a-to-z §2) — il geo holdout confronta proprio "cosa succede all'organico quando spengo il paid".

## Failure modes

1. **Cannibalizzazione brand**: user organico (già deciso) clicca brand ad (ASA brand / Google brand) → contato paid → paid sovrastimato, organic sottostimato. Rilevabile solo con incrementality (a-to-z §4 riga SEO).
2. **Link owned non taggati** → SEO/email/QR finiscono in organic → lavoro SEO invisibile, organic gonfio.
3. **Tracking rotto altrove** → organic cresce artificialmente (assorbe i fallimenti). Sintomo da monitorare: salto di organic share concomitante a un cambio SDK/config.
4. **setCustomerUserId mancante** → identico sempre (e per organic è l'UNICO collegamento esistente, non c'è nemmeno un report piattaforma di riserva).

## Differenze vs scenari paid (sezione "differenze vs gemello" adattata)

- Nessun click ID, nessun ritorno S2S engine, nessuna finestra.
- Attribution per esclusione, non per match.
- Ma stesso identico tratto install→contratto→warehouse: la colla non distingue paid/organic.

## View-through

Non applicabile (nessuna impression paid). Omettere sezione.

## Rimandi doc madre

- a-to-z §2 (incrementality — organic come baseline), §4 (riga SEO/organico + cannibalizzazione), §7 (join).
