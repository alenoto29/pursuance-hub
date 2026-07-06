# Modello di analisi — Consumo condizionatori
> Come si arriva a ogni numero, passo per passo. Tutti i numeri sono calcolati da uno script deterministico (mai stimati a mente). **Modello termofisico**: il condizionatore smaltisce il calore che entra dall'involucro (conduzione + infiltrazioni, dipende dal ΔT) più gli apporti gratuiti estivi (sole + interni, dominanti d'estate). È lo stesso schema del foglio di calcolo riscaldamento papernest, qui applicato al fresco. Costanti comuni: prezzo luce **0,30 €/kWh** (ARERA 2026) · stagione **93 giorni** (15 giu-15 set) · setpoint interno **26°C** · due zone (calda 34°C / temperata 31°C) · bolletta estiva senza AC ≈ **227 €**.

## Il motore termofisico

### Come calcoliamo il fresco (il motore termofisico)
**Cosa misura:** Quanta energia termica deve smaltire il condizionatore in una stagione, casa per casa.

**Come si calcola:** Carico (W) = involucro + apporti. 1) Involucro = K_tot × ΔT, con K_tot = K_cond (conduzione: U medio × superficie disperdente) + K_inf (infiltrazioni: 0,34 × ricambi d'aria/h × volume) e ΔT = T_esterna − T_interna. 2) Apporti gratuiti estivi = sole (vetrate × irraggiamento × fattore solare) + interni (4 W/m²). 3) kWh termici = carico × ore × giorni; kWh elettrici = termici ÷ SEER.

**Esempio concreto (villetta vecchia, zona calda):** Involucro: K_tot = 390,0 + 102,8 = **492,8 W/K**. In zona calda (esterno 34°C, interno 26°C) il salto è ΔT = 8°C → dispersione involucro = 492,8 × 8 = **3.942 W**. Apporti gratuiti (sole 2.662 W + interni 560 W) = **3.222 W**. Carico totale = **7.164 W**. Per 10 ore × 93 giorni = **6.663 kWh termici** da smaltire. Con un AC vecchio (SEER 2,60): 6.663 ÷ 2,60 = **2.563 kWh elettrici** → costo 2.563 × 0,30 € = **775 €**.

**Input e valori:**

| Cosa | Valore | Fonte |
|---|---|---|
| Trasmittanza U (W/m²K) | 1,30 villa / 0,90 tri / 0,30 mono | fisica tecnica / classi energetiche |
| Ricambi d'aria (vol/h) | 0,8 / 0,6 / 0,4 | UNI 10339 / assunzione tenuta infissi |
| Irraggiamento estivo vetrate | 220 W/m² (ore di funzionamento) | assunzione (orientamento misto) |
| Fattore solare effettivo | 0,55 / 0,45 / 0,30 (vetro × tende) | assunzione (schermatura) |
| Apporti interni | 4 W/m² | standard residenziale |
| 0,34 Wh/(m³·K) | capacità termica dell'aria | costante fisica (UNI/ISO 13789) |

**Cosa restituisce:** K_cond/K_inf/K_tot (W/K), apporti (W), kWh termici da smaltire per casa e zona.

## Le 3 analisi del modello

### #2 — Temperatura — quanto costa un grado in più
**Cosa misura:** Quanto si aggiunge in bolletta per ogni grado di termostato in meno (o di estate più calda).

**Come si calcola:** Un grado agisce SOLO sull'involucro (gli apporti solari non dipendono dal ΔT). €/°C = K_tot × 1°C × ore × giorni ÷ SEER × prezzo luce. È identico per zona calda e temperata: dipende solo dall'involucro della casa, non da quanto fa caldo fuori.

**Esempio concreto (villetta vecchia, zona calda):** Un grado pesa solo sull'involucro (gli apporti solari non cambiano col termostato). +1°C di ΔT = +492,8 W → × 10 ore × 93 giorni ÷ 2,60 (SEER) × 0,30 € = **53,30 €**. Quindi alzare il termostato di 3°C (o un'estate 3°C più calda) = 3 × 53,30 = **160 €**.

**Input e valori:**

| Cosa | Valore | Fonte |
|---|---|---|
| K_tot della casa | 29,7 / 184,6 / 492,8 W/K | calcolato (motore) |
| Ore AC al giorno | 6 / 8 / 10 | assunzione intensità d'uso |
| Giorni stagione | 93 (15 giu-15 set) | scelta |
| Efficienza (SEER) | 8,5 / 3,2 / 2,6 | etichetta EU / ENEA |
| Prezzo luce | 0,30 €/kWh | ARERA 2026 |

**Cosa restituisce:** € extra per +1…+5 °C, cumulato sulla stagione (uguale nelle due zone).

### #8 — Efficienza — vecchio split vs A+++
**Cosa misura:** Quanto si risparmia a parità di fresco cambiando un apparecchio vecchio con uno A+++.

**Come si calcola:** 1) Consumo = fresco da smaltire (kWh termici, dal motore) ÷ efficienza (SEER). 2) Risparmio = (consumo vecchio − consumo nuovo) × prezzo luce. Il taglio % dipende solo dal rapporto fra i SEER, quindi è uguale nelle due zone.

**Esempio concreto (villetta vecchia, zona calda):** Stesso fresco da smaltire (zona calda) = 6.663 kWh termici. Vecchio (SEER 2,60): 6.663 ÷ 2,60 = 2.563 kWh. A+++ (SEER 8,5): 6.663 ÷ 8,5 = 784 kWh. Risparmio = (2.563 − 784) × 0,30 € = **538 €/anno** (−69%).

**Input e valori:**

| Cosa | Valore | Fonte |
|---|---|---|
| Fresco da smaltire | kWh termici per casa e zona | calcolato (motore) |
| Efficienza vecchio (SEER) | 2,6 villetta / 3,2 trilocale | etichetta EU / ENEA |
| Efficienza A+++ (SEER) | 8,5 | etichetta EU / ENEA |
| Prezzo luce | 0,30 €/kWh | ARERA 2026 |

**Cosa restituisce:** kWh prima/dopo, € risparmiati all'anno, % di consumo tagliato.

### #10 — Fasce — conviene spostare l'AC di sera?
**Cosa misura:** Se accendere il condizionatore di sera invece che di giorno fa risparmiare (oggi no).

**Come si calcola:** 1) Premio sera = prezzo fascia sera (F2) − prezzo fascia giorno (F1). 2) Costo dello spostamento = consumo AC (kWh) × premio sera.

**Esempio concreto (villetta vecchia, zona calda):** La sera (fascia F2) costa 0,02 € in più per kWh (131 − 107 €/MWh). Spostare i 2.563 kWh dell'AC (zona calda) a quella fascia = 2.563 × 0,02 € = **62 € in più** a stagione.

**Input e valori:**

| Cosa | Valore | Fonte |
|---|---|---|
| Prezzo per fascia F1/F2/F3 | GME, €/MWh | GME (mag 2025-mag 2026) |
| Consumo AC per casa | vedi #1 (zona calda) | calcolato |

**Cosa restituisce:** premio sera (€/kWh), € in più a stagione se si sposta, confronto con estate 2025.

## Gli angoli (contesto)

### #1 — Peso in bolletta (la singola famiglia)
**Cosa misura:** Quanto costa il condizionatore in una stagione, e che fetta è della bolletta estiva.

**Come si calcola:** 1) Consumo e costo dal motore termofisico (involucro + apporti, ÷ SEER × prezzo). 2) Peso = costo AC ÷ (costo AC + bolletta estiva senza AC). Calcolato per le due zone.

**Esempio concreto (villetta vecchia, zona calda):** In zona calda la villetta brucia 2.563 kWh = **775 €** a stagione. Peso = 775 ÷ (775 + 227 di bolletta estiva senza AC) = **77%** della bolletta elettrica d'estate.

**Input e valori:**

| Cosa | Valore | Fonte |
|---|---|---|
| Involucro + apporti per casa | vedi #0 (motore) | calcolato |
| Zona climatica (T esterna) | calda 34°C / temperata 31°C | assunzione (giornata estiva tipo) |
| Setpoint interno | 26°C | comfort raccomandato |
| Bolletta estiva senza AC | ≈ 227 € | ARERA/famiglia tipo × frazione stagione |
| Prezzo luce | 0,30 €/kWh | ARERA 2026 |

**Cosa restituisce:** kWh/stagione, €/stagione, % della bolletta elettrica estiva, per zona.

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

### #0 Involucro + apporti (il motore)

| Casa | K_cond | K_inf | K_tot (W/K) | Q sole | Q interni | Q apporti (W) |
|---|---|---|---|---|---|---|
| Monolocale nuovo efficiente | 15 | 15 | **30** | 330 | 160 | **490** |
| Trilocale anni '90 | 135 | 50 | **185** | 1.386 | 360 | **1.746** |
| Villetta vecchia non isolata | 390 | 103 | **493** | 2.662 | 560 | **3.222** |

### #1 Peso in bolletta — Zona calda (Centro-Sud)

| Casa | kWh/stagione | €/stagione | % bolletta estiva |
|---|---|---|---|
| Monolocale nuovo efficiente | 48 | 14 | 6% |
| Trilocale anni '90 | 749 | 227 | 50% |
| Villetta vecchia non isolata | 2.563 | 775 | 77% |

### #1 Peso in bolletta — Zona temperata (Nord)

| Casa | kWh/stagione | €/stagione | % bolletta estiva |
|---|---|---|---|
| Monolocale nuovo efficiente | 42 | 13 | 5% |
| Trilocale anni '90 | 620 | 188 | 45% |
| Villetta vecchia non isolata | 2.034 | 615 | 73% |

### #2 Temperatura — € extra per gradi in più (cumulato stagione, uguale nelle due zone)

| Casa | +1°C | +2°C | +3°C | +4°C | +5°C |
|---|---|---|---|---|---|
| Monolocale nuovo efficiente | 1 | 1 | 2 | 2 | 3 |
| Trilocale anni '90 | 13 | 26 | 39 | 52 | 65 |
| Villetta vecchia non isolata | 53 | 107 | 160 | 213 | 266 |

### #8 Efficienza — vecchio vs A+++ (zona calda)

| Casa | kWh vecchio | kWh A+++ | taglio | risparmio |
|---|---|---|---|---|
| Trilocale anni '90 | 749 | 282 | −62% | 141 €/anno |
| Villetta vecchia non isolata | 2.563 | 784 | −69% | 538 €/anno |

### #10 Fasce — prezzo energia per fascia (€/MWh)

| Periodo | F1 giorno | F2 sera | F3 notte |
|---|---|---|---|
| Estate 2025 (media) | 109,41 | **121,89** | 103,85 |
| Maggio 2026 | 107,17 | **131,44** | 120,81 |
| Variazione vs 2025 | +20% | +19% | **+39%** |

Costo di spostare l'AC giorno → sera (zona calda): Monolocale +1 € · Trilocale +18 € · Villetta +62 € a stagione.

### #4 Scala nazionale

| Voce | Valore |
|---|---|
| Famiglie con AC | 14,7 milioni (56% di 26,3 mln) |
| Energia per il fresco | 4,4-7,4 TWh/stagione |
| Spesa nazionale | 1,3-2,2 miliardi €/anno |
| Crescita 2013→2024 | ×3,1 (+209%) |
| Quota su elettrico di casa | 5-10% |

## Fonti
ARERA (prezzi, consumo famiglia tipo) · ISTAT (famiglie, diffusione AC) · Eurostat nrg_chdd (gradi-giorno) · GME (prezzi per fascia) · ENEA / etichetta EU (efficienza SEER) · UNI/ISO 13789 e fisica tecnica (trasmittanze, ricambi d'aria, capacità termica dell'aria). Parametri d'involucro e apporti = assunzioni di scenario trasparenti. Dati al 2 giugno 2026.
