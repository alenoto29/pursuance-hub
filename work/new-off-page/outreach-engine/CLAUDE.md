# CLAUDE.md — outreach-engine

Graph-based lead qualification per outreach. Costruisce knowledge graph topic → publisher → giornalista dal DB italiano.

## Stato

Parzialmente scaffolded. Parti funzionanti:
- `scripts/build_topic_graph.py` — costruisce `data/topic_graph.json` da CSV giornalisti IT
- `outreach_roadmap_generator.py` — genera Excel roadmap progetto (openpyxl)
- `outreach_roadmap_2026-03-30.xlsx` — roadmap generata

Parti scaffoldate (vuote): `data/decision_trees/`, `data/message_templates/`, `references/`

## Knowledge graph

`data/topic_graph.json` (415 KB, 17K righe):
- 279 giornalisti, 94 publisher, 31 topic
- **Nodi**: topic, publisher, lead (giornalista)
- **Relazioni**: `covers_topic` (lead→topic), `works_at` (lead→publisher), `published_at` (publisher→topic), `correlated` (topic↔topic co-occorrenza)

**Input sorgente**: `work/outreach-publishers/input/DB Journalists - IT General DB.csv`

## Scope

Questo progetto NON genera articoli. Scope: articolo/report esiste → routing verso giornalisti giusti → messaggio personalizzato. La generazione articoli è in `work/off-page/`.
