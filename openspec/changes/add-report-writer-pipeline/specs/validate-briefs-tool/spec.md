# spec: validate_briefs.py (tool deterministico)

**Tipo**: Tool Python (no LLM)
**Path**: `work/seo/new-off-page/OFFPAGE-SKILLS/PR/report-writer/tools/validate_briefs.py`

## Responsabilità

Pre-flight obbligatorio prima del fan-out writer/grapher. Gate hard (exit 1 = STOP, mai warning).

```
python3 tools/validate_briefs.py \
  --briefs brief_write.md brief_graph.md brief_layout.md \
  --numbers <TOPIC>/numbers.json
```

## Checks

1. **Placeholder → numbers.json**: ogni `{chiave}` trovata nei brief deve avere corrispondente chiave in `numbers.json`. Chiave mancante = exit 1 + lista chiavi orfane.
2. **Scan euristico numeri letterali analitici**: cerca pattern `€`, `kWh`, `%`, `W ` in contesti non-placeholder → warning (non exit 1) con riga + suggerimento.
3. **Brief ben formati**: ogni file brief passato esiste e non è vuoto → exit 1 se mancante.

## Contratto

- Exit 0 = tutti i placeholder risolvono, zero chiavi orfane.
- Exit 1 = almeno una chiave orfana o brief mancante.
- Output: lista chiavi OK, lista chiavi orfane, lista avvisi euristici (su stderr).

## Dipendenze

- stdlib only (json, re, pathlib, sys). Zero deps esterne.
