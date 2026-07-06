## Why

L'outreach di Papernest oggi è frammentato in engine scollegati: `outreach-planner` (pitch da DB noto, dashboard Fly.io), `journalist-finder`/PR (discovery topic-driven → CSV per-topic), e principi di outreach non scritti da nessuna parte. Non esiste un punto unico che spieghi *come* si fa outreach né un modo per arricchire automaticamente il DB dashboard dai topic già lavorati. Serve una suite coerente di 3 skill peer con output unificato, senza riscrivere ciò che già funziona.

## What Changes

- **Nuova skill 1 "outreach-hub"** (`work/seo/new-off-page/outreach-engine/skills/`): documenta principi e processo di outreach + engine di **daily-enrich** che ri-lancia la discovery sui topic già fatti e arricchisce il DB dashboard. Trigger frase: `espandi il database di PR` (solo manuale, niente cron).
- **journalist-finder (skill 3) — output esteso**: oltre alla CSV per-topic, i candidati confluiscono nel DB dashboard LIVE. **BREAKING** rispetto al contratto attuale (oggi scrive solo CSV, non legge/scrive il DB dashboard).
- **outreach-publishers backend — nuova logica di import**: endpoint/funzione di upsert con **dedup pre-insert** (match per email E nome+cognome contro i 2817 esistenti, skip se presente, idempotente) + colonne `auto_added` e `data_added` sulla tabella giornalisti.
- **outreach-publishers dashboard — nuovo tab** che lista i contatti auto-aggiunti con la sola `data_added` (niente stato outreach).
- **Routing**: le 3 skill registrate come peer in `personal/skills/ROUTING.md`; la skill 1 invoca 2 e 3 per riferimento (in-place, niente spostamento file → 18 test journalist-finder intatti).
- `outreach-planner` (skill 2) invariata nel comportamento: continua a pescare dal DB dashboard, che ora è single source of truth.

## Capabilities

### New Capabilities
- `outreach-hub`: skill che documenta principi/processo di outreach e orchestra l'enrich del DB dashboard dai topic già lavorati (trigger `espandi il database di PR`).
- `contact-db-enrichment`: contratto di upsert idempotente verso il DB dashboard (dedup pre-insert per email+nome, flag `auto_added`, `data_added`) condiviso da skill 1 e skill 3.
- `auto-added-contacts-view`: tab dashboard che espone i contatti auto-aggiunti con `data_added`.

### Modified Capabilities
<!-- Nessuna capability OpenSpec preesistente in openspec/specs/ copre journalist-finder/outreach-planner (sono skill markdown, non spec OpenSpec). Il cambio di contratto di journalist-finder è coperto da contact-db-enrichment sopra. -->

## Impact

- **Codice**: `work/seo/new-off-page/outreach-engine/skills/` (skill 1 nuova); `work/seo/new-off-page/outreach-publishers/backend/` (upsert + dedup + migrazione schema: colonne `auto_added`/`data_added`); `work/seo/new-off-page/outreach-publishers/dashboard/` (nuovo tab); `work/seo/new-off-page/OFFPAGE-SKILLS/PR/skills/journalist-finder/` (step extra: push a dashboard oltre CSV).
- **Dati / infra**: scritture dirette sul DB SQLite LIVE su Fly.io. Migrazione schema additiva (nuove colonne nullable). Dedup garantisce idempotenza.
- **Routing/docs**: `personal/skills/ROUTING.md` (3 voci), `CONTEXT.md` (già aggiornato), ADR `vault/decisions/2026-06-01_outreach-suite-unified-dashboard-db.md` (già scritto).
- **Test**: i 18 test di journalist-finder restano (skill in-place); nuovi test per dedup/idempotenza dell'upsert.
