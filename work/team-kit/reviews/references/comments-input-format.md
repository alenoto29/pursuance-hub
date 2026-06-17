# Comments Input Format

Formato operativo per input commenti e output clusterizzato.

## Regola

Il file commenti grezzo può essere un Excel o un Markdown con lista commenti non clusterizzata.

Prima di popolare `H3 Commenti`, bisogna produrre o validare un export clustering usando:

```text
instructions/linee_guida_clustering_commenti_fornitori.md
```

L'export clustering diventa la fonte principale per popolare `H3 Commenti`.

Non inventare commenti mancanti.

Regola d'oro: il testo dei commenti deve essere riportato esattamente come appare nella fonte. È vietato riassumere, parafrasare, riscrivere o alterare il tono del commento.

## Dove Cercare I Commenti

| Caso | Path |
|---|---|
| Input grezzo dell'utente | `data/raw/` |
| Input già clusterizzato | `data/clustered/` |
| Export clustering validato | `runs/{fornitore}/clustering/` |
| Export sentiment validato | `runs/{fornitore}/sentiment/` |

Per la pagina HTML, usare prima `runs/{fornitore}/clustering/`. I file in `data/` sono input o backup, non necessariamente la versione finale approvata.

## Input Accettati

### Excel grezzo
Accettare un foglio con una o più colonne tra:

```text
commento
autore
social
fonte
url
data
fornitore
```

Se le colonne hanno nomi diversi, mapparle in modo prudente e dichiarare le assunzioni nel report.

### Markdown grezzo
Accettare liste o sezioni non clusterizzate, purché ogni commento sia distinguibile.

### Markdown già clusterizzato
Accettare il formato storico sotto, ma validare comunque i cluster con la guida clustering.

## Formato Storico Già Clusterizzato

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

Campi minimi nel file grezzo o derivabili durante la lavorazione:

| Campo | Obbligatorio | Uso |
|---|---|---|
| `social` | si | badge colore e label fonte |
| `source` | si | subreddit, canale, app store, sito, community |
| `author` | si | autore visibile o `anonimo` |
| `url` | si | link al commento o pagina fonte |
| `quote` | si | testo esatto del commento, senza parafrasi |
| `note` | no | contesto non pubblicato o razionale |

Campi obbligatori nell'export clustering:

| Campo | Uso |
|---|---|
| `comment_id` o `local_id` | ID stabile commento |
| `fornitore` | Provider analizzato |
| `cluster_consigliato` | H2 target nel body |
| `cluster_secondario` | Tema forte ma non prevalente |
| `cluster_confidence` | QA clustering |
| `review_cluster` | Flag revisione |
| `excluded` | Esclusione dal calcolo/commenti validi |
| `cluster_motivo` | Motivo assegnazione |
| `commento` o `quote` | Testo esatto |

Campi obbligatori nell'export sentiment:

| Campo | Uso |
|---|---|
| `s_i` | Score sentiment |
| `label_sentiment` | positivo/neutro/negativo |
| `target_scope` | diretto/misto/indiretto |
| `motivazione_sentiment` | Motivo sintetico |
| `q_i` | Qualità commento |
| `r_i` | Recenza |

## Quantita'

- Target: 4-5 commenti pubblicabili per cluster.
- Minimo operativo: 3 commenti per cluster, segnalando limite in `reports/input-validation.md`.
- Se una categoria ha meno di 4 commenti primari, prima cercare commenti con quella categoria in `cluster_secondario`; 3 resta il minimo solo quando non ci sono alternative.
- Chiedere integrazione o usare una sezione ridotta solo se non ci sono commenti secondari sufficienti o se il dataset totale è troppo piccolo.

## Uso Dei Commenti

- `quote` deve essere una citazione reale o un estratto reale copiato dalla fonte.
- Per decidere in quale H2 mostrare il commento, usare `cluster_consigliato` dall'export clustering, non keyword o cluster storici non validati.
- Se un H2 ha meno di 4 commenti con `cluster_consigliato`, usare commenti che contengono quell'H2 in `cluster_secondario`; 3 card è il minimo obbligatorio solo se non ci sono alternative.
- Non duplicare lo stesso `comment_id`/`local_id` in più H2: un commento mostrato come secondario in una categoria povera non va mostrato anche nella categoria principale.
- Prima di duplicare un commento, verificare che non ci siano alternative e chiedere conferma esplicita.
- Se `excluded = true`, non usare il commento come recensione pubblicabile salvo decisione editoriale esplicita.
- Non alterare grammatica, punteggiatura, maiuscole, minuscole, emoji, tono o registro del commento.
- Non tradurre commenti, non normalizzare slang e non correggere errori dell'autore.
- Se il commento è troppo lungo per la card, troncalo solo visualmente seguendo la sezione "Troncatura". Il testo integrale deve restare disponibile nel modal.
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

Accetta alias nel file input, ma normalizza sempre ai 5 cluster standard tramite la guida clustering:

| Alias input | Cluster output |
|---|---|
| prezzi, tariffe, risparmio, bollette care | Tariffe e risparmio |
| assistenza, supporto, servizio clienti, cambio piano | Assistenza e cambio tariffa |
| app, area clienti, bolletta, digitale, autolettura | App, bolletta e digitale |
| attivazione, switch, cambio fornitore, voltura, subentro | Attivazione e cambio fornitore |
| reputazione, trasparenza, brand, fiducia, recensioni generali | Reputazione e trasparenza |

Nota: questo mapping è solo un aiuto. In caso di conflitto, prevale `instructions/linee_guida_clustering_commenti_fornitori.md`.
