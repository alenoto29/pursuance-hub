# Content Dedup Cluster Kit - Cluster Map

## pvo

Scope: `work/seo/pag-verticali-offerte`.

Usa il checker storico delle verticali offerte:
- intro: `codice_intro.html`, `01_intro.html`, `*_intro.html`
- text: `codice_testo.html`, `*_testo.html`
- page: coppia `intro+testo`

Misura testo visibile HTML con 4-gram Jaccard.

## xy

Scope: `work/seo/x or Y`.

Usa il checker X-or-Y:
- preferisce `FINAL_INTRO.html` e `FINAL_TESTO.html`
- fallback su `*_INTRO.html` e `*_TESTO.html`
- misura testo, H2/H3, grassetti e anchor text

## site

Scope: `work` o root custom.

Usa checker generico:
- HTML, Markdown, RTF
- filtra directory tecniche
- misura testo, H1-H3, grassetti e anchor text

## Editorial policy

Quando una coppia fallisce:
- non aggiungere testo generico solo per abbassare la similarity;
- cambia angolo editoriale e struttura delle sezioni;
- differenzia esempi, casi d'uso, tono e densità informativa;
- conserva dati sensibili e fonti reali.

## Final QA

Ogni output generato dal kit deve passare da `scripts/proofread_output.py`.

Il controllo finale:
- carica tutte le reference in questa cartella;
- controlla accenti e registro sull'output finale;
- non modifica i file analizzati;
- non interrompe il JSON perché i messaggi console vengono inviati su `stderr` o inclusi nel payload.

## Page Checker ultimo step

Dopo il QA italiano, il macro runner deve appendere `Page Checker Gate` come ultimo blocco.

Regole:
- se l'utente passa `--page-check-url`, il gate fetch-a gli URL e controlla heading, possibili filler AI, claim prezzo/telefono e qualità italiano;
- se non ci sono URL live, il gate non inventa controlli: scrive `MANUAL_REQUIRED`;
- il report finale va consegnato solo dopo questo blocco.
