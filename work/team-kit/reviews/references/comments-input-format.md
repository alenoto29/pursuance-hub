# Comments Input Format

Formato consigliato per il file Markdown input con commenti divisi per cluster.

## Regola

Il file commenti deve essere la fonte principale per popolare `H3 Commenti` e per calcolare sentiment/score provvisori. Non inventare commenti mancanti.

Regola d'oro: il testo dei commenti deve essere riportato esattamente come appare nella fonte. E' vietato riassumere, parafrasare, riscrivere o alterare il tono del commento.

## Formato Consigliato

```markdown
# Commenti [Nome Fornitore]

## Tariffe e risparmio

- social: Reddit
  source: r/ItaliaPersonalFinance
  author: nome_utente_o_anonimo
  url: https://...
  sentiment: positivo
  quote: "Testo commento o estratto breve"
  note: eventuale contesto utile

- social: YouTube
  source: Nome canale
  author: nome autore
  url: https://...
  sentiment: negativo
  quote: "..."

## Assistenza e cambio tariffa

- social: X
  source: post pubblico
  author: @handle
  url: https://...
  sentiment: neutro
  quote: "..."

## App, bolletta e digitale

...

## Attivazione e cambio fornitore

...

## Reputazione e trasparenza

...
```

## Campi

| Campo | Obbligatorio | Uso |
|---|---|---|
| `social` | si | badge colore e label fonte |
| `source` | si | subreddit, canale, app store, sito, community |
| `author` | si | autore visibile o `anonimo` |
| `url` | si | link al commento o pagina fonte |
| `sentiment` | si | `positivo`, `neutro`, `negativo` |
| `quote` | si | testo esatto del commento, senza parafrasi |
| `note` | no | contesto non pubblicato o razionale |

## Quantita'

- Target: 4-5 commenti pubblicabili per cluster.
- Minimo operativo: 3 commenti per cluster, segnalando limite in `reports/input-validation.md`.
- Se un cluster ha meno di 3 commenti, chiedere integrazione o usare una sezione commenti ridotta solo con conferma.

## Uso Dei Commenti

- `quote` deve essere una citazione reale o un estratto reale copiato dalla fonte.
- Non alterare grammatica, punteggiatura, maiuscole, minuscole, emoji, tono o registro del commento.
- Non tradurre commenti, non normalizzare slang e non correggere errori dell'autore.
- Se il commento e' troppo lungo per la card, troncalo solo visualmente seguendo la sezione "Troncatura". Il testo integrale deve restare disponibile nel modal.
- Mantieni tono sobrio: le card commenti devono rappresentare segnali, non fare sensazionalismo.
- Non pubblicare dati personali non necessari.

## Troncatura

La lunghezza massima visibile nella card deve seguire il riferimento dell'Esempio 1, circa 180 caratteri:

```text
Non ho mai usufruito dell'assistenza clienti. L'app invece funziona bene, mi piace in particolare la funzionalità con la quale stimano i consumi elettrici dei vari dispositivi in casa.
```

Se un commento supera questa lunghezza:

- non riassumere il commento
- taglia il testo prima che rompa l'armonia della card
- rimuovi le ultime 3-4 parole rispetto al limite visivo
- aggiungi `...` seguito dal link `[Scopri di più]`
- conserva il commento integrale nel markup dedicato del modal seguendo `references/comment-popup-pattern.md`

Esempio:

```text
Originale: ...stimano i consumi elettrici dei vari dispositivi in casa.
Card: ...stimano i consumi elettrici dei vari [Scopri di più]
```

## CTA Social

Personalizza il testo del link alla fonte in base alla piattaforma:

| Piattaforma | CTA |
|---|---|
| Reddit | Apri thread |
| X / Twitter | Vedi post |
| YouTube | Leggi commento |
| Altro | Vedi post originale |

## Mapping Cluster

Accetta alias, ma normalizza sempre ai 5 cluster standard:

| Alias input | Cluster output |
|---|---|
| prezzi, tariffe, risparmio, bollette care | Tariffe e risparmio |
| assistenza, supporto, servizio clienti, cambio piano | Assistenza e cambio tariffa |
| app, area clienti, bolletta, digitale, autolettura | App, bolletta e digitale |
| attivazione, switch, cambio fornitore, voltura, subentro | Attivazione e cambio fornitore |
| reputazione, trasparenza, brand, fiducia, recensioni generali | Reputazione e trasparenza |
