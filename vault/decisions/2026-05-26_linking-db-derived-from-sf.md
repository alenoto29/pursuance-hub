# Internal linking database = derivato da SF crawl

**Data**: 2026-05-26
**Status**: accepted (supersedes 2026-04-17)
**Contesto**: drift manuale + ground truth crawl

`work/internal-linking-database.md` ora è OUTPUT auto-generato da `entity/scripts/08_regen_linking_db.py`. Sorgente:
1. SF crawl (URL indexable + anchor reali aggregati)
2. Override editoriali in `work/entity/data/sf/<date>/linking_db_overrides.yaml`

ADR 2026-04-17 (`internal-linking-database-single-source`) RIMANE valido sul concetto "single source of truth" — cambia solo COME si produce il file. Resta autoritativo per skill downstream.

## Perché supersedes

- File manuale ha drift visibile (5+ settimane dopo update). 12 URL rimossi/redirect emersi in audit G4.
- SF crawl = ground truth Googlebot. Manual hand-curated anchor list ≠ realtà.
- Manuale non scala: 664 → N pagine in futuro.

## Cosa cambia per chi consuma

- File `.md` resta path/format identici. Skill che parsano `**URL:** \`...\`` + `**Anchor text consigliati:**` continuano a funzionare.
- Aggiornamento ora = re-run script, non edit manuale.
- Override editoriali in YAML, NON nel `.md`.

## Re-run cadence

- Manuale dopo ogni nuovo crawl SF (raccomandazione: ogni 2 settimane).
- Trigger forzato: cambi strutturali sito (nuove categorie, rename URL).
