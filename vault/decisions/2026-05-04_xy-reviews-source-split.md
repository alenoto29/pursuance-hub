# X-or-Y reviews source split: legacy JSON vs xlsx

**Data**: 2026-05-04
**Status**: accepted
**Contesto**: `work/x or Y/` skill `xy-review-carousel`

Pagine x-or-y consumano recensioni da due sorgenti diverse in funzione del Fornitore:

- **Enel, Iren, Plenitude** → `reviews.json` legacy (vecchio scraping curato)
- **Tutti gli altri Fornitori** → `fornitori_recensioni.xlsx` (output pipeline `recensioni-sentiment` Fase 2)

Fallback per altri Fornitori: se xlsx manca → legacy JSON.

## Perché

- `reviews.json` per Enel/Iren/Plenitude contiene recensioni manualmente curate, qualità alta, già linkate in pagine pubblicate → toccarle = regression risk SEO
- `fornitori_recensioni.xlsx` è gold standard pipeline nuova (33 nuove righe post-QA Fase 2 chiusa), formato omogeneo per nuovi fornitori
- Migrare Enel/Iren/Plenitude a xlsx richiederebbe re-curation manuale → ROI basso

## Conseguenze

- `xy-review-carousel` deve avere logica branch su nome Fornitore
- Carosello mostra solo YouTube/Reddit/Facebook/X — MAI Trustpilot (vedi feedback memory)
- Quando Enel/Iren/Plenitude saranno re-curated → ADR nuovo che superseda
