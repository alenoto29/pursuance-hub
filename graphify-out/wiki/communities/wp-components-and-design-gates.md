# WP Components & Design Gates

**Cohesion:** 0.21 | **Nodes:** 14

## Nodes

- **Regola: Placeholder $IT_*$ mai modificare**  
  
- **Audit Migliori Gas (Pipeline + 3 Skill Chain)**  
  
- **Design System Palette (Primary/Secondary/Destructive/Success/Warning/Stone)**  
  
- **PPN Components (ppn-deal, ppn-cta, ppn-callout, ppn-podium etc)**  
  
- **Design System CAT — Papernest**  
  
- **Rationale: Design System Gate obbligatorio per HTML/CSS papernest**  
  
- **Design System Typography (Avenir HERO/Heading/Body scale)**  
  
- **Rationale: WP reality vs HTML standards (inline styles validi)**  
  
- **PPN Front-End Validator Skill**  
  
- **Rationale: Mobile-first 65% traffico Papernest**  
  
- **PPN UX Reviewer Skill**  
  
- **Gotcha: Gas ≠ Luce (unità Smc/PSV vs kWh/PUN)**  
  
- **Rationale: Gate approvazione umana pre-esecuzione**  
  
- **WP Page Modifier Skill**  
  

## Internal Edges

- Audit Migliori Gas (Pipeline + 3 Skill Chain) **—references→** WP Page Modifier Skill [EXTRACTED]
- Audit Migliori Gas (Pipeline + 3 Skill Chain) **—references→** PPN UX Reviewer Skill [EXTRACTED]
- Audit Migliori Gas (Pipeline + 3 Skill Chain) **—references→** PPN Front-End Validator Skill [EXTRACTED]
- Audit Migliori Gas (Pipeline + 3 Skill Chain) **—rationale_for→** Regola: Placeholder $IT_*$ mai modificare [EXTRACTED]
- Regola: Placeholder $IT_*$ mai modificare **—rationale_for→** WP Page Modifier Skill [EXTRACTED]
- PPN Front-End Validator Skill **—rationale_for→** Rationale: WP reality vs HTML standards (inline styles validi) [EXTRACTED]
- PPN Front-End Validator Skill **—calls→** WP Page Modifier Skill [EXTRACTED]
- PPN Front-End Validator Skill **—references→** PPN Components (ppn-deal, ppn-cta, ppn-callout, ppn-podium etc) [EXTRACTED]
- PPN Front-End Validator Skill **—references→** Design System Palette (Primary/Secondary/Destructive/Success/Warning/Stone) [EXTRACTED]
- PPN Front-End Validator Skill **—semantically_similar_to→** PPN UX Reviewer Skill [INFERRED]
- PPN UX Reviewer Skill **—rationale_for→** Rationale: Mobile-first 65% traffico Papernest [EXTRACTED]
- PPN UX Reviewer Skill **—calls→** WP Page Modifier Skill [EXTRACTED]
- WP Page Modifier Skill **—rationale_for→** Gotcha: Gas ≠ Luce (unità Smc/PSV vs kWh/PUN) [EXTRACTED]
- WP Page Modifier Skill **—rationale_for→** Rationale: Gate approvazione umana pre-esecuzione [EXTRACTED]
- WP Page Modifier Skill **—references→** Design System CAT — Papernest [EXTRACTED]
- Design System CAT — Papernest **—rationale_for→** Rationale: Design System Gate obbligatorio per HTML/CSS papernest [EXTRACTED]
- Design System CAT — Papernest **—references→** Design System Palette (Primary/Secondary/Destructive/Success/Warning/Stone) [EXTRACTED]
- Design System CAT — Papernest **—references→** Design System Typography (Avenir HERO/Heading/Body scale) [EXTRACTED]
- Design System CAT — Papernest **—references→** PPN Components (ppn-deal, ppn-cta, ppn-callout, ppn-podium etc) [EXTRACTED]

[← Back to index](../index.md)