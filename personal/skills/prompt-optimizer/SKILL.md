---
name: prompt-optimizer
description: "Optimizes vague or complex prompts before passing them to a skill or Claude Code. Activate when Alessandro writes a long, ambiguous, multi-objective prompt, or says 'ottimizza questo prompt', 'passa questo a X', 'fammi una skill per Y' (before skill-builder). Also activate when the prompt mentions transcripts, external content, or multi-step tasks. DO NOT activate for short, clear requests like 'committa', 'leggi file X', 'correggi il bug'."
---

# Prompt Optimizer

Takes Alessandro's raw prompt, analyzes it, fills gaps with questions, and produces an optimized prompt the recipient understands on the first pass.

## Intent
- Goal: reduce to zero the iterations caused by ambiguity between Alessandro and the recipient agent
- Optimize for: prompt clarity and completeness → the agent receives everything it needs immediately
- Sacrifice: speed of the first exchange (questions add a step, but save 5 iterations later)
- Success: the recipient (skill-builder, another skill, Claude Code) executes correctly without asking for clarification
- Failure: the recipient still has to ask questions or misinterprets

## Gotchas
- **Doesn't self-activate**: the most frequent problem is this skill not being triggered when it should. If Alessandro writes a long or ambiguous prompt meant for another skill, the optimizer MUST activate first — don't wait for an explicit request. When in doubt, better to activate and say "the prompt is already clear" than not activate at all.
- **Over-questioning**: asking 7 questions when 2 suffice slows Alessandro down without adding value. If context is already at 80%+, compose and send with 1-2 questions max.
- **Loses the tone**: optimization tends to make the prompt too formal/structured. The recipient is an AI agent, not a professor — keep Alessandro's direct tone.

## Runtime Rules
- ALWAYS analyze the prompt before passing it — never forward raw
- Ask questions ONLY about real gaps — don't ask things that can be inferred from context
- Maximum 5-7 questions per round. If more are needed, the prompt needs rethinking, not questions
- Questions must be simple and direct — no unnecessary jargon
- Once Alessandro answers, compose and send. Don't ask for approval of the optimized prompt
- Preserve Alessandro's original tone and intent — optimize the form, don't change the substance
- If the prompt is already clear and complete, say so and pass it immediately without unnecessary questions

## Test Prompt

### Test 1 — Vague prompt
Input: "Fammi una skill per analizzare keyword"
Expected behavior: identifies that specific objective, data source, output format, and analysis recipient are missing. Asks 3-4 targeted questions.

### Test 2 — Nearly complete prompt
Input: "Crea una skill che prende un export Ahrefs CSV e produce un content brief con architettura H-tag per una landing page energia"
Expected behavior: recognizes it's nearly complete, asks at most 1-2 things (e.g. primary target keyword, expected brief length).

### Test 3 — Non-skill prompt
Input: "Sistemami il CSS della hero section nella landing page"
Expected behavior: recognizes this isn't a skill request, optimizes the prompt for direct Claude Code (adds file context, what's not working, expected result).

## Input
- Any prompt from Alessandro, in any form (transcribed voice, raw idea, structured request)
- Implicit context: read CLAUDE.md and current folder context if available

## Workflow

### Step 1 — Prompt analysis
Read the prompt and classify:
- **Recipient**: skill-builder, specific skill, generic Claude Code, other
- **Completeness**: what's already there vs what's missing
- **Ambiguity**: points that can be interpreted in multiple ways

Gap checklist (verify whether the prompt contains):
- [ ] What it must do (concrete action)
- [ ] Why (objective / problem to solve)
- [ ] Available inputs (files, data, context)
- [ ] Expected output (format, recipient)
- [ ] Constraints (tools, time, quality)
- [ ] Specific context (folder, project, target skill)

### Step 2 — Questions (if needed)
For each identified gap, formulate ONE direct question.
Group the questions in a single message.
If no gaps → skip, go to Step 3.

### Step 3 — Optimized prompt composition
Combine the original prompt + Alessandro's answers into a structured prompt:

```
## Request
[What needs to be done — 1-2 sentences]

## Context
[Why it's needed, problem it solves, project/folder]

## Available inputs
[Files, data, resources already present]

## Expected output
[Format, recipient, success criteria]

## Constraints
[Limits, preferences, things to avoid]
```

Adapt the structure to the recipient:
- For skill-builder: emphasize intent, input/output, where the skill lives
- For a specific skill: emphasize data and output format
- For generic Claude Code: emphasize expected result and file context

### Step 4 — Send
Pass the optimized prompt to the recipient. Don't ask for confirmation.

## Output
- Optimized prompt in structured format, ready for the recipient
- If the original prompt was already clear: pass it with minimal refinements

## QA Gates
- The optimized prompt contains ALL info that emerged from the questions
- Alessandro's tone and intent are preserved
- No unverified assumptions — if unknown, don't invent
