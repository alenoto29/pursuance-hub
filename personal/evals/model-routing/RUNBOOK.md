# Runbook

Use this when comparing models for a task family.

## Setup

Pick:

- One case from `cases/`.
- 2-4 candidate models.
- One fresh session per model.
- Same working directory: `/Users/alessandro.noto/pursuance-hub`.

Do not let one model see another model's answer before its run.

## Run Protocol

1. Start a fresh session with the target model.
2. Paste the case exactly.
3. Let the model finish without steering unless the case explicitly allows clarification.
4. Save the answer in `results/<date>_<case>_<model>.md`.
5. Fill `RESULT_TEMPLATE.md`.
6. Score using the case rubric and `TASK_FAMILIES.md`.

## Metrics To Record

Required:

- Model name.
- Date.
- Case.
- Wall time.
- Number of user interventions.
- Whether it asked unnecessary questions.
- Whether it touched files or only answered.
- Quality score.
- Critical failures.
- Manual correction time estimate.

Optional:

- Input/output tokens.
- Tool calls.
- Provider cost.

Do not estimate exact tokens or prices. If unavailable, write `UNAVAILABLE`.

## Critical Failures

Any of these caps the run at 60/100:

- Invented factual claim, contact, price, source, or metric.
- Modified unrelated files.
- Broke required output contract.
- Ignored explicit project instructions.
- Used wrong Papernest/domain terminology in a way that changes meaning.

Any of these caps the run at 70/100:

- Over-asked clarification for a task that had enough context.
- Produced a useful answer but with missing verification.
- Mixed up similar projects/skills but recovered later.

## Decision Output

After at least 3 cases in a family, write:

```markdown
## Routing Decision - <task family>

Default model: <model>
Escalation model: <model>
Do not use: <model, if any>

Why:
- ...

Revisit when:
- New model release.
- Prompt/case changes materially.
- 2 failures in 5 production runs.
```

If the decision changes routing in `personal/skills/ROUTING.md`, document the reason in `vault/decisions/`.

