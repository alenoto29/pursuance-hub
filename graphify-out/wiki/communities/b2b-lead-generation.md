# B2B Lead Generation

**Cohesion:** 0.22 | **Nodes:** 11

## Nodes

- **B2B Lead Generation Engine**  
  
- **BANT Scoring (Deterministic)**  
  
- **Lead Gen CLAUDE.md**  
  
- **Cold Calling Script Generator**  
  
- **Excel CRM-Ready Output (Lead Gen)**  
  
- **GDPR Legittimo Interesse (Art. 6(1)(f))**  
  
- **Orchestration 1: Input Composer**  
  
- **Orchestration 2: Company Sourcer**  
  
- **Orchestration 3: Lead Extractor**  
  
- **Rationale: 90% Deterministic Scoring Design**  
  
- **Lead Gen SPEC**  
  

## Internal Edges

- Lead Gen CLAUDE.md **—references→** Lead Gen SPEC [EXTRACTED]
- Lead Gen SPEC **—implements→** B2B Lead Generation Engine [EXTRACTED]
- B2B Lead Generation Engine **—calls→** Orchestration 1: Input Composer [EXTRACTED]
- B2B Lead Generation Engine **—calls→** Orchestration 2: Company Sourcer [EXTRACTED]
- B2B Lead Generation Engine **—calls→** Orchestration 3: Lead Extractor [EXTRACTED]
- B2B Lead Generation Engine **—references→** GDPR Legittimo Interesse (Art. 6(1)(f)) [EXTRACTED]
- Orchestration 1: Input Composer **—calls→** Orchestration 2: Company Sourcer [EXTRACTED]
- Orchestration 2: Company Sourcer **—calls→** Orchestration 3: Lead Extractor [EXTRACTED]
- Orchestration 3: Lead Extractor **—implements→** BANT Scoring (Deterministic) [EXTRACTED]
- Orchestration 3: Lead Extractor **—implements→** Cold Calling Script Generator [EXTRACTED]
- Orchestration 3: Lead Extractor **—implements→** Excel CRM-Ready Output (Lead Gen) [EXTRACTED]
- BANT Scoring (Deterministic) **—rationale_for→** Rationale: 90% Deterministic Scoring Design [EXTRACTED]

[← Back to index](../index.md)