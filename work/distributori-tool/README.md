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

Generare il frammento self-contained:

```bash
python3 build_gutenberg.py
```

Il blocco generato usa l'URL pubblico del dataset compatto. Per rigenerarlo localmente:

```bash
python3 build_data.py --caps /path/to/gi_comuni_cap.csv \
  --compact --output data/distributors.compact.json
python3 build_gutenberg.py
```

Alternativa con hosting WordPress:

Il file consegnato è già configurato con il dataset pubblico ospitato su GitHub:

`https://cdn.jsdelivr.net/gh/alenoto29/SKILLS@9fdb2fb9f49cad9bf26a62d7c766f497fcceca8c/data/distributori-data.js`

In WordPress aggiungere un blocco **HTML personalizzato** e incollare l'intero
contenuto di `gutenberg-block.html`. Non servono upload o sostituzioni manuali.

Non usare i blocchi Codice, Paragrafo o HTML convertito. Per vedere il risultato usare
**Anteprima** o la pagina pubblicata: Gutenberg non esegue JavaScript nell'editor.

I dati restano fuori dalla pagina: `gutenberg-block.html` contiene solo markup, CSS e
logica, mentre il browser scarica `distributori-data.js` una volta dall'URL pubblico.
