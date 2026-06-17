---
name: fix-4xx-links
description: Trova URL in 404/400 all'interno di wyswyg, content e faq esportati da WordPress e le rimpiazza con il permalink corretto. Usa matching multi-strategia (sibling_slug, suffix_exact, alias provider, parent_walk) + override manuali. Produce un log dettagliato e un file import CSV con colonne ID, Wyswyg, Content, FAQ.
---

# fix-4xx-links

## Quick start

```bash
py skills/fix-4xx-links/scripts/fix_4xx_links.py \
  --export "input/export [data] - Sheet1.csv" \
  --broken "input/4xx [data] - 1 - Internal - All.csv" \
  --output output/ \
  --overrides overrides.csv \
  --dry-run
```

Rimuovi `--dry-run` per produrre i file di output.

## Input attesi

**File export WordPress** — colonne (header case-insensitive):

| Colonna | Contenuto |
|---------|-----------|
| `ID` | Identificativo univoco pagina |
| `Permalink` | URL canonica della pagina |
| `wysiwyg-intro` | HTML dell'intro (blocco WYSIWYG) |
| `Content` | HTML del body article |
| `papernest-faq-answers` | HTML delle FAQ |

**File 4xx Screaming Frog** — colonne:

| Colonna | Contenuto |
|---------|-----------|
| `Address` | URL in 404 o 400 |
| `Status Code` | 404 o 400 |

## Output prodotto

**`output/output_fix_4xx_log.csv`** — log dettagliato, una riga per ogni occorrenza trovata:

| Colonna | Contenuto |
|---------|-----------|
| ID | ID pagina |
| Campo | `wysiwyg-intro` / `content` / `papernest-faq-answers` |
| URL in 4xx | URL rotta trovata |
| URL corretta | Permalink sostituto |
| Score | Confidenza 0-1 |
| Strategia | Come e' stato trovato il match |
| Anchor text | Testo del link originale |
| URL pagina | Permalink della pagina sorgente |
| Esito | `rimpiazzato` / `non trovato permalink` |

**`output/output_fix_4xx_import.csv`** — file import plugin WP, una riga per pagina modificata:

| ID | wysiwyg-intro | Content | papernest-faq-answers |
|----|---------------|---------|----------------------|
| 42 | HTML aggiornato | HTML aggiornato | HTML aggiornato |

## Logica di matching

Strategie in ordine di priorita':

| Strategia | Quando scatta | Esempio |
|---|---|---|
| `override` | URL in overrides.csv | mapping manuale |
| `exact` | Path identico | URL gia' corretta |
| `sibling_slug` | Stesso parent (con alias), SequenceMatcher slug >= 0.70 | `/acea/offerta` -> `/acea/offerte/` |
| `suffix_exact` | Slug finale identico, parent candidato e' sottosequenza del path sbagliato | `/enel/contatti/numero-verde/` -> `/enel/numero-verde/` |
| `global_slug` | SequenceMatcher full path >= 0.80 | path con segmento sbagliato |
| `global_tokens` | Token overlap full path >= 0.60 | path troncato |
| `parent_walk` | Candidato e' prefisso esatto dell'URL sbagliata | `/dolomiti-energia/offerte/` -> `/dolomiti-energia/` |

**Alias provider noti** (bidirezionali): `eni` <-> `eni-plenitude`, `enel` <-> `enel-energia`, `a2a` <-> `a2a-energia`

## Override manuali

Per mappature semantiche che l'algoritmo non puo' derivare, aggiungi una riga a `overrides.csv`:

```csv
URL_4xx,URL_corretta
https://www.papernest.it/luce-gas/compara/offerte-gas-indicizzate/,https://www.papernest.it/luce-gas/compara/offerte-gas/prezzo-variabile/
```

Il file `overrides.csv` si accumula nel tempo — non cancellarlo tra un run e l'altro.

## Opzioni

| Flag | Default | Descrizione |
|---|---|---|
| `--only-404` | off | Considera solo status 404, ignora 400 |
| `--dry-run` | off | Stampa match senza scrivere file |
| `--overrides` | — | Path al CSV override manuali |
