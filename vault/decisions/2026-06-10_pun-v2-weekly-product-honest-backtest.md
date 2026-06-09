# pun-forecast v2: prodotto settimanale, information set onesto, archivio previsioni committato

- **Data**: 2026-06-10
- **Tipo**: ADR
- **Contesto**: grill-with-docs sul kickoff v2 (deciso 2026-06-09). Il kickoff ancorava il criterio di successo al day-ahead orario; il grilling ha fatto emergere che il prodotto vero è un altro.
- **Stato**: accettata

## Decisioni

1. **Prodotto = previsione settimanale 1-7 giorni, daily con banda p10-p90.** Consumatori: report del lunedì (PR/contenuti) + futura landing pubblica "previsione PUN + verifica". Il day-ahead orario resta solo benchmark interno del motore: alle 12:42 di D-1 l'asta MGP pubblica il prezzo vero di D, quindi una previsione day-ahead non lascia tempo di agire e ha valore editoriale nullo.

2. **Gate di pubblicazione ri-ancorato sugli orizzonti del prodotto**: battere seasonal-naive (daily) su TUTTI gli orizzonti 1-7, con margine MAE ≥15% su D+1-D+2 e ≥5-10% su D+5-D+7. Il "≥15-20% sul day-ahead orario" del kickoff diventa metrica diagnostica del motore, non gate.

3. **Information set esplicito per ogni feature.** Ogni feature dichiara il lag minimo rispetto all'origine. In particolare il meteo entra SEMPRE da Open-Meteo *Historical Forecast API* (le previsioni emesse all'epoca, con lead time coerente con l'orizzonte della riga), mai dalle osservazioni (Archive API, usata solo come sanity check del fetch). Usare osservazioni come feature gonfia le metriche proprio sugli orizzonti lunghi del prodotto.

4. **Archivio previsioni committato su git** (`data/forecasts/<origine>.json`, append-only, mai sovrascritto). Eccezione consapevole al pattern `data/` gitignored: pochi KB a file, ~50/anno, ed è il prodotto — il track record "previsto vs reale" della landing è insostituibile (il passato non si ri-prevede onestamente). Gli zip GME (pesanti, riscaricabili) restano gitignored.

5. **Fonti esogene a tier**: tier 1 = calendario italiano (`holidays`) + Open-Meteo + gas MGP-GAS da GME; tier 2 = ENTSO-E (token richiesto, lead time giorni); Terna Transparency esclusa (stessi dati load di ENTSO-E, che li riceve da Terna).

## Alternative scartate

- **Day-ahead orario come prodotto** (kickoff): nessuna azione possibile nel workflow SEO/report tra le 10:00 e le 12:42.
- **Meteo osservato nel backtest**: metriche disoneste a D+5-7, esattamente dove vive il claim del report.
- **Archivio previsioni gitignored**: una macchina persa = track record perso = valore landing perso.
- **Claim di livello assoluto a 7gg** ("giovedì 87.3 €/MWh"): il livello lo decide il gas, cieco oltre l'origine. Il report comunica forma relativa ("giovedì -12% vs media settimana prevista") + livello ancorato all'ultima settimana nota + banda.

## Perché funziona

Allinea metrica, prodotto e narrativa: il numero che gata la pubblicazione è lo stesso che il lettore può verificare la settimana dopo sulla landing. La banda calibrata (coverage misurata 75-85% sul walk-forward) rende gli errori di livello sopravvivibili pubblicamente.

## Conseguenze

- Lo schema dell'archivio previsioni va progettato nella OpenSpec proposal v2 (versione modello/config inclusa in ogni file).
- Le scelte implementative (LightGBM quantile, modello unico con feature `hour`+`horizon`, calibrazione conforme, branch `feature/pun-v2`) sono reversibili e vivono nella proposal OpenSpec, non qui.
