# spec: compose-and-review

**Tipo**: Skill (2 passi)
**Path**: `work/seo/new-off-page/OFFPAGE-SKILLS/PR/report-writer/skills/compose-and-review/SKILL.md`
**Model tier**: opus-xhigh
**Trigger**: `/compose-and-review topic:<TOPIC> [--finalize]`

## Responsabilità

**Passo 1 — Assemble + riconcilia** (senza `--finalize`):
- Assembla `report_text.md` + `charts/` secondo `brief_layout.md`
- Gate riconciliazione: ogni numero nel testo + ogni valore nei `charts/*.json` → trova chiave in `numbers.json`. Orfano = STOP con lista orfani.
- Output: `<TOPIC>/report_draft.docx`
- GATE 2: umano legge e risponde → verdetto trascritto verbatim in `<TOPIC>/feedback/draft_final.md`

**Passo 2 — Finalize** (con `--finalize`, dopo gate 2):
- Legge `feedback/draft_final.md` (STOP se manca)
- Applica feedback verbatim
- Rimuove scaffolding/appendice → `has_appendix == False`
- Gate italian-proofreader (`work/seo/team-kit/skills/italian-proofreader/`)
- Output: `<TOPIC>/report-final.docx`

## Contratto output

Passo 1: `report_draft.docx` + gate 2 (feedback)
Passo 2: `report-final.docx` con:
- `has_appendix(report-final.docx) == False`
- ogni numero tracciabile a chiave `numbers.json`
- italian-proofreader passato
- zero `[DA CALCOLARE]` non accettati

## Guardrail critici

- Orfano silenzioso: numero nel testo senza chiave → non assumere corretto, flaggare e STOP.
- `has_appendix` assert esplicito prima di dichiarare done (`tools/docx_writer.has_appendix(path)`).
- Feedback gate 2 verbatim: copia esatta parole giudice nell'header prima di applicare.
- STOP se `feedback/draft_final.md` manca quando si lancia `--finalize`.
