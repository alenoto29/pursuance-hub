# fix-revamp-acq

Progetto operativo per correggere pagine Papernest fornitori energia dopo audit/page-checker, lavorando direttamente sui file HTML locali.

## Struttura

```
work/seo/fix-revamp-acq/
  <fornitore>/
    <pagina>/
      intro.html
      testo.html
    serp_audit_*
  skills/
    fix-revamp-page-updater/
      SKILL.md
```

Nota: alcuni path possono avere spazi anomali, per esempio `edison/ bolletta/`. Quotare sempre i path nei comandi.

## Skill obbligatoria

Per ogni richiesta di aggiornamento contenuti HTML in questo progetto usare:

`work/seo/fix-revamp-acq/skills/fix-revamp-page-updater/SKILL.md`

Trigger tipici:
- "stesse indicazioni"
- "cambia solo queste cose"
- "modifica i problemi del page checker"
- "aggiorna la pagina del fornitore"
- richiesta con lista di finding Critico/Medio/Basso

## Regole di modifica

- Toccare solo i file e i finding esplicitamente richiesti.
- Cambiare solo informazioni: prezzi, date, costi, tempistiche, target cliente, wording fattuale, anchor testuali se richieste.
- Non modificare struttura, componenti, classi, ID, inline style, shortcode, CTA, script o layout.
- Non sistemare problemi non richiesti, anche se evidenti.
- Non creare report nuovi durante la fase di fix, salvo richiesta esplicita.
- Se un dato è instabile, verificarlo su fonte primaria prima di aggiornare:
  - sito ufficiale del fornitore;
  - ARERA/MIMIT per regole, tutele, fasce, tempistiche normative;
  - documenti/PDF ufficiali se la pagina cita condizioni economiche.
- Per prezzi/offerte inserire o mantenere, quando possibile, data di validità o data controllo accanto al dato.

## Workflow consigliato

1. Individua file coinvolti con `rg --files`.
2. Leggi solo le sezioni interessate con `rg -n` e `sed -n`.
3. Verifica i dati su fonte ufficiale quando necessario.
4. Applica patch minima con `apply_patch`.
5. Verifica:
   - vecchi valori rimossi con `rg`;
   - HTML parsabile con BeautifulSoup;
   - `git status --short` limitato ai path toccati.
6. Risposta finale in italiano:
   - elenco file modificati;
   - cosa è stato cambiato per file;
   - verifiche eseguite;
   - eventuali dati non verificabili o lasciati invariati.

## Comandi utili

```bash
rg --files work/seo/fix-revamp-acq/<fornitore>
rg -n "pattern|vecchio valore|heading" "work/seo/fix-revamp-acq/<fornitore>/<pagina>"
python3 - <<'PY'
from bs4 import BeautifulSoup
from pathlib import Path
for p in Path("work/seo/fix-revamp-acq").glob("**/*.html"):
    BeautifulSoup(p.read_text(), "html.parser")
print("HTML parse OK")
PY
```

