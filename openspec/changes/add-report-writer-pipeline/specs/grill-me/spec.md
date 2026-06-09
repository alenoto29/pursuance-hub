# spec: grill-me (step 3b focus insight)

**Tipo**: Skill GLOBALE (fuori repo)
**Path**: `~/.claude/skills/grill-me/SKILL.md`
**Trigger**: `/grill-me` (o nome via tool Skill)
**Augment**: 2026-06-09 (sessione "cambio pipeline report")

## Responsabilità

Step 3b della pipeline report-writer: dopo il gate 0 (l'umano sceglie gli insight da `insights.md`), interroga l'utente per fissare il focus di ogni insight scelto → `<TOPIC>/focus.md`. Consumer: `analyzer deepen` + `grill-off structure`.

## Origine + regola report

- Base = **verbatim Matt Pocock** (`mattpocock/skills/skills/productivity/grill-me/SKILL.md`): interview relentless, una domanda alla volta, risposta consigliata per ognuna, esplora il codebase invece di chiedere quando possibile.
- Descrizione modificata + sezione aggiunta "Report insights focus mode": per OGNI insight scelto, 5 domande obbligatorie minime; se < 96% comprensione dell'intento → continuare finché raggiunto.

## Distinzione critica

- È **l'unico** step grill-me del sistema. Tutti gli altri grill della pipeline = `grill-off` (basato su `grill-with-docs`), NON grill-me.
- Vive in `~/.claude/skills/` (globale, machine-specific), non in `report-writer/skills/`.

## Contratto output

- `<TOPIC>/focus.md`: per ogni insight scelto, il focus dichiarato dall'utente (dove puntare il taglio editoriale del report).
