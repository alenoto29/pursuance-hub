# Analisi Sentiment Octopus - Revisione v3

## Sintesi
- Commenti analizzati: 46
- Media v2: `0.4265`
- Media v3: `0.5228`
- Delta medio v3 vs v2: `0.0963`
- Mediana v3: `0.65`
- Label v3: 40 positivi, 2 neutri, 4 negativi
- Righe con `|delta v3-v2| >= 0.15`: 17
- Righe con `|delta v3-v2| >= 0.30`: 12
- Cambi label v2 -> v3: 5

## Lettura metodologica
- Ho dato priorita al sentiment verso Octopus, non al sentiment generale del testo.
- Ho separato problemi non risolti da problemi citati ma risolti bene dal fornitore.
- Ho ridotto il peso di parole negative riferite a competitor, mercato o rischi evitati.
- Ho alzato commenti positivi dettagliati che in v2 erano compressi intorno a `+0.40`.
- Ho lasciato negativi veri quando la critica e diretta: trasparenza IVA, fatturazione/conciliazione, claim rinnovabile poco credibile, spam.

## Medie per cluster
| Cluster | n | v2 avg | v3 avg | delta | v3 label mix |
|---|---:|---:|---:|---:|---|
| App, bolletta e digitale | 4 | 0.6716 | 0.75 | 0.0784 | +4 / 0 0 / -0 |
| Assistenza e cambio tariffa | 14 | 0.3998 | 0.5393 | 0.1394 | +12 / 0 1 / -1 |
| Attivazione e cambio fornitore | 8 | 0.2991 | 0.4062 | 0.1071 | +7 / 0 0 / -1 |
| Reputazione e trasparenza | 8 | 0.4067 | 0.4813 | 0.0746 | +7 / 0 0 / -1 |
| Tariffe e risparmio | 12 | 0.4741 | 0.5333 | 0.0592 | +10 / 0 1 / -1 |

## Righe piu cambiate
| id | autore | v2 | v3 | delta | label v2 -> v3 | motivo v3 |
|---:|---|---:|---:|---:|---|---|
| 19 | _crisz | -0.3877 | 0.3 | 0.6877 | negativo -> positivo | errore citato ma rilevato/proattivamente gestito da Octopus; niente da dire |
| 10 | PulsarAndBlackMatter | 0.1732 | 0.75 | 0.5768 | positivo -> positivo | bene, prezzi piu bassi trovati, vecchio gestore piu caro, non pentito |
| 6 | beerIsNotAcrime | 0.2213 | 0.75 | 0.5287 | positivo -> positivo | due anni senza problemi, assistenza e cambio tariffa funzionanti |
| 45 | MICSme | -0.025 | 0.45 | 0.475 | neutro -> positivo | rumore polemico su greenwashing generale, ma valutazione diretta: ottimo sotto ogni punto di vista |
| 14 | ElGatoCitrico | 0.4 | 0.85 | 0.45 | positivo -> positivo | molto bene, assistenza chiara, ottima offerta, mai problemi, consigliato |
| 12 | caribba | 0.2913 | -0.1 | -0.3913 | positivo -> neutro | suggerisce alternative piu convenienti; Octopus non risulta la piu conveniente |
| 20 | AcceptableAd789 | 0.4 | 0.75 | 0.35 | positivo -> positivo | molto bene, assistenza ottima/onesta; problema loro risolto con sconto |
| 33 | CapitalistFemboy | 0.3079 | 0.65 | 0.3421 | positivo -> positivo | sempre bene, voltura rapida, rimborso costi; confronto positivo con gestori classici |
| 40 | Andrexplorer | 0.314 | 0.65 | 0.336 | positivo -> positivo | ottima esperienza e mai avuto problemi |
| 38 | deRTIST | 0.8545 | 0.55 | -0.3045 | positivo -> positivo | Octopus ottima e attivazione senza frizioni; caveat offerte migliori altrove |
| 28 | Tapiocapioca | 0.4 | 0.7 | 0.3 | positivo -> positivo | benissimo, affidabile, senza sorprese; parole negative riferite a rischi evitati |
| 32 | Yuppiduuu | -0.1 | 0.2 | 0.3 | neutro -> positivo | cambio per prezzo ENI migliore, ma giudizio diretto molto positivo su Octopus |
| 30 | LogicalCricket8730 | 0.4 | 0.65 | 0.25 | positivo -> positivo | molto bene, assistenza vera, consumi chiari, costi bassi; assenza app e limite minore |
| 43 | Internal_Somewhere22 | 0.6485 | 0.4 | -0.2485 | positivo -> positivo | elogio breve positivo |
| 23 | urania1894 | -0.1974 | 0.05 | 0.2474 | negativo -> neutro | misto: mi trovo bene ma mancata risposta WhatsApp e criticita diretta |
| 35 | Interesting_Plant173 | -0.4256 | -0.2 | 0.2256 | negativo -> negativo | aumento chiamate spam segnalato; resto tutto ok, quindi negativo lieve |
| 2 | robertogl | 0.9365 | 0.75 | -0.1865 | positivo -> positivo | prezzi bassi, cambio offerta facile, consigliato; caveat non i piu bassi |

## Righe che secondo me erano piu probabilmente errate in v2
- `6`: v2 `0.2213` -> v3 `0.75`. due anni senza problemi, assistenza e cambio tariffa funzionanti.
- `12`: v2 `0.2913` -> v3 `-0.1`. suggerisce alternative piu convenienti; Octopus non risulta la piu conveniente.
- `14`: v2 `0.4` -> v3 `0.85`. molto bene, assistenza chiara, ottima offerta, mai problemi, consigliato.
- `19`: v2 `-0.3877` -> v3 `0.3`. errore citato ma rilevato/proattivamente gestito da Octopus; niente da dire.
- `20`: v2 `0.4` -> v3 `0.75`. molto bene, assistenza ottima/onesta; problema loro risolto con sconto.
- `23`: v2 `-0.1974` -> v3 `0.05`. misto: mi trovo bene ma mancata risposta WhatsApp e criticita diretta.
- `28`: v2 `0.4` -> v3 `0.7`. benissimo, affidabile, senza sorprese; parole negative riferite a rischi evitati.
- `30`: v2 `0.4` -> v3 `0.65`. molto bene, assistenza vera, consumi chiari, costi bassi; assenza app e limite minore.
- `32`: v2 `-0.1` -> v3 `0.2`. cambio per prezzo ENI migliore, ma giudizio diretto molto positivo su Octopus.
- `33`: v2 `0.3079` -> v3 `0.65`. sempre bene, voltura rapida, rimborso costi; confronto positivo con gestori classici.
- `35`: v2 `-0.4256` -> v3 `-0.2`. aumento chiamate spam segnalato; resto tutto ok, quindi negativo lieve.
- `40`: v2 `0.314` -> v3 `0.65`. ottima esperienza e mai avuto problemi.
- `45`: v2 `-0.025` -> v3 `0.45`. rumore polemico su greenwashing generale, ma valutazione diretta: ottimo sotto ogni punto di vista.

## File prodotti
- `runs/octopus/sentiment/octopus_sentiment_scores_revised_v3.xlsx`
- `instructions/linee_guida_sentiment_fornitori.md` aggiornata con calibrazione intensita
