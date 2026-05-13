# Scoring Method

Metodo provvisorio per calcolare score e colori quando il punteggio non e' ancora definito dal team.

## Obiettivo

Generare score coerenti, spiegabili e stabili per:
- overall rating fornitore
- score dei 5 cluster
- ranking comparatore
- colore barre

Se l'utente fornisce score ufficiali, usare quelli e non ricalcolare.

## Input Consigliati

Per ogni cluster:
- numero commenti positivi
- numero commenti neutri
- numero commenti negativi
- severita' dei commenti negativi
- rilevanza del cluster per la decisione utente

## Formula Cluster Provvisoria

Scala 0-10.

```text
base = ((positivi * 1.0) + (neutri * 0.55) + (negativi * 0.15)) / totale_commenti
score_cluster = round((base * 10) - penalita_severita + bonus_chiarezza, 1)
```

Limiti:
- minimo `4.8` se i dati sono pochi ma non emergono criticita' gravi
- massimo `9.2` salvo dati molto forti e verificati
- se totale commenti < 5, segnare score come provvisorio nel report

Penalita severita:
- `0`: criticita' leggere o isolate
- `0.3`: problemi ricorrenti ma non bloccanti
- `0.7`: reclami seri su bollette, assistenza o attivazione
- `1.0`: problemi gravi frequenti o rischi reputazionali

Bonus chiarezza:
- `0.0`: informazioni confuse o miste
- `0.2`: trend abbastanza chiaro
- `0.4`: trend molto coerente su piu' fonti

## Peso Overall

Overall rating su 10:

| Cluster | Peso |
|---|---:|
| Tariffe e risparmio | 30% |
| Assistenza e cambio tariffa | 22% |
| App, bolletta e digitale | 15% |
| Attivazione e cambio fornitore | 18% |
| Reputazione e trasparenza | 15% |

```text
overall = round(sum(score_cluster * peso), 1)
```

Il testo metodo deve dire che il voto nasce da un calcolo pesato dei cluster, non dalla media aritmetica semplice.

## Colori Barre

| Score | Colore | Classe template |
|---:|---|---|
| `>= 7.5` | verde | `fill-green` / stato positivo |
| `>= 6.2` e `< 7.5` | arancione | `fill-orange` / stato medio |
| `< 6.2` | rosso | `fill-red` / stato critico |

Per barre percentuali:

```text
width = clamp(score * 10, 0, 100)
```

## Percentuali Sentiment

Per ogni cluster:

```text
positivo_pct = round(positivi / totale * 100)
neutro_pct = round(neutri / totale * 100)
negativo_pct = 100 - positivo_pct - neutro_pct
```

Se il file input contiene gia' percentuali affidabili, usa quelle.

## Ranking Comparatore

Se il ranking non e' fornito:
- ordina i 9 provider per overall rating discendente
- in caso di pari merito, usa reputazione/trasparenza come tie-break
- se ancora pari, mantieni ordine editoriale del template

Segnala nel report che il ranking e' provvisorio se non deriva da dati approvati.

## Testo Metodo Punteggio

Il metodo deve restare vicino al template e spiegare in breve:
- fonti commenti analizzate
- cluster usati
- peso maggiore a tariffe e assistenza
- penalizzazione per criticita' ricorrenti
- voto finale come sintesi pesata
