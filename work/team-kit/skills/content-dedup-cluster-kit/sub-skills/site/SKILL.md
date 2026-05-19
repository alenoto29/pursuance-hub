---
name: content-dedup-site
description: "Sub-skill fallback di content-dedup-cluster-kit per cartelle generiche fuori dai path canonici (articoli off-page, export sito, schede non ancora coperte, work generico). Usa solo lexicon-common e openers-common senza delta. Esegue dedup + italian-proofreader + LanguageTool + page-checker text-only + lexicon-suggester."
---

# Sub-skill: Site (fallback generico)

Fallback universale quando il path non matcha xy né pvo. Coverage tipica: articoli off-page (`work/off-page/`), export sito statico, schede offerta non ancora promosse, cartelle scratch.

## Intent

Garantire copertura su contenuti fuori dai 2 cluster specializzati senza richiedere override CLI manuale. Lexicon comune basta perché su questi contenuti non c'è un template lessicale dedicato.

## Gotchas

1. **Niente delta lessicale**: solo `references/lexicon-common.md` + `references/openers-common.md`. Su contenuti molto specializzati (es. whale outreach con Teresa Monaco) accettare che il lexicon-suggester possa flag meno cose. È un trade-off voluto.
2. **Filtra dir tecniche**: `.git`, `.tmp`, `__pycache__`, `node_modules`, `.venv`, `venv`, `skills`, `scripts`, `assets`, `references`, `reports`, `exports`. Lo script site lo fa già.
3. **Extensions di default**: `.html`, `.md`, `.rtf`. Aggiungere altre solo via `--extensions`.

## Runtime Rules

1. Caricare solo: `references/lexicon-common.md` + `references/openers-common.md`. Niente delta.
2. Filtrare dir tecniche di default (lista in `check_site_similarity.py`).
3. Misurare testo + H1-H3 + grassetti + anchor text.

## Test Prompt

```
Esegui sub-skill site: `python3 scripts/run_content_dedup_cluster.py --cluster site --root work/off-page`.
Attesa: scan HTML/MD/RTF, report cita solo lexicon-common.md.
```

## Output Contract

JSON: `pairs[]`, `violations[]`, `lexicon_suggestions[]` (solo common), `languagetool_findings[]`, `italian_proofreader`, `page_checker`.

## Vedi anche

- Script: `../../scripts/check_site_similarity.py`
- DB comune: `../../references/lexicon-common.md`, `../../references/openers-common.md`
