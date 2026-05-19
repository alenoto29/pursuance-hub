---
name: content-dedup-xy
description: "Sub-skill di content-dedup-cluster-kit specializzata per Pagine x-or-y (confronto 1-vs-1 fornitori). Esegue dedup + italian-proofreader + LanguageTool + page-checker text-only + lexicon-suggester con delta lessicale comparativo. Non invocare direttamente: passa dal router macro."
---

# Sub-skill: Pagine x-or-y

Specializzata per cartelle in `work/x or Y/`. Pattern file: `FINAL_INTRO.html` + `FINAL_TESTO.html` per coppia. Fallback `*_INTRO.html` + `*_TESTO.html`.

## Intent

Pagine x-or-y confrontano 2 Fornitori (es. `enel-vs-iren-luce/`). Pattern editoriali fortemente comparativi: rischio alto di N-grammi ripetuti tra coppie diverse (es. "X conviene se cerchi prezzo bloccato, Y se cerchi flessibilità" usato 30 volte cross-pagine). Lexicon delta `lexicon-xy.md` fornisce alternative comparative concrete.

## Gotchas

1. **38 coppie x-or-y attive (2026-05)**: similarity check costoso. Usa `--top 30` per evitare report kilometrici.
2. **CTA + tabelle dati MAI da diversificare**: prezzo, telefono `tel:0282953724`, costante `$IT_NRJ_CTA_fullwidth_general_nrj0$` sono fissi. Lexicon-suggester skippa N-grammi che contengono pattern CTA.
3. **Reviews JSON differiscono per fornitore**: enel/iren/plenitude da `reviews.json` vecchio, altri da `fornitori_recensioni.xlsx`. Citazioni recensioni vanno preservate (vedi `feedback_xy_reviews_source`).

## Runtime Rules

1. Caricare in ordine: `references/lexicon-common.md` (base) + `sub-skills/xy/lexicon-xy.md` (delta).
2. Caricare opener: `references/openers-common.md` + `sub-skills/xy/openers-xy.md`.
3. Pattern file preferito `FINAL_INTRO.html` + `FINAL_TESTO.html`, fallback `*_INTRO.html` + `*_TESTO.html`.
4. Misurare testo + H2/H3 + grassetti + anchor text (lo script xy lo fa già).
5. Skippare N-grammi che contengono pattern CTA o costanti `$IT_NRJ_*$`.

## Test Prompt

```
Esegui sub-skill xy via macro runner: `python3 scripts/run_content_dedup_cluster.py --cluster xy`.
Attesa: 38 coppie analizzate, report cita lexicon-xy.md per N-grammi comparativi >3 occorrenze.
```

## Output Contract

JSON sub-skill ritorna verso router con campi: `pairs[]`, `violations[]`, `lexicon_suggestions[]` (filtered da lexicon-xy), `languagetool_findings[]`, `italian_proofreader`, `page_checker`.

## Vedi anche

- Lexicon delta: `lexicon-xy.md`
- Opener delta: `openers-xy.md`
- Script: `../../scripts/check_xy_similarity.py`
- Project memory: `project_xy_cta_refactor_may2026`, `feedback_xy_page_quality`
