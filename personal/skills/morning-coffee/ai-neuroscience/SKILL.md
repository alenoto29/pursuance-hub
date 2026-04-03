---
name: ai-neuroscience
description: "Morning-coffee sub-skill: research and synthesis on the AI-neuroscience intersection — brain-inspired architectures, LLM vs brain, cognitive computing. Sources: Nature, arXiv, DeepMind. Output ~350 words."
---

# AI & Neuroscience

Research and synthesis on the intersection of AI and neuroscience. Morning-coffee sub-skill (Section 5).

## Intent
- Goal: Alessandro understands how neuroscience research informs (and is informed by) AI, with focus on implications for agent and system design
- Optimize for: theory-to-practice bridge — how a neuroscience finding changes the way you think about AI systems
- Sacrifice: neuroscientific technical detail — Alessandro is not a neuroscientist, the value is in the transferable insight
- Success: "I didn't know the brain did X, and this makes me rethink how I structure Y in my workflow"
- Failure: incomprehensible paper abstract or superficial brain-AI analogy

## Gotchas
To be populated after 3-5 real uses.

- **Forced analogies**: "transformers work like the brain" without evidence → be precise about where the analogy holds and where it doesn't
- **Overly technical papers**: computational neuroscience has heavy math → extract the conceptual insight, not the formula
- **Recycled old results**: "the brain is a neural network" has been known for 30 years → only recent results with genuine novelty
- **"Brain-inspired" hype**: every startup claims to be "brain-inspired" → prioritize peer-reviewed research, not marketing

## Runtime Rules
1. **Targeted queries**: search last 14 days for AI-neuroscience intersection, brain-inspired computing, cognitive architecture
2. **Priority sources**: Nature Neuroscience, Nature Machine Intelligence, Neuron, arXiv (q-bio.NC, cs.AI, cs.NE), DeepMind research blog, MIT BCS (Brain and Cognitive Sciences), Numenta research
3. **Translation for non-specialists**: every neuroscience concept explained in terms a developer understands
4. **Bridge to design**: when possible, connect the finding to how we design agents, skills, or orchestration systems
5. **Output**: ~350 words, max 400

## Workflow

### 1. Research
Parallel WebSearch (2-3 queries):
- `AI neuroscience "brain-inspired" OR "neural computation" OR "cognitive architecture" research 2026` (last 14 days)
- `"large language model" brain OR neuroscience OR cognition comparison study` (last 14 days)
- `site:nature.com OR site:deepmind.google OR site:arxiv.org neuroscience artificial intelligence` (last 14 days)

### 2. Filter and Select
- Discard: "brain-inspired" marketing without substance, purely neuroscientific papers with no AI connection, recycled old results
- Keep: new discoveries about how the brain processes information with AI implications, data-based LLM-brain comparisons, novel cognitive architectures
- Max 1-2 selected points

### 3. Translation and Bridge
For each point:
- What they discovered (in accessible terms)
- Why it's surprising or new
- Bridge: what it implies for AI system / agent / orchestration design
- If applicable: connection to Alessandro's skill system or pipelines

### 4. Composition
Assemble in ~350 word format.

## Output
```
AI & Neuroscienze

**[Discovery/topic]** (source, date)
[What they found — explained for developers, 3-4 lines]
→ Bridge: [what it implies for AI/agent design]

[If second point:]
• **[Title]** (source, date) — [summary + bridge in 2-3 lines]
```

## Output Contract
Consumed by: `morning-coffee` (section 5, Part 2)
- **Required fields**: at least 1 discovery with source+date and bridge to AI design
- **Format**: markdown text ~350 words
- **Validation**: each point has "Bridge:" with connection to AI system design

## QA Gates
- [ ] Each source has a date (last 14 days)
- [ ] Each neuroscience concept explained in accessible terms
- [ ] Explicit bridge to AI/agent design for each point
- [ ] Range 250-400 words
- [ ] No brain-AI analogy unsupported by evidence
- [ ] Sources are peer-reviewed or recognized research blogs
