---
name: outreach-hub
description: "Hub dell'outreach off-page Papernest. Documenta principi e processo (come scegliere giornalisti, target over DR, email tier A/B/C, mai inventare email, pitch 2-step) e orchestra il daily-enrich del DB dashboard: ri-lancia la discovery sui topic gia lavorati e fa confluire i nuovi contatti nel DB outreach-publishers (dedup+skip). Trigger frase: 'espandi il database di PR'. Rinvia alle due skill peer per i task specifici."
model_tier: opus
model_rationale: "Hub di orchestrazione + giudizio editoriale (quali topic ri-girare, quando fermarsi). L'esecuzione discovery e delegata a journalist-finder (Sonnet). Qui resta il coordinamento e i principi."
---

# outreach-hub

Punto unico dell'outreach off-page Papernest. Due ruoli: (1) **documenta** principi e processo;
(2) **orchestra** il daily-enrich del DB dashboard. NON duplica la logica delle skill peer.

## Suite (3 skill peer) — vedi `CONTEXT.md` → Suite outreach

| # | Skill | Cosa fa | Trigger |
|---|---|---|---|
| 1 | **outreach-hub** (questa) | principi + daily-enrich DB | `espandi il database di PR` |
| 2 | **outreach-planner** (`work/seo/new-off-page/outreach-publishers/skills/`) | batch + pitch da DB noto | "giornalisti / planner" |
| 3 | **journalist-finder** (`work/seo/new-off-page/OFFPAGE-SKILLS/PR/skills/`) | discovery topic-driven, nuovi giornalisti | `espandi il database con giornalisti che parlano di <topic>` |

Output unificato: skill 1 e 3 confluiscono nel **DB dashboard LIVE** (`outreach-publishers`,
SQLite Fly.io) via `POST /api/journalists/enrich` (dedup email O nome+cognome → skip,
`enrichment_source=journalist-finder`). CSV per-topic = artefatto intermedio. ADR `vault/decisions/2026-06-01_outreach-suite-unified-dashboard-db.md`.

## Intent
- Obiettivo: lanciato `espandi il database di PR`, il DB dashboard si arricchisce di giornalisti
  nuovi-in-target scoperti ri-girando la discovery sui topic gia lavorati (`PR/<TOPIC>/`).
- Ottimizza per: precision + idempotenza. Meglio 0 nuovi che 1 duplicato/garbage in prod.
- Sacrifica: nulla di automatico in background (no cron). Parte solo a comando.
- Successo: i nuovi contatti compaiono nel tab "Auto-aggiunti" della dashboard, dedupati.
- Fallimento: email inventate, duplicati in prod, UPDATE di righe curate a mano.

## Gotchas
- **Trigger ≠ cron**: `espandi il database di PR` e SOLO manuale. Nessuna schedulazione (deciso 2026-06-01).
- **MAI inventare email**: vale l'intera disciplina di journalist-finder (tier A/B/C). Senza email → escluso.
- **Skip, mai UPDATE**: l'endpoint enrich salta i contatti gia presenti (email O nome+cognome).
  NON tocca il lavoro manuale del team. La marcatura provenienza e `enrichment_source=journalist-finder`.
- **Topic gia fatti = sottocartelle `PR/<TOPIC>/`** con `PLAN/` + `INPUT/*.csv` (oggi: NUCLEARE, CHAMPIONS).
  NON sono i topic del topic_graph.json (quello e analitico, non operativo).
- **Pesante**: ogni topic ri-girato lancia discovery web (Sonnet) → costo token. Alessandro su Pro:
  avvisare e confermare il numero di topic prima di partire.
- **Deploy richiesto**: l'endpoint `/api/journalists/enrich` deve essere deployato in prod perche il
  push funzioni contro LIVE. Per test → `--dry-run` o `--api-base http://localhost:8080`.

## Runtime Rules
1. NON fare discovery qui a mano: delega a `journalist-finder` (skill 3) per ogni topic.
2. Enumerare i topic gia lavorati = sottocartelle `PR/<TOPIC>/` con `PLAN/*_plan.json` + `INPUT/*.csv`.
3. Avvisare Alessandro del numero di topic da ri-girare e del costo, attendere conferma (gate Pro-plan).
4. Per ogni topic: eseguire la pipeline journalist-finder (FASE 2→6), che include il push al dashboard.
5. Il push usa `05_push_dashboard.py` (dedup+skip lato endpoint). Idempotente: re-run non duplica.
6. Per discovery di un topic NUOVO (non gia in `PR/`), instradare a journalist-finder con un plan nuovo,
   non gestirlo qui.
7. Riportare a fine run il totale `created`/`skipped` aggregato per topic.

## Test Prompt
1. "espandi il database di PR" → enumera NUCLEARE+CHAMPIONS, chiede conferma, ri-gira discovery, push, report created/skipped.
2. "espandi il database di PR" lanciato due volte → seconda run created=0 (tutto skip, idempotente).
3. "come si fa outreach?" → la skill spiega i principi (target over DR, tier email, pitch 2-step) senza eseguire nulla.
4. "espandi il database con giornalisti che parlano di cinema" → topic NUOVO → instrada a journalist-finder (skill 3), non gira qui.

## Input
- Sottocartelle topic `PR/<TOPIC>/` (PLAN + INPUT CSV) = topic gia lavorati.
- Skill peer: `journalist-finder/SKILL.md` (esecuzione discovery), `outreach-planner/SKILL.md` (pitch).
- Endpoint `POST /api/journalists/enrich` (backend outreach-publishers).

## Workflow
```
espandi il database di PR:
  1. topics = [d for d in PR/* if (d/PLAN/*_plan.json and d/INPUT/*.csv)]
  2. avvisa "ri-giro N topic (lista), costo ~stimato" → ATTENDI conferma
  3. per ogni topic:
       journalist-finder FASE 2→5 (discovery + scoring + CSV + QA)
       FASE 6: 05_push_dashboard.py --topic-dir <TOPIC>   (push dashboard, dedup+skip)
  4. aggrega e riporta created/skipped per topic
```
Per topic nuovo → vedi journalist-finder (skill 3). Per pitch su DB → vedi outreach-planner (skill 2).

## Output
- DB dashboard arricchito (nuovi contatti `enrichment_source=journalist-finder`, visibili nel tab "Auto-aggiunti").
- Report aggregato created/skipped per topic.
- Nessuna modifica a contatti pre-esistenti.

## QA Gates
- Ogni topic passa il `04_qa_gate.py` di journalist-finder (exit 0) prima del push.
- Push idempotente: una seconda run consecutiva riporta created=0.
- Nessun contatto inserito senza email (mai inventare).
