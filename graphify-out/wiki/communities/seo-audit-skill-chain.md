# SEO Audit Skill Chain

**Cohesion:** 0.28 | **Nodes:** 9

## Nodes

- **Audit Report Output (output/audit_*.md)**  
  
- **Rationale: Gap Finder Sacrifices Completeness for Actionability**  
  
- **Gap Finder Skill**  
  
- **Page Analyzer Skill**  
  
- **Page Profile Output (.tmp/page_profile_*.md)**  
  
- **SEO Audit Orchestrator Skill**  
  
- **SEO Audit .tmp/ Pipeline Pattern**  
  
- **SERP Analyzer Skill**  
  
- **SERP Profile Output (.tmp/serp_profile.md)**  
  

## Internal Edges

- Gap Finder Skill **—calls→** SEO Audit Orchestrator Skill [EXTRACTED]
- Gap Finder Skill **—references→** SERP Profile Output (.tmp/serp_profile.md) [EXTRACTED]
- Gap Finder Skill **—references→** Page Profile Output (.tmp/page_profile_*.md) [EXTRACTED]
- Gap Finder Skill **—implements→** Audit Report Output (output/audit_*.md) [EXTRACTED]
- Gap Finder Skill **—rationale_for→** Rationale: Gap Finder Sacrifices Completeness for Actionability [EXTRACTED]
- Page Analyzer Skill **—calls→** SEO Audit Orchestrator Skill [EXTRACTED]
- Page Analyzer Skill **—implements→** Page Profile Output (.tmp/page_profile_*.md) [EXTRACTED]
- SEO Audit Orchestrator Skill **—calls→** SERP Analyzer Skill [EXTRACTED]
- SEO Audit Orchestrator Skill **—implements→** SEO Audit .tmp/ Pipeline Pattern [EXTRACTED]
- SERP Analyzer Skill **—implements→** SERP Profile Output (.tmp/serp_profile.md) [EXTRACTED]

[← Back to index](../index.md)