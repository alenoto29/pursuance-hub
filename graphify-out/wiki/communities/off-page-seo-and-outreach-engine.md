# Off-Page SEO & Outreach Engine

**Cohesion:** 0.15 | **Nodes:** 20

## Nodes

- **Off-Page CLAUDE.md**  
  
- **DOCX Output (Off-Page Article)**  
  
- **link_pool.md (Internal Link Pool)**  
  
- **Teresa Monaco (Outreach Author Persona)**  
  
- **Outreach Engine CLAUDE.md**  
  
- **Topic-Publisher-Journalist Knowledge Graph**  
  
- **Outreach Strategy: Exclusivity**  
  
- **Outreach Strategy: Newsjacking**  
  
- **Rationale: 2-Step Email Pitch Design**  
  
- **validate_planner_output.py (QA Gate)**  
  
- **Outreach Publishers CLAUDE.md**  
  
- **Outreach Dashboard (6-Tab SPA)**  
  
- **data.json (Outreach Publisher DB)**  
  
- **graph.json (Outreach Publisher Graph)**  
  
- **Outreach Publishers Pipeline (normalize → enrich → graph)**  
  
- **Rationale: NetworkX over Neo4j**  
  
- **Rationale: SQLite over JSON files (Outreach v2)**  
  
- **Outreach Publishers SPEC v2**  
  
- **Skill: off-page-skill (Article Generator)**  
  
- **Skill: outreach-planner**  
  

## Internal Edges

- Off-Page CLAUDE.md **—references→** Skill: off-page-skill (Article Generator) [EXTRACTED]
- Skill: off-page-skill (Article Generator) **—references→** Teresa Monaco (Outreach Author Persona) [EXTRACTED]
- Skill: off-page-skill (Article Generator) **—implements→** DOCX Output (Off-Page Article) [EXTRACTED]
- Skill: off-page-skill (Article Generator) **—references→** link_pool.md (Internal Link Pool) [EXTRACTED]
- Skill: off-page-skill (Article Generator) **—semantically_similar_to→** Skill: outreach-planner [INFERRED]
- Teresa Monaco (Outreach Author Persona) **—references→** Skill: outreach-planner [INFERRED]
- link_pool.md (Internal Link Pool) **—semantically_similar_to→** data.json (Outreach Publisher DB) [INFERRED]
- Outreach Engine CLAUDE.md **—implements→** Topic-Publisher-Journalist Knowledge Graph [EXTRACTED]
- Outreach Engine CLAUDE.md **—references→** data.json (Outreach Publisher DB) [EXTRACTED]
- Outreach Engine CLAUDE.md **—references→** Outreach Publishers CLAUDE.md [EXTRACTED]
- Topic-Publisher-Journalist Knowledge Graph **—calls→** Outreach Publishers Pipeline (normalize → enrich → graph) [EXTRACTED]
- Topic-Publisher-Journalist Knowledge Graph **—rationale_for→** Rationale: NetworkX over Neo4j [EXTRACTED]
- Outreach Publishers CLAUDE.md **—references→** Outreach Publishers SPEC v2 [EXTRACTED]
- Outreach Publishers CLAUDE.md **—implements→** Outreach Publishers Pipeline (normalize → enrich → graph) [EXTRACTED]
- Outreach Publishers CLAUDE.md **—references→** Outreach Dashboard (6-Tab SPA) [EXTRACTED]
- Outreach Publishers CLAUDE.md **—references→** data.json (Outreach Publisher DB) [EXTRACTED]
- Outreach Publishers CLAUDE.md **—references→** graph.json (Outreach Publisher Graph) [EXTRACTED]
- Outreach Publishers CLAUDE.md **—references→** Skill: outreach-planner [EXTRACTED]
- Outreach Publishers SPEC v2 **—implements→** Outreach Publishers Pipeline (normalize → enrich → graph) [EXTRACTED]
- Outreach Publishers SPEC v2 **—rationale_for→** Rationale: SQLite over JSON files (Outreach v2) [EXTRACTED]

[← Back to index](../index.md)