# Outreach suite — output unificato nel DB dashboard LIVE

- **Data**: 2026-06-01
- **Tipo**: ADR (architettura cross-progetto)
- **Contesto**: new-off-page — riorganizzazione dell'outreach in 3 skill peer (hub principi+daily-enrich, outreach-planner, journalist-finder). Grilling pre-openspec.

## Decisione

Tutta l'enrichment di contatti (skill 1 daily-enrich su topic già fatti + skill 3 topic-discovery on-demand) **scrive direttamente nel DB dashboard LIVE** (`outreach-publishers`, SQLite su Fly.io, 2817 giornalisti). Non in uno staging separato.

Salvaguardie obbligatorie:
- **Dedup pre-insert**: prima di ogni INSERT, match per email O per nome+cognome contro le righe esistenti; se già presente → **skip** (mai UPDATE). Run **idempotente** (re-run non duplica).
- **Provenienza via colonne esistenti (ZERO migrazione)**: in implementazione (task 1.1) emerge che lo schema ha già `email UNIQUE`, `created_at` (= data aggiunta) ed `enrichment_source`. Si marca `enrichment_source='journalist-finder'` invece di aggiungere `auto-added`/`data_added`. Nessun `ALTER TABLE` su prod.
- **Endpoint dedicato `POST /api/journalists/enrich`** (non riuso di `/import/csv`, che fa UPDATE): isola l'auto-add skip-if-exists. Test `backend/tests/test_enrich.py` (6 pass).
- **Nuovo tab dashboard "Auto-aggiunti"** che lista i contatti con `enrichment_source='journalist-finder'` + `created_at` (niente stato outreach).
- La **CSV per-topic** di PR resta come artefatto intermedio (checkpoint discovery), non come store operativo parallelo. Push via `PR/skills/journalist-finder/tools/05_push_dashboard.py`.

Trigger della skill 1 = **frase manuale** `espandi il database di PR` (niente cron: "background giornaliero" scartato).

## Alternative considerate

- **Staging table + import manuale**: più sicuro, gate umano prima di toccare prod. Scartato: l'utente vuole arricchimento diretto, il gate rallenta troppo per uso quotidiano.
- **Insert sempre + pulizia duplicati periodica**: più semplice ma lascia prod sporco tra una pulizia e l'altra. Scartato a favore del dedup pre-insert.
- **Mantenere store separati** (PR scrive solo CSV, solo skill 1 tocca il dashboard): scartato — entrambi i trigger dicono "espandi il database", un solo store operativo evita drift.

## Perché funziona / rischi

Un solo store operativo (dashboard DB) = single source of truth per l'outreach; `outreach-planner` pesca da lì senza sync. Il dedup pre-insert + idempotenza contiene il rischio principale (sporcare prod / duplicati). Il flag `auto-added` mantiene reversibilità: un auto-add sbagliato è filtrabile/eliminabile per provenienza.

Rischio residuo: write diretti su prod LIVE senza gate umano → un bug nell'engine può inserire garbage in produzione. Mitigato da dedup + flag + dal fatto che la discovery (journalist-finder) ha già QA gate e regola "MAI inventare email".

## Riferimenti

- Glossario: `CONTEXT.md` → **Suite outreach (3 skill)**, **Outreach**
- ADR correlato: `vault/decisions/2026-05-29_pr-outreach-engine-standalone-free.md`
- Skill esistenti: `work/new-off-page/OFFPAGE-SKILLS/PR/skills/journalist-finder/`, `work/new-off-page/outreach-publishers/skills/outreach-planner/`
