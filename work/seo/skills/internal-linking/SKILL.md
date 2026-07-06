---
name: internal-linking
description: Single API per scegliere link interni + anchor in contenuti generati papernest.it. Sostituisce parsing duplicato del .md da parte di ogni skill.
---

# Internal Linking API

## Intent
Single API per scegliere link interni + anchor in contenuti generati papernest.it. Sostituisce parsing duplicato del .md da parte di ogni skill.

## Gotchas
- File DB è auto-generato (ADR 2026-05-26). NON modificare a mano.
- Cache in-memory: loader carica una volta per processo. Refresh se DB cambia mid-sessione: `query.load(force=True)`.
- URL canonicalization OBBLIGATORIA prima di chiamare `get_anchors` / `url_exists`. Funzione `canonicalize` ESPORTATA.
- `suggest_links` torna max k, ma può tornare meno se topic non matcha. NESSUN fallback inventato (no hallucination).
- Directory ha hyphen (`internal-linking`) — import Python via path relativo, non package name.

## Runtime Rules (max 8)
1. SEMPRE `canonicalize(url)` prima di passare a `get_anchors`/`url_exists`.
2. Score `suggest_links` = `(keyword_match * 0.5) + (same_cluster * 0.3) + (anchor_bonus * 0.2)`.
3. Penalità self-link: score = 0 se target == source.
4. Anchor returned: max 6 per URL (mirror del DB).
5. Output stabile/deterministico: stesso input → stesso output (no random).
6. Nessuna chiamata di rete. Nessuna LLM. Tutto in-process.
7. Errore se DB file mancante: raise FileNotFoundError con path atteso.
8. Logging silenzioso. Solo errori in stderr.

## Test Prompt
- Input: `get_anchors("https://www.papernest.it/luce-gas/bolletta/")`
- Expected: lista non vuota.
- Input: `suggest_links("https://www.papernest.it/luce-gas/contatore/", ["bolletta", "lettura"], k=3)`
- Expected: list di tuple (url, anchor, score), k<=3, no self-link.

## Input
- URL stringhe (qualsiasi formato; canonicalizzate internamente)
- Keyword list (lowercase consigliato)

## Workflow (per skill che la consuma)
```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path("work/seo/skills/internal-linking")))
from query import get_anchors, suggest_links, canonicalize
```
Mai parsare il .md direttamente.

## Output
- `get_anchors`: `list[str]` (max 6) o `None` se URL non in DB
- `suggest_links`: `list[tuple[str, str, float]]` ordinato per score desc — (url, anchor, score)
- `url_exists`: `bool`

## QA Gates
- `cd work/seo/skills/internal-linking && python3 -m pytest tests/ -v` → 6 test pass
