---
name: fix-revamp-page-updater
description: "Aggiornare chirurgicamente pagine HTML Papernest in work/seo/fix-revamp-acq dopo page-checker/audit: corregge solo i finding richiesti su prezzi, costi, tempistiche, claim, target cliente, naming e anchor testuali, preservando struttura, componenti, classi, ID, style, shortcode e CTA."
---

# Fix Revamp Page Updater

## Intent

Applicare fix informazionali a pagine Papernest fornitori energia dentro `work/seo/fix-revamp-acq`, partendo da una lista di finding del page-checker o da istruzioni puntuali dell'utente.

La skill vince quando il contenuto richiesto è aggiornato e verificato, senza alterare struttura HTML o componenti.

Prima di modificare, la skill deve orientarsi su un report di audit/page-checker del fornitore, come il report Edison già generato. Il report serve solo a capire il contesto e i possibili problemi; l'agente parte con le modifiche solo sui punti che Alessandro indica esplicitamente.

## Gotchas

- "Cambia solo queste cose" è vincolante: non correggere altro.
- I file possono essere `intro.html`, `testo.html` o varianti già presenti nella cartella pagina.
- I codici HTML da modificare stanno nella cartella del fornitore di riferimento, sotto `work/seo/fix-revamp-acq/<fornitore>/<pagina>/`.
- Alcuni path possono contenere spazi iniziali: quotare sempre.
- Prezzi energia, costi, rating, contatti e date sono instabili: verificare con fonte primaria.
- Page-checker può avere finding utili ma non sempre perfetti: se una fonte ufficiale contraddice il report, seguire la fonte e segnalarlo.
- Il report page-checker non è una lista automatica di cose da correggere: correggere solo i finding selezionati dall'utente.

## Runtime Rules

1. Leggi prima il `CLAUDE.md` del progetto.
2. Cerca e leggi il report page-checker/audit del fornitore, se presente.
3. Identifica nel report solo i finding che l'utente chiede di sistemare.
4. Identifica file e righe con `rg --files`, `rg -n`, `sed -n`; non aprire tutto se non serve.
5. Modifica solo i finding esplicitamente richiesti dall'utente.
6. Preserva identici: tag structure, classi, ID, attributi, inline style, shortcode, componenti `ppn-*`, CTA, script e ordine sezioni.
7. Cambia solo testo visibile, valori numerici, date, note informative e anchor text quando richiesto.
8. Usa fonti primarie per dati fattuali: sito fornitore, schede ufficiali/PDF, ARERA/MIMIT.
9. Usa `apply_patch` per edit manuali.
10. Dopo patch verifica vecchi valori, parsing HTML e status git.

## Input

Attesi uno o più elementi:

- fornitore e pagina, es. `edison/disdetta` o link a cartella locale;
- finding da correggere, es. `CriticoPrezzi non allineati`;
- eventuali valori nuovi forniti dall'utente;
- eventuale report page-checker HTML/MD.

Se manca il path locale, cercalo sempre sotto la cartella del fornitore di riferimento: `work/seo/fix-revamp-acq/<fornitore>/`. Le pagine da modificare vivono in sottocartelle della cartella fornitore, di solito `work/seo/fix-revamp-acq/<fornitore>/<pagina>/`.

Se manca il report page-checker, cercalo nei path più probabili:

- `page-checker/scratch/<fornitore>*/`
- `work/seo/fix-revamp-acq/<fornitore>/`
- file tipo `*-audit-*.html`, `*-pages-audit-*.html`, `serp_audit_report.md`

Se il report non esiste, puoi comunque procedere solo se l'utente fornisce finding chiari e path locali.

## Workflow

### 1. Scope

Prima leggi il report page-checker del fornitore per capire:

- quali pagine sono coinvolte;
- quali finding esistono;
- severità e testo esatto dei problemi;
- eventuali fonti già usate dal report.

Poi restringi lo scope ai soli finding nominati dall'utente. Non applicare altri fix presenti nel report.

Trova il codice HTML partendo dalla cartella del fornitore:

```bash
rg --files "work/seo/fix-revamp-acq/<fornitore>"
```

Poi entra nella sottocartella della pagina corrispondente al finding, ad esempio:

- `work/seo/fix-revamp-acq/edison/disdetta/`
- `work/seo/fix-revamp-acq/edison/area-clienti/`
- `work/seo/fix-revamp-acq/a2a/bolletta/`

Mappa ogni finding ai file coinvolti:

- contenuto sopra la pagina o nav iniziale: `intro.html`;
- corpo pagina, tabelle, FAQ, card, anchor editoriali: `testo.html`;
- file con nome diverso: ispeziona il folder e usa il file che contiene il testo.

Non toccare pagine non nominate.

### 2. Evidence

Per ogni finding fattuale:

- cerca il valore attuale nel file;
- verifica fonte ufficiale;
- annota mentalmente vecchio valore → nuovo valore;
- se il dato ufficiale non è chiaro, non inventare: formula in modo meno assoluto o chiedi conferma.

Fonti preferite:

- offerte/prezzi: pagina offerta ufficiale o PDF condizioni economiche del fornitore;
- bollette/fasce/frequenze/tutele: fornitore + ARERA;
- contatti/moduli/disdetta: pagina assistenza/modulistica ufficiale;
- recensioni/rating: fonte del rating con data controllo.

### 3. Patch

Applicare patch minima:

- sostituire valori e frasi nel punto esatto;
- mantenere lo stesso contenitore HTML;
- se una tabella è errata, cambiare solo testo celle/righe esistenti quando basta;
- aggiungere una breve nota solo se necessaria a rendere corretto il dato;
- non riordinare sezioni o ripulire formatting globale.

### 4. QA

Esegui almeno:

```bash
rg -n "vecchio valore|vecchio claim" "path/toccato"
python3 - <<'PY'
from bs4 import BeautifulSoup
from pathlib import Path
files = ["path1.html", "path2.html"]
for f in files:
    soup = BeautifulSoup(Path(f).read_text(), "html.parser")
    print(f, "tables=", len(soup.find_all("table")))
PY
git status --short -- <path>
```

Se `rg` dei vecchi valori ritorna exit code 1, va bene: significa nessun match.

## Output

Rispondi in italiano, breve e operativo:

```
Fatto. File modificati:
- [file] — cosa è cambiato.
- [file] — cosa è cambiato.

Verifiche:
- vecchi valori rimossi;
- HTML parsabile;
- nessuna modifica fuori scope.
```

Non includere lunghi estratti HTML nel finale salvo richiesta.
