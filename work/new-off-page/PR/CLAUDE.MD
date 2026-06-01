# CLAUDE.md — PR (outreach engine topic-driven)

Engine standalone: dato il Topic di un report, scopre giornalisti IT in target, ne risolve
l'email a tier di confidence, popola la CSV locked del topic. Distinto da
`outreach-publishers` (dashboard, DB contatti noti) — qui si SCOPRONO giornalisti nuovi.

## Modello esecutivo (gratis, deterministico)

- **Opus** pianifica 1× per topic → `<TOPIC>/PLAN/<topic>_plan.json` (angle, topic_core,
  espansione, seed, pesi, thresholds, email hints). Tutto il giudizio editoriale sta qui.
- **Sonnet** esegue la discovery seguendo `skills/journalist-finder/SKILL.md` (rigida) +
  tool `WebSearch`/`WebFetch` nativi. Cheap. Produce SOLO `.tmp/candidates.json`.
- **Python** (tool deterministici): scoring, email pattern, write CSV, QA gate. No LLM.

## Pipeline

```
0  tools/00_build_dr_lookup.py                 # one-shot: data.json → data/dr_lookup.json
1  Opus → <TOPIC>/PLAN/<topic>_plan.json       # piano per-topic (angle, core, seed, pesi)
2  Sonnet (SKILL.md) → <TOPIC>/.tmp/candidates.json   # discovery + evidenze + email
3  python3 tools/01_scoring.py --topic-dir <TOPIC>     # → .tmp/scored.json
   + filtro manuale: target>=floor, 1/publisher, cap; aggiungi why_in_target (col J)
4  python3 tools/03_write_csv.py --topic-dir <TOPIC>   # scrive CSV locked (A–K + col R)
5  python3 tools/04_qa_gate.py  --topic-dir <TOPIC>    # exit 0 obbligatorio
6  python3 tools/05_push_dashboard.py --topic-dir <TOPIC> [--dry-run]  # push DB dashboard (dedup+skip)
```

**Output unificato (2026-06-01)**: dopo QA, `05_push_dashboard.py` fa confluire i contatti nel DB dashboard `outreach-publishers` via `POST /api/journalists/enrich` (`enrichment_source=journalist-finder`, dedup+skip idempotente). CSV per-topic = artefatto intermedio. Parte della suite outreach a 3 skill (ADR `vault/decisions/2026-06-01_outreach-suite-unified-dashboard-db.md`).

Test: `python3 skills/journalist-finder/tests/run_tests.py` (18 pass, deterministici)

## Struttura per topic

```
<TOPIC>/
  INPUT/   *.csv   # CSV locked (colonne A-K AppScript, col R aggiunta)
  PLAN/    *_plan.json
  .tmp/    candidates.json, scored.json   # checkpoint, non committato
```

## Regole ferree

- **Email tier A/B/C** + flag `confirmed` in colonna R. Tier A=scraped (`true`), B/C=`false`.
  MAI inventare. Dettaglio: `skills/journalist-finder/references/email_tiers.md`.
- **Colonne A–K immutabili** (AppScript: "DO NOT MOVE UP TO K"). Confidence solo in col R.
- **Target over DR**: ranking = target_score; DR da `dr_lookup.json` = solo tie-breaker.
- **1 riga per persona** (freelancer inclusi).
- **Sonnet produce solo candidates.json** — scoring/write/QA li lancia Opus/user dopo.

## Riferimenti

- ADR: `vault/decisions/2026-05-29_pr-outreach-engine-standalone-free.md`
- Glossario: `CONTEXT.md` → Outreach, PR, Giornalista in target, Author page, Email tier A/B/C
- OpenSpec: `openspec/changes/add-pr-outreach-engine/`

## Stato

Pilot NUCLEARE done (2026-05-29): 9 collega + 13 nuovi = 22 righe totali (2 tier A, 11 tier B).
QA PASS. CSV: `NUCLEARE/INPUT/DB Journalists - 🇮🇹 Nucleare.csv`.
