# Analysis summary — condizionatori-spagna

Digest deterministico da numbers.json. Generato per grill-off stage:structure.

---

## Headline number

**174,4 €** — costo stagionale estate (93 gg, 6 h/giorno, setpoint 26°C) di una villa 140 m² con climatizzatore classe G in Spagna 2026 (PVPC media 0,129 €/kWh).

---

## A1 — Confronto classi A+++ vs G per ogni abitazione

| Abitazione | A+++ (€/stag) | G (€/stag) | Risparmio € | Risparmio % |
|---|---|---|---|---|
| Monolocale 45 m² | 12,27 | 43,45 | 31,18 | 71,8% |
| Appartamento 90 m² | 27,27 | 96,57 | 69,30 | 71,8% |
| Villa 140 m² | 49,24 | 174,4 | 125,16 | 71,8% |

Il risparmio percentuale è identico (71,8%) per tutte le abitazioni — dipende solo dal rapporto SEER (8,5 / 2,4 = 3,54×).

**Payback upgrade (costo extra A+++ ~250 €):**
- Villa: 2,0 anni
- Appartamento: 3,6 anni
- Monolocale: 8,0 anni

---

## A2 — Il paradosso delle grandi case

Contro-intuitivo: la classe energetica conta più della dimensione.

| Confronto | Casa piccola G | Casa grande A+++ | Rapporto (piccola/grande) |
|---|---|---|---|
| Mono G (45 m²) vs Apt A+++ (90 m²) | 43,45 € | 27,27 € | **1,59×** |
| Apt G (90 m²) vs Villa A+++ (140 m²) | 96,57 € | 49,24 € | **1,96×** |
| Mono G (45 m²) vs Villa A+++ (140 m²) | 43,45 € | 49,24 € | 0,88× (paradosso NON vale) |

Il monolocale classe G da 45 m² consuma il 59% più dell'appartamento A+++ da 90 m².
L'appartamento G da 90 m² consuma quasi il doppio della villa A+++ da 140 m².

---

## A3 — Proiezioni lifetime (Villa G vs Villa A+++)

| Scenario | Villa G | Villa A+++ |
|---|---|---|
| 1 stagione | 174,4 € | 49,24 € |
| 5 stagioni | 872 € | 246 € |
| 12 stagioni (vita utile) | 2.093 € | 591 € |
| Risparmio cumulato (12 anni) | — | **1.502 €** |

---

## A4 — Sensibilità al setpoint (quanto pesa ogni grado)

Incremento costo per ogni grado sotto il setpoint raccomandato IDAE (26°C):
- Villa G: **11,91 €/°C** a stagione
- Villa A+++: 3,36 €/°C
- Appartamento G: 5,99 €/°C

Proiezioni Villa G con estate più calda (modello termofisico, non previsione):
- +1°C verano: 186,31 €
- +2°C: 198,22 €
- +3°C: 210,13 €

---

## A5 — Scenari prezzo energia (Villa G)

| Scenario | €/kWh | Costo stagionale Villa G |
|---|---|---|
| 2024 (min recente) | 0,128 | ~173 € |
| 2026 (attuale) | 0,129 | 174,4 € |
| 2022 (crisi energetica) | 0,287 | **388 €** |
| Stress +20% | 0,155 | 209,27 € |

---

## Analisi non calcolabili (flag)

- Consumo ventola-sola (fan only): [DA CALCOLARE — potenza nameplate non reperita]
- Consumo modo dry: [DA CALCOLARE — carico latente non modellato]
- Confronto IT vs ES (PUN/PVPC): fuori scope modello attuale

---

## Note metodologiche

Modello termofisico (carico sensibile): involucro (U=1,0 W/m²K, ACH=0,6) + apporti solari (250 W/m², SHGC=0,45) + apporti interni (4 W/m²). Ogni combinazione abitazione×classe risolve la potenza di picco → kWh/stagione → € con PVPC ES 2026. Assunzioni dichiarate, non calibrate su misure reali; cross-check OCU (~10%/°C vs modello 5,9-6,8%). Fonte prezzo: PVPC media annuale ES (costeenergia.es, pre-imposte).
