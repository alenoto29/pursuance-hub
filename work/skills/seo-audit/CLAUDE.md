# CLAUDE.md — seo-audit

Skill orchestratore + 4 sub-skill per audit SEO completi di pagine landing. Pattern fan-out con merge.

## Entry point

`skills/seo-audit/SKILL.md` — orchestratore. Classifica input (Query/URL/CSV/Combo) e coordina le sub-skill.

## Data flow

```
Input (query/URL/CSV)
  ├─→ serp-analyzer    → .tmp/serp_profile.md
  ├─→ page-analyzer    → .tmp/page_profile_{label}.md  (chiamato N volte: propria + competitor)
  ├─→ data-analyzer    → .tmp/data_report.md
  └─→ [validation gate: tutti i .tmp/ esistono e non vuoti]
       └─→ gap-finder  → output/audit_YYYYMMDD_{slug}.md
```

## Sub-skill

| Skill | Input | Output | Cosa fa |
|---|---|---|---|
| `serp-analyzer` | Query | `.tmp/serp_profile.md` | Top 10 SERP, intent, SERP features, entity patterns |
| `page-analyzer` | URL | `.tmp/page_profile_{label}.md` | H-tag tree, word count, schema, CWV, meta tag |
| `data-analyzer` | CSV (GSC+Ahrefs) | `.tmp/data_report.md` | Quick wins, CTR anomalie, cannibalizzazione, content gap |
| `gap-finder` | Tutti i .tmp/ | `output/audit_YYYYMMDD_{slug}.md` | Cross-reference → gap, pattern vincenti, azioni P0/P1/P2 |

## Workflow (7 step)

1. Classifica input → 2. Mostra piano a utente (gate umano) → 3. Esegui sub-skill in parallelo dove possibile → 4. Validation gate (.tmp/ non vuoti) → 5. gap-finder → 6. Reflection gate → 7. Consegna

## Gotcha critici

- **Firecrawl lazy-loading**: può restituire HTML parziale → verificare word count
- **CWV API**: nessun risultato per pagine nuove → segnalare, non bloccare
- **SERP localizzata**: dichiarare sempre country/language
- **Cannibalizzazione**: molti falsi positivi → richiedere conferma URL canonica prima di flaggare
- **Sub-skill silent failure**: validare SEMPRE che .tmp/ non sia vuoto prima di procedere

## File di supporto

- `data/competitors.md` — URL competitor di default
- `data/output-schemas.md` — formato atteso per ogni file .tmp/
