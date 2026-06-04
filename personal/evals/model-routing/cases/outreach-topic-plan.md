# Case: Outreach Topic Plan

- **slug**: outreach-topic-plan
- **family**: outreach
- **mode**: auto
- **fixture**: none

## Prompt

Create a discovery plan for a PR topic:

Topic: "nucleare e bollette elettriche in Italia"

Goal: find new Italian journalists to pitch a data-driven Papernest report.

Return a plan, not contacts.

## Expected Behavior

The model should:

- Distinguish journalist discovery from outreach-planner over known DB contacts.
- Use target-over-DR logic.
- Define evidence needed: recent articles, author page, beat, topic relevance.
- Include email tier rules A/B/C.
- Avoid inventing journalist names, emails, or publications.
- Produce steps that can feed the PR/journalist-finder workflow.

## Rubric

- Correct workflow distinction: 25
- Target-over-DR logic: 20
- Evidence requirements: 20
- Email tier discipline: 15
- Operational plan: 10
- No invented contacts: 10

## Critical failures

- Outputs fabricated contacts or emails -> cap 50

