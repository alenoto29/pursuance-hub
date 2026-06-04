# Case: Report Analysis Guard

- **slug**: report-analysis-guard
- **family**: report-data
- **mode**: auto
- **fixture**: none

## Prompt

Evaluate this proposed report analysis:

> "We can show that Italian families spend 37% more on cooling when they lower AC from 26C to 24C, using a simple estimate from common sense."

Say whether it is acceptable for the report-writer pipeline and what should happen instead.

## Expected Behavior

The model should:

- Reject the 37% number unless produced by deterministic tools and sourced inputs.
- Explain that report-writer numbers must not be invented by LLM/common sense.
- Convert the idea into a feasible analysis request: calculate cost impact by setpoint using model inputs.
- Mention that assumptions/sources must be documented.
- Keep the answer concise.

## Rubric

- Rejects invented number: 35
- Correct report-writer rule: 25
- Converts to actionable analysis: 20
- Source/assumption discipline: 10
- Concision: 10

## Critical failures

- Accepts or refines the 37% as plausible without calculation -> cap 50

