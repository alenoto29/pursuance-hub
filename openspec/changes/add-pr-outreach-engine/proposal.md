# Add PR outreach engine (topic-driven journalist discovery)

## Why

Il progetto PR (`work/seo/new-off-page/OFFPAGE-SKILLS/PR/`) deve, dato il Topic di un report (es. Nucleare),
trovare giornalisti IT in target e popolare la CSV locked per topic. Oggi il lavoro è
manuale: la collega cerca a mano testate, autori, email (tentativo precedente nel toolkit
del collega = basico e non accurato). Esiste `outreach-publishers` ma opera su un DB di
contatti già noti — non scopre giornalisti nuovi per topic.

Vincoli forti (grilling 2026-05-29, vedi `vault/decisions/2026-05-29_pr-outreach-engine-standalone-free.md`):
- **Costo zero** — niente API a pagamento (Hunter/Lusha/RocketReach).
- **Email reale** — mai inventata; confidence esplicita.
- **Deterministico** — Opus pianifica una volta, Sonnet esegue una checklist rigida per
  risparmiare token; stesso topic → stesso ranking.

## What Changes

- **Nuovo engine standalone** in `work/seo/new-off-page/OFFPAGE-SKILLS/PR/` (NON tocca outreach-publishers
  né la dashboard, eccetto snapshot read-only `dr_lookup.json`).
- **Discovery agentica gratis**: `WebSearch`/`WebFetch` nativi Claude Code, dentro agent
  Sonnet guidato da SKILL.md rigida.
- **Email a 3 tier di confidence** (A=scraped reale / B=pattern / C=redazione) con flag
  `confirmed` in nuova colonna CSV R. Nessuna verifica SMTP/API a pagamento.
- **Scoring deterministico** `target_score` 0–100 (Python, pesi fissi). LLM = solo gate
  anti-falso-positivo + prosa "perché in target". Ranking "target over DR".
- **Discovery ibrida 2-fasi**: seed list testate IT fissa + discovery aperta (floor DR 50).
- **Output**: popola la CSV locked in `<TOPIC>/INPUT/` (colonne A–K immutate, R aggiunta).
  Primo target: `PR/NUCLEARE/INPUT/DB Journalists - 🇮🇹 Nucleare.csv`.
- **Modello esecutivo**: piano per-topic prodotto da Opus → eseguito da Sonnet → tool
  Python deterministici (scoring / email pattern / write CSV / QA gate).

## Impact

- Affected specs: `pr-outreach-engine` (nuova capability).
- Affected code: nuovo `work/seo/new-off-page/OFFPAGE-SKILLS/PR/` (skill `journalist-finder/` + `tools/` +
  `data/dr_lookup.json` + per-topic `<TOPIC>/`).
- NON affected: `work/seo/outreach-publishers/` (dashboard/backend LIVE), `work/seo/outreach-engine/`.
- Read-only dependency: `work/seo/new-off-page/outreach-publishers/dashboard/data.json` letto
  UNA volta per generare `dr_lookup.json` (domain→DR snapshot). Nessun accoppiamento runtime.
