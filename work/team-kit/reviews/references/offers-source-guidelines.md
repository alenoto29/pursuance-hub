# Offers Source Guidelines

Regole per compilare l'H2 finale `Le offerte disponibili di [Nome Fornitore]` senza chiedere le offerte come input obbligatorio.

## Obiettivo

Recuperare autonomamente le offerte principali del fornitore e inserirle nello stile del template, preferendo fonti Papernest e mantenendo le card `<ppn-deal>` quando possibile.

## Ordine Fonti

1. Pagina offerte Papernest del fornitore:

```text
https://www.papernest.it/luce-gas/fornitori-energia-elettrica/[slug-fornitore]/offerte/
```

Esempi slug:
- `enel`
- `eni-plenitude`
- `octopus-energy`
- `a2a-energia`

2. Se la pagina `/offerte/` non esiste o non contiene card utili, prova la pagina fornitore senza `/offerte/`:

```text
https://www.papernest.it/luce-gas/fornitori-energia-elettrica/[slug-fornitore]/
```

3. Se non trovi offerte Papernest affidabili, usa il sito ufficiale del fornitore per nome offerta e descrizione/prezzo, ma il bottone deve puntare a una pagina Papernest pertinente quando esiste.

4. Se non riesci a replicare il markup delle card, consulta `assets/data/export nrj0 17-04.xlsx` come riferimento di export NRJ0 e/o riusa lo stile `<ppn-deal>` del template.

## Regole Slug

Deriva lo slug dal nome fornitore:
- minuscolo
- spazi convertiti in trattini
- rimuovere accenti e punteggiatura
- gestire eccezioni note:
  - Eni Plenitude -> `eni-plenitude`
  - Enel Energia -> `enel`
  - Octopus Energy -> `octopus-energy`
  - A2A Energia -> `a2a-energia`

Se non sei sicuro dello slug, cerca sul sito Papernest o nelle pagine gia' note prima di procedere.

## Contenuto Card

Ogni card offerta deve includere:
- URL pagina offerta o pagina fornitore Papernest
- `cta-left-href` coerente con URL
- `rate`, se il template lo richiede
- prezzo/testo prezzo luce e, se disponibile, gas
- logo fornitore da `references/loghi_fornitori_wordpress.md`
- nome offerta
- CTA principale: `Scopri l'offerta`
- CTA secondaria: `Più info`

Se prezzo o gas non sono verificabili, usa un testo descrittivo non assertivo invece di inventare:
- `Prezzo: consulta la scheda offerta`
- `Gas: verifica disponibilita'`

## Numero Offerte

- Target: 2-3 offerte principali.
- Se Papernest mostra una sola offerta, usa una sola card e adatta il testo introduttivo.
- Non creare card duplicate solo per raggiungere un numero.

## QA Offerte

- Non inventare prezzi.
- Non usare offerte scadute se la pagina indica data o validita' superata.
- Se usi il sito ufficiale come fonte, annotalo in `reports/source-log.md`.
- Se non trovi nessuna offerta affidabile, mantieni l'H2 finale con testo informativo e una card/link verso la pagina fornitore Papernest, segnalando il limite in `reports/input-validation.md`.
