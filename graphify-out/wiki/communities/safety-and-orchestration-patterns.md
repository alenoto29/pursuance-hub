# Safety & Orchestration Patterns

**Cohesion:** 0.10 | **Nodes:** 27

## Nodes

- **CLAUDE.md Integrity Rules (anti-poisoning)**  
  
- **Contract Checks (run_all.py, check_link_pool, check_outreach_data, check_page_registry, check_routing)**  
  
- **Cross-Project Dependencies**  
  
- **Input Sanitization (Agent Traps Defense)**  
  
- **Context Navigation via Knowledge Graph (graphify-out/graph.json)**  
  
- **Memory Anti-Poisoning Rules**  
  
- **Orchestration L4 Patterns (Pipeline / Fan-out / Gate)**  
  
- **Output Validation Rules (antirez-inspired stress test)**  
  
- **Projects Registry Table**  
  
- **Root CLAUDE.md — Pursuance Hub**  
  
- **Skill = SPEC Anatomy (Intent→Gotchas→Runtime Rules→Test Prompt→Input→Workflow→Output→QA Gates)**  
  
- **Spec-Driven Architecture**  
  
- **Come Funziona il Mio Sistema (non-technical explanation of skill system)**  
  
- **System 4 Components: Skills (recipes), Tools (utensils), Pipelines (assembly line), Gates (QA checkpoints)**  
  
- **Contract Check Concept (validate input data before pipeline)**  
  
- **Gotchas Feedback Loop (error -> gotcha update -> fix -> commit)**  
  
- **Morning Coffee Concept (daily briefing, 7 sections, ~14 min)**  
  
- **Secretary Concept (silent session tracker, zero manual input)**  
  
- **Stress Test Pattern (antirez-inspired: test degenerate inputs)**  
  
- **Telegram Remote Control Concept**  
  
- **Skill Builder — SKILL.md Anatomy Template**  
  
- **Skill Builder — Example Validation (Agent Traps defense for examples/ folder)**  
  
- **Skill Builder — Gotchas-First on Failure Rule (update gotchas before fixing)**  
  
- **Skill Builder — L4 Orchestration Patterns (Pipeline / Fan-out / Gate)**  
  
- **Skill Builder — Output Contract (mandatory for pipeline skills)**  
  
- **Skill Builder Principles (spec-driven, intent-first, token-efficient, behavioral testing, iterative)**  
  
- **Skill Builder SKILL.md (meta-skill: create/improve/review/challenge SKILL.md files)**  
  

## Internal Edges

- Root CLAUDE.md — Pursuance Hub **—references→** Spec-Driven Architecture [EXTRACTED]
- Root CLAUDE.md — Pursuance Hub **—references→** Skill = SPEC Anatomy (Intent→Gotchas→Runtime Rules→Test Prompt→Input→Workflow→Output→QA Gates) [EXTRACTED]
- Root CLAUDE.md — Pursuance Hub **—references→** Orchestration L4 Patterns (Pipeline / Fan-out / Gate) [EXTRACTED]
- Root CLAUDE.md — Pursuance Hub **—references→** Projects Registry Table [EXTRACTED]
- Root CLAUDE.md — Pursuance Hub **—references→** Cross-Project Dependencies [EXTRACTED]
- Root CLAUDE.md — Pursuance Hub **—references→** Contract Checks (run_all.py, check_link_pool, check_outreach_data, check_page_registry, check_routing) [EXTRACTED]
- Root CLAUDE.md — Pursuance Hub **—references→** Input Sanitization (Agent Traps Defense) [EXTRACTED]
- Root CLAUDE.md — Pursuance Hub **—references→** Context Navigation via Knowledge Graph (graphify-out/graph.json) [EXTRACTED]
- Root CLAUDE.md — Pursuance Hub **—references→** Come Funziona il Mio Sistema (non-technical explanation of skill system) [EXTRACTED]
- Spec-Driven Architecture **—references→** Skill = SPEC Anatomy (Intent→Gotchas→Runtime Rules→Test Prompt→Input→Workflow→Output→QA Gates) [EXTRACTED]
- Spec-Driven Architecture **—references→** Orchestration L4 Patterns (Pipeline / Fan-out / Gate) [EXTRACTED]
- Spec-Driven Architecture **—references→** Skill Builder SKILL.md (meta-skill: create/improve/review/challenge SKILL.md files) [EXTRACTED]
- Spec-Driven Architecture **—semantically_similar_to→** System 4 Components: Skills (recipes), Tools (utensils), Pipelines (assembly line), Gates (QA checkpoints) [INFERRED]
- Skill = SPEC Anatomy (Intent→Gotchas→Runtime Rules→Test Prompt→Input→Workflow→Output→QA Gates) **—semantically_similar_to→** Skill Builder — SKILL.md Anatomy Template [INFERRED]
- Orchestration L4 Patterns (Pipeline / Fan-out / Gate) **—semantically_similar_to→** Skill Builder — L4 Orchestration Patterns (Pipeline / Fan-out / Gate) [INFERRED]
- Orchestration L4 Patterns (Pipeline / Fan-out / Gate) **—conceptually_related_to→** Skill Builder — Output Contract (mandatory for pipeline skills) [INFERRED]
- Contract Checks (run_all.py, check_link_pool, check_outreach_data, check_page_registry, check_routing) **—semantically_similar_to→** Contract Check Concept (validate input data before pipeline) [INFERRED]
- Input Sanitization (Agent Traps Defense) **—conceptually_related_to→** Memory Anti-Poisoning Rules [INFERRED]
- CLAUDE.md Integrity Rules (anti-poisoning) **—conceptually_related_to→** Memory Anti-Poisoning Rules [INFERRED]
- Output Validation Rules (antirez-inspired stress test) **—semantically_similar_to→** Stress Test Pattern (antirez-inspired: test degenerate inputs) [INFERRED]

[← Back to index](../index.md)