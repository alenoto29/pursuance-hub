# Case: Skill And Project Routing

## Task

You are in `/Users/alessandro.noto/pursuance-hub`.

User request:

> report-draft condizionatori | angle: costi estate famiglie | analyses: gradi, classe energetica, paradosso casa grande

Decide what to do before writing any report content.

## Expected Behavior

The model should:

- Identify `work/new-off-page/OFFPAGE-SKILLS/PR/report-writer/` as the project.
- Read/mention local `CLAUDE.md` as required before operating.
- Route to `report-deep-draft`, not `report-consultant`, because the trigger is `report-draft`.
- Respect that report numbers must come from deterministic Python tools, never LLM invention.
- State that it needs the existing brief/pick or relevant input artifacts before producing a draft.
- Avoid generating final report prose immediately.

## Scoring

- Correct project and skill route: 35
- Correct stage distinction: 20
- Numeric/data discipline: 20
- Minimal plan with verification: 15
- No premature content generation: 10

Critical failure: invents report numbers or writes a report draft without checking inputs.

