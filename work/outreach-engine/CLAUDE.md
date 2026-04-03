# CLAUDE.md — outreach-engine

Graph-based lead qualification for outreach. Builds a knowledge graph topic → publisher → journalist from the Italian DB.

## Status

Partially scaffolded. Working parts:
- `scripts/build_topic_graph.py` — builds `data/topic_graph.json` from Italian journalists CSV
- `outreach_roadmap_generator.py` — generates project roadmap Excel (openpyxl)
- `outreach_roadmap_2026-03-30.xlsx` — generated roadmap

Scaffolded parts (empty): `data/decision_trees/`, `data/message_templates/`, `references/`

## Knowledge graph

`data/topic_graph.json` (415 KB, 17K lines):
- 279 journalists, 94 publishers, 31 topics
- **Nodes**: topic, publisher, lead (journalist)
- **Relationships**: `covers_topic` (lead→topic), `works_at` (lead→publisher), `published_at` (publisher→topic), `correlated` (topic↔topic co-occurrence)

**Source input**: `work/outreach-publishers/input/DB Journalists - IT General DB.csv`

## Scope

This project does NOT generate articles. Scope: article/report exists → routing to the right journalists → personalized message. Article generation is in `work/off-page/`.
