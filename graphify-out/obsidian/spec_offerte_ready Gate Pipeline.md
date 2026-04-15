---
source_file: "work/spec_offerte_ready/CLAUDE.md"
type: "document"
community: "Scheda Offerta Pipeline"
tags:
  - graphify/document
  - graphify/EXTRACTED
  - community/Scheda_Offerta_Pipeline
---

# spec_offerte_ready Gate Pipeline

## Connections
- [[skill_offerta (Offer Page Generator L4)]] - `calls` [EXTRACTED]
- [[skill_pre_analisi (Differentiation Report Generator)]] - `calls` [EXTRACTED]
- [[spec_offerte_ready CLAUDE]] - `implements` [EXTRACTED]

#graphify/document #graphify/EXTRACTED #community/Scheda_Offerta_Pipeline