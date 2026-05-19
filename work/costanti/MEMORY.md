# MEMORY — costanti-updater

Context cross-sessione curato. Post-run agent **propone** entry, Alessandro approva/rifiuta inline.

Scope: gotcha pending non ancora risolti in codice, pattern fornitori problematici ricorrenti (≥2 snapshot), soglie override decise, anomalie sistemiche.

NON: cronologia operativa (→ `RUNLOG.md`), regole stabili (→ `CLAUDE.md`), decisioni hard-to-reverse (→ `vault/decisions/`).

---

## Gotcha pending

<!-- gotcha emersi mid-run non ancora codificati in CLAUDE.md / lib/. Esempio:
- 2026-05-19: rebrand_map.yaml proposto ma non ancora committato (zero entry). Da popolare al primo rebrand reale rilevato.
-->

- 2026-05-19: `rebrand_map.yaml` non ancora creato. Sarà generato al primo trigger QA agent che rileva candidato rebrand.
- 2026-05-19: `config.yaml` aggiornamento pending → aggiungere `min_ccv_annuale: 10`, `min_fascia_price: 0.001`, `canary_suppliers: [Enel Energia, Eni Plenitude, A2A Energia, Iren Mercato, Edison Energia]`, `max_row_count_delta_pct: 30`.

## Pattern fornitori problematici

<!-- Fornitori che richiedono trattamento speciale o causano anomalie ricorrenti. Esempio:
- ENERGIA PULITA / ENERGIA VERDE ITALIA: simplified collide su "energia" (Gotcha #3). Sempre rigenerare via simplify_supplier(), mai usare inherited.
-->

<!-- vuoto al baseline 2026-05-19, popolato run-by-run -->

## Soglie override decise

<!-- Snapshot in cui Alessandro ha lanciato --force o cambiato config.yaml. Esempio:
- 2026-05-04: --force applicato (max_changed_pct=63%) per snapshot post-rebrand Eni Plenitude.
-->

<!-- vuoto al baseline -->

## Anomalie sistemiche

<!-- Pattern che si ripetono 2+ snapshot senza fix codice. Esempio:
- Acea fasce Vol_/Alpha_ (Gotcha #5): regex TITLE_RE non match. ~20 righe escluse ogni snapshot. Da decidere se updateare regex o ignorare permanente.
-->

- 2026-05-19: file `PO_Offerte_D_MLIBERO_*.xml` Dual ignorato di proposito (ADR `2026-05-19_costanti-flat-skip-dual-ignore.md`). Monitor volume se >5% catalog → re-aprire.
- 2026-05-19: Gotcha #5 (fasce gas `Vol_`/`Alpha_` escluse) pre-esistente. Non ancora risolto.
