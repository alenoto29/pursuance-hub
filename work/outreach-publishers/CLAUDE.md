# CLAUDE.md — outreach-publishers

Pipeline outreach per giornalisti energia: entity DB (838 giornalisti, 328 publisher, 3 mercati) → ranking → email personalizzate.

## Struttura

```
input/          → 3 CSV sorgente (IT/ES/FR journalist database)
entities/       → JSON per publisher (IT: 94, ES: 150, FR: 83)
tools/          → normalize_csv.py, scrape_entities.py
dashboard/      → index.html + data.js + planner_results.js + outreach_history.js
references/     → Brief.xlsx, workflow_library.xlsx
skills/         → outreach-planner (popolato), 5 scaffolded
```

## Skill attiva: outreach-planner

`skills/outreach-planner/SKILL.md` — unica skill operativa. Prende descrizione report → produce:
1. Lista ranked di giornalisti (30-100 score, 3 tier: high/medium/low)
2. Email personalizzata per ciascuno (max 150 parole, lingua del mercato)

**Input**: `dashboard/data.json` (database normalizzato)
**Output**: `dashboard/planner_results.js` (sovrascrive) + append a `outreach_history.js` (persistente)

## Tool Python

```bash
python3 tools/normalize_csv.py          # 3 CSV → data.js + data.json
python3 tools/scrape_entities.py        # enrichment entità da author pages
python3 tools/scrape_entities.py --market IT  # singolo mercato
python3 tools/scrape_entities.py --dry-run    # preview
```

## Regole chiave

- **REDAZIONE != giornalista**: email generiche → tono formale, nessun riferimento personale
- **DR=0 != DR basso**: dato mancante, non escludere automaticamente
- **Lingua email**: IT→italiano, ES→español, FR→français (sempre match mercato)
- **Report già inviati**: se giornalista ha già ricevuto report su stesso topic → referenziarlo nell'email
- **Precisione > recall**: 20 buoni contatti > 100 mediocri

## Dashboard

`dashboard/index.html` — single-page app vanilla JS, no backend. Carica 3 file JS (data, planner_results, history). Aprire direttamente nel browser.

## Skill scaffoldate (non ancora implementate)

orchestrator, scenario-router, lead-finder, lead-qualifier, dashboard-pusher
