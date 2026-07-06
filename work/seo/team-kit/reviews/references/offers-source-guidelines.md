# Offers Source Guidelines

Regole per compilare l'H2 finale `Le offerte disponibili di [Nome Fornitore]` senza chiedere le offerte come input obbligatorio.

## Obiettivo

Recuperare autonomamente le offerte principali del fornitore e inserirle nello stile card HTML desktop/mobile del template, preferendo fonti Papernest.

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

4. Se non riesci a recuperare tutti i dettagli, usa comunque la card HTML del template con testi prudenti per i campi non verificati e segnala il limite in chat dopo la generazione.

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

Se non sei sicuro dello slug, cerca sul sito Papernest o nelle pagine già note prima di procedere.

## Contenuto Card

Ogni offerta deve avere una card desktop e una mobile:
- `class="desktop-card"` per desktop
- `class="mobile-card"` per mobile

Ogni card offerta deve includere:
- URL pagina offerta o pagina fornitore Papernest
- logo fornitore da `references/loghi_fornitori_wordpress.md` o `references/provider-assets.md`
- rating e numero voti se disponibili; se il numero voti non è affidabile, non inventarlo
- nome fornitore
- nome offerta
- prezzo materia prima luce e/o gas
- CCV mensile e annuale
- descrizione breve: prezzo fisso/indicizzato, uso domestico, durata o condizione principale
- stima mensile su 2.700 kWh/anno, se calcolabile
- 2-3 punti sintetici nella box interna
- CTA principale

Per fornitori non partner:
- CTA: `Scopri di più`
- link verso pagina offerta Papernest, pagina fornitore Papernest o fonte affidabile pertinente.

Per Iren, Magis, Engie e Illumia:
- aggiungi badge `Partner Papernest`
- CTA: `02 94 75 68 03`
- link: `tel:0294756803`

Non usare `<ppn-deals-list>` e `<ppn-deal>` per nuove pagine recensioni, salvo richiesta esplicita.

Campi visivi:
- logo fornitore da `references/loghi_fornitori_wordpress.md`
- bordo viola `#5A51FF`
- CTA teal `#00c5af`
- nota finale della stima: consumi usati, cosa include e cosa resta escluso dal costo finale.

Se prezzo o gas non sono verificabili, usa un testo descrittivo non assertivo invece di inventare:
- `Prezzo: consulta la scheda offerta`
- `Gas: verifica disponibilità`
- `CCV: verifica nella scheda offerta`
- `Stima mensile non calcolata per dati insufficienti`

## Testo Introduttivo Offerte

Nel body non nominare Papernest come processo di lavoro. Evita formule come:

```text
Dalle pagine Papernest consultate per questa generazione emergono...
```

Preferisci frasi naturali per l'utente:

```text
Dal catalogo offerte di [Fornitore] emergono...
Tra le offerte disponibili di [Fornitore] ci sono...
Per [Fornitore], le soluzioni principali includono...
```

Papernest resta fonte e destinazione dei link, ma non va citato nel body come se stessi descrivendo la generazione della pagina.

## Numero Offerte

- Target: 2-3 offerte principali.
- Se Papernest mostra una sola offerta, usa una sola card e adatta il testo introduttivo.
- Non creare card duplicate solo per raggiungere un numero.

## QA Offerte

- Non inventare prezzi.
- Non usare offerte scadute se la pagina indica data o validita' superata.
- Se usi il sito ufficiale come fonte, annotalo in `reports/source-log.md`.
- Se non trovi nessuna offerta affidabile, mantieni l'H2 finale con testo informativo e una card/link verso la pagina fornitore Papernest, segnalando il limite in `reports/input-validation.md`.
