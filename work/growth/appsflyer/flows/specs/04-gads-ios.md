# SPEC 04 — Google Ads × iOS

Meta:
- OS: iOS · Canale: Google Ads (Search, YouTube, Display, App Campaign)
- Tipo attribution: **MISTO** — slice deterministico + slice SKAN aggregato + modeled
- Gemello: 05-meta-ios (stessa struttura mista, dipendenze diverse)
- Output file: `flows/04-gads-ios.md`

## Fatti vincolati — viaggio dati

### Step 1 — Click
- Click su YouTube/Search/Display (in app Google o web mobile). `gclid` generato come su Android.
- MA: il gclid serve solo finché sei nel mondo web/Google — vedi step 2.

### Step 2 — App Store: il muro
- **iOS non ha install referrer API**: il gclid NON attraversa lo store. Qualunque parametro click muore alla porta, salvo percorsi speciali (deep link se app già installata = non è un install flow).
- Questo è IL buco strutturale che genera tutto il resto dello scenario (SKAN, gap allocation).
- Config: niente da fare — è un limite piattaforma, si aggira con gli strumenti degli step seguenti.

### Step 3 — Install + primo open
- `appsflyer_id` nasce. IDFA disponibile SOLO se ATT opt-in (~13-35%, a-to-z §1).
- Config: ATT prompt design (timing/copy influenzano opt-in rate — leva reale).

### Step 4 — Attribution: lo SPLIT (cuore dello scenario)
Il traffico si spacca in slice — ogni install cade in UNO di questi:

1. **Slice deterministico**:
   - ATT granted su entrambi i lati → IDFA match con click Google.
   - Deep link / deferred deep link via OneLink — per Google raro nel flusso standard (il click lo gestisce Google, non passa da OneLink) [DA VERIFICARE: casi reali OneLink su traffico Google].
2. **Slice probabilistico AppsFlyer**: modeling su segnali tipo IP/user agent, consent-dependent — quota e affidabilità variabili [DA VERIFICARE policy probabilistic AppsFlyer × Google 2026].
3. **Slice SKAN (aggregato)**: Apple manda postback SKAN a Google (ad network registrato). Copia postback ad AppsFlyer se configurato il **secondary endpoint** (`NSAdvertisingAttributionReportEndpoint` in Info.plist → appsflyer). Campagna-level, mai user.
4. **Dentro Google**: modeled conversions proprie (search intent + first-party graph Google) — numeri di Ads Manager ≠ numeri AppsFlyer by design. Dipendenza SKAN di Google = MEDIA (a-to-z §5): compensa con i suoi dati.

- Dove lo vedi: AppsFlyer dashboard (slice 1-2 user-level; SKAN in report SKAN separato); Google Ads (suoi numeri modellati); MAI una vista unica user-level completa.
- Config: SKAN 4 attivo lato Google; secondary postback endpoint; SSOT AppsFlyer ON (dedup determ vs SKAN — a-to-z §4 correzione chiave).

### Step 5 — SKAN conversionValue
- Il postback SKAN porta il CV: mapping 6 bit NOSTRO su eventi precoci ("signup", "bolletta caricata", "preventivo") — a-to-z §9.
- 3 postback SKAN 4: 0-2gg fine / 3-7gg coarse / 8-35gg coarse. Il 3° è oro per ciclo contratto (a-to-z §9).
- Config: **CV schema configurato in AppsFlyer** (Conversion Studio o equivalente) — trappola #1 se manca: postback arrivano con CV vuoto.

### Step 6 — setCustomerUserId
- Colla, identico. Nota importante per iOS: la colla funziona SEMPRE per il tratto install→contratto (è roba nostra, non serve consenso ad-tracking) — quello che può mancare è il tratto click→install, non il resto.

### Step 7 — Eventi in-app + contratto
- Eventi user-level dentro AppsFlyer normalmente (il buio è a monte, non qui).
- Contratto firmato → backend.

### Step 8 — S2S ritorno
- (a) AppsFlyer S2S contratto → SSOT/LTV.
- (b) Verso Google: **limitato**. Il gclid per il flusso app-install iOS non esiste post-store → l'offline conversion import con gclid copre solo flussi web (Search → sito → app o lead web). Per il traffico app: eventi forwarded (slice determ) + SKAN CV. Enhanced Conversions (hashed PII) lato web parallelo. [DA VERIFICARE: opzioni 2026 Google per app-first iOS senza gclid — on-device measurement?]
- Il segnale a Google resta più povero che su Android: accettarlo e compensare con incrementality (a-to-z §2).

### Step 9 — Warehouse + gap allocation
- Righe miste: determ (`google_ads | it_luce_search | ios | determ.`) + righe NULL (`NULL | NULL | ios | slice SKAN`) — a-to-z §7 riga anna_04.
- Gap allocation: campagna×giorno, peso CV, flag `skan_modeled` — meccanica in a-to-z §8, NON riderivare, rimandare.

## Failure modes

1. **CV schema non configurato / fermo a SKAN 2** → trappola #1 (a-to-z §9): paghi il segnale, non lo leggi.
2. **Secondary postback endpoint mancante** → AppsFlyer non vede i postback SKAN → SSOT incompleta, gap allocation impossibile (non conosci il totale SKAN per campagna).
3. **SSOT off / doppio conteggio determ+SKAN** → install contati 2× (una volta user-level, una volta nel report SKAN).
4. **setCustomerUserId mancante** → identico sempre.
5. **Confronto ingenuo Ads Manager vs AppsFlyer** → numeri diversi by design (modeled vs misurato): non è un bug, è il motivo per cui si riconcilia nel warehouse (a-to-z §12).

## Differenze vs gemello (05-meta-ios)

- Dipendenza SKAN: Google MEDIA (compensa con search intent + first-party), Meta ALTA (a-to-z §5).
- Ritorno: Google gclid/EC (web-centrico), Meta CAPI (PII-centrico, più adatto al caso papernest app).
- Finestra: Google data-driven; Meta 7d click rigida → problema ciclo lungo più acuto su Meta.

## Slice & gap allocation (sezione obbligatoria — scenario misto)

- Ripartizione: quota determ dipende da ATT opt-in (13-35%) + deep link; il resto è SKAN/NULL.
- Allocazione NULL: rimando secco a a-to-z §8 (gap proporzionale + peso CV + gotchas lag/soglia/coorte).

## Appendice view-through (obbligatoria — iOS paid)

- Impression YouTube/Display senza click: nessun click ID, nessun token → quasi buio totale (a-to-z §4 ultima riga). Solo SKAN view-through (se configurato lato Google) e modeling interno Google. Trattare come "non misurabile user-level, solo aggregato/incrementality".

## Rimandi doc madre

- a-to-z §1 (ATT), §4 (matrice + correzione "iOS ≠ solo volumi"), §5, §8 (gap allocation), §9 (SKAN meccanica).
