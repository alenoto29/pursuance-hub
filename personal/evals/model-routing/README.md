# Model Routing Evals

Purpose: decide which model to use for each recurring Alessandro workflow, using real work-shaped tasks instead of generic benchmarks.

This is a two-way-door system: keep it small, run it often, update the routing when evidence changes.

## What This Measures

The eval suite ranks models by task family, not globally.

Core dimensions:

- **Correctness**: follows the task contract, preserves facts, avoids invented claims.
- **Domain judgment**: uses Papernest/SEO/energy terminology correctly.
- **Surgical behavior**: changes only what was requested.
- **Format reliability**: returns the exact required output shape.
- **Cost and speed**: token usage, wall time, retries, and manual correction effort.

## What This Does Not Measure

- Generic reasoning benchmarks.
- One-off "which model feels smarter" impressions.
- Exact provider pricing unless a current source is attached to the result.
- Model quality forever. Re-run when models, prompts, or workflows change.

## Decision Rule

For each task family, pick the cheapest/fastest model that clears the quality floor.

Default quality floor:

- Overall score >= 80/100.
- No critical failure.
- Format score >= 4/5.
- Human correction time <= 10 minutes for production workflows.

Escalate to a stronger model when:

- The task is ambiguous or high-risk.
- It touches legal/compliance, live backend, hard-to-reverse architecture, or sourced report numbers.
- The cheaper model fails the same family twice in the last 5 runs.

## Directory

- `TASK_FAMILIES.md`: canonical task families and scoring weights.
- `RUNBOOK.md`: how to run a comparable model test.
- `RESULT_TEMPLATE.md`: required report for each run.
- `cases/`: fixed eval cases.
- `results/`: model run reports.

## Current Seed Cases

Start with 6 cases:

1. `skill-routing.md`: choose the right skill/project entry point from a user request.
2. `html-surgical-edit.md`: edit Papernest-like HTML without breaking structure.
3. `seo-page-audit.md`: produce prioritized findings with evidence.
4. `outreach-topic-plan.md`: plan journalist discovery without inventing contacts.
5. `report-analysis-guard.md`: distinguish report ideas from calculated numbers.
6. `code-review-bughunt.md`: review a small backend diff for real risks.

Add cases only when they represent work Alessandro actually repeats.

