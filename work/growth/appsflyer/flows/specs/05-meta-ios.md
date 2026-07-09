# SPEC 05 — Meta × iOS

Meta:
- OS: iOS · Canale: Meta (FB/IG feed, reel, stories; Advantage+ app campaigns)
- Tipo attribution: **MISTO** — lo scenario più difficile dei 6 (SKAN-dipendente + finestra corta + ciclo contratto lungo)
- Gemello: 04-gads-ios (stessa struttura; qui dipendenza SKAN più alta e finestra più rigida)
- Output file: `flows/05-meta-ios.md`

## Fatti vincolati — viaggio dati

### Step 1 — Click (o view)
- Click su ad in FB/IG → `fbclid`. View-through pesa molto (feed/reel: 1d view) — vedi appendice.
- Per il web iOS Meta usa AEM (Aggregated Event Measurement); per il flusso APP il regime è SKAN-centrico. AEM citato come contesto, non protagonista qui [DA VERIFICARE: perimetro AEM app vs web 2026].

### Step 2 — App Store: stesso muro di 04
- fbclid non attraversa lo store (no install referrer iOS). Identico buco strutturale — rimando a 04 step 2, non riderivare.

### Step 3 — Install + primo open
- `appsflyer_id` nasce; IDFA solo con doppio consenso (ATT nell'app + segnale lato Meta) → quota determ piccola.
- Config: ATT prompt design.

### Step 4 — Attribution: lo SPLIT
1. **Slice deterministico** (piccolo): ATT granted + match Meta; deep link dove esiste.
2. **Slice SKAN**: postback Apple → Meta; copia ad AppsFlyer via secondary endpoint (identico a 04).
3. **Dentro Meta**: Advantage+ = modeling aggressivo; numeri Ads Manager fortemente modellati. Dipendenza SKAN ALTA (a-to-z §5): AEO/Advantage+ sensibile a CV mapping e soglia privacy.
- Dove lo vedi: AppsFlyer (slice determ user-level + report SKAN), Ads Manager (numeri modellati, ≠ by design).
- Config: SSOT ON, secondary endpoint, SKAN 4 lato Meta.

### Step 5 — SKAN conversionValue (più critico che in 04)
- Meta ottimizza AEO/value su CV → schema CV mal fatto = delivery peggiora DAVVERO (non solo reporting).
- **Lo schema CV è per-APP, non per-network**: lo stesso mapping 6 bit serve Google e Meta insieme → va progettato una volta, bene, per entrambi (decisione condivisa con 04).
- Eventi precoci nel CV: "bolletta caricata"/"preventivo" (a-to-z §10). 3° postback (8-35gg) = contratto entro 35gg visibile almeno coarse=high.
- Config: CV schema (trappola #1), coordinato con 04.

### Step 6 — setCustomerUserId
- Colla, identico. Stesso punto di 04: install→contratto è sempre user-level nostro.

### Step 7 — Eventi in-app + il problema finestra (SPECIFICO papernest)
- **Finestra Meta 7d click / 1d view** vs ciclo ricerca→firma contratto energia che spesso la supera (a-to-z §10).
- Fix vincolato (a-to-z §10): evento intermedio precoce ad alto valore DENTRO la finestra → è il segnale su cui Meta ottimizza; il contratto arriva dopo via CAPI ma spesso fuori attribuzione Meta.
- Conseguenza pratica: dentro Ads Manager il contratto può NON comparire mai — la verità contratti per campagna Meta iOS vive nel warehouse (determ + skan_modeled), non in Ads Manager.

### Step 8 — S2S ritorno
- (a) AppsFlyer S2S contratto → SSOT/LTV.
- (b) **Meta CAPI**: contratto come evento server con hashed email/phone + external_id + event_id. Vantaggio PII papernest al massimo qui (a-to-z §3). EMQ da monitorare in Events Manager.
- (c) Dedup event_id Pixel⇄CAPI se il funnel tocca anche web.
- Config: CAPI, hashing, event_id, EMQ; scegliere quali eventi mandare anche se fuori finestra (servono comunque al modeling Meta [DA VERIFICARE: uso Meta di eventi out-of-window 2026]).

### Step 9 — Warehouse + gap allocation
- Righe miste come 04. Esempio determ: `af-912 | lucia_02 | meta | it_gas_adv+ | ios | 55€ | determ. (PII/deeplink)` (a-to-z §7).
- Quota NULL attesa più alta che su Google (meno determ) → gap allocation pesa di più. Rimando a-to-z §8.

## Failure modes

1. **CV schema non configurato** → qui è doppio danno: reporting cieco E delivery Advantage+ peggiora (ottimizza su segnale vuoto).
2. **Soglia privacy SKAN**: campagne piccole → Apple nasconde source o manda solo coarse → bucket `unknown`, non forzare (a-to-z §8 gotchas). Meta soffre di più per la granularità campagne.
3. **event_id mancante** → doppio conteggio (identico a 02).
4. **EMQ basso** → match contratti basso → modeling Meta sottostima → bid scendono su campagne che in realtà convertono.
5. **Leggere Ads Manager come verità contratti** → per iOS Meta è la lettura più sbagliata di tutte (finestra + modeling): verità = warehouse.
6. **setCustomerUserId mancante** → identico sempre.

## Differenze vs gemello (04-gads-ios)

- Dipendenza SKAN: ALTA vs media.
- Finestra: 7d click/1d view rigida vs data-driven → problema ciclo lungo più acuto qui.
- Ritorno: CAPI+PII (più adatto a papernest app) vs gclid/EC (web-centrico).
- View-through: pesa molto di più (feed/reel).
- Quota determ più piccola → gap allocation più importante.

## Slice & gap allocation (sezione obbligatoria — scenario misto)

- Come 04 ma con NULL share più alta. Peso CV nella allocazione particolarmente utile qui (campagne Advantage+ con CV alto vs basso divergono molto — esempio numerico a-to-z §8).

## Appendice view-through (obbligatoria — iOS paid)

- 1d view Meta: impression senza click → nessun ID → solo SKAN view-through + modeling Meta. Quota rilevante del reported Meta può essere view-through modellato: altro motivo per non leggere Ads Manager come verità. Incrementality (geo holdout) = unico giudice del valore reale del view-through (a-to-z §2).

## Rimandi doc madre

- a-to-z §1, §3 (PII vantaggio), §4, §5, §8, §9, §10 (ciclo lungo — sezione scritta per questo scenario).
