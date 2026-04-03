---
name: seo-digest
description: "Morning-coffee sub-skill: research and synthesis on SEO updates, algorithm changes, AI Overview, best practices. Filter: Italian energy market (papernest.it). Output ~350 words with authoritative sources."
---

# SEO Digest

Research and synthesis on SEO and search updates. Morning-coffee sub-skill (Section 3).

## Intent
- Goal: Alessandro knows what changed in the SEO world and what it means for papernest.it (Italian energy market)
- Optimize for: actionability — every update must have a "what you do with this info"
- Sacrifice: global coverage — only what impacts his work (Italian SERPs, energy, informational content)
- Success: Alessandro identifies 1 concrete SEO action to take or monitor
- Failure: list of Google updates that change nothing in his work

## Gotchas
To be populated after 3-5 real uses.

- **Irrelevant updates**: Google makes continuous updates, most don't impact informational energy sites → filter by vertical
- **Volatility panic**: normal SERP fluctuations passed off as "updates" → distinguish between Google-confirmed updates and community speculation
- **AI Overview hype**: every week someone says "SEO is dead" → focus on concrete data, not opinions
- **US vs IT market**: most SEO news is US-centric → translate the impact for the Italian market

## Runtime Rules
1. **Targeted queries**: search last 7 days for algorithm updates, AI Overview, search trends
2. **Priority sources**: Search Engine Land, Search Engine Journal, Ahrefs Blog, Google Search Central Blog, Barry Schwartz (SE Roundtable), Lily Ray, Glenn Gabe
3. **Vertical filter**: every piece of news passes the test "does this impact an informational energy site in Italy?"
4. **Distinguish confirmed vs speculation**: explicitly flag whether an update is Google-confirmed or a community observation
5. **Output**: ~350 words, max 400

## Workflow

### 1. Research
Parallel WebSearch (2-3 queries):
- `Google algorithm update OR "core update" OR "spam update" OR "search update" 2026` (last 7 days)
- `"AI overview" OR "search generative experience" OR SGE update impact` (last 7 days)
- `SEO news site:searchengineland.com OR site:searchenginejournal.com OR site:ahrefs.com/blog` (last 7 days)

### 2. Filter and Select
- Discard: updates impacting only e-commerce/local/video, speculation without data, opinions without sources
- Keep: confirmed updates, AI Overview changes, new best practices for informational content
- Max 2-3 selected points

### 3. Translation for IT Energy Market
For each point:
- Specific impact on papernest.it: energy offer pages, informational content, Italian SERPs
- Concrete action (if applicable): what to monitor in GSC/Ahrefs, what to change in strategy

### 4. Composition
Assemble in ~350 word format.

## Output
```
SEO Updates

• **[Update/news]** (source, date) — [confirmed/observed]
  [What changed in 1-2 lines]
  → papernest impact: [specific to IT energy market]
  → Action: [what to do/monitor]

• **[Update/news]** (source, date) — [confirmed/observed]
  [What changed in 1-2 lines]
  → papernest impact: [specific]
```

## Output Contract
Consumed by: `morning-coffee` (section 3, Part 1)
- **Required fields**: at least 1 update with source, date, impact, and status (confirmed/observed)
- **Format**: markdown text ~350 words
- **Validation**: each point has impact translated for IT energy market

## QA Gates
- [ ] Each source has a date (last 7 days)
- [ ] Each update flagged as "Google confirmed" or "community observation"
- [ ] Impact translated for papernest.it / Italian energy market
- [ ] Range 250-400 words
- [ ] No "SEO is dead" or unjustified panic
