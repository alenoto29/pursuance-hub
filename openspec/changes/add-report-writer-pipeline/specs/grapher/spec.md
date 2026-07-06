# spec: grapher

**Tipo**: Skill
**Path**: `work/seo/new-off-page/OFFPAGE-SKILLS/PR/report-writer/skills/grapher/SKILL.md`
**Model tier**: sonnet (chart spec = strutturale, non editoriale)
**Trigger**: `/grapher topic:<TOPIC>`
**Prerequisito**: `validate_briefs.py` su `brief_graph.md` exit 0

## Responsabilità

Produce il portfolio chart del report da `brief_graph.md` + `numbers.json`. Chart branded, ogni dato tracciabile.

## Input

- `<TOPIC>/brief_graph.md` (chart spec con `{placeholder}`)
- `<TOPIC>/numbers.json` (dati chart)
- `references/brand.py` (palette/font papernest)

## Contratto output

- `<TOPIC>/charts/<id>.png` per ogni chart (branded, self-explanatory)
- `<TOPIC>/charts/<id>.json` sidecar dati (tracciabilità chiavi → numbers.json)

## Guardrail critici

- Dati chart SOLO da `numbers.json`. Zero valori hardcoded o ricalcolati.
- Ogni PNG ha fonte in footer (`references/brand.py` gestisce il layout).
- Sidecar JSON obbligatorio: compose-and-review lo usa per la gate di riconciliazione.
- Chart spec non implementabile (placeholder mancante) → STOP (validate_briefs.py deve aver già bloccato).
