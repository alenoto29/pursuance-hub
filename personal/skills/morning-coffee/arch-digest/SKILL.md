---
name: arch-digest
description: "Morning-coffee sub-skill: research and synthesis on spec-driven architecture, agentic patterns, AI orchestration. Output ~350 words with authoritative sources and applications to Alessandro's workflow."
---

# Arch Digest

Research and synthesis on spec-driven architecture and agentic design patterns. Morning-coffee sub-skill (Section 2).

## Intent
- Goal: find recent developments in spec-driven architecture and agentic patterns that Alessandro can apply to his workflow
- Optimize for: direct applicability — every point must have a "how this applies to your work"
- Sacrifice: academic completeness — better 1-2 actionable insights than a literature survey
- Success: Alessandro reads it and thinks "I can use this in the next skill/pipeline"
- Failure: list of abstract papers with no connection to his workflow

## Gotchas
To be populated after 3-5 real uses.

- **Abstractionism**: article on "agentic architecture" too generic → filter for concrete implementations with code or workflow examples
- **Hype cycle**: new tool/framework every week → prioritize stable patterns and architectural approaches, not the tool of the day
- **Workflow disconnect**: interesting insight but not applicable → every point MUST have an explicit connection to the skill/pipeline/L4 system

## Runtime Rules
1. **Targeted queries**: search developments from the last 7-14 days on spec-driven development, agentic patterns, AI orchestration
2. **Priority sources**: Simon Willison blog, Anthropic engineering blog, LangChain/LangGraph blog, arXiv (cs.SE, cs.AI), Latent Space podcast/blog, Hacker News newest (`news.ycombinator.com/newest`)
3. **Applicability filter**: for each result ask "can Alessandro use this in his skill system, L4 pipelines, or agent orchestration?"
4. **Study plan**: if `study/architettura/PIANO.md` is active, connect results to the current day/week exercise
5. **Output**: ~350 words, max 400. Structure: insight → what it is → how it applies

## Workflow

### 1. Research
Parallel WebSearch (2-3 queries):
- `"spec driven" OR "specification driven" development AI agent workflow 2026` (last 14 days)
- `"agentic design patterns" OR "AI orchestration" OR "agent pipeline" implementation` (last 14 days)
- `site:simonwillison.net OR site:anthropic.com/research OR site:blog.langchain.dev agent architecture` (last 14 days)

### 2. Filter and Select
- Discard: articles without concrete implementation, hype without substance, tool announcements without patterns
- Keep: new architectural patterns, orchestration approaches, lessons learned from real implementations
- Max 2-3 selected points

### 3. Workflow Connection
For each selected point:
- Check if it's relevant to: skill system (SKILL.md anatomy), L4 pipelines (pipeline/fan-out/gate), output contracts, agent orchestration
- Write the explicit connection: "This applies to [specific aspect] of your workflow because..."

### 4. Study Plan (if active)
- Read `study/architettura/PIANO.md`
- Calculate current week/day
- Connect at least 1 result to the week's exercise or topic

### 5. Composition
Assemble in ~350 word format with bullet structure.

## Output
```
Architettura & Workflow

• **[Title/concept]** (source, date)
  [What it is in 1-2 lines]
  → How it applies: [specific workflow connection]

• **[Title/concept]** (source, date)
  [What it is in 1-2 lines]
  → How it applies: [specific workflow connection]

Study plan: [exercise/topic of the day with link]
```

## Output Contract
Consumed by: `morning-coffee` (section 2, Part 1)
- **Required fields**: at least 1 insight with source, date, and workflow connection
- **Format**: markdown text ~350 words
- **Validation**: each point has "How it applies:" with specific reference to skill system or pipelines

## QA Gates
- [ ] Each source has a publication date (last 14 days)
- [ ] Each point has an explicit connection to Alessandro's workflow
- [ ] Range 250-400 words
- [ ] No tool/framework recommended without explaining the underlying pattern
- [ ] If study plan is active → connection present
