# Analisi Sentiment Octopus - Calibrazione v4

## Perche questa v4
La v3 correggeva molti falsi negativi, ma aveva ancora qualche inconsistenza relativa: alcuni commenti brevi ma positivi e commenti lunghi con piu prove concrete finivano troppo vicini. La v4 introduce una calibrazione pairwise: esperienza lunga, assenza di problemi, risparmio concreto e cambio tariffa riuscito pesano piu di un generico elogio breve.

## Sintesi
- Media v2: `0.4265`
- Media v3: `0.5228`
- Media v4: `0.5457`
- Delta v4 vs v3: `0.0229`
- Mediana v4: `0.7`
- Label v4: 40 positivi, 2 neutri, 4 negativi
- Cambi label v3 -> v4: `0`

## Pattern aggiunti
- `molto bene + risparmio diretto`: fascia naturale `+0.65` / `+0.75`.
- `esperienza lunga + mai problemi + assistenza/cambio tariffa`: fascia `+0.80` / `+0.90`.
- `prezzi bassi ma non i piu bassi`: resta positivo forte se il resto contiene vantaggio operativo e raccomandazione, ma non va a estremo.
- `caveat minore`: riduzione leggera, circa `0.05` / `0.10`.
- `elogio breve`: positivo, ma normalmente sotto un commento con prove concrete multiple.

## Esempi chiave
- `1`: v3 `0.65` -> v4 `0.7`. esperienza diretta positiva + risparmio; breve ma con beneficio concreto.
- `2`: v3 `0.75` -> v4 `0.75`. prezzi bassi, grande vantaggio cambio offerta e consigliato; caveat non i piu bassi.
- `6`: v3 `0.75` -> v4 `0.85`. due anni, mai problemi, assistenza ok, cambio tariffa riuscito e prezzo concreto.
- `10`: v3 `0.75` -> v4 `0.8`. bene, prezzi piu bassi trovati, vecchio gestore 30% piu caro, non pentito.
- `14`: v3 `0.85` -> v4 `0.85`. molto bene, assistenza chiara, ottima offerta, mai problemi, consigliato.
- `20`: v3 `0.75` -> v4 `0.8`. molto bene, assistenza ottima/onesta; problema loro risolto con sconto.
- `21`: v3 `0.8` -> v4 `0.85`. stra soddisfatto, assistenza rapida, molti cambi tariffa facili e senza costi.
- `33`: v3 `0.65` -> v4 `0.75`. sempre bene, voltura rapida, rimborso costi; confronto positivo con gestori classici.
- `40`: v3 `0.65` -> v4 `0.7`. ottima esperienza e mai avuto problemi.
- `45`: v3 `0.45` -> v4 `0.55`. rumore polemico su greenwashing generale, ma valutazione diretta forte: ottimo sotto ogni punto di vista.

## Modifiche v4 vs v3
| id | autore | v3 | v4 | delta | motivo |
|---:|---|---:|---:|---:|---|
| 6 | beerIsNotAcrime | 0.75 | 0.85 | 0.1 | due anni, mai problemi, assistenza ok, cambio tariffa riuscito e prezzo concreto |
| 33 | CapitalistFemboy | 0.65 | 0.75 | 0.1 | sempre bene, voltura rapida, rimborso costi; confronto positivo con gestori classici |
| 45 | MICSme | 0.45 | 0.55 | 0.1 | rumore polemico su greenwashing generale, ma valutazione diretta forte: ottimo sotto ogni punto di vista |
| 1 | Zackio9 | 0.65 | 0.7 | 0.05 | esperienza diretta positiva + risparmio; breve ma con beneficio concreto |
| 3 | Francescollo | 0.65 | 0.7 | 0.05 | bene, assistenza veloce e prezzo competitivo |
| 5 | Unbundle3606 | 0.35 | 0.4 | 0.05 | prezzi buoni e preferenza per Octopus rispetto ad alternative rischiose |
| 7 | janeshep | 0.75 | 0.8 | 0.05 | ottimi prezzi e ottimo servizio clienti; claim non rilevante per il giudizio |
| 10 | PulsarAndBlackMatter | 0.75 | 0.8 | 0.05 | bene, prezzi piu bassi trovati, vecchio gestore 30% piu caro, non pentito |
| 12 | caribba | -0.1 | -0.05 | 0.05 | suggerisce alternative piu convenienti; Octopus non risulta la piu conveniente |
| 16 | Trixpr | 0.65 | 0.7 | 0.05 | molto bene e condizioni piu favorevoli via assistenza |
| 19 | _crisz | 0.3 | 0.35 | 0.05 | errore citato ma rilevato/proattivamente gestito da Octopus; niente da dire |
| 20 | AcceptableAd789 | 0.75 | 0.8 | 0.05 | molto bene, assistenza ottima/onesta; problema loro risolto con sconto |
| 21 | Hungry-Long-4578 | 0.8 | 0.85 | 0.05 | stra soddisfatto, assistenza rapida, molti cambi tariffa facili e senza costi |
| 27 | cicababba | 0.8 | 0.85 | 0.05 | app ottima, chiarezza, supporto sempre disponibile, processo online senza attriti |
| 30 | LogicalCricket8730 | 0.65 | 0.7 | 0.05 | molto bene, assistenza vera, consumi chiari, costi bassi; assenza app come limite minore |
| 38 | deRTIST | 0.55 | 0.6 | 0.05 | Octopus ottima e attivazione senza frizioni; caveat offerte migliori altrove |
| 40 | Andrexplorer | 0.65 | 0.7 | 0.05 | ottima esperienza e mai avuto problemi |
| 42 | theitalianpastaboi | 0.6 | 0.65 | 0.05 | molto bene e raccomandazione diretta |

## File prodotti
- `runs/octopus/sentiment/octopus_sentiment_scores_revised_v4_readable.xlsx`
- `instructions/linee_guida_sentiment_fornitori.md` aggiornata con coerenza relativa
