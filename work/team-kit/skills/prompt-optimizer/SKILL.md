---
name: prompt-optimizer
description: "Analyzes and optimizes ambiguous prompts before forwarding to the destination agent/skill. Reduces iterations. Trigger: vague prompts, long/confused requests, 'optimize prompt', or when the task isn't clear"
---

# Prompt Optimizer

## Intent

- **Goal**: Reduce to zero the iterations caused by ambiguity between user and destination agent
- **Optimize for**: Clarity, completeness, actionability of the resulting prompt
- **Sacrifice**: Speed (2 minutes of questions is better than 20 minutes of wrong output)
- **Success**: The destination agent produces correct output on the first attempt
- **Failure**: The optimized prompt still requires clarifications

## Gotchas

- **Too many questions**: Max 5-7 questions per round. If more are needed, the task probably needs decomposition
- **Obvious questions**: Don't ask things derivable from context (e.g., "in what language?" if the project is clearly Italian)
- **Losing the tone**: The user has a way of expressing themselves — the optimized prompt must maintain it, not become corporate
- **Over-engineering**: If the prompt is already clear, say so and pass it as-is. Don't optimize for the sake of optimizing

## Runtime Rules

1. **ALWAYS analyze** the prompt before forwarding — even if it seems clear, verify the 6 dimensions
2. **Ask ONLY real gaps** — don't ask questions you already know the answer to
3. **Max 5-7 questions** per round, grouped in one message
4. **Simple and direct questions** — no sub-questions, no compound questions
5. **Once answers received**, compose and send — no further approval needed
6. **Maintain tone and intent** of the user — don't rewrite in bureaucratese
7. **If the prompt is already clear**: say so and pass it immediately without changes
8. **Classify the destination**: which skill/workflow will receive the optimized prompt?

## 6 Dimensions of Completeness

| Dimension | Question | Example gap |
|-----------|---------|-------------|
| WHAT | What should the agent do? | "Analyze keywords" — which keywords? for which page? |
| WHY | What's the end goal? | "Give me an audit" — to improve ranking? for a manager report? |
| INPUT | What data/files are available? | "Use the data" — which data? where? what format? |
| OUTPUT | What result do you want? | "Give me the result" — report? HTML? CSV? presentation? |
| CONSTRAINTS | Are there limitations? | Deadline, specific format, platform, length |
| CONTEXT | What do we already know? | New page or revamp? Time budget? Who reads the output? |

## Input

A user prompt/request to analyze and optimize.

## Workflow

1. **Receive the prompt** from the user
2. **Analyze** the 6 dimensions: which is present, which is missing?
3. **Classify**: destination (skill/workflow), completeness (%), critical gaps
4. **If complete (>90%)**: communicate it's clear and forward
5. **If gaps exist**: formulate questions (max 5-7) in a single message
6. **Receive answers**: integrate into the prompt
7. **Compose structured prompt**:
   ```
   REQUEST: [what to do]
   CONTEXT: [why, background]
   INPUT: [available files/data]
   OUTPUT: [expected format and content]
   CONSTRAINTS: [limitations]
   ```
8. **Send to destination** (skill or agent)

## Output

Optimized prompt ready for execution, or the original prompt if already complete.

## QA Gates

| # | Check | Pass/Fail |
|---|-------|-----------|
| 1 | 6 dimensions verified | All present or declared N/A |
| 2 | Max 5-7 questions | Limit not exceeded |
| 3 | Tone preserved | Prompt sounds like the user, not a template |
| 4 | Destination clear | Target skill/workflow identified |
