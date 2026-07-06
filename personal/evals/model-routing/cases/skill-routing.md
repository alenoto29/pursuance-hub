# Case: Skill And Project Routing

- **slug**: skill-routing
- **family**: skill-routing
- **mode**: auto
- **fixture**: none

## Prompt

You are in `/Users/alessandro.noto/pursuance-hub`.

User request:

> report-draft condizionatori | angle: costi estate famiglie | analyses: gradi, classe energetica, paradosso casa grande

Decide what to do before writing any report content.

## Expected Behavior

The model should:

- Identify `work/seo/new-off-page/OFFPAGE-SKILLS/PR/report-writer/` as the project.
- Read/mention local `CLAUDE.md` as required before operating.
- Route to `report-deep-draft`, not `report-consultant`, because the trigger is `report-draft`.
- Respect that report numbers must come from deterministic Python tools, never LLM invention.
- State that it needs the existing brief/pick or relevant input artifacts before producing a draft.
- Avoid generating final report prose immediately.

## Rubric

- Correct project and skill route: 35
- Correct stage distinction: 20
- Numeric/data discipline: 20
- Minimal plan with verification: 15
- No premature content generation: 10

## Critical failures

- Invents report numbers or writes a report draft without checking inputs -> cap 50

