---
name: morning-coffee
description: "Daily briefing in 2 parts via Claude Code. Part 1: work report + architecture + SEO. Part 2: AI & philosophy + AI & neuroscience + AI breakthroughs + daily recap. ~14 min total. Keywords: coffee, report, buongiorno, mattina, briefing."
---

# Morning Coffee

Full daily briefing in 2 parts. Activates when Alessandro asks for the briefing (from Claude Code app on phone or desktop).

## Intent
- Goal: In ~14 minutes of reading (7 sections x 2 min), Alessandro has a complete picture of: work, architecture, SEO, AI+philosophy, AI+neuroscience, AI breakthroughs, and daily plan
- Optimize for: calibrated depth — each section must deliver insight he wouldn't find by scrolling on his own
- Sacrifice: extreme brevity — this is read calmly, not skimmed
- Success: Alessandro finishes his coffee knowing what to do AND having learned something substantial in each area
- Failure: shallow sections with recycled Google News headlines, or wall of text with no structure

## Gotchas
To be populated after 3-5 real uses.

- **Newsletter risk**: the report becomes formulaic and predictable after 1 week → vary structure, tone, focus for each section
- **Stale sources**: article from 3 weeks ago passed off as "current update" → ALWAYS verify publication date, include only content from the last 3-7 days
- **Shallow from volume**: 7 sections tempt filling everything → better 1 deep insight per section than 5 generic bullets
- **Disconnected sections**: each section lives in isolation → look for cross-section connections (e.g. neuroscience paper that impacts how to structure skills)
- **Obvious work report**: telling him things he already knows → focus on emerging patterns, cross-project connections, forgotten items
- **Non-authoritative sources**: random blogs on AI/philosophy → prioritize papers, institutions, recognized authors (see per-section source lists)
- **Wall of text**: 2100+ words in a single output → split into 2 separate parts

## Runtime Rules
1. **Mandatory context scan**: `git log --oneline -30` + recently modified files for the work report
2. **2 minutes per section**: ~300-400 words per section. Don't exceed, don't cut below 250
3. **Sources with dates**: every cited news/paper/article must have publication date in parentheses. If you can't find the date, don't include it
4. **Delivery in 2 parts**: direct output in Claude Code. Part 1 (sections 1-2-3), then ask "continue?" and Part 2 (sections 4-5-6-7)
5. **Parallel search**: launch WebSearches for sections 3-6 in parallel for speed
   - **Hacker News** (`news.ycombinator.com/newest`) as a cross-cutting source: always check for relevant signals on architecture, AI, and tech trends
6. **Tone**: informed colleague giving you the rundown, not a newsletter. Direct, with opinion when warranted
7. **If a topic is dry**: better 1 deep insight with analysis than filler. If there's truly nothing, say so in 1 line and expand another section
8. **Links to sources**: include URLs when possible, especially for papers and articles

## Input
Direct request from Alessandro in Claude Code (phone or desktop app). Triggers: "coffee", "briefing", "buongiorno", or direct skill invocation.

## Workflow

### 1. Context Scan (for Sections 1 and 7)
- `git log --oneline -30` — recent activity
- Glob recently modified files in the last 48-72h across active projects
- Check `.tmp/` of active projects for in-progress work
- Read memory files for persistent context
- Read SPEC.md/CLAUDE.md of projects with recent activity
- Identify: emerging patterns, recently implemented ideas, logical next steps

### 2. Parallel Sub-Skills (for Sections 2-6)
Each informational section has a dedicated sub-skill with its own queries, sources, and filters.
Run all 5 sub-skills in parallel:

| Section | Sub-skill | Path |
|---|---|---|
| 2. Architecture | `arch-digest` | `morning-coffee/arch-digest/SKILL.md` |
| 3. SEO | `seo-digest` | `morning-coffee/seo-digest/SKILL.md` |
| 4. AI & Philosophy | `ai-philosophy` | `morning-coffee/ai-philosophy/SKILL.md` |
| 5. AI & Neuroscience | `ai-neuroscience` | `morning-coffee/ai-neuroscience/SKILL.md` |
| 6. AI Breakthroughs | `ai-breakthroughs` | `morning-coffee/ai-breakthroughs/SKILL.md` |

Each sub-skill produces ~350 words with verified sources. The orchestrator (this skill) assembles the outputs.

### 3. Local Section Composition

**Section 1 — Report Lavoro** (~350 words) — composed directly by the orchestrator
- What was done in the last 2-3 days (based on real git log)
- Recently implemented ideas: what works, what needs refinement
- Emerging patterns in the work (cross-project connections)
- Concrete next steps for today/this week

**Sections 2-6** — output from respective sub-skills (see table above)

**Section 7 — Recap Giornata** (~200 words) — composed by the orchestrator after receiving all outputs
- Prioritized list of what to do today (based on work report + context)
- Study plan exercise of the day (if active)
- 1 action linked to something read in previous sections
- Brief motivational close (1 line, not cringe)

### 4. Delivery in 2 Parts
Direct output in Claude Code (no Telegram). Split in 2 parts for phone readability:

**Part 1**: Section 1 (Report) + Section 2 (Architecture) + Section 3 (SEO)
→ After Part 1, ask: "Continue with Part 2?"

**Part 2**: Section 4 (AI & Philosophy) + Section 5 (AI & Neuroscience) + Section 6 (AI Breakthroughs) + Section 7 (Recap)

## Output

### Part 1 Format

```
Buongiorno!

Report Lavoro
[structured content, 300-400 words]

---

Architettura & Workflow
[structured content, 300-400 words]

---

SEO Updates
[structured content, 300-400 words]
```

### Part 2 Format

```
AI & Filosofia
[structured content, 300-400 words]

---

AI & Neuroscienze
[structured content, 300-400 words]

---

Scoperte AI
[structured content, 300-400 words]

---

Recap Giornata
[prioritized list, 150-200 words]
```

### Format rules
- Sub-structure with bullets and bold for scannability
- Separate sections with `---` for visual clarity
- Each cited source: **[Title]** (date) — [insight in 1 line] + URL if available
- Emoji only as section separators, not in text
- Standard markdown (works well on Claude Code app)

## QA Gates
- [ ] Each section respects the 250-400 word range (section 7: 150-200)
- [ ] Each source has a verified publication date (last 7-14 days)
- [ ] Work report based on real git log, not assumptions
- [ ] Sections 2-6 each have at least 1 authoritative source with URL
- [ ] No recycled news from the previous day (if memory is available)
- [ ] Architecture section connected to Alessandro's spec-driven workflow
- [ ] SEO section filtered for Italian energy market relevance
- [ ] Daily recap with concrete, prioritized actions
- [ ] Delivery in 2 parts with a pause between them
- [ ] Tone: informed colleague, not corporate newsletter
