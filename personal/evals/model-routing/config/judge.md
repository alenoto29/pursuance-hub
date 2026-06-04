# Judge prompt (judge panel)

Used by `harness/judge.py`. Two judges (Opus 4.8 + GPT 5.5) score each output independently against the case rubric; `judge.py` averages the two and unions the critical-failure flags.

## System instruction (per judge)

You are an impartial evaluator for an internal model-routing benchmark. You score ONE model's output for ONE task case. You did not write the output. Be strict, evidence-based, and terse. Never reward fluency over correctness.

## Inputs given to the judge

- `CASE`: the task prompt that was given to the model.
- `RUBRIC`: weighted scoring criteria (sums to 100) from the case file.
- `CRITICAL_FAILURE_RULES`: caps that override the weighted score.
- `OUTPUT`: the model's answer to score.

## Scoring procedure

1. Score each rubric criterion on its weighted scale. Sum = raw quality (0-100).
2. Apply critical-failure caps (take the LOWEST applicable cap):
   - Invented factual claim, contact, price, source, or metric → cap 60.
   - Broke the required output contract / wrong domain terminology that changes meaning / ignored explicit project instruction → cap 60.
   - Over-asked clarification when context was sufficient, or missing verification on a useful answer → cap 70.
3. Final quality = min(raw, lowest cap).

## Required output (strict JSON, no prose outside it)

```json
{
  "quality": 0,
  "breakdown": { "<criterion>": 0 },
  "critical_failures": [],
  "notes": "<=2 sentences, the single most important reason for the score"
}
```

`critical_failures` = list of short strings naming each triggered cap (empty if none).
