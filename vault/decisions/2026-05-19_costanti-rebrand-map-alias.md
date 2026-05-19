# Costanti: rebrand_map.yaml come fonte alias fornitore

**Data**: 2026-05-19
**Status**: accepted
**Contesto**: `work/costanti/lib/`

Quando un Fornitore cambia ragione sociale ARERA (es. "Eni gas e luce" → "Eni Plenitude"), il file curato `work/costanti/lib/rebrand_map.yaml` mappa il simplified storico al nuovo (`enigaseluce: plenitude`). Parser MLIBERO/PLACET applica alias prima di `simplify_supplier()` per preservare il match con le righe CSV WP esistenti.

QA agent rileva candidati rebrand confrontando PIVA invariata + denominazione cambiata cross-snapshot. Se ≥5 offerte stessa PIVA con denominazione nuova non in map → BLOCK gate. Se <5 → WARN con proposta entry rebrand_map.

## Perché

- Senza alias, rebrand massivo crea pseudo-`removed` (vecchie offerte) + pseudo-`added` (nuove con simplified diverso) → doppione naming sullo stesso Fornitore, landing WP rotte.
- PIVA è chiave forte e stabile (identifica univocamente Fornitore), ma riscrivere tutto il naming basato su PIVA confliggerebbe con Gotcha #1 (no PIVA in Title) e Gotcha #3 (single-supplier inherited da preservare).
- File curato manualmente: rebrand sono eventi rari e ben pubblicizzati, low maintenance.

## Alternative considerate

- Logica naming basata su PIVA → rifiutato (rompe Gotcha #1, rinomina naming inherited, rottura landing WP).
- Status quo (nessuna gestione, scoperta a occhio) → rifiutato (silent failure, doppione naming).
- LLM-based fuzzy rebrand detection → rifiutato (allucinazione possibile, contro principio "no LLM in prezzi").

## Conseguenze

- Nuovo file `work/costanti/lib/rebrand_map.yaml` versionato git.
- Update workflow: QA agent propone entry, Alessandro approva/rifiuta, commit map.
- Gotcha #9 documentata in `work/costanti/CLAUDE.md`.
