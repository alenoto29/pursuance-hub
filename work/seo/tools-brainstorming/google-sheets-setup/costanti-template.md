# Template Costanti — Tool Interattivi Papernest

## Formato
`$ita_nrj_{fornitore}_{nOfferta}_{campo}$`

## Campi disponibili

| Campo | Descrizione | Esempio valore |
|-------|-------------|----------------|
| `nome` | Nome commerciale offerta | "Plenitude Fix Time Luce" |
| `prezzo` | Prezzo €/kWh o €/Smc | "0.087" |
| `prezzo_display` | Prezzo formattato | "0,087 €/kWh" |
| `tipo` | Tipo tariffa | "Prezzo fisso" / "Prezzo variabile" |
| `mercato` | Luce o Gas | "Luce" / "Gas" |
| `costo_annuo` | Stima costo annuale | "580" |
| `risparmio` | Risparmio vs media mercato | "120" |
| `rating` | Rating medio (1-5) | "4.2" |
| `verde` | Energia verde | "Sì" / "No" |
| `durata` | Durata contratto | "12 mesi" / "24 mesi" |
| `bonus` | Bonus attivazione | "50€ sconto in bolletta" |
| `canone` | Canone mensile | "0" / "9.90" |
| `fornitore_nome` | Nome fornitore display | "Enel Energia" |
| `fornitore_rating` | Rating fornitore | "4.1" |
| `fornitore_recensioni` | Numero recensioni | "12.450" |

## Costanti usate nei tool (con valori demo)

### Fornitori
| Costante | Valore demo |
|----------|-------------|
| `$ita_nrj_enel_nome$` | Enel Energia |
| `$ita_nrj_enel_rating$` | 4.1 |
| `$ita_nrj_enel_recensioni$` | 12.450 |
| `$ita_nrj_eni_nome$` | Eni Plenitude |
| `$ita_nrj_eni_rating$` | 3.9 |
| `$ita_nrj_eni_recensioni$` | 8.720 |
| `$ita_nrj_a2a_nome$` | A2A Energia |
| `$ita_nrj_a2a_rating$` | 4.0 |
| `$ita_nrj_a2a_recensioni$` | 5.340 |
| `$ita_nrj_edison_nome$` | Edison |
| `$ita_nrj_edison_rating$` | 3.8 |
| `$ita_nrj_edison_recensioni$` | 6.890 |
| `$ita_nrj_sorgenia_nome$` | Sorgenia |
| `$ita_nrj_sorgenia_rating$` | 4.3 |
| `$ita_nrj_sorgenia_recensioni$` | 4.210 |
| `$ita_nrj_illumia_nome$` | Illumia |
| `$ita_nrj_illumia_rating$` | 4.0 |
| `$ita_nrj_illumia_recensioni$` | 2.180 |

### Offerte Luce
| Costante | Valore demo |
|----------|-------------|
| `$ita_nrj_enel_01_nome$` | E-Light Luce |
| `$ita_nrj_enel_01_prezzo$` | 0.082 |
| `$ita_nrj_enel_01_prezzo_display$` | 0,082 €/kWh |
| `$ita_nrj_enel_01_tipo$` | Prezzo fisso |
| `$ita_nrj_enel_01_mercato$` | Luce |
| `$ita_nrj_enel_01_costo_annuo$` | 545 |
| `$ita_nrj_enel_01_risparmio$` | 95 |
| `$ita_nrj_enel_01_verde$` | Sì |
| `$ita_nrj_enel_01_durata$` | 12 mesi |
| `$ita_nrj_enel_01_bonus$` | 30€ sconto |
| `$ita_nrj_eni_01_nome$` | Trend Casa Luce |
| `$ita_nrj_eni_01_prezzo$` | 0.079 |
| `$ita_nrj_eni_01_prezzo_display$` | 0,079 €/kWh |
| `$ita_nrj_eni_01_tipo$` | Prezzo variabile |
| `$ita_nrj_eni_01_mercato$` | Luce |
| `$ita_nrj_eni_01_costo_annuo$` | 525 |
| `$ita_nrj_eni_01_risparmio$` | 115 |
| `$ita_nrj_eni_01_verde$` | Sì |
| `$ita_nrj_eni_01_durata$` | 24 mesi |
| `$ita_nrj_eni_01_bonus$` | Nessuno |
| `$ita_nrj_a2a_01_nome$` | Click Luce |
| `$ita_nrj_a2a_01_prezzo$` | 0.085 |
| `$ita_nrj_a2a_01_prezzo_display$` | 0,085 €/kWh |
| `$ita_nrj_a2a_01_tipo$` | Prezzo fisso |
| `$ita_nrj_a2a_01_mercato$` | Luce |
| `$ita_nrj_a2a_01_costo_annuo$` | 565 |
| `$ita_nrj_a2a_01_risparmio$` | 75 |
| `$ita_nrj_a2a_01_verde$` | No |
| `$ita_nrj_a2a_01_durata$` | 12 mesi |
| `$ita_nrj_a2a_01_bonus$` | 50€ buono Amazon |
| `$ita_nrj_edison_01_nome$` | World Luce |
| `$ita_nrj_edison_01_prezzo$` | 0.088 |
| `$ita_nrj_edison_01_prezzo_display$` | 0,088 €/kWh |
| `$ita_nrj_edison_01_tipo$` | Prezzo fisso |
| `$ita_nrj_edison_01_mercato$` | Luce |
| `$ita_nrj_edison_01_costo_annuo$` | 585 |
| `$ita_nrj_edison_01_risparmio$` | 55 |
| `$ita_nrj_edison_01_verde$` | Sì |
| `$ita_nrj_edison_01_durata$` | 24 mesi |
| `$ita_nrj_edison_01_bonus$` | 25€ sconto |
| `$ita_nrj_sorgenia_01_nome$` | Next Energy Luce |
| `$ita_nrj_sorgenia_01_prezzo$` | 0.081 |
| `$ita_nrj_sorgenia_01_prezzo_display$` | 0,081 €/kWh |
| `$ita_nrj_sorgenia_01_tipo$` | Prezzo variabile |
| `$ita_nrj_sorgenia_01_mercato$` | Luce |
| `$ita_nrj_sorgenia_01_costo_annuo$` | 535 |
| `$ita_nrj_sorgenia_01_risparmio$` | 105 |
| `$ita_nrj_sorgenia_01_verde$` | Sì |
| `$ita_nrj_sorgenia_01_durata$` | 12 mesi |
| `$ita_nrj_sorgenia_01_bonus$` | 80€ buono regalo |

### Offerte Gas
| Costante | Valore demo |
|----------|-------------|
| `$ita_nrj_enel_02_nome$` | E-Light Gas |
| `$ita_nrj_enel_02_prezzo$` | 0.95 |
| `$ita_nrj_enel_02_prezzo_display$` | 0,95 €/Smc |
| `$ita_nrj_enel_02_tipo$` | Prezzo fisso |
| `$ita_nrj_enel_02_mercato$` | Gas |
| `$ita_nrj_enel_02_costo_annuo$` | 980 |
| `$ita_nrj_enel_02_risparmio$` | 140 |
| `$ita_nrj_eni_02_nome$` | Trend Casa Gas |
| `$ita_nrj_eni_02_prezzo$` | 0.89 |
| `$ita_nrj_eni_02_prezzo_display$` | 0,89 €/Smc |
| `$ita_nrj_eni_02_tipo$` | Prezzo variabile |
| `$ita_nrj_eni_02_mercato$` | Gas |
| `$ita_nrj_eni_02_costo_annuo$` | 920 |
| `$ita_nrj_eni_02_risparmio$` | 200 |
| `$ita_nrj_a2a_02_nome$` | Click Gas |
| `$ita_nrj_a2a_02_prezzo$` | 0.92 |
| `$ita_nrj_a2a_02_prezzo_display$` | 0,92 €/Smc |
| `$ita_nrj_a2a_02_tipo$` | Prezzo fisso |
| `$ita_nrj_a2a_02_mercato$` | Gas |
| `$ita_nrj_a2a_02_costo_annuo$` | 950 |
| `$ita_nrj_a2a_02_risparmio$` | 170 |
| `$ita_nrj_edison_02_nome$` | World Gas |
| `$ita_nrj_edison_02_prezzo$` | 0.97 |
| `$ita_nrj_edison_02_prezzo_display$` | 0,97 €/Smc |
| `$ita_nrj_edison_02_tipo$` | Prezzo fisso |
| `$ita_nrj_edison_02_mercato$` | Gas |
| `$ita_nrj_edison_02_costo_annuo$` | 1005 |
| `$ita_nrj_edison_02_risparmio$` | 115 |
| `$ita_nrj_sorgenia_02_nome$` | Next Energy Gas |
| `$ita_nrj_sorgenia_02_prezzo$` | 0.88 |
| `$ita_nrj_sorgenia_02_prezzo_display$` | 0,88 €/Smc |
| `$ita_nrj_sorgenia_02_tipo$` | Prezzo variabile |
| `$ita_nrj_sorgenia_02_mercato$` | Gas |
| `$ita_nrj_sorgenia_02_costo_annuo$` | 910 |
| `$ita_nrj_sorgenia_02_risparmio$` | 210 |

### Dati Mercato
| Costante | Valore demo |
|----------|-------------|
| `$ita_nrj_media_prezzo_luce$` | 0.097 |
| `$ita_nrj_media_prezzo_gas$` | 1.08 |
| `$ita_nrj_media_costo_annuo_luce$` | 640 |
| `$ita_nrj_media_costo_annuo_gas$` | 1120 |
