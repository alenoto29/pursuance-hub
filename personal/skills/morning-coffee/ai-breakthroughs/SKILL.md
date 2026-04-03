---
name: ai-breakthroughs
description: "Morning-coffee sub-skill: research and synthesis on major AI breakthroughs — new models, benchmarks, emergent capabilities. Focus on real innovation and technical depth, no hype. Sources: arXiv, official labs. Output ~350 words."
---

# AI Breakthroughs

Research and synthesis on recent and significant AI breakthroughs. Morning-coffee sub-skill (Section 6).

## Intent
- Goal: Alessandro knows the most significant AI breakthroughs of the week, with focus on real innovation and technical depth
- Optimize for: signal over noise — only breakthroughs that change something, not marketing announcements
- Sacrifice: complete coverage — better 1 well-analyzed breakthrough than 5 headlines
- Success: Alessandro understands what was discovered, why it's significant, and what the implications are
- Failure: list of "X releases new model" without technical analysis

## Gotchas
To be populated after 3-5 real uses.

- **Announcement hype**: every lab announces "the most powerful model ever" → look at benchmarks, papers, limitations
- **Benchmark gaming**: SOTA on benchmark X doesn't mean real breakthrough → look for qualitative emergent capabilities, not just numbers
- **Marketing vs research**: corporate blog post ≠ peer-reviewed paper → prioritize papers with methodology and replicable results
- **Recency bias**: a 2-day-old discovery seems more important than a 2-week-old one → evaluate by real impact, not novelty
- **Excluded complexity**: oversimplifying a complex technical result → preserve the complexity that makes the discovery significant

## Runtime Rules
1. **Targeted queries**: search last 7 days for AI breakthroughs, new models, emergent capabilities
2. **Priority sources**: arXiv (cs.AI, cs.LG, cs.CL, cs.CV), Google DeepMind blog, OpenAI research, Anthropic research, Meta AI (FAIR), Papers With Code, Hugging Face blog, Hacker News newest (`news.ycombinator.com/newest`)
3. **Credibility hierarchy**: arXiv paper > lab research blog > journalistic coverage > social media tweet/post
4. **Accessible technical analysis**: explain technical complexity so a non-ML developer understands, without trivializing
5. **Concrete implications**: for each discovery, "what this means in practice" — for the industry, for his workflow, for the future
6. **Output**: ~350 words, max 400

## Workflow

### 1. Research
Parallel WebSearch (2-3 queries):
- `AI breakthrough OR "state of the art" OR "new model" research paper 2026` (last 7 days)
- `site:arxiv.org "artificial intelligence" OR "machine learning" OR "language model" breakthrough` (last 7 days)
- `AI announcement OR release OR research site:deepmind.google OR site:openai.com OR site:anthropic.com OR site:ai.meta.com` (last 7 days)

### 2. Filter and Select
- Discard: marketing announcements without papers, incremental benchmark improvements (<5%), minor models without architectural novelty
- Keep: new emergent capabilities, architectural breakthroughs, results that change previous assumptions, new scaling laws
- Max 1-2 selected discoveries (prioritize quality)

### 3. Technical Analysis
For each discovery:
- **What**: accessible but not trivialized description
- **Why it's significant**: what changes compared to previous state of the art
- **How it works**: technical intuition (not formula, but mechanism)
- **Limitations**: what it CANNOT do, where it fails
- **Implications**: what it means for the industry and for Alessandro's work

### 4. Composition
Assemble in ~350 word format.

## Output
```
Scoperte AI

**[Discovery/model name]** (lab, date) — [paper link if available]
[What it is — accessible explanation, 3-4 lines]
[Why it's significant — 2-3 lines]
[Limitations — 1-2 lines]
→ Implications: [what changes in practice]

[If second discovery:]
• **[Name]** (lab, date) — [summary + significance in 3-4 lines]
```

## Output Contract
Consumed by: `morning-coffee` (section 6, Part 2)
- **Required fields**: at least 1 discovery with lab+date, explanation, significance, and implications
- **Format**: markdown text ~350 words
- **Validation**: each discovery has a paper/official announcement as source (no speculation)

## QA Gates
- [ ] Each discovery has a primary source (paper or official lab announcement)
- [ ] Publication date verified (last 7 days)
- [ ] Technical explanation accessible but not trivialized
- [ ] Limitations mentioned (not just hype)
- [ ] Concrete implications present
- [ ] Range 250-400 words
- [ ] No marketing announcement passed off as breakthrough
