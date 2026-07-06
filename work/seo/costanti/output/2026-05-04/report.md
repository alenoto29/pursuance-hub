# Report Costanti ↔ ARERA 2026-05-04

- **Data analisi**: 2026-05-19T12:28:00
- **CSV input**: `/Users/alessandro.noto/Desktop/2.0 COSTANTI - Costanti Offerte (NRJ) (1).csv`
- **Snapshot ARERA**: `work/seo/arera/2026-05-04`
- **Totale costanti analizzate**: 5037
- **Offerte portale parsate**: 7176
- **Offerte portale kept (post skip)**: 7093

## Riepilogo

| Categoria | Conteggio |
|---|---|
| Changed (prezzi cambiati) | **1719** |
| Added (nuove in ARERA) | **4927** |
| Removed (non più in ARERA) | **2083** |
| Unchanged | 1141 |
| Anomalie (low confidence) | **94** |
| Skipped (R1/R2/FLAT) | **83** |
| Coverage | **58.7%** |

## Skipped — breakdown

| Reason | Conteggio |
|---|---|
| `fascia_below_threshold` | 24 |
| `ccv_below_threshold` | 59 |

_Dettaglio: `skipped.json` nella stessa cartella._

## Changed per fornitore (top 15)

| Fornitore | Offerte cambiate |
|---|---|
| SEGNOVERDE S.P.A. | 92 |
| Olimpia S.r.l. | 83 |
| ALPHASTAR | 57 |
| EUREKA GAS&POWER SRL | 54 |
| Be One Spa | 44 |
| Tua Srl | 39 |
| ENERGIA PULITA S.R.L. | 35 |
| Reale Energia Srl | 35 |
| E.ON Energia S.p.A. | 32 |
| GAZEL SRL | 27 |
| Vivigas S.p.A. | 27 |
| Edison Energia | 24 |
| UTILITA' SPA | 24 |
| Enel | 21 |
| VERONA SERVICE S.R.L. | 21 |

## Top 10 delta più grossi (%)

| Offerta | Fascia | Delta % |
|---|---|---|
| Fastweb Energia Fix | F1 | +16200.00% |
| Fastweb Energia Fix | F1 | +16200.00% |
| E.ON Libera Gas Protetta | UNICA | +11687.50% |
| CALORE SICURO RATA COSTANTE | UNICA | +11346.54% |
| E.ON Gas - Amico new | UNICA | +8312.50% |
| Special Web | UNICA | +6818.24% |
| ONE SMART LUCE | F2 | +6522.33% |
| E.ON Gas Insieme | UNICA | +6325.00% |
| ONE SMART LUCE | F1 | +6045.67% |
| ONE SMART LUCE | F3 | +5679.00% |

## Dettaglio Changed

### A2A Easy Gas — A2A Energia (GAS)
_title base: `IT_a2a_GAS_01`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| UNICA | PSV | 0.0 | — |

_CCV: None € → 150.0 €_

### Smart Casa Gas — A2A Energia (GAS)
_title base: `IT_a2a_GAS_04`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: None € → 135.0 €_

### Smart Business - Gas — A2A Energia (GAS)
_title base: `IT_a2a_GAS_05`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: None € → 216.0 €_

### A2A Click - GAS — A2A Energia (GAS)
_title base: `IT_a2a_GAS_07`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| UNICA | 0,4000 €/Smc | 0.47 | +0.070000 |

_CCV: None € → 108.0 €_

### A2A Full Gas — A2A Energia (GAS)
_title base: `IT_a2a_GAS_08`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| UNICA | 0,4900 €/Smc | 0.52 | +0.030000 |

_CCV: None € → 135.0 €_

### Smart Casa+ Gas — A2A Energia (GAS)
_title base: `IT_a2a_GAS_09`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: None € → 135.0 €_

### LUCE CASA LIGHT WEB — Gas Sales energia (NRJ)
_title base: `IT_gassales_NRJ_02`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F1 | — | 0.000000 | — |

_CCV: 57.0 € → 70.2312 €_

### A2A Easy Luce — A2A Energia (NRJ)
_title base: `IT_a2a_NRJ_01`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F1 | PUN | 0.0 | — |

_CCV: None € → 150.0 €_

### A2A Start Gas — A2A Energia (GAS)
_title base: `IT_a2a_GAS_10`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| UNICA | 0,4500 €/Smc | 0.52 | +0.070000 |

_CCV: None € → 114.0 €_

### PLACET Variabile — A2A Energia (NRJ)
_title base: `IT_a2a_NRJ_03`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F0 | PUN + 0,039996 €/kWh* | 0.036360 | -0.003636 |
| F1 | PUN + 0.039996 €/kWh* | 0.036360 | -0.003636 |
| F23 | PUN + 0.039996 €/kWh* | 0.036360 | -0.003636 |

_CCV: None € → 192.0 €_

### Smart Casa Luce — A2A Energia (NRJ)
_title base: `IT_a2a_NRJ_04`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F1 | PUN + 0.025003 €/kWh | 0.025 | -0.000003 |

_CCV: None € → 114.0 €_

### IMPENSABILE LUCE — Gas Sales energia (NRJ)
_title base: `IT_gassales_NRJ_04`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: 78.0 € → 79.2312 €_

### A2A PLACET VARIABILE Gas Condominio — A2A Energia (GAS)
_title base: `IT_a2a_GAS_12`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: None € → 144.0 €_

### A2A PLACET FISSA Gas Condominio — A2A Energia (GAS)
_title base: `IT_a2a_GAS_13`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| UNICA | 0,5900 €/Smc | 0.690000 | +0.100000 |

_CCV: None € → 144.0 €_

### Risparmio Chiaro Luce — Sinergas (NRJ)
_title base: `IT_sinergas_NRJ_02`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F0 | PUN + 0,023903 €/kWh | 0.02409 | +0.000187 |
| F1 | 0,02173 €/kWh | 0.02409 | +0.002360 |

_CCV: 104.0 € → 144.0 €_

### SMART GREEN LUCE — Union Gas e Luce (NRJ)
_title base: `IT_uniongaseluce_NRJ_01`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F1 | 0,00780 €/kWh | 0.007750 | -0.000050 |

_CCV: 156.0 € → 69.6 €_

### ABBASSO LA BOLLETTA PUN — Gas Sales energia (NRJ)
_title base: `IT_gassales_NRJ_05`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: 170.04 € → 171.2316 €_

### Acea Sprint Web — Acea (GAS)
_title base: `IT_acea_GAS_01`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| UNICA | PSV + 0,011€/Smc | 0.02300 | +0.012000 |

### Placet Fissa — Acea (GAS)
_title base: `IT_acea_GAS_02`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| UNICA | 0,57€/Smc | 1.560000 | +0.990000 |

_CCV: None € → 252.0 €_

### Acea Energia PLACET Variabile Gas Casa — Acea (GAS)
_title base: `IT_acea_GAS_03`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| UNICA | PSV + 0,13€/Smc | 0.280000 | +0.150000 |

_CCV: None € → 216.0 €_

### Acea Energia PLACET Fissa Luce Casa — Acea (NRJ)
_title base: `IT_acea_NRJ_02`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F0 | 0,169 €/kWh | 0.300000 | +0.131000 |
| F1 | 0,24100 €/kWh | 0.301000 | +0.060000 |

_CCV: None € → 252.0 €_

### Placet Variabile — Acea (NRJ)
_title base: `IT_acea_NRJ_03`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F0 | PUN + 0,0352€/kWh | 0.040000 | +0.004800 |
| F1 | PUN + 0,0352€/kWh | 0.040000 | +0.004800 |
| F23 | PUN + 0,0352€/kWh | 0.040000 | +0.004800 |

_CCV: None € → 216.0 €_

### miaSerena — Acinque Energia (ex Acel Energia) (GAS)
_title base: `IT_acel_GAS_01`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| UNICA | PSV + 0,088 €/Smc | 0.095946 | +0.007946 |

_CCV: None € → 150.0 €_

### miaDinamica — Acinque Energia (ex Acel Energia) (GAS)
_title base: `IT_acel_GAS_02`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| UNICA | PSV + 0,12 €/Smc | 0.127946 | +0.007946 |

_CCV: None € → 120.0 €_

### miaCasa+ dinamica — Acinque Energia (ex Acel Energia) (GAS)
_title base: `IT_acel_GAS_03`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: 175.0 € → 190.0 €_

### Edison Dynamic Plus Luce — Edison Energia (NRJ)
_title base: `IT_edison_NRJ_04`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F1 | PUN + 0,0220 €/kWh (oltre 2.200 kWh/anno) | 0.01 | -0.012000 |
| F2 | — | 0.01 | — |
| F3 | — | 0.01 | — |

### miaDinamica — Acinque Energia (ex Acel Energia) (NRJ)
_title base: `IT_acel_NRJ_02`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F1 | PUN + 0,025€/kWh | 0.029150 | +0.004150 |

_CCV: None € → 150.0 €_

### miaCasa+ dinamica — Acinque Energia (ex Acel Energia) (NRJ)
_title base: `IT_acel_NRJ_03`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: 175.0 € → 177.0 €_

### Mitica Energia 12 Web — Dolomiti Energia (NRJ)
_title base: `IT_dolomiti_NRJ_09`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F1 | 0,11 €/kWh | 0.125 | +0.015000 |

### Acea Fix — Acea (GAS)
_title base: `IT_acea_GAS_04`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| UNICA | 0,314 €/Smc | 0.990000 | +0.676000 |

_CCV: 72.0 € → 180.0 €_

### E.ON LuceClickVerde — E-On (NRJ)
_title base: `IT_eon_NRJ_04`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F1 | 0,0906 €/kWh | 0.1058 | +0.015200 |

_CCV: 108.0 € → 109.2311 €_

### Acea Energia PLACET Fissa Gas Casa — Acea (GAS)
_title base: `IT_acea_GAS_08`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| UNICA | 0,9500 €/Smc | 1.560000 | +0.610000 |

_CCV: 144.0 € → 252.0 €_

### Leggerissima Ultra — Ajò Energia (NRJ)
_title base: `IT_ajo_NRJ_01`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: None € → 72.0 €_

### Flex Azienda — Ajò Energia (NRJ)
_title base: `IT_ajo_NRJ_02`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: None € → 600.0 €_

### Freedom — Ajò Energia (NRJ)
_title base: `IT_ajo_NRJ_03`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: None € → 180.0 €_

### Easy Flex — Ajò Energia (NRJ)
_title base: `IT_ajo_NRJ_04`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: None € → 288.0 €_

### Acea Sprint Web — Acea (NRJ)
_title base: `IT_acea_NRJ_01`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F1 | PUN + 0,004 €/kWh | 0.007000 | +0.003000 |

### E.ON Luce Insieme — E-On (NRJ)
_title base: `IT_eon_NRJ_06`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F1 | 0,0784 €/kWh | 0.1058 | +0.027400 |

_CCV: 108.0 € → 109.2311 €_

### ALPERIA SMART SERVICES PLACET FISSA LUCE DOMESTICO — Alperia (NRJ)
_title base: `IT_alperia_NRJ_05`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: None € → 180.0 €_

### Alperia Placet Variabile — Alperia (NRJ)
_title base: `IT_alperia_NRJ_06`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: None € → 180.0 €_

### Casa Top — AMG Gas Luce (GAS)
_title base: `IT_amg_GAS_01`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: None € → 90.0 €_

### PLACET Fissa — AMG Gas Luce (GAS)
_title base: `IT_amg_GAS_02`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: None € → 144.0 €_

### PLACET Variabile — AMG Gas Luce (GAS)
_title base: `IT_amg_GAS_03`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: None € → 144.0 €_

### PLACET Fissa — AMG Gas Luce (NRJ)
_title base: `IT_amg_NRJ_02`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: None € → 144.0 €_

### PLACET Variabile — AMG Gas Luce (NRJ)
_title base: `IT_amg_NRJ_03`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F0 | PUN + 0,044 €/kWh | 0.040000 | -0.004000 |
| F1 | PUN + 0,044 €/kWh | 0.040000 | -0.004000 |
| F23 | PUN + 0,044 €/kWh | 0.040000 | -0.004000 |

_CCV: None € → 144.0 €_

### Luce Sicura — AMG Gas Luce (NRJ)
_title base: `IT_amg_NRJ_04`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F1 | PUN + 0,014006 €/kWh | 0 | -0.014006 |

_CCV: None € → 96.0 €_

### PLACET Variabile — AMGas e luce (GAS)
_title base: `IT_amgas_GAS_01`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| UNICA | PSV + 2,5000 €/Smc | 0.041800 | -2.458200 |

_CCV: None € → 180.0 €_

### PLACET Fissa — AMGAS e luce (GAS)
_title base: `IT_amgas_GAS_02`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: None € → 180.0 €_

### PLACET Fissa — AMGAS e luce (NRJ)
_title base: `IT_amgas_NRJ_02`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: None € → 240.0 €_

### PLACET Variabile — AMGAS e luce (NRJ)
_title base: `IT_amgas_NRJ_03`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F0 | PUN + 0,526279 €/kWh | 0.350000 | -0.176279 |
| F1 | PUN + 0,518837 €/kWh | 0.350000 | -0.168837 |
| F23 | PUN + 0,529629 €/kWh | 0.350000 | -0.179629 |

_CCV: None € → 240.0 €_

... e altre 1669 offerte changed (vedi report.json)

## Added (prime 30)

| Fornitore | Offerta | Commodity | Tipo | Fasce |
|---|---|---|---|---|
| 2G energia srl | PLACET FISSA LUCE BUSINESS | NRJ | fissa | F1, F2, F3, F0 |
| 2G energia srl | PLACET VARIABILE LUCE BUSINESS | NRJ | variabile | unica |
| A.F. ENERGIA SRL | PLACET VARIABILE ENERGIA DOMESTICO | NRJ | variabile | unica |
| ABY POWER SRL | ABY POWER PLACET FISSA ELE DOMESTICA 202604 | NRJ | fissa | F0, BF1, BF23 |
| ABY POWER SRL | ABY POWER PLACET VARIABILE ELE DOMESTICA 202604 | NRJ | variabile | unica |
| ABY POWER SRL | ABY POWER PLACET FISSA ELE ALTRI USI 202604 | NRJ | fissa | F1, F2, F3, F0 |
| ABY POWER SRL | ABY POWER PLACET VARIABILE ELE ALTRI USI 202604 | NRJ | variabile | unica |
| AGESP ENERGIA SRL | AGESP ENERGIA SRL PLACET Variabile Energia Elettrica Do | NRJ | variabile | unica |
| AGESP ENERGIA SRL | AGESP ENERGIA SRL PLACET Variabile Energia Elettrica Al | NRJ | variabile | unica |
| ALPERIA SMART SERVICES SRL | ALPERIA SMART SERVICES PLACET FISSA LUCE DOMESTICI | NRJ | fissa | F0, BF1, BF23 |
| ALPERIA SMART SERVICES SRL | ALPERIA SMART SERVICES PLACET VARIABILE LUCE DOMESTICI | NRJ | variabile | unica |
| ATENA TRADING SRL | ATENA PLACET VARIABILE ENERGIA ELETTRICA DOMESTICA | NRJ | variabile | unica |
| ATENA TRADING SRL | ATENA PLACET VARIABILE ENERGIA ELETTRICA NON DOMESTICA | NRJ | variabile | unica |
| ATS Power srl | ATSPLACETPUNELEDOMESTICI | NRJ | variabile | unica |
| Asec Trade Srl | PLACET BUSINESS LUCE FISSA | NRJ | fissa | F1, F2, F3, F0, BF1, BF23 |
| Asec Trade Srl | PLACET BUSINESS LUCE VARIABILE | NRJ | variabile | unica |
| Asec Trade Srl | PLACET CASA LUCE VARIABILE | NRJ | variabile | unica |
| BARI ENERGIA SRL | Bari Energia Placet Variabile Energia Elettrica Dom | NRJ | variabile | unica |
| BARI ENERGIA SRL | Bari Energia Placet Fissa Energia Elettrica Domesti | NRJ | fissa | F0, BF1, BF23 |
| BARI ENERGIA SRL | Bari Energia Placet Variabile Energia Elettrica Alt | NRJ | variabile | unica |
| BARI ENERGIA SRL | Bari Energia Placet Fissa Energia Elettrica Altri u | NRJ | fissa | F1, F2, F3, F0 |
| BASILICATA ENERGIA SRL | Basilicata Energia Placet Variabile Ele Consumer | NRJ | variabile | unica |
| BASILICATA ENERGIA SRL | Basilicata Energia Placet Fissa Ele Consumer | NRJ | fissa | F0, BF1, BF23 |
| BASILICATA ENERGIA SRL | Basilicata Energia Placet Variabile Ele Altri Usi | NRJ | variabile | unica |
| BLUE LUCE E GAS SRL | PLACET DOM VAR EE | NRJ | variabile | unica |
| BLUE LUCE E GAS SRL | PLACET AU VAR EE | NRJ | variabile | unica |
| CLICK TO GREEN SRL | ClickToGreen PLACET Variabile Energia Elettrica Domesti | NRJ | variabile | unica |
| CLICK TO GREEN SRL | ClickToGreen PLACET Variabile Energia Elettrica Altri u | NRJ | variabile | unica |
| Colsam Energie srl | COLSAM ENERGIE PLACET VARIABILE LUCE CASA | NRJ | variabile | unica |
| Colsam Energie srl | COLSAM ENERGIE PLACET FISSA LUCE CASA | NRJ | fissa | F1, F2, F3, F0, BF1, BF23 |

... e altre 4897 added (vedi report.json)


## Anomalie — review richiesta

| Score | Costanti | Portale |
|---|---|---|
| 0.771 | Alperia — ALPERIA SMART SERVICES PLACET FISSA GAS DOMESTICO | ALPERIA SMART SERVICES SRL — ALPERIA SMART SERVICES PLACET FISSA GAS CONDOMINIO |
| 0.771 | Alperia — ALPERIA SMART SERVICES PLACET VARIABILE GAS DOMESTICO | ALPERIA SMART SERVICES SRL — ALPERIA SMART SERVICES PLACET VARIABILE GAS CONDOMINIO |
| 0.8 | LENERGIA S.P.A. — PLACET ENERGIA ELETTRICA DOMESTICO FISSO | LENERGIA S.P.A. — PLACET DOMESTICO EE FISSO |
| 0.8 | UTILITA' SPA — PLACET_FISSA_ENERGIA_ELETTRICA_BUSINESS | ILLUMIA SpA — ILLUMIA PLACET FISSA LUCE BUSINESS |
| 0.825 | ALPHASTAR — Fisso_No_Stress_Family_Carbon_Free_DO_Mono | ALPHASTAR — Fisso_No_Stress_Family_DO |
| 0.825 | ALPHASTAR — Fisso_No_Stress_Family_FCN_Capital_DO_Mono | ALPHASTAR — Fisso_No_Stress_Family_DO |
| 0.8 | CAMPIDONICO ENERGY S.R.L. — ACTIVE ENERGY BUSINESS LINE PRIVILEGE | CAMPIDONICO ENERGY S.R.L. — ACTIVE ENERGY BUSINESS LINE |
| 0.8 | CAMPIDONICO ENERGY S.R.L. — ACTIVE ENERGY BUSINESS LINE TAYLOR | CAMPIDONICO ENERGY S.R.L. — ACTIVE ENERGY BUSINESS LINE |
| 0.8 | COIMEPA SERVIZI S.R.L. — FUTURA EE DOM REV3 | COIMEPA SERVIZI S.R.L. — FUTURA EE AUSI REV3 |
| 0.771 | Enegan S.P.A. — Supersicura_Insieme_2.0_EE_AU_Monoraria | Enegan S.P.A. — Supersicura_+_EE_AU_Monoraria |
| 0.771 | Enegan S.P.A. — Supersicura_Insieme_2.0_EE_AU_Multioraria | Enegan S.P.A. — Supersicura_+_EE_AU_Multioraria |
| 0.771 | Enegan S.P.A. — Supersicura_Insieme_2.0_EE_AU_Multioraria | Enegan S.P.A. — Supersicura_+_EE_AU_Multioraria |
| 0.771 | Enegan S.P.A. — Supersicura_Insieme_2.0_EE_AU_Multioraria | Enegan S.P.A. — Supersicura_+_EE_AU_Multioraria |
| 0.771 | Enegan S.P.A. — Supersicura_Insieme_2.0_EE_AU_Multioraria | Enegan S.P.A. — Supersicura_+_EE_AU_Multioraria |
| 0.771 | Enegan S.P.A. — Supersicura_Insieme_2.0_EE_AU_Monoraria | Enegan S.P.A. — Supersicura_+_EE_AU_Monoraria |
| 0.771 | Enegan S.P.A. — Supersicura_Insieme_2.0_EE_AU_Multioraria | Enegan S.P.A. — Supersicura_+_EE_AU_Multioraria |
| 0.771 | Enegan S.P.A. — Supersicura_Insieme_2.0_EE_AU_Monoraria | Enegan S.P.A. — Supersicura_+_EE_AU_Monoraria |
| 0.771 | Enegan S.P.A. — Supersicura_Insieme_2.0_EE_AU_Multioraria | Enegan S.P.A. — Supersicura_+_EE_AU_Multioraria |
| 0.771 | Enegan S.P.A. — Supersicura_Insieme_2.0_EE_AU_Monoraria | Enegan S.P.A. — Supersicura_+_EE_AU_Monoraria |
| 0.771 | Enegan S.P.A. — Supersicura_Insieme_2.0_EE_AU_Monoraria | Enegan S.P.A. — Supersicura_+_EE_AU_Monoraria |
| 0.8 | EUREKA GAS&POWER SRL — FLEX SOLUTION LUCE_0126.1 | EUREKA GAS&POWER  SRL — FLEX SOLUTION LUCE_0426.1 |
| 0.8 | EUREKA GAS&POWER SRL — FLEX SOLUTION LUCE_0126.1 | EUREKA GAS&POWER  SRL — FLEX SOLUTION LUCE_0426.1 |
| 0.8 | EUREKA GAS&POWER SRL — FLEX SOLUTION LUCE_0126.1 | EUREKA GAS&POWER  SRL — FLEX SOLUTION LUCE_0426.1 |
| 0.8 | EUREKA GAS&POWER SRL — FLEX SOLUTION LUCE_0126.1 | EUREKA GAS&POWER  SRL — FLEX SOLUTION LUCE_0426.1 |
| 0.8 | EUREKA GAS&POWER SRL — FLEX HOMELIGHT_0126.1 | EUREKA GAS&POWER  SRL — FLEX HOMELIGHT_0426.1 |
| 0.8 | EUREKA GAS&POWER SRL — FLEX SOLUTION LUCE_0126.1 | EUREKA GAS&POWER  SRL — FLEX SOLUTION LUCE_0426.1 |
| 0.8 | EUREKA GAS&POWER SRL — FLEX SOLUTION LUCE_0126.1 | EUREKA GAS&POWER  SRL — FLEX SOLUTION LUCE_0426.1 |
| 0.8 | EUREKA GAS&POWER SRL — FLEX SOLUTION LUCE_0126.1 | EUREKA GAS&POWER  SRL — FLEX SOLUTION LUCE_0426.1 |
| 0.8 | EUREKA GAS&POWER SRL — FLEX SOLUTION LUCE_0126.1 | EUREKA GAS&POWER  SRL — FLEX SOLUTION LUCE_0426.1 |
| 0.8 | EUREKA GAS&POWER SRL — FLEX SOLUTION LUCE_0126.1 | EUREKA GAS&POWER  SRL — FLEX SOLUTION LUCE_0426.1 |
| 0.8 | EUREKA GAS&POWER SRL — FLEX SOLUTION LUCE_0126.1 | EUREKA GAS&POWER  SRL — FLEX SOLUTION LUCE_0426.1 |
| 0.8 | EUREKA GAS&POWER SRL — FLEX SOLUTION LUCE_0126.1 | EUREKA GAS&POWER  SRL — FLEX SOLUTION LUCE_0426.1 |
| 0.8 | EUREKA GAS&POWER SRL — FLEX SOLUTION LUCE_0126.1 | EUREKA GAS&POWER  SRL — FLEX SOLUTION LUCE_0426.1 |
| 0.8 | EUREKA GAS&POWER SRL — FLEX SOLUTION LUCE_0126.1 | EUREKA GAS&POWER  SRL — FLEX SOLUTION LUCE_0426.1 |
| 0.8 | EUREKA GAS&POWER SRL — FLEX SOLUTION LUCE_0126.1 | EUREKA GAS&POWER  SRL — FLEX SOLUTION LUCE_0426.1 |
| 0.8 | EUREKA GAS&POWER SRL — FLEX SOLUTION LUCE_0126.1 | EUREKA GAS&POWER  SRL — FLEX SOLUTION LUCE_0426.1 |
| 0.8 | EUREKA GAS&POWER SRL — FLEX SOLUTION LUCE_0126.1 | EUREKA GAS&POWER  SRL — FLEX SOLUTION LUCE_0426.1 |
| 0.8 | EUREKA GAS&POWER SRL — FLEX SOLUTION LUCE_0126.1 | EUREKA GAS&POWER  SRL — FLEX SOLUTION LUCE_0426.1 |
| 0.8 | EUREKA GAS&POWER SRL — FLEX SOLUTION LUCE_0126.1 | EUREKA GAS&POWER  SRL — FLEX SOLUTION LUCE_0426.1 |
| 0.8 | ForGreen S.p.a. — WeForGreen EcoHome Luce - Consumer DOM | ForGreen S.p.a. — WeForGreen EcoHome Luce - Prosumer DOM |
| 0.8 | GOLDENERGY S.P.A. — InsiemEnergia Casa Fix Top50 EE | GOLDENERGY S.P.A. — InsiemEnergia Casa Fix Over60 EE |
| 0.8 | GOLDENERGY S.P.A. — InsiemEnergia_Business_Azienda_EE | GOLDENERGY S.P.A. — InsiemEnergia Business Smart EE |
| 0.8 | ITALY GREEN POWER S.P.A. — FISSO 3X3 EE - DOMESTICO | ITALY GREEN POWER S.P.A. — FISSO 3X3  EE - INDUSTRY |
| 0.8 | LENERGIA S.P.A. — DELTA CONSUMER MEDIUM GREEN | LENERGIA S.P.A. — DELTA CONSUMER TOP GREEN |
| 0.8 | LENERGIA S.P.A. — DELTA CONSUMER BASIC GREEN | LENERGIA S.P.A. — DELTA CONSUMER TOP GREEN |
| 0.8 | Olimpia S.r.l. — RESIDENZIALE EE B 0325 | Olimpia S.r.l. — RESIDENZIALE EE B 0426 |
| 0.8 | Olimpia S.r.l. — RESIDENZIALE EE F 0325 | Olimpia S.r.l. — RESIDENZIALE EE F 0426 |
| 0.8 | SEGNOVERDE S.P.A. — IMPRESA SMALL PREMIUM FIX | SEGNOVERDE S.P.A. — IMPRESA SMALL PREMIUM INDEX |
| 0.8 | Sfera Energia SRL — FISSO 3X3 EE - DOMESTICO | Sfera Energia SRL — FISSO 3X3  EE - INDUSTRY |
| 0.8 | Vivigas S.p.A. — VIVIplan Real Fix24 LuceGas | Vivigas S.p.A. — VIVIplan Real Fix LuceGas |

## Removed (primi 30 di 2083)

| Fornitore | Offerta | Title |
|---|---|---|
| A2A Energia | A2A PLACET VARIABILE Gas Domestico | `IT_a2a_GAS_03_Prezzo` |
| A2A Energia | A2A PLACET FISSA Gas Domestico | `IT_a2a_GAS_02_Prezzo` |
| A2A Energia | A2A PLACET FISSA Gas Business | `IT_a2a_GAS_06_Prezzo` |
| A2A Energia | Extra2a - Gas | `IT_a2a_GAS_11_Prezzo` |
| A2A Energia | Smart Business - Luce | `IT_a2a_NRJ_05_F1_Prezzo` |
| Butangas | Luce Casa | `IT_butangas_NRJ_01_F1_Prezzo` |
| A2A Energia | A2A PLACET FISSA Luce Domestico | `IT_a2a_NRJ_02_F0_Prezzo` |
| Levigas | LIGHT EE VAR | `IT_levigas_NRJ_13_F1_Prezzo` |
| ABenergie | SoloWeb Gas+ | `IT_abenergie_GAS_01_Prezzo` |
| ABenergie | PLACET Variabile | `IT_abenergie_GAS_02_Prezzo` |
| ABenergie | 6 MESIxTE | `IT_abenergie_NRJ_01_F0_Prezzo` |
| ABenergie | PLACET Variabile | `IT_abenergie_NRJ_02_F0_Prezzo` |
| Acea | Placet Fissa Business | `IT_acea_GAS_05_Prezzo` |
| Acea | Acea Energia PLACET Variabile Gas Business | `IT_acea_GAS_06_Prezzo` |
| Acea | Sprint Business | `IT_acea_GAS_07_Prezzo` |
| Levigas | 10X SEMPRE EE VAR | `IT_levigas_NRJ_01_F1_Prezzo` |
| Levigas | NO SPREAD EE VAR | `IT_levigas_NRJ_10_F1_Prezzo` |
| Acea | Acea Energia PLACET Fissa Luce Business | `IT_acea_NRJ_05_F0_Prezzo` |
| A2A Energia | PLACET Fissa Business | `IT_a2a_NRJ_06_F0_Prezzo` |
| Acea | Placet Variabile Business | `IT_acea_NRJ_06_F0_Prezzo` |
| Acinque Energia (ex Acel Energia) | miaConvenienza | `IT_acel_GAS_04_Prezzo` |
| Acinque Energia (ex Acel Energia) | Mia Certezza 24 | `IT_acel_GAS_05_Prezzo` |
| Acinque Energia (ex Acel Energia) | miaOccasione | `IT_acel_GAS_06_Prezzo` |
| Acinque Energia (ex Acel Energia) | miaConvenienza | `IT_acel_NRJ_04_F1_Prezzo` |
| Acinque Energia (ex Acel Energia) | miaCertezza | `IT_acel_NRJ_05_F0_Prezzo` |
| Acinque Energia (ex Acel Energia) | miaOccasione | `IT_acel_NRJ_06_F0_Prezzo` |
| AGN Energia | Gas Naturale Web | `IT_agn_GAS_01_Prezzo` |
| AGN Energia | Gas Casa | `IT_agn_GAS_02_Prezzo` |
| AGN Energia | Power 100% green | `IT_agn_NRJ_01_F0_Prezzo` |
| AGN Energia | Power Casa | `IT_agn_NRJ_02_F0_Prezzo` |
