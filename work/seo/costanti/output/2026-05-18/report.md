# Report Costanti ↔ ARERA 2026-05-18

- **Data analisi**: 2026-05-20T12:27:57
- **CSV input**: `/Users/alessandro.noto/Desktop/2.0 COSTANTI - Costanti Offerte (NRJ) (1).csv`
- **Snapshot ARERA**: `work/seo/arera/2026-05-18`
- **Totale costanti analizzate**: 5037
- **Offerte portale parsate**: 7783
- **Offerte portale kept (post skip)**: 7496

## Riepilogo

| Categoria | Conteggio |
|---|---|
| Changed (prezzi cambiati) | **1846** |
| Added (nuove in ARERA) | **5371** |
| Removed (non più in ARERA) | **2091** |
| Unchanged | 1000 |
| Anomalie (low confidence) | **100** |
| Skipped (R1/R2/FLAT) | **287** |
| Coverage | **58.5%** |

## Skipped — breakdown

| Reason | Conteggio |
|---|---|
| `price_above_ceiling` | 191 |
| `fascia_below_threshold` | 22 |
| `ccv_below_threshold` | 74 |

_Dettaglio: `skipped.json` nella stessa cartella._

## Changed per fornitore (top 15)

| Fornitore | Offerte cambiate |
|---|---|
| SEGNOVERDE S.P.A. | 107 |
| Olimpia S.r.l. | 83 |
| ALPHASTAR | 57 |
| EUREKA GAS&POWER SRL | 56 |
| Be One Spa | 43 |
| Tua Srl | 39 |
| E.ON Energia S.p.A. | 37 |
| Reale Energia Srl | 36 |
| ENERGIA PULITA S.R.L. | 30 |
| GAZEL SRL | 28 |
| Vivigas S.p.A. | 27 |
| Edison Energia | 24 |
| UTILITA' SPA | 24 |
| A2A ENERGIA SPA | 23 |
| Enel | 22 |

## Top 10 delta più grossi (%)

| Offerta | Fascia | Delta % |
|---|---|---|
| Fastweb Energia Fix | F1 | +16200.00% |
| Fastweb Energia Fix | F1 | +16200.00% |
| E.ON Libera Gas Protetta | UNICA | +11125.00% |
| E.ON GasVerde Protetta | UNICA | +8200.00% |
| CALORE SICURO RATA COSTANTE | UNICA | +7975.47% |
| E.ON Gas - Amico new | UNICA | +7750.00% |
| Special Web | UNICA | +6566.67% |
| ONE SMART LUCE | F2 | +6522.33% |
| DOMESTICO_ENERGIA | F1 | +6233.33% |
| DOMESTICO_ENERGIA | F2 | +6233.33% |

## Dettaglio Changed

### A2A Easy Gas — A2A Energia (GAS)
_title base: `IT_a2a_GAS_01`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| UNICA | PSV | 0.0 | — |

_CCV: None € → 150.0 €_

### A2A PLACET VARIABILE Gas Domestico — A2A Energia (GAS)
_title base: `IT_a2a_GAS_03`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: None € → 144.0 €_

### Smart Casa Gas — A2A Energia (GAS)
_title base: `IT_a2a_GAS_04`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: None € → 114.0 €_

### Smart Business - Gas — A2A Energia (GAS)
_title base: `IT_a2a_GAS_05`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: None € → 180.0 €_

### A2A Click - GAS — A2A Energia (GAS)
_title base: `IT_a2a_GAS_07`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| UNICA | 0,4000 €/Smc | 0.47 | +0.070000 |

_CCV: None € → 108.0 €_

### A2A PLACET FISSA Gas Business — A2A Energia (GAS)
_title base: `IT_a2a_GAS_06`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: None € → 192.0 €_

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

_CCV: None € → 114.0 €_

### LUCE CASA LIGHT WEB — Gas Sales energia (NRJ)
_title base: `IT_gassales_NRJ_02`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F1 | — | 0.000000 | — |
| F2 | — | 0.000000 | — |
| F3 | — | 0.000000 | — |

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

_CCV: None € → 135.0 €_

### IMPENSABILE LUCE — Gas Sales energia (NRJ)
_title base: `IT_gassales_NRJ_04`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: 78.0 € → 97.2312 €_

### Smart Business - Luce — A2A Energia (NRJ)
_title base: `IT_a2a_NRJ_05`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F1 | 0,05000 €/kWh | 0.02 | -0.030000 |
| F2 | 0,05000 €/kWh | 0.02 | -0.030000 |

_CCV: None € → 216.0 €_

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

### A2A PLACET FISSA Luce Domestico — A2A Energia (NRJ)
_title base: `IT_a2a_NRJ_02`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F0 | — | 0.189000 | — |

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
| UNICA | 0,57€/Smc | 1.330000 | +0.760000 |

_CCV: None € → 144.0 €_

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
| F0 | 0,169 €/kWh | 0.290000 | +0.121000 |

_CCV: None € → 144.0 €_

### Placet Variabile — Acea (NRJ)
_title base: `IT_acea_NRJ_03`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F0 | PUN + 0,0352€/kWh | 0.046360 | +0.011160 |
| F1 | PUN + 0,0352€/kWh | 0.046360 | +0.011160 |
| F23 | PUN + 0,0352€/kWh | 0.046360 | +0.011160 |

_CCV: None € → 144.0 €_

### PLACET Fissa Business — A2A Energia (NRJ)
_title base: `IT_a2a_NRJ_06`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F0 | — | 0.189000 | — |
| F1 | 0,50000 €/kWh | 0.190000 | -0.310000 |
| F2 | 0,50000 €/kWh | 0.192990 | -0.307010 |
| F3 | 0,50000 €/kWh | 0.184000 | -0.316000 |

### miaSerena — Acinque Energia (ex Acel Energia) (GAS)
_title base: `IT_acel_GAS_01`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| UNICA | PSV + 0,088 €/Smc | 0.095946 | +0.007946 |

_CCV: None € → 120.0 €_

### miaDinamica — Acinque Energia (ex Acel Energia) (GAS)
_title base: `IT_acel_GAS_02`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| UNICA | PSV + 0,12 €/Smc | 0.127946 | +0.007946 |

_CCV: None € → 100.0 €_

### miaCasa+ dinamica — Acinque Energia (ex Acel Energia) (GAS)
_title base: `IT_acel_GAS_03`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|

_CCV: 175.0 € → 160.0 €_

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
| F1 | PUN + 0,025€/kWh | 0.030250 | +0.005250 |

_CCV: None € → 150.0 €_

### miaCasa+ dinamica — Acinque Energia (ex Acel Energia) (NRJ)
_title base: `IT_acel_NRJ_03`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F1 | 0,00814 €/kWh | 0.011000 | +0.002860 |

_CCV: 175.0 € → 172.0 €_

### Mitica Energia 12 Web — Dolomiti Energia (NRJ)
_title base: `IT_dolomiti_NRJ_09`_

| Fascia | Vecchio | Nuovo | Delta |
|---|---|---|---|
| F1 | 0,11 €/kWh | 0.121 | +0.011000 |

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
| UNICA | 0,9500 €/Smc | 1.330000 | +0.380000 |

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

... e altre 1796 offerte changed (vedi report.json)

## Added (prime 30)

| Fornitore | Offerta | Commodity | Tipo | Fasce |
|---|---|---|---|---|
| A.F. ENERGIA SRL | PLACET VARIABILE ENERGIA DOMESTICO | NRJ | variabile | unica |
| ABY POWER SRL | ABY POWER FISSA PLACET DOMESTICA 202604bis | NRJ | fissa | F0, BF1, BF23 |
| ABY POWER SRL | ABY POWER VARIABILE PLACET ALTRI USI 202604bis | NRJ | variabile | unica |
| ABY POWER SRL | ABY POWER VARIABILE PLACET DOMESTICA 202604bis | NRJ | variabile | unica |
| AGESP ENERGIA SRL | AGESP ENERGIA SRL PLACET Variabile Energia Elettrica Do | NRJ | variabile | unica |
| AGESP ENERGIA SRL | AGESP ENERGIA SRL PLACET Variabile Energia Elettrica Al | NRJ | variabile | unica |
| ALPERIA SMART SERVICES SRL | ALPERIA SMART SERVICES PLACET VARIABILE LUCE ALTRI USI | NRJ | variabile | unica |
| ARIA ENERGIA SRL | ENERGIA PLACET CASA | NRJ | variabile | unica |
| ATENA TRADING SRL | ATENA PLACET VARIABILE ENERGIA ELETTRICA NON DOMESTICA | NRJ | variabile | unica |
| ATENA TRADING SRL | ATENA PLACET VARIABILE ENERGIA ELETTRICA DOMESTICA | NRJ | variabile | unica |
| Alperia BWC Energy Srl | ALPERIA SMART SERVICES PLACET FISSA LUCE ALTRI USI | NRJ | fissa | F1, F2, F3, F0 |
| Alperia FELIX Energy Srl | ALPERIA SMART SERVICES PLACET FISSA LUCE ALTRI USI | NRJ | fissa | F1, F2, F3, F0 |
| Alperia FELIX Energy Srl | ALPERIA SMART SERVICES PLACET VARIABILE LUCE DOMESTICO | NRJ | variabile | unica |
| Alperia FELIX Energy Srl | ALPERIA SMART SERVICES PLACET VARIABILE LUCE ALTRI USI | NRJ | variabile | unica |
| Alperia FELIX Energy Srl | ALPERIA SMART SERVICES PLACET FISSA LUCE DOMESTICO | NRJ | fissa | F0, BF1, BF23 |
| Asec Trade Srl | PLACET BUSINESS LUCE FISSA | NRJ | fissa | F1, F2, F3, F0, BF1, BF23 |
| Asec Trade Srl | PLACET BUSINESS LUCE VARIABILE | NRJ | variabile | unica |
| BARI ENERGIA SRL | Bari Energia Placet Variabile Energia Elettrica Dom | NRJ | variabile | unica |
| BARI ENERGIA SRL | Bari Energia Placet Fissa Energia Elettrica Domesti | NRJ | fissa | F0, BF1, BF23 |
| BARI ENERGIA SRL | Bari Energia Placet Variabile Energia Elettrica Alt | NRJ | variabile | unica |
| BASILICATA ENERGIA SRL | Basilicata Energia Placet Variabile Ele Altri Usi | NRJ | variabile | unica |
| BASILICATA ENERGIA SRL | Basilicata Energia Placet Variabile Ele Consumer | NRJ | variabile | unica |
| BASILICATA ENERGIA SRL | Basilicata Energia Placet Fissa Ele Consumer | NRJ | fissa | F0, BF1, BF23 |
| BLUE LUCE E GAS SRL | PLACET DOM VAR EE | NRJ | variabile | unica |
| BLUE LUCE E GAS SRL | PLACET AU VAR EE | NRJ | variabile | unica |
| CLICK TO GREEN SRL | ClickToGreen PLACET Variabile Energia Elettrica Altri u | NRJ | variabile | unica |
| CLICK TO GREEN SRL | ClickToGreen PLACET Variabile Energia Elettrica Domesti | NRJ | variabile | unica |
| Cogeme Energia Srl | Offerta Placet Energia Variabile | NRJ | variabile | unica |
| Colsam Energie srl | COLSAM ENERGIE PLACET VARIABILE LUCE ALTRI USI | NRJ | variabile | unica |
| Colsam Energie srl | COLSAM ENERGIE PLACET VARIABILE LUCE CASA | NRJ | variabile | unica |

... e altre 5341 added (vedi report.json)


## Anomalie — review richiesta

| Score | Costanti | Portale |
|---|---|---|
| 0.771 | Alperia — ALPERIA SMART SERVICES PLACET FISSA GAS DOMESTICO | ALPERIA SMART SERVICES SRL — ALPERIA SMART SERVICES PLACET FISSA GAS DOMESTICI |
| 0.771 | Alperia — ALPERIA SMART SERVICES PLACET VARIABILE GAS DOMESTICO | ALPERIA SMART SERVICES SRL — ALPERIA SMART SERVICES PLACET VARIABILE GAS CONDOMINIO |
| 0.771 | Octopus — Octopus Energy PLACET Fissa Gas Naturale Domestico | OCTOPUS ENERGY ITALIA SRL — Octopus Energy PLACET Variabile Gas Naturale Domestico |
| 0.771 | CLICK TO GREEN SRL — ClickToGreen PLACET Fissa Energia Elettrica Altri usi | Egogreen Srl — Egogreen PLACET fissa Luce altri usi |
| 0.771 | CLICK TO GREEN SRL — ClickToGreen PLACET Fissa Energia Elettrica Domestico | OCTOPUS ENERGY ITALIA SRL — Octopus Energy PLACET Fissa Energia Elettrica Domestico |
| 0.8 | LENERGIA S.P.A. — PLACET ENERGIA ELETTRICA DOMESTICO FISSO | LENERGIA S.P.A. — PLACET DOMESTICO EE FISSO |
| 0.771 | SEV S.P.A. — SEV PLACET FISSA ENERGIA ELETTRICA NON DOMESTICA | SEV S.P.A. — SEV PLACET VARIABILE ENERGIA ELETTRICA NON DOMESTICA |
| 0.8 | UTILITA' SPA — PLACET_FISSA_ENERGIA_ELETTRICA_BUSINESS | A2A ENERGIA SPA — A2A PLACET FISSA Luce Business |
| 0.8 | YADA ENERGIA S.R.L — NeN PLACET fissa luce business | YADA ENERGIA S.R.L — NeN PLACET variabile luce business |
| 0.825 | ALPHASTAR — Fisso_No_Stress_Family_Carbon_Free_DO_Mono | ALPHASTAR — Fisso_No_Stress_Family_DO |
| 0.825 | ALPHASTAR — Fisso_No_Stress_Family_FCN_Capital_DO_Mono | ALPHASTAR — Fisso_No_Stress_Family_DO |
| 0.8 | CAMPIDONICO ENERGY S.R.L. — ACTIVE ENERGY BUSINESS LINE PRIVILEGE | CAMPIDONICO ENERGY S.R.L. — ACTIVE ENERGY BUSINESS LINE |
| 0.8 | CAMPIDONICO ENERGY S.R.L. — ACTIVE ENERGY BUSINESS LINE TAYLOR | CAMPIDONICO ENERGY S.R.L. — ACTIVE ENERGY BUSINESS LINE |
| 0.8 | COIMEPA SERVIZI S.R.L. — FUTURA EE DOM REV3 | COIMEPA SERVIZI S.R.L. — FUTURA EE DOM REV4 |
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
| 0.8 | GOLDENERGY S.P.A. — InsiemEnergia_Business_Azienda_EE | GOLDENERGY S.P.A. — InsiemEnergia Business Comfort EE |
| 0.8 | ITALY GREEN POWER S.P.A. — FISSO 3X3 EE - DOMESTICO | ITALY GREEN POWER S.P.A. — FISSO 3X3  EE - INDUSTRY |
| 0.8 | Olimpia S.r.l. — RESIDENZIALE EE B 0325 | Olimpia S.r.l. — RESIDENZIALE EE B 0426 |
| 0.8 | Olimpia S.r.l. — RESIDENZIALE EE F 0325 | Olimpia S.r.l. — RESIDENZIALE EE F 0426 |

## Removed (primi 30 di 2091)

| Fornitore | Offerta | Title |
|---|---|---|
| A2A Energia | Extra2a - Gas | `IT_a2a_GAS_11_Prezzo` |
| Butangas | Luce Casa | `IT_butangas_NRJ_01_F1_Prezzo` |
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
| AGN Energia | Power Casa Zero | `IT_agn_NRJ_03_F0_Prezzo` |
| AGSM AIM Energia | AGSM AIM Energia PLACET Fissa Gas Naturale Domestico | `IT_aim_GAS_03_Prezzo` |
| Levigas | LUCE SCONTO FACILE | `IT_levigas_NRJ_12_F1_Prezzo` |
| Ajò Energia | Offerta non disponibile | `IT_ajo_GAS_01_Prezzo` |
| Ajò Energia | Offerta non disponibile | `IT_ajo_GAS_02_Prezzo` |
| Ajò Energia | Offerta non disponibile | `IT_ajo_GAS_03_Prezzo` |
