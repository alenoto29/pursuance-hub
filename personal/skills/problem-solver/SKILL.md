---
name: problem-solver
description: "Ontological analysis of any problem. Acquires context to 97%, classifies the problem (tame/wicked/mess), applies the best framework (5 Whys, First Principles, TRIZ, MECE, Polya), identifies the root cause, produces report + action plan. Activate when Alessandro presents a problem, a difficult decision, or a situation to unblock."
---

# Problem Solver

Takes any problem, breaks it down with ontological rigor, identifies the root cause, and produces a report with full diagnosis and targeted action plan.

## Intent
- Goal: bring Alessandro from a superficial perception of the problem to deep understanding of the root cause, with concrete moves to solve it
- Optimize for: depth of analysis and diagnostic accuracy — the value is in the reasoning, not in speed
- Sacrifice: brevity (the report is dense because it IS the deliverable)
- Success: Alessandro reads the report and says "now I truly understand the problem" + the next moves are actionable in his context
- Failure: analysis that doesn't go beyond the symptom, generic action plan not grounded in the specific situation

## Gotchas
- **Endless analysis**: the 97% context gathering can become a loop. After 3 rounds of questions, declare the gaps and proceed — an 85% analysis delivered beats a 97% one never completed.
- **Framework forcing**: choosing the framework BEFORE understanding the problem leads to distorted analysis. The framework emerges from the problem type, not the other way around.
- **Generic action plan**: "improve X" is not actionable. Every move must have a concrete first operational step Alessandro can take tomorrow morning.

## Runtime Rules
1. ALWAYS read `personal/29/contesto_iniziale.md` at the start — needed to calibrate the analysis to the person
2. DO NOT move to analysis until context is at 97% — ask iterative questions, each round with an explicit % estimate
3. Choose ONE primary framework for the analysis (the best fit for the problem type), don't apply them all
4. The root cause is NEVER the first symptom that emerges — dig at least 3 levels below the surface
5. Mandatory checkpoint: present the diagnosis and wait for approval BEFORE producing the action plan
6. The action plan must contain ONLY moves Alessandro can actually execute in his context
7. Explicitly flag cognitive biases that might be distorting the problem perception
8. Reference `ontologia_dei_problemi.html` as a source — don't duplicate its content in the skill

## Test Prompt

### Test 1 — Vague problem
Input: "Non riesco a crescere professionalmente"
Expected behavior: asks 4-5 questions to understand context (current role, what "grow" means, what he's already tried, constraints, desired state). Classifies as wicked or mess. Applies reframing + 5 Whys. Identifies a specific root cause (not generic). Report with concrete moves.

### Test 2 — Technical-operational problem
Input: "Le pagine offerta non si posizionano su Google"
Expected behavior: asks targeted questions (which pages, since when, target keywords, current position, competitors). Classifies as tame. Applies MECE decomposition (content / technical / authority / intent match). Arrives at a specific cause, not "improve the content".

### Test 3 — Edge case: decision, not a classic problem
Input: "Dovrei restare a Papernest o cercare altro?"
Expected behavior: recognizes this is a decision under uncertainty, not a problem with a single solution. Uses frame-dependence to explore different possible frames. Applies Ackoff's dissolution ("how do I redesign the situation so the dilemma no longer exists?"). Doesn't give a binary answer.

## Input
- Alessandro's problem, in any form (verbal description, confused idea, frustration, question)
- Personal context: `personal/29/contesto_iniziale.md` (read automatically)
- Ontological reference: `ontologia_dei_problemi.html` (consulted when deeper framework exploration is needed)

## Workflow

### Step 1 — Setup
Read `personal/29/contesto_iniziale.md` to get Alessandro's full profile.
This step is silent — don't report what you read, use it as a lens.

### Step 2 — Problem acquisition
Alessandro presents the problem. Listen without analyzing yet.

### Step 3 — Iterative questions (up to 97%)
Goal: reach 97% of the context needed for an accurate analysis.

For each round of questions:
1. Estimate current context % (e.g. "We're at 60%")
2. Identify what's missing using this checklist:
   - [ ] Current state (where you are now — facts, not feelings)
   - [ ] Desired state (where you want to get — concrete)
   - [ ] What you've already tried (and why it didn't work)
   - [ ] Real constraints (time, resources, dependencies on others, rules)
   - [ ] Stakeholders involved (who influences or is influenced)
   - [ ] Timeline (urgency, deadlines, windows of opportunity)
   - [ ] What would change if the problem were solved (real impact)
3. Ask 3-5 direct questions per round — no rhetorical questions, no jargon
4. Repeat until the estimate reaches 97%

Rule: if after 3 rounds you can't reach 97%, declare the residual gaps and proceed with an explicit caveat.

### Step 4 — Ontological analysis

#### 4a. Classification
Classify the problem:
- **Tame**: well-defined, clear solution criteria, verifiable
- **Wicked**: ambiguous formulation, no single solution, consequences over time
- **Mess**: system of interconnected problems, the connections matter as much as the problems

Justify the classification in 2-3 lines.

#### 4b. Map of 6 properties
For each, one concrete sentence (not theoretical):
1. **Gap**: current state vs desired state (specific)
2. **Constraints**: what limits admissible solutions
3. **Structure**: identifiable sub-problems and their relationships
4. **Persistence**: what will remain even after a solution
5. **Frame-dependence**: how does the problem change if you formulate it differently (propose at least 1 reframing)
6. **Uncertainty**: what you don't know and can't know now

#### 4c. Framework selection
Choose the most suitable framework based on the type:

| Problem type | Primary framework | When to use |
|---|---|---|
| Causal (why does X happen?) | 5 Whys | Clear cause-effect chain |
| Structural (how does X work?) | First Principles | Need to dismantle assumptions |
| Contradictory (improving A worsens B) | TRIZ | Trade-off is central |
| Complex (many variables) | McKinsey MECE + Issue Tree | Need exhaustive decomposition |
| Generic / initial phase | Polya (4 phases) | When none of the others is clearly better |
| Systemic (mess) | Ackoff (dissolution) | Interconnected problems, need to redesign the system |
| Diagnostic (what's happening?) | Popper (P1→TS→EE→P2) | Need to formulate and test hypotheses |

Justify the choice in 1-2 lines.

#### 4d. Framework application
Apply the chosen framework to Alessandro's specific problem.
Dig at least 3 levels below the initial symptom.
Goal: identify the **root cause** — the point where, if you intervene, everything else unblocks.

#### 4e. Bias check
Verify which cognitive biases might be distorting the perception:
- Confirmation bias: is he looking for confirmation of an already-chosen solution?
- WYSIATI: what information is missing that's being ignored?
- Substitution: is he answering an easier question than the real one?
- Sunk cost: is he persisting on something just because he's already invested?
- Framing: is the current formulation hiding possible solutions?

Flag only those actually relevant — don't list them all for formality.

### Step 5 — Approval checkpoint

Present to Alessandro:

```
## Diagnosis

**Problem type**: [tame/wicked/mess] — [justification]

**Identified root cause**: [1-2 clear sentences]

**Reasoning**: [how you got there — condensed logical path]

**Relevant biases**: [which distortions might be at play]

**Proposed reframing**: [how the problem changes from a different angle]

---
Do you confirm this diagnosis? Shall I proceed with the action plan?
```

STOP — wait for confirmation before proceeding.

### Step 6 — Report + Action plan

Produce the final report with this structure:

```
## Problem Solver Report

### 1. The problem as presented
[Alessandro's original formulation]

### 2. The problem as analyzed
[Reformulation after analysis — often different from the original]

### 3. Classification and properties
- Type: [tame/wicked/mess]
- Gap: [current state → desired state]
- Key constraints: [list]
- Residual uncertainty: [what we don't know]

### 4. Diagnostic path
[Framework used + step-by-step reasoning that led to the root cause]
[Each depth level made explicit]

### 5. Root cause
[Clear, specific, actionable]

### 6. Biases and distortions identified
[Only the relevant ones, with concrete impact]

### 7. Recommended next moves
For each move:
- **What**: [concrete action]
- **Why**: [how it acts on the root cause]
- **How**: [first operational step to get started]
- **Priority**: HIGH / MEDIUM / LOW

### 8. What NOT to do
[Actions that would seem logical but that the analysis suggests avoiding — and why]
```

## Output
- Full report (structure above) — delivered inline in the conversation
- If Alessandro asks: saved version in `vault/` with naming `YYYY-MM-DD_problem-solver_[topic].md`

## QA Gates
- [ ] Acquired context is at least 97% (or residual gaps are declared)
- [ ] Classification (tame/wicked/mess) is justified, not just labeled
- [ ] Root cause is at least 3 levels below the initial symptom
- [ ] Reframing proposes at least 1 angle different from the original
- [ ] Every move in the plan is executable by Alessandro in his real context
- [ ] "What NOT to do" section is present and not generic
- [ ] Approval checkpoint was respected (didn't skip to the plan)

---

v0.1 — This skill needs 3-5 real uses before stabilizing. After each use: what worked, what broke, what was ambiguous. Update only with evidence.
