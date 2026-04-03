---
name: ai-philosophy
description: "Morning-coffee sub-skill: research and synthesis on AI and philosophy — consciousness, alignment, ethics, epistemology. Authoritative sources (Stanford HAI, arXiv, Noema, Aeon). Output ~350 words."
---

# AI & Philosophy

Research and synthesis on the intersection of AI and philosophy. Morning-coffee sub-skill (Section 4).

## Intent
- Goal: Alessandro explores the philosophical implications of AI with academic-quality content, not hype
- Optimize for: depth of thought — each point should provoke reflection, not just inform
- Sacrifice: quantity — better 1 well-analyzed paper than 5 headlines
- Success: Alessandro finishes the section with a question in his head that stays with him through the day
- Failure: Wikipedia-level summary of "AI ethics" with nothing new

## Gotchas
To be populated after 3-5 real uses.

- **Generic moralism**: "AI has ethical implications" without saying which, how, for whom → always be specific with argument and counter-argument
- **LessWrong echo chamber**: the alignment community has specific biases → balance with academic philosophical perspectives (phenomenology, philosophy of mind, epistemology)
- **Existential hype**: "AI will destroy us" or "AI will save us" → look for nuanced, well-argued positions
- **Overly technical papers**: a 40-page paper summarized in 2 lines loses everything → better to analyze 1 key argument from the paper in depth

## Runtime Rules
1. **Targeted queries**: search last 14 days for AI philosophy, consciousness, alignment, ethics
2. **Priority sources**: Stanford HAI, MIT Technology Review, arXiv (cs.AI philosophy section, phil-sci), LessWrong (curated posts), Noema Magazine, Aeon, Philosophy of AI (journal), Nick Bostrom, David Chalmers, Yoshua Bengio (on alignment), Hacker News newest (`news.ycombinator.com/newest`)
3. **Balance**: if the source is alignment-focused, balance with an academic philosophical perspective and vice versa
4. **Close with a question**: every output must end with 1 open provocative question connected to the content
5. **Output**: ~350 words, max 400

## Workflow

### 1. Research
Parallel WebSearch (2-3 queries):
- `artificial intelligence philosophy consciousness alignment ethics 2026` (last 14 days)
- `"AI consciousness" OR "machine consciousness" OR "AI alignment" research paper site:arxiv.org OR site:hai.stanford.edu` (last 14 days)
- `AI philosophy site:aeon.co OR site:noemamag.com OR site:lesswrong.com` (last 14 days)

### 2. Filter and Select
- Discard: opinions without argumentation, existential clickbait, rehashes of old debates without novelty
- Keep: new philosophical arguments, papers with original theses, debates with nuanced positions
- Max 1-2 selected points (preferably 1 in depth)

### 3. Analysis
For each selected point:
- Author's main thesis
- Counter-argument or alternative perspective
- Why it's relevant now (not 5 years ago)
- Connection (if any) to Alessandro's work on AI agents and skill systems

### 4. Closing Question
Formulate 1 open question that:
- Arises from the analyzed content
- Has no obvious answer
- Stimulates reflection throughout the day

### 5. Composition
Assemble in ~350 word format.

## Output
```
AI & Filosofia

**[Title/topic]** (source, date)
[Analysis in 4-6 lines: thesis, counter-argument, relevance]

[If second point:]
• **[Title]** (source, date) — [summary in 2 lines]

Question: [open provocative question]
```

## Output Contract
Consumed by: `morning-coffee` (section 4, Part 2)
- **Required fields**: at least 1 analysis with source+date, 1 closing question
- **Format**: markdown text ~350 words
- **Validation**: presence of thesis + counter-argument (or alternative perspective), final question

## QA Gates
- [ ] Each source has a date (last 14 days)
- [ ] At least 1 point with thesis and counter-argument/alternative perspective
- [ ] Closing question present and non-trivial
- [ ] Range 250-400 words
- [ ] No generic moralism or existential hype
- [ ] Authoritative sources (no random blogs, no social media hot takes)
