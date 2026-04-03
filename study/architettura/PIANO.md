# Spec-Driven Architecture Plan — 4 Weeks

> 30 min/day | Mon-Fri | Start: March 31, 2026 | Goal: given a complex problem, design a complete L4 pipeline with skills, contracts, predictive gotchas

---

## Why this plan

You built a spec-driven system with 4 meta-skills, 3 L4 patterns, 12 active projects. But there's a difference between "having built it" and "thinking natively that way". Today you're between L2 and L3 (you direct and review). This plan takes you to L4: you write the spec, evaluate the outcome, the code is a black box.

**Measurable milestone**: Faced with an important problem, you know how to:
1. Classify it (tame / wicked / mess)
2. Choose the right L4 pattern (pipeline / fan-out / gate)
3. Decompose into sub-skills with measurable intents
4. Write output contracts between skills
5. Predict the 3 most likely failure modes (predictive gotchas)
6. Design recovery for each failure
7. All in <30 minutes, on paper/markdown

---

## Resources

| Resource | Type | Path / Link |
|----------|------|-------------|
| Skill Builder SKILL.md | "Textbook" — anatomy, L4 patterns, principles | `personal/skills/skill-builder/SKILL.md` |
| Knowledge Base | Strategic insights, 5 Levels, quotes | `personal/skills/skill-builder/knowledge-base.md` |
| SEO Audit (fan-out) | Complete L4 example, 4 sub-skills | `work/skills/seo-audit/` |
| Lead-Gen (pipeline) | L4 pipeline example with checkpoints | `work/lead-gen/` |
| Spec Offerte Ready (gate) | L4 gate example with human approval | `work/spec_offerte_ready/` |
| Problem Solver | Problem classification framework | `personal/skills/problem-solver/SKILL.md` |
| Ontologia dei Problemi | Reference HTML for taxonomy | `personal/extra/ontologia_dei_problemi.html` |
| Output Schemas (seo-audit) | Templates for .tmp/ and final outputs | `work/skills/seo-audit/data/output-schemas.md` |

### To watch (in parallel, while eating or on break)
- [Anthropic: Building effective agents](https://www.anthropic.com/research/building-effective-agents) — how Anthropic thinks about agentic patterns
- Videos in the knowledge-base (Dark Factory, 5 Levels) — already analyzed, rewatch to consolidate
- Your own repo: each project is a case study

---

## Week 1: Disassemble — What you have and why it works

**Focus**: Read your creations with fresh eyes. Understand the *why* behind every architectural choice. Not "what it does" but "why it's built this way".

| Day | Date | Topic | What to do (30 min) |
|-----|------|-------|---------------------|
| 1 | Mon 31/3 | Anatomy of a skill | Read `skill-builder/SKILL.md` in full. On a sheet of paper draw the 9 sections with arrows from one to the next. For each section write: *why is it in that position and not another?* You'll discover the order isn't random — it's a funnel from intent to validation. |
| 2 | Tue 1/4 | Disassemble fan-out | Read `seo-audit/` — orchestrator + all 4 sub-skills + output-schemas. Draw the data flow: input → classification → parallel sub-skills → .tmp/ → gap-finder → output. Mark where data **transforms** (not just where it passes through). |
| 3 | Wed 2/4 | Disassemble pipeline | Read `lead-gen/CLAUDE.md` + all skills. Draw: the .tmp/ checkpoints between each phase, the human approval arrows. What happens if phase 2 fails? Compare with yesterday's fan-out — same principles, different flow. |
| 4 | Thu 3/4 | Disassemble gate | Read `spec_offerte_ready/CLAUDE.md` + skill_pre_analisi + skill_offerta. Draw the human approval point. Key question: *what could go wrong if you approve an incomplete Differentiation Report?* Look for the answer in the output contract. |
| 5 | Fri 4/4 | Pattern comparison | Place the 3 drawings side by side. For each one write: (1) when you use it, (2) the most likely failure mode, (3) how it recovers from an error. Write the first reflection note in `notes/week1.md`. |

**Guiding questions for the whole week:**
- Why does Intent come before Workflow?
- Why do Gotchas come before Runtime Rules?
- What would happen if you removed a section?

---

## Week 2: Connect — The fabric that holds it together

**Focus**: Output contracts, validation, .tmp/, gotchas feedback loop. The difference between "skills that work on their own" and "a pipeline that works end-to-end".

| Day | Date | Topic | What to do (30 min) |
|-----|------|-------|---------------------|
| 6 | Mon 7/4 | Output contracts | Read the Differentiation Report contract (`spec_offerte_ready`) and the schemas in `seo-audit/data/output-schemas.md`. Exercise: write an output contract for a hypothetical "competitor-monitor" skill that passes data to the gap-finder. Required fields, format, validation rule. |
| 7 | Tue 8/4 | .tmp/ architecture | Map ALL .tmp/ files in the repo (seo-audit, lead-gen, scheda-offerta). For each: file name, who writes it, who reads it, what it contains, what happens if it's empty. Exercise: design the .tmp/ schema for a 3-step pipeline that doesn't exist yet (choose a real problem). |
| 8 | Wed 9/4 | Gotchas taxonomy | Read ALL gotchas from all skills in the repo. Categorize them: **(A)** data/input error, **(B)** agent behavior error, **(C)** human-in-the-loop error, **(D)** external service error. Count: which category dominates? What does that say about where things break? |
| 9 | Thu 10/4 | Validation gates | Analyze the 3 types of validation in the repo: pre-merge (.tmp/ check in seo-audit), reflection gate (score 90/100 in scheda-offerta), contract validation (pre-start in spec_offerte_ready). For each: what does it catch and what does it let through? Exercise: write validation gates for the pipeline from day 7. |
| 10 | Fri 11/4 | Failure & recovery | For each L4 pattern, write the complete recovery protocol: phase N fails → what happens? .tmp/ corrupted → what happens? Sub-skill returns empty → what happens? Output contract violated → what happens? Write `notes/week2.md`. |

**Key insight of the week**: Skills are neurons. Contracts are synapses. If the contracts don't work, the brain doesn't think — even if every neuron is perfect.

---

## Week 3: Design — From problem to pipeline

**Focus**: Pure architectural thinking. Take real problems and turn them into spec-driven designs. **Paper/markdown only — you build nothing.** The design is the deliverable.

| Day | Date | Topic | What to do (30 min) |
|-----|------|-------|---------------------|
| 11 | Mon 14/4 | Classification → Pattern | Use the problem-solver framework. Take 5 real problems from your work (past or future). For each: classify (tame/wicked/mess), choose the L4 pattern, justify in 2 lines why that one and not the others. |
| 12 | Tue 15/4 | Design #1: Fan-out | Choose the problem best suited for fan-out. Design: orchestrator + N sub-skills. For each sub-skill: intent (1 line), input, output (.tmp/ with exact name). Write the merge logic: how does it combine results? |
| 13 | Wed 16/4 | Design #2: Pipeline | Choose a problem that requires sequential phases. Design: N phases, .tmp/ checkpoint between each, output contract between phases, recovery protocol for each step. Question: if you restart from phase 3, is the phase 2 checkpoint sufficient? |
| 14 | Thu 17/4 | Design #3: Gate | Choose a problem that requires human approval. Design: what the pre-gate phase produces, what the human must validate (explicit checklist), what the post-gate phase does. Focus: how do you prevent the human from approving defective output? |
| 15 | Fri 18/4 | Predicting holes | For each design (12, 13, 14): write 3 **predictive** gotchas — things you know will go wrong before executing. For each: (1) what happens, (2) why it happens, (3) how you mitigate. Write `notes/week3.md`. |

**Golden rule of the week**: A design without predictive gotchas is a design you haven't thought through enough.

---

## Week 4: Build and Break — Mastery

**Focus**: Take a design from week 3, build it for real, make it fail on purpose, iterate with evidence.

| Day | Date | Topic | What to do (30 min) |
|-----|------|-------|---------------------|
| 16 | Mon 21/4 | Build | Of the 3 designs from week 3, choose the most useful one for your work right now. Write the actual SKILL.md files using skill-builder. Each skill with intent, gotchas (from day 15), runtime rules, workflow, output contract if in pipeline. |
| 17 | Tue 22/4 | Test run | Execute the pipeline on a real case. DO NOT fix anything on-the-fly. Document everything: what works, what breaks, what's ambiguous, what the agent interpreted differently from what you intended. |
| 18 | Wed 23/4 | Gotchas-first fix | For every failure from day 17: update gotchas FIRST (you have fresh context), then fix the workflow/rules. Sacred pattern: `failure → gotcha update → fix → commit together`. Never the reverse. |
| 19 | Thu 24/4 | Stress test | Launch edge scenarios on purpose: malformed input, sub-skill that returns empty, output contract violated, .tmp/ missing. For each: does the pipeline behave as expected? If not → fix + gotcha. |
| 20 | Fri 25/4 | Architect's Checklist | Write your personal checklist: **"When I design an L4 pipeline, I always verify..."** — based on 4 weeks of work. Save it in `CHECKLIST.md`. Write `notes/week4.md` — the final reflection. |

---

## How this plan gets updated

The plan is not fixed. As you work in the repo during these 4 weeks:
- If you do something in the repo relevant to the day's exercise → incorporate it
- If an exercise feels too easy → skip it and do the next one
- If you discover an uncovered gap → add it to the current week
- Every Friday in the reflection note: "what would I add/remove from the plan?"

Claude updates the plan with you during morning coffee and work sessions.

---

## Rules

1. **30 min/day** of active work. Consistency > intensity
2. **Draw by hand** (paper or tablet) the flows for weeks 1-2 — the brain connects better when drawing
3. When analyzing your skills, always ask yourself: **"why did I make this choice?"** — if you can't answer, you've found a gap
4. Week 3: **design only**, don't build anything. The temptation is strong, resist
5. If you skip a day, pick up from the exact point. Don't restart
6. Every Friday write `notes/weekN.md` — free-form reflection, no template
7. The exercise problems must be **real** (from your work, not made up)

---

## Tracking

```
Wk.1 (Disassemble): [ ] [ ] [ ] [ ] [ ]
Wk.2 (Connect):     [ ] [ ] [ ] [ ] [ ]
Wk.3 (Design):      [ ] [ ] [ ] [ ] [ ]
Wk.4 (Build):       [ ] [ ] [ ] [ ] [ ]
```

Weekly notes:
```
[ ] notes/week1.md
[ ] notes/week2.md
[ ] notes/week3.md
[ ] notes/week4.md
```

Final deliverable:
```
[ ] CHECKLIST.md — your spec-driven architect checklist
```

---

*Created: March 29, 2026*
