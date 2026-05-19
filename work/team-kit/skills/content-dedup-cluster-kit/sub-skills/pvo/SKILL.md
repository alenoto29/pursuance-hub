---
name: content-dedup-pvo
description: "Sub-skill di content-dedup-cluster-kit specializzata per Pagine verticali offerte e fornitori (`pag-verticali-offerte/offerte-vert`, `fornitori-vert`). Esegue dedup + italian-proofreader + LanguageTool + page-checker text-only + lexicon-suggester con delta lessicale verticali. Non invocare direttamente: passa dal router macro."
---

# Sub-skill: Pagine verticali (offerte / fornitori)

Specializzata per cartelle in `work/pag-verticali-offerte/` (`offerte-vert/` e `fornitori-vert/`). Pattern file storico: `codice_intro.html` + `codice_testo.html`.

## Intent

Pagine verticali aggregano N Fornitori in template a 10 blocchi (podio, accordion, tabella, cluster card, ...). Su `fornitori-vert/` ogni Fornitore ha 4 sibling (`/luce/`, `/gas/`, `/luce-e-gas/`, `/contatti/`): rischio cannibalizzazione cross-sibling alto. Lexicon delta `lexicon-pvo.md` copre termini ricorrenti del template (podio, cluster, fornitori, verticale).

## Gotchas

1. **Blocco 5 (fisso/variabile) preservato as-is**: formula pricing `F1 + PUN + CCV` non va diversificata. Lo script skippa N-grammi che contengono `PUN`, `CCV`, `F1`, `PSV`.
2. **Sibling cross-fornitore sono diversi**: enel/luce vs a2a/luce DEVE essere diverso. Sibling stesso fornitore (a2a/luce vs a2a/gas) DEVE avere lessico di Block 05 differenziato sì, ma podio/struttura simili.
3. **Podio ha logo+nome+prezzo fissi**: non confondere ripetizioni di nome fornitore in podio come duplicati. Lexicon-suggester skippa nomi propri energetici (Enel, Eni, Iren, ...).

## Runtime Rules

1. Caricare lexicon: `references/lexicon-common.md` + `sub-skills/pvo/lexicon-pvo.md`.
2. Caricare opener: `references/openers-common.md` + `sub-skills/pvo/openers-pvo.md`.
3. Pattern file: `codice_intro.html`/`codice_testo.html` o `01_intro.html`/`*_testo.html` (fallback).
4. Skippare N-grammi con formule pricing (`F1`, `PUN`, `CCV`, `PSV`, `€/kWh`, `€/Smc`).
5. Skippare nomi Fornitore (whitelist da `CONTEXT.md`: Enel, Eni, Iren, Edison, A2A, Sorgenia, Octopus, Plenitude, ...).

## Test Prompt

```
Esegui sub-skill pvo: `python3 scripts/run_content_dedup_cluster.py --cluster pvo`.
Attesa: scan `offerte-vert/` + `fornitori-vert/`, report cita lexicon-pvo.md per termini ricorrenti template.
```

## Output Contract

JSON sub-skill: `pairs[]`, `violations[]`, `lexicon_suggestions[]` (filtered con whitelist Fornitori + formule), `languagetool_findings[]`, `italian_proofreader`, `page_checker`.

## Vedi anche

- Lexicon delta: `lexicon-pvo.md`
- Opener delta: `openers-pvo.md`
- Script: `../../scripts/check_pvo_similarity.py`
- Project memory: `project_pag_verticali_offerte`, `project_fornitori_vert_skill`, `project_generate_vertical_page`
