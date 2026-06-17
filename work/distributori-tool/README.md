# Trova distributore

Widget statico per cercare il Distributore locale luce e gas tramite Comune o CAP.
Mostra i numeri di pronto intervento e il sito ufficiale presenti negli export ARERA.

## Anteprima locale

```bash
python3 -m http.server 8765
```

Aprire `http://localhost:8765`.

## Rigenerare i dati

Scaricare il CSV `gi_comuni_cap.csv` dal database indicato in `ATTRIBUTION.md`, poi:

```bash
python3 build_data.py --caps /path/to/gi_comuni_cap.csv
python3 test_data.py
```

Input attesi nella cartella:

- `distributori_energia.xlsx`
- `distributori_gas.xlsx`
- `export_general.xlsx` (conservato come anagrafica, non necessario al lookup)

Il frontend non effettua chiamate esterne: carica solo `data/distributors.json`.

## Gutenberg

Generare il frammento WordPress self-contained:

```bash
python3 build_gutenberg.py
```

Il file da consegnare/incollare e' `gutenberg-block.html`.
Contiene markup, CSS, JavaScript e dataset compatto inline: non richiede Apps Script,
upload manuali, CDN o chiamate esterne obbligatorie a runtime.

Se WordPress non esegue gli script nel campo in cui viene incollato il blocco
(sintomo: rotella che gira all'infinito e nessun suggerimento durante la ricerca),
usare `gutenberg-block-iframe.html`: contiene lo stesso widget isolato in un iframe
self-contained e lazy-loaded.

Se anche `gutenberg-block-iframe.html` non funziona, il campo WordPress sta filtrando
anche gli script dentro `srcdoc`. In quel caso usare `wordpress-iframe-embed.html`:
il widget vive in `hosted-widget.html` e WordPress riceve solo un iframe con `src`
pubblico, senza script inline.

Se non si vuole dipendere da hosting esterno, usare `wordpress-data-iframe-embed.html`:
contiene un iframe `data:` self-contained. E' l'ultima variante copy-paste possibile
prima di dover passare da shortcode/plugin o da un file statico caricato sul sito.

Per rigenerare prima il dataset compatto:

```bash
python3 build_data.py --caps /path/to/gi_comuni_cap.csv \
  --compact --output data/distributors.compact.json
python3 build_gutenberg.py
```

In WordPress aggiungere un blocco **HTML personalizzato** e incollare l'intero
contenuto di `gutenberg-block.html`. Nei campi che filtrano gli script inline,
incollare invece l'intero contenuto di `gutenberg-block-iframe.html`.
Nei campi piu' restrittivi incollare solo `wordpress-iframe-embed.html`.
Se l'hosting esterno non e' disponibile, incollare `wordpress-data-iframe-embed.html`.

Non usare i blocchi Codice, Paragrafo o HTML convertito. Per vedere il risultato usare
**Anteprima** o la pagina pubblicata: Gutenberg non esegue JavaScript nell'editor.

Per ridurre l'impatto sui Core Web Vitals, il dataset viene indicizzato solo quando
l'utente entra nel campo di ricerca o inizia a digitare.
