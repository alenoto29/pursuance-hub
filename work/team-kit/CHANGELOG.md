# CHANGELOG — Team Kit

Tracking versioni del kit e delle singole skill. Bump versione ogni volta che modifichi una `SKILL.md`, una sua reference, un guardrail o aggiungi una Gotcha sostanziale.

Formato: `[skill] vX.Y — YYYY-MM-DD — descrizione`. Versioni: `v0.X` = sperimentale (in stabilizzazione, < 5 usi reali), `v1.0+` = stabile.

## Stato corrente skill

| Skill | Versione | Ultimo update | Stato |
|---|---|---|---|
| content-revamp | v0.1 | 2026-05-13 | sperimentale |
| ppn-design-system | v0.1 | 2026-05-13 | sperimentale |
| italian-proofreader | v0.1 | 2026-05-13 | sperimentale |
| page-checker | v0.1 | 2026-05-13 | sperimentale (ha CLAUDE.md proprio + references/) |
| off-page-skill | v0.1 | 2026-05-13 | sperimentale |
| prompt-optimizer | v0.1 | 2026-05-13 | sperimentale |
| problem-solver | v0.1 | 2026-05-13 | sperimentale |
| llm-query | v0.1 | 2026-05-13 | sperimentale |
| arera-comparator | v0.1 | 2026-05-13 | sperimentale (Python: `scripts/arera_comparator.py`) |
| seo-audit-bundle | v0.1 | 2026-05-13 | sperimentale (5 sub-skill: seo-audit + serp-analyzer + page-analyzer + data-analyzer + gap-finder) |
| ui-ux-pro-max | v0.1 | 2026-05-13 | sperimentale (LICENSE propria) |
| skill-builder | v0.1 | 2026-05-13 | sperimentale |
| papernest-review-page-builder | v0.1 | 2026-05-13 | sperimentale (in `reviews/`, replica template Octopus) |

## Storia

### 2026-05-13 — Restructure kit

- Riscritto `CLAUDE.md` con skill list completa (mancavano: `arera-comparator`, `llm-query`, `problem-solver`, `seo-audit-bundle`, `skill-builder`, `ui-ux-pro-max`, `reviews/`)
- Aggiunto `README.md` human-facing (era stato cancellato): install per piattaforma + contribution loop
- Aggiunto `CHANGELOG.md` (questo file): versioning per-skill + data ultimo update, per evitare drift su Antigravity/Codex
- `CLAUDE.md` ora delega `contesto_team.md` e `architettura-reference.md` invece di duplicarli
- Skill rinominate in storia git: `llm_query/` → `llm-query/`, `off-page-article/` → `off-page-skill/` (deletion vecchi path da committare)

### 2026-XX-XX — Initial release

Kit creato in commit `b8b9e6d` (`add: team-kit, design-system global, outreach roadmap, workflow library`).

## Come bumpare versione

Quando modifichi una skill:

1. Modifica `SKILL.md` o file in `references/` / `guardrails/`
2. Bumpa versione in tabella sopra (`v0.1` → `v0.2` se patch, `v1.0` se stabilizzata dopo 5+ usi puliti)
3. Aggiungi entry in `## Storia` con data + breve descrizione di cosa cambia
4. Commit: `update: [skill] vX.Y — [descrizione]`

## Stabilizzazione (v0.X → v1.0)

Una skill diventa `v1.0` quando:

- Ha avuto almeno **5 usi reali** documentati
- La sezione `## Gotchas` ha almeno **3 entry** raccolte da fallimenti veri (non ipotesi)
- I `## Test Prompt` sono stati eseguiti con successo
- Almeno 1 utente diverso dal creatore l'ha usata senza intervento del maintainer
