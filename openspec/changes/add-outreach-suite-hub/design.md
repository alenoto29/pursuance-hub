## Context

Outreach Papernest oggi: `outreach-planner` (dashboard Fly.io, SQLite, 2817 giornalisti noti, batch+pitch), `journalist-finder`/PR (discovery topic-driven → CSV per-topic, 18 test pass, pilot NUCLEARE done), e principi di outreach non documentati. La GitHub `papernest-seo-toolkit/PR` è "level 1"; il `journalist-finder` locale è già più maturo. Vincoli: niente API a pagamento (discovery via WebSearch/WebFetch nativi), Alessandro su piano Pro (attenzione a task pesanti), DB dashboard è LIVE in produzione. Decisioni di scope già prese in grilling (vedi ADR 2026-06-01).

## Goals / Non-Goals

**Goals:**
- 3 skill peer coerenti che coprono tutto l'outreach, registrate in `personal/skills/ROUTING.md`.
- Skill 1 `outreach-hub`: principi + daily-enrich (trigger frase `espandi il database di PR`).
- Output unificato: skill 1 e skill 3 confluiscono nel DB dashboard con upsert idempotente.
- Nuovo tab dashboard per contatti auto-aggiunti.
- Zero regressioni su journalist-finder (skill resta in-place, 18 test intatti).

**Non-Goals:**
- Riscrivere journalist-finder o outreach-planner.
- Spostare fisicamente le skill esistenti.
- Cron/schedulazione del daily-enrich (escluso: solo trigger frase manuale).
- Tracciare stato outreach o data di contatto nel nuovo tab (solo `data_added`).
- Modificare la skill Whale (fuori suite).

## Decisions

- **Write diretti sul DB dashboard LIVE con dedup pre-insert** (non staging). Razionale e alternative: vedi ADR `vault/decisions/2026-06-01_outreach-suite-unified-dashboard-db.md`.
- **Dedup per email E nome+cognome**, **skip** se match → idempotenza (no UPDATE, non tocca il curato a mano). Alternativa "insert sempre + pulizia periodica" scartata (prod sporco). Alternativa "UPDATE come /import/csv" scartata (sovrascrive lavoro manuale).
- **ZERO migrazione schema** (rivisto in task 1.1): il backend ha già `email UNIQUE`, `created_at` (= data aggiunta) ed `enrichment_source` (provenienza). Si marca `enrichment_source='journalist-finder'`; nessun ALTER TABLE su prod LIVE. Alternativa "colonne dedicate `auto_added`/`data_added`" scartata (ridondante con created_at, tocca schema prod).
- **Nuovo endpoint `POST /api/journalists/enrich`** (non riuso di `/import/csv`): isola l'auto-add (skip-if-exists + source) dal CSV import manuale (che fa UPDATE). Centralizza dedup+marcatura+audit in un punto testabile.
- **Skill 1 orchestra in-place via ROUTING.md**: invoca journalist-finder al suo path; nessun move file. Alternativa "consolidare tutto sotto outreach-engine/skills/" scartata (rompe path/test/tie dashboard).
- **CSV per-topic resta artefatto intermedio**: journalist-finder continua a scrivere la CSV locked (checkpoint), poi push al DB. Non si rompe il contratto colonne A–K.

## Risks / Trade-offs

- **Write su prod LIVE senza gate umano** → mitigazione: dedup pre-insert + idempotenza + flag `auto_added` (riga sbagliata filtrabile/eliminabile per provenienza) + QA gate già in journalist-finder ("MAI inventare email").
- **Match nome+cognome troppo aggressivo** (omonimi diversi skippati erroneamente) → mitigazione: match combinato email-OR-(nome+cognome); accettiamo recall leggermente più basso per evitare duplicati (coerente con "precision over recall" di journalist-finder).
- **Migrazione su DB Fly.io** → mitigazione: colonne nullable additive, deploy backend prima del primo enrich; rollback = drop colonne, nessuna perdita dati esistenti.
- **Carico discovery sul piano Pro** → mitigazione: daily-enrich solo manuale, l'utente controlla quando girarlo.

## Migration Plan

1. Migrazione schema additiva: `ALTER TABLE` per `auto_added` + `data_added` (nullable).
2. Deploy backend con endpoint/funzione upsert + dedup + test idempotenza.
3. Esteso journalist-finder: dopo write CSV, push candidati a upsert.
4. Skill 1 `outreach-hub` + voci ROUTING.md.
5. Nuovo tab dashboard (frontend).
6. Rollback: drop colonne nuove + revert deploy backend; CSV per-topic e 2817 contatti restano integri.

## Open Questions

- Schema esatto tabella giornalisti dashboard (nomi colonne email/nome) da verificare in `outreach-publishers/backend/` prima di implementare l'upsert.
- Formato `data_added` (ISO date vs datetime) — da allineare alle convenzioni esistenti del backend.
