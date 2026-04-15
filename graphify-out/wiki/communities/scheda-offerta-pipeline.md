# Scheda Offerta Pipeline

**Cohesion:** 0.38 | **Nodes:** 7

## Nodes

- **Differentiation Report (9-section Output Contract)**  
  
- **page_registry.md (Cross-page Differentiation Source of Truth)**  
  
- **skill_offerta (Offer Page Generator L4)**  
  
- **skill_pre_analisi (Differentiation Report Generator)**  
  
- **spec_offerte_ready Guardrails (no prices, no schema, no reused H2)**  
  
- **spec_offerte_ready CLAUDE.md**  
  
- **spec_offerte_ready Gate Pipeline**  
  

## Internal Edges

- spec_offerte_ready CLAUDE.md **—implements→** spec_offerte_ready Gate Pipeline [EXTRACTED]
- spec_offerte_ready CLAUDE.md **—implements→** spec_offerte_ready Guardrails (no prices, no schema, no reused H2) [EXTRACTED]
- spec_offerte_ready CLAUDE.md **—implements→** page_registry.md (Cross-page Differentiation Source of Truth) [EXTRACTED]
- spec_offerte_ready Gate Pipeline **—calls→** skill_pre_analisi (Differentiation Report Generator) [EXTRACTED]
- spec_offerte_ready Gate Pipeline **—calls→** skill_offerta (Offer Page Generator L4) [EXTRACTED]
- skill_pre_analisi (Differentiation Report Generator) **—implements→** Differentiation Report (9-section Output Contract) [EXTRACTED]
- skill_offerta (Offer Page Generator L4) **—references→** Differentiation Report (9-section Output Contract) [EXTRACTED]
- skill_offerta (Offer Page Generator L4) **—references→** page_registry.md (Cross-page Differentiation Source of Truth) [EXTRACTED]

[← Back to index](../index.md)