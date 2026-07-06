# A2A Page-Checker Report (deterministic pillars 1+3)

| Axis | n_H2 | page_verdict | page_avg_ai | page_avg_spam | repeated_starter | Gulpease avg | range OK |
|---|---|---|---|---|---|---|---|
| luce | 6 | GREEN | 0.7 | 2.1 | no | 63.5 | ✓ |
| gas | 6 | GREEN | 0.0 | 2.1 | no | 63.3 | ✓ |
| prezzo-fisso | 7 | GREEN | 0.0 | 1.9 | no | 63.2 | ✓ |
| prezzo-variabile | 7 | GREEN | 2.6 | 1.9 | no | 66.5 | ✓ |

## Per-axis details

### luce

**H1**: Offerte luce A2A di maggio 2026

**Verdict**: GREEN | avg_ai=0.7 | avg_spam=2.1 | repeated_starter=None

- H1: ai=0 spam=15 verdict=GREEN
- H2: "Le tariffe luce a confronto card per card" ai=0 spam=0 verdict=GREEN
- H2: "Fisso e variabile spiegati senza giri di parole" ai=0 spam=0 verdict=GREEN
- H2: "Cambiare fornitore senza sorprese né blackout" ai=0 spam=0 verdict=GREEN
- H2: "Quando ti serve la voltura, quando il subentro, quando l'allaccio" ai=5 spam=0 verdict=GREEN
- H2: "Chi chiamare e per quale motivo" ai=0 spam=0 verdict=GREEN
- H2: "Agli occhi dei clienti reali" ai=0 spam=0 verdict=GREEN

**Gulpease**: avg=63.5 (min=53.1, max=77.0) — in range 55-70: True


### gas

**H1**: Offerte gas A2A di maggio 2026

**Verdict**: GREEN | avg_ai=0.0 | avg_spam=2.1 | repeated_starter=None

- H1: ai=0 spam=15 verdict=GREEN
- H2: "Sotto trovi ogni offerta gas con prezzo e durata" ai=0 spam=0 verdict=GREEN
- H2: "Conviene di più il prezzo fisso o il prezzo variabile" ai=0 spam=0 verdict=GREEN
- H2: "Tutto quello che serve per passare a un nuovo fornitore" ai=0 spam=0 verdict=GREEN
- H2: "Voltura, subentro o allaccio sul contatore" ai=0 spam=0 verdict=GREEN
- H2: "A che numero chiamare a seconda del motivo" ai=0 spam=0 verdict=GREEN
- H2: "Le esperienze dei clienti senza filtri" ai=0 spam=0 verdict=GREEN

**Gulpease**: avg=63.3 (min=53.2, max=77.0) — in range 55-70: True


### prezzo-fisso

**H1**: Offerte A2A a prezzo fisso di maggio 2026

**Verdict**: GREEN | avg_ai=0.0 | avg_spam=1.9 | repeated_starter=None

- H1: ai=0 spam=15 verdict=GREEN
- H2: "Listino luce prezzo fisso senza filtri" ai=0 spam=0 verdict=GREEN
- H2: "Le offerte gas a prezzo fisso ancora in vendita" ai=0 spam=0 verdict=GREEN
- H2: "Bolletta che balla o bolletta prevedibile" ai=0 spam=0 verdict=GREEN
- H2: "Da un fornitore all'altro senza interruzioni di fornitura" ai=0 spam=0 verdict=GREEN
- H2: "Voltura subentro allaccio, tre cose diverse" ai=0 spam=0 verdict=GREEN
- H2: "Trovare il numero verde giusto al primo squillo" ai=0 spam=0 verdict=GREEN
- H2: "Recensioni autentiche da Reddit, YouTube e X" ai=0 spam=0 verdict=GREEN

**Gulpease**: avg=63.2 (min=53.7, max=77.0) — in range 55-70: True


### prezzo-variabile

**H1**: Offerte A2A a prezzo variabile di maggio 2026

**Verdict**: GREEN | avg_ai=2.6 | avg_spam=1.9 | repeated_starter=None

- H1: ai=0 spam=15 verdict=GREEN
- H2: "Le tariffe luce prezzo variabile attive a maggio 2026" ai=0 spam=0 verdict=GREEN
- H2: "Ogni offerta gas prezzo variabile aggiornata a maggio 2026" ai=0 spam=0 verdict=GREEN
- H2: "Cosa cambia davvero tra fisso e variabile" ai=13 spam=0 verdict=GREEN
- H2: "Cambiare fornitore e accendere davvero la nuova offerta" ai=8 spam=0 verdict=GREEN
- H2: "Sul contatore non si fa una sola cosa" ai=0 spam=0 verdict=GREEN
- H2: "Numeri verde mappati per esigenza" ai=0 spam=0 verdict=GREEN
- H2: "Voci dalla community che usa il fornitore" ai=0 spam=0 verdict=GREEN

**Gulpease**: avg=66.5 (min=50.3, max=81.0) — in range 55-70: True


