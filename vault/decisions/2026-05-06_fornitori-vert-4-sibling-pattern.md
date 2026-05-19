# Fornitori-vert: pattern 4-sibling per Fornitore

**Data**: 2026-05-06
**Status**: accepted
**Contesto**: `work/pag-verticali-offerte/fornitori-vert/`

Ogni Fornitore in `fornitori-vert` ha esattamente 4 URL figli (sibling):
1. `/<fornitore>/luce/`
2. `/<fornitore>/gas/`
3. `/<fornitore>/luce-e-gas/`
4. `/<fornitore>/contatti/`

Skill `generate-supplier-page` (Phase A+B+C+D done) genera tutti e 4 con A2A 16/16 PASS come pilot, Eni next.

## Perché

- Copertura SERP: query come "<fornitore> luce", "<fornitore> gas", "<fornitore> dual fuel", "<fornitore> contatti" sono 4 intent distinti
- Pattern uniforme = template riusabile, scale-out a 50+ fornitori senza re-design
- Cluster topical autorevole per ciascun Fornitore (boost authority pagina madre)

## Alternative considerate

- 1 pagina unica per Fornitore con tab → rifiutato (cannibalizza SERP intent specifici)
- 2 sibling (luce + gas) → rifiutato (perde dual fuel + contatti, intent commerciali alti)
- 5+ sibling (es. assistenza, recensioni, faq) → rifiutato (rumore, intent già coperti da altre pagine canonical)

## Conseguenze

- Roll-out manuale fornitore-per-fornitore via skill (A2A pilot → Eni → ...)
- Spec + plan committati 2026-05-06 in `docs/superpowers/`
- Limit-guard Pro plan: avvisare prima di task multi-fornitore (Alessandro NON è su Max)
