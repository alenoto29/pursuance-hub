# Pulizia link 4xx — Guida per Claude

## Step 0 — Attiva Caveman (obbligatorio)

Prima di qualsiasi altra cosa: attiva Caveman per ridurre i token di output.

```
/caveman
```

---

## Cosa fa questo progetto

Trova link interni in 404/400 nei campi wyswyg, content, faq esportati da WP,
li sostituisce con il permalink corretto, produce:

- **log completo** (ogni sostituzione con score e strategia)
- **review CSV** (solo i match dubbi — l'unico da mostrare all'utente)
- **import CSV** per il plugin WP (ID, Wyswyg, Content, FAQ)

---

## Workflow

### 1. Input

L'utente porta **due file CSV** nella cartella `input/`:

| File | Colonne |
|------|---------|
| Export WP `export [data].csv` | ID · Permalink · wysiwyg-intro · Content · papernest-faq-answers |
| Screaming Frog `4xx [data].csv` | Address · Status Code |

### 2. Dry-run

```bash
py skills/fix-4xx-links/scripts/fix_4xx_links.py \
  --export "input/export [data].csv" \
  --broken "input/4xx [data].csv" \
  --output output/ \
  --overrides overrides.csv \
  --dry-run
```

Lo script stampa **solo i match che richiedono verifica** (score < soglia, parent_walk, non trovato).
I match certi (override, exact, sibling_slug >= 0.88, suffix_exact >= 0.84) non vengono stampati.

### 3. Verifica con l'utente

Leggi `output/output_fix_4xx_review.csv` e mostra all'utente **solo quelle righe**.
Non mostrare mai il log completo — contiene centinaia di righe auto-approvate.

Per ogni riga da verificare chiedi: "Questo match e' corretto o va corretto?"

Regole di verifica:
- **Fornitore non si cambia mai**: `enel != iren`, `eni != engie`
- Alias noti gia' gestiti: `eni` <-> `eni-plenitude`, `enel` <-> `enel-energia`, `a2a` <-> `a2a-energia`
- Match troppo generico (es. `/compara/` invece di `/compara/offerte-gas/prezzo-variabile/`) = sbagliato
- Mappature semantiche (es. `indicizzate` = `prezzo-variabile`) non derivabili: vanno in `overrides.csv`

### 4. Aggiorna overrides.csv

Per ogni match sbagliato o mappatura semantica:

```csv
URL_4xx,URL_corretta
https://www.papernest.it/luce-gas/compara/offerte-gas-indicizzate/,https://www.papernest.it/luce-gas/compara/offerte-gas/prezzo-variabile/
```

`overrides.csv` si accumula nel tempo — non cancellarlo.

### 5. Run definitivo

```bash
py skills/fix-4xx-links/scripts/fix_4xx_links.py \
  --export "input/export [data].csv" \
  --broken "input/4xx [data].csv" \
  --output output/ \
  --overrides overrides.csv
```

Output in `output/`:
- `output_fix_4xx_log.csv` — log completo (non mostrare all'utente)
- `output_fix_4xx_review.csv` — solo i match dubbi
- `output_fix_4xx_import.csv` — import plugin WP (ID, wysiwyg-intro, Content, papernest-faq-answers)

---

## Logica di matching

| Strategia | Auto-approvata? | Esempio |
|---|---|---|
| `override` | SI | mapping manuale |
| `exact` | SI | URL gia' corretta |
| `sibling_slug` >= 0.88 | SI | `offerta` -> `offerte` |
| `suffix_exact` >= 0.84 | SI | `/enel/contatti/numero-verde/` -> `/enel/numero-verde/` |
| tutto il resto | NO — va in review | `global_slug`, `parent_walk`, score basso |

**Alias provider**: `eni` <-> `eni-plenitude`, `enel` <-> `enel-energia`, `a2a` <-> `a2a-energia`

---

## Struttura cartelle

```
pulizia 4xx/
├── CLAUDE.md
├── overrides.csv           <- accumula nel tempo
├── input/
├── output/
└── skills/fix-4xx-links/
    ├── SKILL.md
    └── scripts/fix_4xx_links.py
```
