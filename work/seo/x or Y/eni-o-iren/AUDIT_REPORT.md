# Audit Report — ENI-O-IREN_TESTO.html
**Date**: 2026-04-15
**Status**: READY
**Score**: 99/100

## Dimension Scores
| Dimension | Score | Max |
|-----------|-------|-----|
| Keyword | 19 | 20 |
| Content Quality | 25 | 25 |
| InfoGain | 25 | 25 |
| E-E-A-T | 15 | 15 |
| Human/UX | 15 | 15 |

## Score Notes

**Keyword (−1)**: Focus keyword "meglio eni o iren" in H2 ✓; non verbatim nei primi 100 parole del body (−1 pt). Density ~1.5% ✓, LSI terms: mercato libero, bolletta, kWh ✓.

## Issues Found

### CRITICAL
- None

### WARNING
- **W1 — Duplicate expert card**: Due blocchi `.review-card` expert card presenti (riga ~85 e riga ~197). La riga 197 è la posizione canonica post-carousel. La riga 85 è stata aggiunta dal fix C1 ma non è stato rimosso il blocco originale a riga 197. Non blocca READY ma è contenuto duplicato — ideale rimuovere quello a riga 85.
- **W2 — $IT_NRJ0_ placement (accepted)**: `$IT_NRJ0_MLluce_fullwidth_convenienti$` a riga 83 è fuori posizione canonica. ACCEPTED da Alessandro — non rimuovere.

## Structural Check
- `<div>`: 75 | `</div>`: 75 — bilanciati ✓
- H2: 2 ✓
- H3: 5 (3 sezione + 2 carousel) ✓
- Pros/cons: 12 bullet (3×2×2) ✓
- Deal cards luce: ✓ | Deal cards gas: ✓
- Offer notes luce: ✓ | Offer notes gas: ✓
- Review carousel: ✓ (5 Eni + 3 Iren, prima slide --active)
- Expert card Daniele Pjetri 4 box: ✓ (riga 197)
- ARERA footer disclaimer: ✓
- CTA finale open+closed: ✓
- Script setTimeout+try/catch: ✓

## Placeholder Check
| Placeholder | Count |
|---|---|
| $IT_NRJ0_MLluce_fullwidth_convenienti$ | 1 ✓ |
| $IT_today_date$ | 2 ✓ |
| $IT_NRJ_BOX_Orari_Apertura$ | 2 ✓ |
| $IT_CTA_Info_Hover_Text$ | 2 ✓ |
| $IT_CTA_Testo$ | 2 ✓ |
| **Totale** | **9** |

## Forbidden Content Check
- Ahrefs, ricerche/mese, AI Overview, People Also Ask: 0 ✓
- FAQ block: 0 ✓
- Score N/100 nel testo: 0 ✓
- Citazioni @handle in pros/cons: 0 ✓
- "tra i più", "uno dei", "praticamente imbattuto": 0 ✓

## Changes from Previous Audit (was NOT READY 78/100)
- **C1 (expert card missing)**: FIXED — expert card HTML Daniele Pjetri presente a riga 197 con 4 box (canone delta 105€, lock-in 2028, brand nazionale, polizze). Expert card extra anche a riga 85 (vedi W1).
- **C2 ($IT_ orphan)**: ACCEPTED da Alessandro, non blocca.

## Verdict
Pagina READY per la pubblicazione. Score 99/100, zero CRITICAL. Azione opzionale: rimuovere expert card duplicata a riga ~85.
