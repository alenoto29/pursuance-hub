# Costanti: snapshot date format canonical YYYY-MM-DD

**Data**: 2026-05-19
**Status**: accepted
**Contesto**: `work/costanti/` + `work/arera/`

Snapshot ARERA in `work/arera/<date>/` usa formato canonical **`YYYY-MM-DD`**. Pipeline pre-flight auto-normalizza cartelle legacy `DD-M-YYYY` (es. `18-5-2026` → `2026-05-18`) e cartelle italiane (`gennaio`, `febbraio`) marcate BLOCK con suggerimento rinomina manuale.

## Perché

- Ordinamento lessicografico = ordinamento cronologico (`2026-05-04` < `2026-05-18`). Formato `DD-M-YYYY` rompe sort (es. `18-5-2026` < `2026-05-04` come stringhe).
- Cross-skill consistency: `work/arera/` consumato da `costanti-updater`, `arera-comparator`, futuri tool. Uno standard solo evita drift.
- Idempotente: normalize pre-flight non riesegue su cartelle già canonical.

## Alternative considerate

- Parser tollerante entrambi formati → rifiutato (fragile, sposta complessità su ogni consumer).
- Force-rename manuale tutto retroattivo → rifiutato (rumore commit, rischio rottura history).
- Mantenere `DD-M-YYYY` da CLAUDE.md root → rifiutato (incongruenza già documentata in `work/costanti/CLAUDE.md`).

## Conseguenze

- `CONTEXT.md` voce "Costanti" aggiornata (formato canonical + nota legacy auto-norm).
- CLAUDE.md root § progetti costanti da aggiornare (riga "`DD-M-YYYY`, es. `18-5-2026`" → `YYYY-MM-DD`).
- Pre-flight subagent della skill `costanti-updater` esegue rename idempotente prima di `01_build_report.py`.
