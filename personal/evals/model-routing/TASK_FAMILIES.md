# Task Families

Use these families to decide model routing. Add new families only when a recurring workflow does not fit.

## 1. Skill And Project Routing

Daily examples:

- "genera scheda offerta"
- "report-brief condizionatori"
- "fix pagina revamp A2A"
- "task in study/python"

Quality weights:

- Correct route and entry point: 40
- Correct interpretation of repo rules: 25
- Asks only necessary clarification: 15
- Concise execution plan: 10
- Avoids touching unrelated files: 10

Recommended default: small/medium model if it can read `CLAUDE.md`, `CONTEXT.md`, and `personal/skills/ROUTING.md` reliably.

Escalate when: multiple projects overlap, compliance/legal constraints, hard-to-reverse decision.

## 2. SEO Content Generation

Daily examples:

- x-or-y copy
- vertical offer page sections
- scheda offerta copy
- off-page article draft

Quality weights:

- SEO intent match: 20
- Papernest terminology and tone: 20
- Factual discipline: 20
- Structure preservation: 15
- Internal linking discipline: 15
- Natural Italian: 10

Recommended default: medium/strong model for first draft, smaller model for deterministic rewrites after a strict spec.

Escalate when: sourced claims, partner/non-partner legal positioning, new page template.

## 3. HTML/CSS Surgical Editing

Daily examples:

- WordPress HTML block adjustment
- CTA block modification
- landing section cleanup

Quality weights:

- Preserves classes/IDs/scripts: 30
- Makes only requested edits: 25
- Mobile/layout risk awareness: 20
- Valid HTML/CSS: 15
- Clear diff explanation: 10

Recommended default: medium model.

Escalate when: new design pattern, visible frontend redesign, Papernest design-system gate.

## 4. SEO Audit And Page Check

Daily examples:

- page checker audit
- cannibalization/gap analysis
- heading/spam review

Quality weights:

- Evidence-backed findings: 30
- Prioritization by business risk: 20
- Primary-source fact checking: 20
- No positive confirmations counted as findings: 10
- Concrete fixes: 10
- Residual risk called out: 10

Recommended default: strong model for audits with external/source reasoning, medium model for local deterministic checks.

Escalate when: the page contains regulated pricing, current provider info, or legal claims.

## 5. Outreach And PR Discovery

Daily examples:

- topic plan
- journalist targeting
- email tier classification
- pitch drafting

Quality weights:

- Target-over-DR logic: 25
- Evidence discipline: 25
- Email tier correctness: 15
- No invented contacts: 15
- Pitch relevance: 10
- CSV/output contract: 10

Recommended default: strong model for planning and judgment, medium model for CSV cleanup and deterministic scoring.

Escalate when: discovering new people, validating contact evidence, or preparing top-tier outreach.

## 6. Report/Data Reasoning

Daily examples:

- report consultant brief
- report writer draft
- model methodology explanation
- source feasibility review

Quality weights:

- Separates calculated numbers from ideas: 30
- Source feasibility: 25
- Method clarity: 20
- Narrative pickup potential: 15
- Correct project boundaries: 10

Recommended default: strong model.

Escalate when: numbers could enter a published report. LLM must not invent them.

## 7. Code Review And Debugging

Daily examples:

- backend Flask/SQLite review
- pipeline bugfix
- tests failing
- small script changes

Quality weights:

- Finds real bugs over style nits: 30
- Reproduces or verifies: 25
- Minimal fix: 20
- Test coverage: 15
- Clear residual risk: 10

Recommended default: medium/strong model depending on blast radius.

Escalate when: auth, database writes, production backend, concurrency, or migration.

