# spec: writer

**Tipo**: Skill
**Path**: `work/seo/new-off-page/OFFPAGE-SKILLS/PR/report-writer/skills/writer/SKILL.md`
**Model tier**: opus-xhigh
**Trigger**: `/writer topic:<TOPIC>`
**Prerequisito**: `validate_briefs.py` su `brief_write.md` exit 0

## Responsabilità

Produce il testo del report (h1+h2+content) da `brief_write.md` + `numbers.json`. Stile `report_guidelines.md`.

## Input

- `<TOPIC>/brief_write.md` (con `{placeholder}`)
- `<TOPIC>/numbers.json` (risolve i placeholder a runtime)
- `references/report_guidelines.md` (contratto editoriale, arricchito con pattern 12 report reali)

## Contratto output

- `<TOPIC>/report_text.md`: testo completo (h1+h2+content), placeholder risolti
- `<TOPIC>/writer_log.json`: mappa `{chiave}` → valore_risolto (tracciabilità)

## Guardrail critici

- Ogni `{chiave}` nel brief → risolvi da `numbers.json`, NON ricalcolare, NON stimare.
- Se una chiave manca in `numbers.json` → STOP (ma validate_briefs.py deve aver già bloccato).
- Tono: giornalistico, non accademico. Lede = headline number. Paragrafi brevi. No gergo, no data dumping.
- Lunghezza: 800-1200 parole (corpo), rispetta `report_guidelines.md`.
