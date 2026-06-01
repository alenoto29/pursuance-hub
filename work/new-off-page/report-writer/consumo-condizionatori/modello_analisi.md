# Modello di analisi — Consumo condizionatori
> Come si arriva a ogni numero, passo per passo. Tutti i numeri sono calcolati da uno script deterministico (mai stimati a mente). Costanti comuni: prezzo luce **0,30 €/kWh** (ARERA 2026) · stagione **93 giorni** (15 giugno-15 settembre) · bolletta estiva senza AC ≈ **227 €**.

## Le 3 analisi del modello

### #2 — Temperatura — quanto costa un grado in più
**Cosa misura:** Quanto si aggiunge in bolletta se l'estate è più calda, casa per casa.

**Come si calcola:** 1) Costo di un grado-giorno = consumo stagione (kWh) ÷ gradi-giorno dell'anno × prezzo luce. 2) Costo per +X°C = costo di un grado-giorno × giorni della stagione × X.

**Esempio concreto (villetta vecchia):** Costo di un grado-giorno = 1.431 kWh ÷ 380 gradi-giorno × 0,30 € = **1,14 €**. Un grado in più per tutta la stagione = 93 gradi-giorno in più. Quindi +3 °C = 1,14 € × 93 × 3 = **317 €**.

**Input e valori:**

| Cosa | Valore | Fonte |
|---|---|---|
| Consumo stagione per casa | vedi #1 | calcolato |
| Gradi-giorno Italia 2024 (CDD) | 380 | Eurostat nrg_chdd |
| Giorni stagione | 93 (15 giu-15 set) | scelta |
| Prezzo luce | 0,30 €/kWh | ARERA 2026 |

**Cosa restituisce:** € extra per +1…+5 °C, cumulato sulla stagione (tabella sotto).

### #8 — Efficienza — vecchio split vs A+++
**Cosa misura:** Quanto si risparmia a parità di fresco cambiando un apparecchio vecchio con uno A+++.

**Come si calcola:** 1) Consumo = fresco da produrre (kWh termici) ÷ efficienza dell'apparecchio (SEER). 2) Risparmio = (consumo vecchio − consumo nuovo) × prezzo luce.

**Esempio concreto (villetta vecchia):** Stesso fresco da produrre = 3.720 kWh termici. Vecchio (efficienza 2,60): 3.720 ÷ 2,60 = 1.431 kWh. A+++ (efficienza 8,5): 3.720 ÷ 8,5 = 438 kWh. Risparmio = (1.431 − 438) × 0,30 € = **300 €/anno** (−69%).

**Input e valori:**

| Cosa | Valore | Fonte |
|---|---|---|
| Fresco da produrre per casa | kWh termici | calcolato |
| Efficienza vecchio (SEER) | 2,6 villetta / 3,2 trilocale | etichetta EU / ENEA |
| Efficienza A+++ (SEER) | 8,5 | etichetta EU / ENEA |
| Prezzo luce | 0,30 €/kWh | ARERA 2026 |

**Cosa restituisce:** kWh prima/dopo, € risparmiati all'anno, % di consumo tagliato.

### #10 — Fasce — conviene spostare l'AC di sera?
**Cosa misura:** Se accendere il condizionatore di sera invece che di giorno fa risparmiare (oggi no).

**Come si calcola:** 1) Premio sera = prezzo fascia sera (F2) − prezzo fascia giorno (F1). 2) Costo dello spostamento = consumo AC (kWh) × premio sera.

**Esempio concreto (villetta vecchia):** La sera (fascia F2) costa 0,02 € in più per kWh (131 − 107 €/MWh). Spostare i 1.431 kWh dell'AC a quella fascia = 1.431 × 0,02 € = **35 € in più** a stagione.

**Input e valori:**

| Cosa | Valore | Fonte |
|---|---|---|
| Prezzo per fascia F1/F2/F3 | GME, €/MWh | GME (mag 2025-mag 2026) |
| Consumo AC per casa | vedi #1 | calcolato |

**Cosa restituisce:** premio sera (€/kWh), € in più a stagione se si sposta, confronto con estate 2025.

## Gli angoli (contesto)

### #1 — Peso in bolletta (la singola famiglia)
**Cosa misura:** Quanto consuma e costa il condizionatore in una stagione, e che fetta è della bolletta estiva.

**Come si calcola:** 1) Consumo = potenza × ore al giorno × giorni × quota di accensione ÷ efficienza (SEER). 2) Costo = consumo × prezzo luce. 3) Peso = costo AC ÷ (costo AC + bolletta estiva senza AC).

**Esempio concreto (villetta vecchia):** Potenza 8,00 kW × 10 ore × 93 giorni × 0,50 (acceso a metà) ÷ 2,60 (efficienza) = **1.431 kWh**. Costo = 1.431 kWh × 0,30 € = **433 €**. Peso = 433 € ÷ (433 + 227 di bolletta estiva senza AC) = **66%**.

**Input e valori:**

| Cosa | Valore | Fonte |
|---|---|---|
| Potenza / ore / efficienza | per casa (mono/tri/villa) | assunzioni scenario |
| Quota di accensione (duty) | 0,50 | assunzione |
| Giorni stagione | 93 | scelta |
| Consumo annuo famiglia | 2.700-3.200 kWh | ARERA/famiglia tipo |
| Prezzo luce | 0,30 €/kWh | ARERA 2026 |

**Cosa restituisce:** kWh/stagione, €/stagione, % della bolletta elettrica estiva.

### #4 — Scala nazionale + crescita in 10 anni
**Cosa misura:** Quanta elettricità (e spesa) il raffrescamento vale in tutta Italia, e quanto è cresciuto.

**Come si calcola:** 1) Famiglie con AC = famiglie italiane × % che ha l'AC. 2) Energia = famiglie con AC × consumo medio per famiglia. 3) Crescita = (più diffusione: oggi/2013) × (più caldo: CDD oggi/2013).

**Esempio concreto (scala Italia):** Famiglie con AC = 26,3 mln × 56% = **14,7 mln**. Energia = 14,7 mln × 400 kWh = **5,9 TWh** (spesa 1,8 mld €). Crescita 10 anni = più diffusione (×1,9) × più caldo (×1,6) = **×3,1**.

**Input e valori:**

| Cosa | Valore | Fonte |
|---|---|---|
| Famiglie italiane | 26,3 mln | ISTAT 2023-24 |
| % con AC (diffusione) | 56% (2024), 29,4% (2013) | ISTAT Dotazioni energetiche 2024 |
| Consumo medio per il fresco | 300-500 kWh (range assunto) | assunzione |
| Gradi-giorno (CDD) | medie 2013-15 vs 2022-24 | Eurostat |

**Cosa restituisce:** milioni di famiglie con AC, TWh, mld €, ×crescita, % su elettrico di casa.

## Tabelle dei risultati

### #1 Peso in bolletta

| Casa | kWh/stagione | €/stagione | % bolletta estiva |
|---|---|---|---|
| Monolocale nuovo efficiente | 82 | 25 | 10% |
| Trilocale anni '90 | 581 | 176 | 44% |
| Villetta vecchia non isolata | 1.431 | 433 | 66% |

### #2 Temperatura — € extra per gradi in più (cumulato stagione)

| Casa | +1°C | +2°C | +3°C | +4°C | +5°C |
|---|---|---|---|---|---|
| Monolocale nuovo efficiente | 6 | 12 | 18 | 24 | 30 |
| Trilocale anni '90 | 43 | 86 | 129 | 172 | 215 |
| Villetta vecchia non isolata | 106 | 212 | 317 | 423 | 529 |

### #8 Efficienza — vecchio vs A+++

| Casa | kWh vecchio | kWh A+++ | taglio | risparmio |
|---|---|---|---|---|
| Trilocale anni '90 | 581 | 219 | −62% | 110 €/anno |
| Villetta vecchia non isolata | 1.431 | 438 | −69% | 300 €/anno |

### #10 Fasce — prezzo energia per fascia (€/MWh)

| Periodo | F1 giorno | F2 sera | F3 notte |
|---|---|---|---|
| Estate 2025 (media) | 109,41 | **121,89** | 103,85 |
| Maggio 2026 | 107,17 | **131,44** | 120,81 |
| Variazione vs 2025 | +20% | +19% | **+39%** |

Costo di spostare l'AC giorno → sera: Monolocale +2 € · Trilocale +14 € · Villetta +35 € a stagione.

### #4 Scala nazionale

| Voce | Valore |
|---|---|
| Famiglie con AC | 14,7 milioni (56% di 26,3 mln) |
| Energia per il fresco | 4,4-7,4 TWh/stagione |
| Spesa nazionale | 1,3-2,2 miliardi €/anno |
| Crescita 2013→2024 | ×3,1 (+209%) |
| Quota su elettrico di casa | 5-10% |

## Fonti
ARERA (prezzi, consumo famiglia tipo) · ISTAT (famiglie, diffusione AC) · Eurostat nrg_chdd (gradi-giorno) · GME (prezzi per fascia) · ENEA / etichetta EU (efficienza SEER). Dati al 1 giugno 2026.
