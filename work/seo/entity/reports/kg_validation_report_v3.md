# KG Entity v3 — Validation Report

**Snapshot**: 2026-05-26
**Sample size**: 50 MENTION edges (seed=42)
**Reviewer**: Claude Opus 4.7 (automatic via evidence_text + alias check)

## Summary

- True positives: **48**/50
- False positives: **2**/50
- FP rate: **4.0%**
- Confidence default applied to all MENTION edges: **0.96**
- MENTION edges updated in `knowledge_graph_v3.json`: 3305

## False Positives Detail

### KG-0028 — `asm-energia`
- **Source**: <https://www.papernest.it/luce-gas/compara/eni-o-a2a/>
- **Evidence**: `uppo nato nel 2008 dalla fusione tra AEM Milano e ASM Brescia, partecipato dai Comuni di Milano e Bresc`
- **Reason**: FP: alias ASM matches ASM Brescia (historical AEM/ASM fusion), not ASM Energia supplier. ASM alias too short/generic.

### KG-0046 — `enel`
- **Source**: <https://www.papernest.it/luce-gas/compara/a2a-o-sorgenia/>
- **Evidence**: `nt-size: 15px; color: #1f2440; } .ppn-offer-note--enel { background: #f3f1ff; border-color: #dfd9ff; } .`
- **Reason**: FP: match on CSS class .ppn-offer-note--enel, not body text mention

## Findings & Recommendations

- **Alias overreach**: short generic aliases (es. `ASM` di 3 caratteri) generano FP cross-entity. Raccomandazione: rimuovere alias <=4 caratteri da `fornitori_aliases_overrides.yaml`, oppure aggiungere context window check (es. richiedere alfanumerici prima/dopo).
- **CSS class artifacts**: estrazione matcha nomi entity dentro classi CSS (`.ppn-offer-note--enel`). Raccomandazione: in `11b_kg_entity_v3.py` filtrare regioni `<style>` e attributi `class=` prima di text-match.

## Per-Entity Sample Distribution (top 10)

| Entity | Sampled | FP |
|---|---|---|
| `dual` | 8 | 0 |
| `mercato-libero` | 5 | 0 |
| `arera` | 4 | 0 |
| `prezzo-fisso` | 4 | 0 |
| `prezzo-variabile` | 3 | 0 |
| `psv` | 3 | 0 |
| `mercato-tutelato` | 3 | 0 |
| `enel` | 2 | 1 |
| `vivi-energia` | 2 | 0 |
| `domiciliazione` | 2 | 0 |

## Caveats

- Confidence applied uniformly. Future iteration: per-entity confidence (es. `arera`=0.99, `asm-energia`=0.6).
- Sample 50/3305 = 1.5% coverage. CI wide; rifare validation con sample 200+ post extraction fixes.
- Reviewer is LLM (Opus), not human. Bias possibile su borderline. Future: A/B vs human review subset.