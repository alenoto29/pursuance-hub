# Content Dedup Cluster Kit - 2026-05-21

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

#### ⚠️ Duplicati Granulari Rilevati (p, li)
Sono stati rilevati i seguenti testi identici all'interno dei tag `<p>` o `<li>` tra diverse pagine dello stesso cluster:
- **Tra `luce/codice_testo.html` e `prezzo-fisso/codice_testo.html`** (1 testi identici):
  - Bonus 12,00 € una tantum — Aderendo all'offerta [NOME] il cliente riceverà in regalo sulla sua fornitura di energia elettrica un bonus di 12,00 euro che sarà accreditato sulla bolletta del 12° mese di fornitura: 12,00 €
- **Tra `prezzo-fisso/codice_testo.html` e `prezzo-variabile/codice_testo.html`** (10 testi identici):
  - Agibilità o permesso di costruire
  - Carta d'identità e codice fiscale del nuovo intestatario
  - Documento d'identità e codice fiscale
  - Durata: 30-60 giorni · Costo: 350-700€ in base alla distanza dalla rete
  - Durata: 7-15 giorni lavorativi · Costo: ~32€ + diritti di segreteria
  - Lettura contatore alla data di passaggio
  - POD da bolletta precedente o da contatore se visibile
  - Potenza da installare: 3 kW per uso domestico standard
  - Tipo di contatore: monorario o biorario
  - Visura catastale aggiornata dell'immobile


## Lexicon Suggestions
- Nessun N-gram ripetuto sopra threshold (4-gram, 3+ cross-pagina).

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
