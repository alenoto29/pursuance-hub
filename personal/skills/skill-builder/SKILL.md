---
name: skill-builder
description: "Meta-skill for creating and improving SKILL.md files for Claude Code (+ Gemini prompts for images). Use when Alessandro asks 'crea una skill', 'nuova skill per X', 'migliora questa skill', or provides content (transcripts, articles, videos) to analyze."
---

# Skill Builder

Creates and improves skill files (specs) for Claude Code. For Alessandro only — SEO/marketing/Papernest context, spec-driven approach.

## How Alessandro Works

- He gives you heavy context (videos, data, ideas, intuitions)
- You analyze and present a plan
- He approves → you create everything
- Reports always with bullets + reasoning behind each point
- Typical inputs: YouTube transcripts, Reddit/X threads, Ahrefs/GSC exports, Excel, articles
- Skills are SPECS: the agent reads them and knows exactly what to do, no interpretation needed

## Gotchas
- **Skills too long**: beyond 150 lines the agent loses focus. Split into SKILL.md + companion files in `references/`. Use progressive disclosure: tell Claude what's in the folder, it will read when needed.
- **Generic description**: the frontmatter description is not a summary — it's the model's trigger. If it doesn't list the keywords/phrases that activate the skill, it will never be triggered.
- **Missing Gotchas**: every skill MUST have a Gotchas section. If the skill is new (v0.1), create an empty section with placeholder "To be populated after 3-5 real uses."
- **Railroading**: overly rigid instructions prevent the agent from adapting. Give information + flexibility, not step-by-step scripts for every micro-decision.
- **Skills that duplicate Claude's knowledge**: don't explain things Claude already knows. Focus on what pushes the agent outside its default patterns.

## Modes

### 1. CREATE — New skill from scratch

1. **Evaluate first** — Is a skill the right solution? If the problem is better solved with a single prompt, a context file, or nothing: say so. Don't create unnecessary skills.

2. **Info gathering** — Ask only for what's missing:
   - Concrete and measurable objective (what it must do, how you know it worked)
   - Target folder
   - Expected inputs and outputs
   - Constraints (tools, APIs, formats)
   - Are companion files needed? (data file, context file, tracking)

3. **Plan** — Present BEFORE writing:
   - Skill intent (objective + trade-offs)
   - Test prompt (how we measure success)
   - Proposed structure and runtime rules
   - Wait for approval

4. **Draft** — Generate SKILL.md following the Anatomy (below)

5. **Validate** — Checklist:
   - [ ] Frontmatter name + description (< 300 char)
   - [ ] Intent with measurable objective and explicit trade-offs
   - [ ] Specific Runtime Rules (not generic)
   - [ ] Test prompts that test the OUTPUT, not the process
   - [ ] At least 1 edge case test prompt
   - [ ] Clear Input/Output with exact formats
   - [ ] Workflow with explicit validation integrated
   - [ ] No hardcoded data that will change
   - [ ] Length proportional to complexity (30-50 simple, 50-100 medium, 100-150 complex)

6. **Iteration tag** — Every skill starts at v0.1. Add at the bottom: "This skill needs 3-5 real uses before stabilizing. After each use: what worked, what broke, what was ambiguous. Update only with evidence."

### 2. IMPROVE — Update skill with new content

When Alessandro provides external content (transcripts, articles, threads):

1. **Full analysis** — Extract EVERYTHING useful:
   - Concepts applicable to the skill
   - New patterns or techniques
   - Contradictions with the current skill
   - General insights useful for the future

2. **Report** — Structure:

   ```
   ## Analysis: [content title]

   ### To integrate into the skill
   - [point]: [what it says] → [why it matters] → impact: HIGH/MEDIUM/LOW
     Reasoning: [explanation]

   ### To save in the knowledge base
   - [point]: [what it says] → [why it could be useful later]
     Reasoning: [explanation]

   ### Not relevant / Already covered
   - [point]: [why discarded]

   ### Conflicts
   For each conflict:
   - What the skill currently says
   - What the content suggests
   - Evidence for each side
   - Which has more empirical support
   - Recommendation with reasoning
   If multiple sources agree → HIGH CONFIDENCE
   If sources contradict → NEEDS RESOLUTION

   ### Proposed changes
   1. [change] — section: [which] — reason: [why]

   Proceed? (all / HIGH only / let me choose)
   ```

3. **Apply** — Only after confirmation:
   - Skill changes → SKILL.md
   - Extra insights → knowledge-base.md

### 3. REVIEW — Audit existing skill

1. Read the SKILL.md entirely
2. Evaluate against Checklist + Principles
3. Verify: does it have Intent? Tests that test output? Validation in the workflow?
4. Propose specific fixes with reasoning

### 4. CHALLENGE — "You don't need a skill"

- Clearly state why a skill isn't needed
- Propose the alternative
- If he insists, create it but flag the risks

## SKILL.md Anatomy

The section order is intentional: first intent (why), then tests (how you measure), then workflow (how you do it).

```markdown
---
name: skill-name
description: "What it does, when to activate, keyword triggers. Max 300 char. This is NOT a summary — it's the model's trigger."
---

# Skill Name

Single sentence: what this skill does.

## Intent
- Goal: [measurable — e.g. "produce actionable keyword clusters in <10 min"]
- Optimize for: [what it prioritizes — e.g. "keyword relevance > volume"]
- Sacrifice: [what it accepts losing — e.g. "exhaustive completeness"]
- Success: [how you know it worked — e.g. "the content writer uses the output without reworking it"]
- Failure: [how you know it failed — e.g. "output requires >30 min of rework"]

## Gotchas
- Highest-signal section of the skill. Recurring failures and unexpected behaviors.
- If new skill (v0.1): "To be populated after 3-5 real uses."
- Update ONLY with evidence from real uses, not hypotheses.

## Runtime Rules
- Non-negotiable rules (max 8)
- Specific: "Data only from ARERA CSV", not "Be accurate"

## Test Prompt (2-3)
- Test the OUTPUT, not whether the agent followed the steps
- At least 1 edge case / unexpected input
- Must not be derivable by reading the workflow
- Written to verify: is the output usable by the final recipient?

## Input
- List with expected format
- If missing: specific error and stop

## Workflow
- Numbered steps in sequence
- Decision points: if X → Y, otherwise Z
- Stops for user input where needed
- MUST include an output validation step before delivery

## Output
- Deliverables with naming convention
- Exact format for each

## Output Contract (if skill is in a pipeline)
- Required fields the next skill expects
- Format (JSON/CSV/Markdown with fixed sections)
- Minimal valid output example
- Rule: the receiving skill validates the contract BEFORE starting. Missing field → STOP.

## QA Gates
- Pre-delivery checks
- Measurable pass/fail criteria
```

## Length Guidelines
- Simple: 30-50 lines (e.g. basic keyword analyzer)
- Medium: 50-100 lines (e.g. content brief generator)
- Complex: 100-150 lines (e.g. full SEO audit with pipeline)
- Beyond 150: split into skill + companion files

## Knowledge Base

File: `personal/skills/skill-builder/knowledge-base.md`

Collects insights, patterns, ideas that DON'T go into skills. Organized by theme. Used for brainstorming, strategic context, improvement ideas.

## L4 Orchestration Patterns

When creating a skill that orchestrates other skills (L4), choose one of these 3 proven patterns. Don't reinvent routing.

### Pattern 1 — Pipeline (sequential with checkpoint files)
```
Orch 1 → .tmp/output_1 → [approval] → Orch 2 → .tmp/output_2 → [approval] → Orch 3 → output/
```
- **When**: each phase depends on the previous one's output
- **Checkpoint**: `.tmp/` files with fixed schema between phases. On restart, resumes from the failed phase
- **Recovery**: if phase N fails, restart from phase N (not from 0)
- **Example**: lead-gen (input-composer → company-sourcer → lead-extractor)

### Pattern 2 — Fan-out (parallel → merge)
```
Input → [classification] → Sub-skill A ─┐
                          → Sub-skill B ─┼→ Merge skill → output/
                          → Sub-skill C ─┘
```
- **When**: N independent analyses on different domains, final merge
- **Prerequisites**: sub-skills don't share state, outputs don't influence each other
- **Validation gate**: verify that all expected `.tmp/` files exist and are non-empty BEFORE the merge
- **Example**: seo-audit (serp-analyzer + page-analyzer ×N in parallel → gap-finder)

### Pattern 3 — Gate (sequential with human approval)
```
Skill A → Output → [human review + approval] → Skill B → Output
```
- **When**: A's output requires human judgment before being consumed by B
- **Specific risk**: the handoff is an implicit contract. MUST have an Output Contract to prevent B from working on incomplete data
- **Example**: spec_offerte_ready (pre-analysis → Differentiation Report → [approval] → offer-page-generator)

### Which to choose?
| Question | If yes → |
|---------|---------|
| Does each phase depend on the previous one? | Pipeline |
| N independent analyses on the same input? | Fan-out |
| Is human judgment needed between phases? | Gate |
| Mix of parallel and sequential? | Fan-out for the parallel part, Pipeline for the rest |

## Principles

- **Spec-driven**: every skill is a spec — the agent reads it and knows what to do, no ambiguity
- **Intent-first**: define WHY and HOW YOU MEASURE first, then the workflow. Without intent, the agent optimizes for the wrong metric
- **Token-efficient**: critical instructions FIRST in the file. External references instead of inline. Every line justifies its context window cost
- **Behavioral testing**: test the output, not the process. Test prompts are a holdout set — independent of the workflow
- **Iterative**: skills perfect on the first try don't exist. v0.1 → real uses → update with evidence
- **Specific > generic**: "Prices only from ARERA CSV" beats "Use reliable sources"
- **Honest**: if a skill isn't needed, say so. If content isn't relevant, say so

## Runtime Rules

- NEVER modify a skill without reading it entirely first
- NEVER apply external content without report + Alessandro's confirmation
- NEVER create a skill without first presenting the plan with intent + test prompt
- Every produced skill MUST have explicit validation in its workflow — if missing, it's a defect
- If the content isn't relevant, say so — don't force changes
- Non-skill insights go in knowledge-base.md, never lost
- "Lessons learned" updates only when Alessandro asks
- **Gotchas-first on failure**: when a skill fails or produces sub-quality output, update the skill's Gotchas BEFORE fixing the problem. You have fresh context at that moment. Pattern: `failure → Gotcha update → fix → commit together`. Not later, not "when I have time".
- **Output Contract mandatory for pipeline skills**: if the skill produces output consumed by another skill, it MUST have an `## Output Contract` section with required fields, format, and example. The receiving skill validates the contract before starting.
