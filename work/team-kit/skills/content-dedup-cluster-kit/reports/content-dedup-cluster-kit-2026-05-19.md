# Content Dedup Cluster Kit - 2026-05-19

## Sintesi
- `pvo` (pag-verticali-offerte): **PASS**
  - `intro`: 0 unità, 0 violazioni, max sim 0.000
  - `text`: 0 unità, 0 violazioni, max sim 0.000
  - `page`: 0 unità, 0 violazioni, max sim 0.000

## Regola editoriale comune
- Mantieni i primi 2-3 H2 solo quando servono davvero per search intent e UX.
- Ruota gli H2 successivi per ordine, taglio, esempi, casi d'uso e profondità.
- Differenzia soprattutto scrittura: frasi, lessico, ritmo, grassetti, link e anchor text.
- Tutti i periodi devono avere senso sintattico, grammaticale e di analisi del periodo.
- Non toccare prezzi, CTA, placeholder, dati ARERA, schema, fonti, recensioni o citazioni reali.

### Cluster `pvo`

## Lexicon Suggestions
- Threshold: 4-gram, ≥3 occorrenze su ≥2 pagine distinte.
- N-gram problematici totali: **1364**
- Top 3 per occorrenze:
  - `pagina ufficiale su eniplenitude` (24× su 4 pagine: `builds/gas/codice_testo.html`×3, `builds/luce/codice_testo.html`×9, `builds/prezzo-fisso/codice_testo.html`×6, `builds/prezzo-variabile/codice_testo.html`×6)
    - Alternative: *nessuna alternativa in DB (aggiungi a lexicon)*
  - `ufficiale su eniplenitude com` (24× su 4 pagine: `builds/gas/codice_testo.html`×3, `builds/luce/codice_testo.html`×9, `builds/prezzo-fisso/codice_testo.html`×6, `builds/prezzo-variabile/codice_testo.html`×6)
    - Alternative: *nessuna alternativa in DB (aggiungi a lexicon)*
  - `su eniplenitude com scopri` (24× su 4 pagine: `builds/gas/codice_testo.html`×3, `builds/luce/codice_testo.html`×9, `builds/prezzo-fisso/codice_testo.html`×6, `builds/prezzo-variabile/codice_testo.html`×6)
    - Alternative: *nessuna alternativa in DB (aggiungi a lexicon)*
  - ... altri 1361 N-gram nel JSON completo

## LanguageTool Findings
- Status: **UNAVAILABLE**
- Skip motivo: `language_tool_python` non installato o Java mancante.
- Install: `pip install language-tool-python` (richiede JRE).
## Italian Proofreader QA
- Status: **PASS**
- Reference caricate: clusters.md, italian-proofreader.md, lexicon-common.md, openers-common.md, page-checker.md
- Check applicati: accenti, registro, testo visibile, nessuna modifica non-linguistica
- Nessun problema linguistico deterministico rilevato nell'output.
## Page Checker Gate
- Reference applicata: page-checker.md
- Pilastri: heading quality, fact-check risk, qualità italiano.
- Stato report: **PASS**
- Stato pagine live: **MANUAL_REQUIRED**
- Nessun URL passato a `--page-check-url`: prima di consegnare una pagina pubblicabile, eseguire page-checker sull'URL finale.
