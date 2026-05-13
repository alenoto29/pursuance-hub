# Validazione ambiente skill

Data preparazione: 2026-05-06
Data generazione ENEL: 2026-05-06

## Output generati

- `output/intro.html`
- `output/body.html`

## Fornitore principale

- Fornitore: Enel Energia
- File commenti usato: `commenti_enel_cluster.md`
- Totale commenti dichiarato: 154
- Logo usato: `https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2022/01/enel.svg`

## Cluster e score provvisori

Gli score sono provvisori e calcolati dai sentiment disponibili nel file commenti, applicando il metodo locale di `references/scoring-method.md` con penalizzazione editoriale per criticita' ricorrenti.

| Cluster | Commenti | Positivi | Neutri | Negativi | Score |
|---|---:|---:|---:|---:|---:|
| Tariffe e risparmio | 56 | 7% | 70% | 23% | 5,1 |
| Assistenza e cambio tariffa | 10 | 10% | 70% | 20% | 5,0 |
| App, bolletta e digitale | 42 | 24% | 55% | 21% | 5,7 |
| Attivazione e cambio fornitore | 36 | 3% | 50% | 47% | 4,2 |
| Reputazione e trasparenza | 10 | 0% | 10% | 90% | 4,0 |

Overall provvisorio: 4,8/10.

## Limiti e assunzioni

- Il file commenti non contiene una colonna data; i record riportano `n/d` dove la data non e' disponibile.
- Il campione social e' sbilanciato verso commenti critici, soprattutto nei cluster attivazione e reputazione.
- I commenti inseriti nelle card riportano testo esatto dal file sorgente; i testi lunghi sono troncati solo nella card e disponibili integralmente nel modal.
- Ranking e confronto sono provvisori: i competitor usano i valori gia' presenti nel template Octopus/reference locale, mentre Enel usa i dati calcolati da questo file.
- Le offerte sono state recuperate da pagine Papernest consultate il 2026-05-06; prezzi e condizioni restano da riverificare prima della pubblicazione.
