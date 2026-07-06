# Edison Page-Checker Report

**Data analisi**: 2026-05-13
**Pagine**: luce, gas, prezzo-fisso, prezzo-variabile

## Riepilogo

| Axis | Gate tecnici | Heading | AI avg | Spam avg | Gulpease | Contatti | Dati prezzo |
|---|---:|---|---:|---:|---:|---|---|
| luce | READY | GREEN | 0.0 | 0.0 | 59.5 | PASS | WARN |
| gas | READY | GREEN | 0.0 | 0.0 | 60.6 | PASS | WARN |
| prezzo-fisso | READY | GREEN | 0.0 | 0.0 | 60.4 | PASS | WARN |
| prezzo-variabile | READY | GREEN | 0.0 | 0.0 | 57.1 | PASS | WARN |

## Dettaglio

### luce

- URL attesa: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/edison/offerte/luce/
- Gate tecnici generator: READY
- H1: Offerte luce Edison di maggio 2026 (GREEN, flags=[])
- H2: 6 totali, repeated starter=None
- AI/spam: avg_ai=0.0, avg_spam=0.0, phrase_hits=0
- Italiano: Gulpease 59.5, media parole/frase 15.3, virgole/100 parole 3.6
- Contatti Edison: PASS (fonte: https://www.edisonenergia.it/edison/assistenza/contatti)
- Dati prezzo: WARN — snapshot ARERA 2026-05-04, offerte=12, scadute=4, scadono oggi=8
  - Esempi scaduti in input: EDISON DYNAMIC PLUS LUCE (06/05/2026); EDISON EASYFIX LUCE (06/05/2026); EDISON LUCE FIX12 (06/05/2026); EDISON WEB LUCE (06/05/2026)
  - Esempi in scadenza oggi: EDISON DYNAMIC BUSINESS LUCE (13/05/2026); EDISON DYNAMIC LUCE (13/05/2026); EDISON FLEX BUSINESS LUCE (13/05/2026); EDISON SUPERFLEX BUSINESS LUCE (13/05/2026)

### gas

- URL attesa: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/edison/offerte/gas/
- Gate tecnici generator: READY
- H1: Offerte gas Edison di maggio 2026 (GREEN, flags=[])
- H2: 6 totali, repeated starter=None
- AI/spam: avg_ai=0.0, avg_spam=0.0, phrase_hits=0
- Italiano: Gulpease 60.6, media parole/frase 15.6, virgole/100 parole 3.3
- Contatti Edison: PASS (fonte: https://www.edisonenergia.it/edison/assistenza/contatti)
- Dati prezzo: WARN — snapshot ARERA 2026-05-04, offerte=10, scadute=4, scadono oggi=6
  - Esempi scaduti in input: EDISON DYNAMIC PLUS GAS (06/05/2026); EDISON EASYFIX GAS (06/05/2026); EDISON GAS FIX12 (06/05/2026); EDISON WEB GAS (06/05/2026)
  - Esempi in scadenza oggi: EDISON DYNAMIC BUSINESS GAS (13/05/2026); EDISON DYNAMIC GAS (13/05/2026); EDISON FLEX BUSINESS GAS (13/05/2026); EDISON SUPERFLEX BUSINESS GAS (13/05/2026)

### prezzo-fisso

- URL attesa: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/edison/offerte/prezzo-fisso/
- Gate tecnici generator: READY
- H1: Offerte Edison a prezzo fisso di maggio 2026 (GREEN, flags=[])
- H2: 7 totali, repeated starter=None
- AI/spam: avg_ai=0.0, avg_spam=0.0, phrase_hits=0
- Italiano: Gulpease 60.4, media parole/frase 15.7, virgole/100 parole 2.8
- Contatti Edison: PASS (fonte: https://www.edisonenergia.it/edison/assistenza/contatti)
- Dati prezzo: WARN — snapshot ARERA 2026-05-04, offerte=6, scadute=6, scadono oggi=0
  - Esempi scaduti in input: EDISON EASYFIX LUCE (06/05/2026); EDISON LUCE FIX12 (06/05/2026); EDISON WEB LUCE (06/05/2026); EDISON EASYFIX GAS (06/05/2026)

### prezzo-variabile

- URL attesa: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/edison/offerte/prezzo-variabile/
- Gate tecnici generator: READY
- H1: Offerte Edison a prezzo variabile di maggio 2026 (GREEN, flags=[])
- H2: 7 totali, repeated starter=None
- AI/spam: avg_ai=0.0, avg_spam=0.0, phrase_hits=0
- Italiano: Gulpease 57.1, media parole/frase 17.5, virgole/100 parole 2.3
- Contatti Edison: PASS (fonte: https://www.edisonenergia.it/edison/assistenza/contatti)
- Dati prezzo: WARN — snapshot ARERA 2026-05-04, offerte=16, scadute=2, scadono oggi=14
  - Esempi scaduti in input: EDISON DYNAMIC PLUS LUCE (06/05/2026); EDISON DYNAMIC PLUS GAS (06/05/2026)
  - Esempi in scadenza oggi: EDISON DYNAMIC BUSINESS LUCE (13/05/2026); EDISON DYNAMIC LUCE (13/05/2026); EDISON FLEX BUSINESS LUCE (13/05/2026); EDISON SUPERFLEX BUSINESS LUCE (13/05/2026)

## Fix Prioritari

1. Contatti Edison: corretto nel master e nei build (`800 14 14 14` nuovi clienti, `800 031 121` business).
2. H1 luce/gas: corretto da `Migliori offerte...` a `Offerte...` per allineamento al nuovo template.
3. Dati prezzo: prima di pubblicare oltre il 13/05/2026 serve refresh ARERA o verifica ufficiale Edison, perché lo snapshot locale è del 04/05/2026 e diverse offerte hanno validità 06/05 o 13/05.
