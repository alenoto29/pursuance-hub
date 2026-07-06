# .githooks/

Git hooks versionati nel repo (portabili su entrambi i laptop + condivisibili col team).
A differenza di `.git/hooks/` (locale, non committato), questi sono tracciati.

## Attivazione (1 volta per laptop)

```bash
git config core.hooksPath .githooks
```

Da quel momento Git usa gli hook qui dentro invece di `.git/hooks/`.

## Hook attivi

### `pre-commit` — contract-check gate
Lancia `work/seo/skills/contract-checks/run_all.py` prima di ogni commit.
- **FAIL** (exit 1) → commit **bloccato** (contratto rotto: ROUTING ref mancante, data.json assente/corrotto, ecc.)
- **WARN** (exit 0) → commit passa con avviso (es. cannibalization H2 duplicate)

Bypass d'emergenza (usare con criterio): `git commit --no-verify`

Semantica FAIL vs WARN: vedi `CONTEXT.md` § "Contract check — FAIL vs WARN".
