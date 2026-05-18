# Content Dedup Cluster Kit - 2026-05-18

## Sintesi
- `pvo` (pag-verticali-offerte): **FAIL**
  - `text`: 23 unità, 57 violazioni, max sim 0.499

## Regola editoriale comune
- Mantieni i primi 2-3 H2 solo quando servono davvero per search intent e UX.
- Ruota gli H2 successivi per ordine, taglio, esempi, casi d'uso e profondità.
- Differenzia soprattutto scrittura: frasi, lessico, ritmo, grassetti, link e anchor text.
- Non toccare prezzi, CTA, placeholder, dati ARERA, schema, fonti, recensioni o citazioni reali.
## Italian Proofreader QA
- Status: **PASS**
- Reference caricate: clusters.md, italian-proofreader.md, page-checker.md
- Check applicati: accenti, registro, testo visibile, nessuna modifica non-linguistica
- Nessun problema linguistico deterministico rilevato nell'output.
## Page Checker Gate
- Reference applicata: page-checker.md
- Pilastri: heading quality, fact-check risk, qualità italiano.
- Stato report: **PASS**
- Stato pagine live: **MANUAL_REQUIRED**
- Nessun URL passato a `--page-check-url`: prima di consegnare una pagina pubblicabile, eseguire page-checker sull'URL finale.
