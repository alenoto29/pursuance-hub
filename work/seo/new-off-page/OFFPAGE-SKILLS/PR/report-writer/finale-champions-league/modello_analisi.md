# Modello di analisi — Finale Champions League
> Come si arriva a ogni numero, passo per passo. Tutti i numeri sono calcolati da uno script deterministico (`compute_run.py`) — nessun numero è stimato a mente. **Modello appliance bottom-up**: potenza del dispositivo (W) × durata di visione (h) = consumo (kWh) × tariffa (€/kWh) = costo. Il modello è deliberatamente semplice: elettronica passiva, nessun calore di processo. Costanti comuni: tariffa **0,3024 €/kWh** (ARERA 2026) · tariffa F2 sera **0,3267 €/kWh** (ARERA + GME maggio 2026) · famiglie italiane con TV **25,2 milioni** (ISTAT).

---

## Il motore: appliance bottom-up

### Come calcoliamo il consumo (il motore)
**Cosa misura:** Quanta energia elettrica assorbe un dispositivo durante una partita o una serata Champions.

**Come si calcola:**
```
kWh = potenza [W] / 1000 × ore di visione [h]
€   = kWh × tariffa [€/kWh]
```
Zero termofisica, zero cicli termici: i dispositivi di consumo passivo (TV, laptop, tablet) si modellano come carichi costanti a potenza nominale. L'errore di questo assunto (standby/dimmer/brightness auto) è inferiore al 10% e dichiarato nelle assunzioni.

**Durate di visione (assunzioni scenario trasparenti):**

| Scenario | Durata | Contenuto |
|---|---|---|
| Solo la gara (match_only) | 1,83h | 90 min gara + 15 min HT + 5 min recupero medio |
| Partita tipo (full_viewing) | 3,0h | pre-partita 1h + gara 1,83h + post 17 min |
| Serata finale (final) | 3,5h | pre più lungo + gara + eventuali commenti + premiazione |
| Stagione tipica | 8 partite × 3h = 24h | spettatore italiano medio (stima) |
| Stagione hardcore | 13 partite × 3h = 39h | tifoso che segue la squadra italiana fino alla finale |

**Dispositivi e wattage (assunzioni trasparenti — ENEA + specifiche produttori):**

| Dispositivo | Watt | Fonte/nota |
|---|---|---|
| TV 43" smart LED classe A 2024 | 38W | ENEA prod. 43" LED classe A EU 2021, range 35–42W |
| TV 55" smart LED classe C 2022 | 82W | ENEA prod. 55" LED classe C, range 75–90W |
| TV 65" vecchia classe F + soundbar | 195W | ENEA 65" pre-2021 150-175W + soundbar 25-35W |
| Tablet 10" (iPad / Samsung Tab) | 6W | Spec. ufficiali: batteria ~30Wh, autonomia ~5h = 6W |
| Laptop ultrabook 13" (MacBook Air M2) | 18W | Apple energy report: 18W durante riproduzione video |
| Laptop standard 15" (business/studenti) | 35W | Spec. generiche Intel/AMD 15", streaming: 30–40W |
| Laptop gaming 15" (ASUS ROG, MSI) | 110W | Misurato in streaming: GPU attiva HW-decode + 144Hz = 90–130W |

---

## Le analisi — Angolo A

### #A1 — Costo per partita (profilo TV × tariffa)
**Cosa misura:** Quanto spende ogni profilo di telespettatore per guardare una singola partita di Champions League, a tariffa piatta e a tariffa F2 sera.

**Come si calcola:**
```
kWh = W × 3,0h / 1000
€_flat = kWh × 0,3024
€_F2   = kWh × 0,3267
```

**Esempio concreto (TV 65" F + soundbar, serata tipo):**
195W × 3,0h / 1000 = **0,585 kWh** → tariffa flat: 0,585 × 0,3024 = **€0,177** · tariffa F2: 0,585 × 0,3267 = **€0,191**

**Risultati:**

| Profilo | W | kWh/partita | €/partita flat | €/partita F2 |
|---|---|---|---|---|
| TV 43" classe A (Spettatore attento) | 38 | 0,114 | €0,035 | €0,037 |
| TV 55" classe C (Telespettatore tipo) | 82 | 0,246 | €0,074 | €0,080 |
| TV 65" F + soundbar (Tifoso da poltrona) | 195 | 0,585 | €0,177 | €0,191 |

### #A2 — Costo per stagione (8 partite)
**Cosa misura:** Il costo cumulato di una stagione Champions per lo spettatore italiano medio (8 partite × 3h).

**Come si calcola:** `€_stagione = kWh/partita × 8 × tariffa`

**Risultati:**

| Profilo | kWh/stagione | €/stagione flat | €/stagione F2 |
|---|---|---|---|
| TV 43" classe A | 0,912 | **€0,28** | €0,30 |
| TV 55" classe C | 1,968 | **€0,60** | €0,64 |
| TV 65" F + soundbar | 4,680 | **€1,42** | €1,53 |
| Tifoso hardcore (13 partite) | 7,605 | **€2,30** | €2,49 |

### #A3 — Impatto PUN F2 sulla finale (sabato sera, 21:00)
**Cosa misura:** Quanto costa in più la finale rispetto a una partita ipotetica di mezzogiorno, per il premium F2 della fascia sera.

**Come si calcola:**
```
F2 premium retail = 0,0243 €/kWh (GME maggio 2026: F2 131,44 vs F1 107,17 €/MWh)
€_premium_finale = kWh_finale × 0,0243
```

La finale è sabato ore 21:00 → fascia F2 per tutta la durata (3,5h).

| Profilo | kWh finale | €_flat | €_F2 | Premium € | Premium % |
|---|---|---|---|---|---|
| TV 43" A | 0,133 | €0,040 | €0,043 | +€0,003 | +8,2% |
| TV 55" C | 0,287 | €0,087 | €0,094 | +€0,007 | +8,1% |
| TV 65" F + soundbar | 0,683 | €0,206 | €0,223 | +€0,017 | +8,0% |

**Nota metodologica:** il premium F2 è applicato alla componente energia variabile; si tratta del delta retail, non del delta wholesale grezzo (PUN F2−F1 = +22,7% wholesale ≠ +8% retail perché le componenti fisse di rete/oneri non variano). Il dato 0,0243 €/kWh è la stima retail attuale, non la variazione wholesale.

### #A4 — Scala nazionale (serata finale)
**Cosa misura:** Quante kWh e quanti € spendono collettivamente gli italiani che guardano la finale.

**Come si calcola:**
```
kWh_nazionali = N_HH × kWh_per_HH
€_nazionali   = kWh_nazionali × tariffa_flat
```

Mix realistico TV italiane (assunzione dichiarata): 20% 65" F+soundbar / 45% 55" C / 35% 43" A
→ kWh medio per HH (finale 3,5h): 0,20×0,683 + 0,45×0,287 + 0,35×0,133 = **0,312 kWh/HH**

| Scenario | HH guardano | GWh totale | Costo totale |
|---|---|---|---|
| Finale senza squadra italiana | 7,0 milioni | **2,185 GWh** | **€661.000** |
| Finale con squadra italiana | 10,0 milioni | **3,121 GWh** | **€944.000** |
| Stagione intera (15M HH, 8 partite) | 15,0 milioni | **32,112 GWh** | **€9,71 milioni** |

### #A5 — Confronto europeo (stessa finale, tariffe diverse)
**Cosa misura:** Quanto spende uno spettatore italiano vs spagnolo, tedesco, francese per guardare la stessa finale sulla stessa TV (55" C, 3,5h).

**Fonte:** Eurostat nrg_pc_204, H2 2024, famiglie, band DB, IVA inclusa (approssimativo).

| Paese | Tariffa €/kWh | €/finale (0,287 kWh) | vs Italia |
|---|---|---|---|
| Spagna | 0,188 | €0,054 | −38% |
| Francia | 0,228 | €0,065 | −25% |
| **Italia** | **0,302** | **€0,087** | — |
| Germania | 0,392 | €0,112 | +29% |

L'italiano paga il **61% in più** dello spagnolo per vedere la stessa finale sullo stesso schermo.

---

## Le analisi — Angolo B

### #B1 — Consumo per partita (4 dispositivi)
**Cosa misura:** Quanto kWh e quanti centesimi costa guardare una Champions su tablet, ultrabook, laptop standard o gaming.

**Risultati per serata tipo (3h):**

| Dispositivo | W | kWh/match | €/match flat |
|---|---|---|---|
| Tablet 10" | 6 | **0,018** | €0,005 |
| Laptop ultrabook 13" | 18 | **0,054** | €0,016 |
| Laptop standard 15" | 35 | **0,105** | €0,032 |
| *(Smart TV 43" A — riferimento)* | 38 | *0,114* | *€0,034* |
| Laptop gaming 15" | 110 | **0,330** | €0,100 |

**La sorpresa:** il laptop gaming (110W) consuma più dell'intera catena TV+streamer (smart TV 43" A + Chromecast: ~42W totali). Per guardare la Champions si paga quasi **3× in più** rispetto a una TV efficiente.

### #B2 — Stagione (8 partite × 3h) + equivalenze
**Cosa misura:** Il costo cumulato a stagione e — per dare concretezza — quante "operazioni quotidiane" corrispondono a quel consumo.

| Dispositivo | kWh/stagione | €/stagione | Equivale a… |
|---|---|---|---|
| Tablet 10" | 0,144 | €0,04 | 0,2 lavaggi lavatrice 60°C |
| Laptop ultrabook | 0,432 | €0,13 | 0,5 lavaggi lavatrice |
| Laptop standard | 0,840 | €0,25 | 0,9 lavaggi lavatrice |
| Laptop gaming | 2,640 | **€0,80** | **2,9 lavaggi lavatrice** / 5,3 sessioni asciugacapelli / 264h LED |

**Il paradosso del gaming laptop:** guardare 8 partite di Champions su un laptop gaming consuma quanto **3 cicli di lavatrice a 60°C** — o 5 sessioni di asciugacapelli da 15 minuti. Con il tablet, le stesse 8 partite pesano quanto **meno di un quinto di un bucato**.

### #B3 — Confronto gaming vs tablet a scala nazionale
**Cosa misura:** Quanto risparmio collettivo ci sarebbe se parte degli italiani che guardano su gaming laptop passasse al tablet.

**Come si calcola:**
```
Δ_kWh = (kWh_gaming − kWh_tablet) × N_HH
Δ_€   = Δ_kWh × tariffa_flat
```

Se 1 milione di italiani che guardano Champions su gaming laptop passasse al tablet:
- Risparmio stagionale: **2.496.000 kWh** = 2,5 GWh
- Risparmio economico: **€754.800** → circa €755.000/anno

---

## Tabelle dei risultati (riferimento rapido)

### Angolo A — TV per partita (full viewing 3h)

| Profilo | W | kWh/match | €/match flat | €/match F2 | kWh/stag (×8) | €/stag flat |
|---|---|---|---|---|---|---|
| TV 43" classe A | 38 | 0,114 | €0,035 | €0,037 | 0,912 | €0,28 |
| TV 55" classe C | 82 | 0,246 | €0,074 | €0,080 | 1,968 | €0,60 |
| TV 65" F+soundbar | 195 | 0,585 | €0,177 | €0,191 | 4,680 | €1,42 |

### Angolo A — Finale (3,5h)

| Profilo | kWh | €_flat | €_F2 | Premium F2 |
|---|---|---|---|---|
| TV 43" classe A | 0,133 | €0,040 | €0,043 | +€0,003 (+8,2%) |
| TV 55" classe C | 0,287 | €0,087 | €0,094 | +€0,007 (+8,1%) |
| TV 65" F+soundbar | 0,683 | €0,206 | €0,223 | +€0,017 (+8,0%) |

### Angolo B — Dispositivi per partita e stagione

| Dispositivo | W | kWh/match (3h) | €/match | kWh/stag (×8) | €/stag |
|---|---|---|---|---|---|
| Tablet 10" | 6 | 0,018 | €0,005 | 0,144 | €0,04 |
| Laptop ultrabook | 18 | 0,054 | €0,016 | 0,432 | €0,13 |
| Laptop standard | 35 | 0,105 | €0,032 | 0,840 | €0,25 |
| Laptop gaming | 110 | 0,330 | €0,100 | 2,640 | **€0,80** |

### Scala nazionale — serata finale

| Scenario HH | Mix TV | GWh | €_totale |
|---|---|---|---|
| 7M (senza IT) | mix realistico | 2,185 | **€661.000** |
| 10M (con IT) | mix realistico | 3,121 | **€944.000** |
| Stagione 15M HH | mix realistico | 32,112 | **€9,71 milioni** |

---

## Fonti
ARERA (tariffa monorario 2026) · GME (PUN fasce maggio 2026) · ISTAT (famiglie, penetrazione TV) · Eurostat nrg_pc_204 H2 2024 (prezzi EU, approssimativo) · ENEA database etichette energetiche TV · Specifiche produttori Apple / Samsung / ASUS (wattage dispositivi) · Auditel (stime audience, riferimento finali UCL 2022-25). Parametri di visione = assunzioni di scenario trasparenti. Dati al 2 giugno 2026.
