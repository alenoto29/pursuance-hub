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

**Input sorgente**: `work/seo/new-off-page/outreach-publishers/input/DB Journalists - 🇮🇹 General DB.csv`

## Scope

Questo progetto NON genera articoli. Scope: articolo/report esiste → routing verso giornalisti giusti → messaggio personalizzato. La generazione articoli è in `work/seo/off-page/`.

## Skill: outreach-hub (suite outreach, skill 1 di 3)

`skills/outreach-hub/SKILL.md` — hub dell'outreach off-page. Documenta i principi + orchestra il
**daily-enrich** del DB dashboard: ri-gira la discovery (`journalist-finder`) sui topic già lavorati
(`PR/<TOPIC>/`) e fa confluire i nuovi contatti nel DB `outreach-publishers` via
`POST /api/journalists/enrich` (dedup email O nome+cognome → skip, `enrichment_source=journalist-finder`).

- **Trigger**: `espandi il database di PR` (solo manuale, niente cron).
- **Suite (3 skill peer)**: 1 outreach-hub · 2 outreach-planner (`outreach-publishers/skills/`) · 3 journalist-finder (`PR/skills/`). Vedi `CONTEXT.md` → **Suite outreach** + ADR `vault/decisions/2026-06-01_outreach-suite-unified-dashboard-db.md`. Routing: ROUTING.md righe 13, 13a, 13b.
- **Output unificato**: DB dashboard LIVE = single source of truth; CSV per-topic = artefatto intermedio.
