# Graphify scope = backbone only (no full repo)

**Data**: 2026-04-13
**Status**: accepted
**Contesto**: knowledge graph / graphify-out

Il knowledge graph costruito da `graphify` ha scope backbone: solo skill, tool, CLAUDE.md, file di routing/spec. NON include output WP, snapshot ARERA, articoli off-page, scratch in `pursuance/`.

## Perché

Full-repo graph gonfia rumore (centinaia di output content/SEO che non sono codice navigabile), costa tempo di build, e degrada query semantica. Backbone è ciò che serve per navigazione architettura + dipendenze cross-skill.

## Conseguenze

- `graphify update .` rapido, AST-only per file in scope
- Query `graphify path` affidabili tra skill e progetti
- Output content/SEO (es. articoli whale, schede offerta) NON sono nodi → cercare con grep/find
- Decisione "non ri-discutere" — eventuale espansione richiede ADR nuovo che superseda questo
