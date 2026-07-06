# spec: grill-off

**Tipo**: Skill (param stage)
**Path**: `work/seo/new-off-page/OFFPAGE-SKILLS/PR/report-writer/skills/grill-off/SKILL.md`
**Model tier**: opus-xhigh
**Trigger**: `/grill-off stage:intent|structure|issue`

## Responsabilità

Interview strutturata 1-domanda/turno con recommendation, purpose varia per stage:

| Stage | Quando | Input | Output |
|---|---|---|---|
| `intent` | Prima di papers-references | topic + angle grezzo | `intent.md` |
| `structure` | Dopo gate 1 OK (analisi approvata) | xlsx digest + pick umano | `brief_write.md` + `brief_graph.md` + `brief_layout.md` |
| `issue` | Dopo gate 1 NOT OK (analisi rifiutata) | xlsx digest + motivo rifiuto | `fix_analysis_brief.md` |

## Contratto output

- **Tutti i brief di stage `structure`** devono usare `{chiave}` (da `numbers.json`) per ogni valore computato, MAI numeri letterali calcolati. Anni, fatti pubblicati esterni = OK come letterali.
- **Verdetto gate** trascritto verbatim in header del brief di uscita.
- **Loop guard stage `issue`**: contatore iterazione in header fix_analysis_brief.md. Alla 3ª: STOP + escalation.

## Guardrail critici

- grill-off `structure` produce brief con `{chiave}` → validate_briefs.py deve passare exit 0 prima di procedere a writer/grapher.
- Question bank `intent` = placeholder (da completare con collega off-page). Non blocca le altre skill.

## Dipendenze

- Legge: `<TOPIC>/intent.md` (per stage structure/issue) + digest analisi (`analysis_summary.md`)
- Scrive: artefatti brief nella working dir `<TOPIC>/`
- `references/questions_<stage>.md` per ogni stage
