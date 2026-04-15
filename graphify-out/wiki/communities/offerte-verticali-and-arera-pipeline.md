# Offerte Verticali & ARERA Pipeline

**Cohesion:** 0.16 | **Nodes:** 22

## Nodes

- **ARERA Comparator Skill**  
  
- **assemble-page Skill**  
  
- **ARERA Data Source (XML/CSV Portale Offerte)**  
  
- **JSON-LD Schema.org @graph**  
  
- **Multi-Offer Pipeline (offer_config.json)**  
  
- **Orbit Glass Brutal Design System**  
  
- **ppn-* Shadow DOM Closed Components**  
  
- **CSS Class Prefix pvo-* (pag-verticali-offerte)**  
  
- **Reflection Gate Pattern (score >= 90/100)**  
  
- **SEO Audit Fan-out Pattern**  
  
- **Spec-Driven Assembly Pattern**  
  
- **WordPress Embeddable Components Pattern**  
  
- **frontend-scheda-offerta Skill**  
  
- **offerte-vert CLAUDE.md**  
  
- **offerte-vert SPEC.md**  
  
- **papernest-blocks CLAUDE.md**  
  
- **scheda-offerta CLAUDE.md**  
  
- **scheda-offerta SPEC.md**  
  
- **sentiment-energia CLAUDE.md**  
  
- **seo-audit CLAUDE.md**  
  
- **seo-audit data-analyzer Skill**  
  
- **seo-scheda-offerta Skill**  
  

## Internal Edges

- ARERA Comparator Skill **—implements→** ARERA Data Source (XML/CSV Portale Offerte) [EXTRACTED]
- ARERA Comparator Skill **—shares_data_with→** scheda-offerta CLAUDE.md [EXTRACTED]
- offerte-vert CLAUDE.md **—references→** offerte-vert SPEC.md [EXTRACTED]
- offerte-vert CLAUDE.md **—references→** assemble-page Skill [EXTRACTED]
- offerte-vert CLAUDE.md **—shares_data_with→** sentiment-energia CLAUDE.md [EXTRACTED]
- offerte-vert CLAUDE.md **—implements→** Spec-Driven Assembly Pattern [EXTRACTED]
- offerte-vert CLAUDE.md **—implements→** WordPress Embeddable Components Pattern [EXTRACTED]
- offerte-vert CLAUDE.md **—references→** ppn-* Shadow DOM Closed Components [EXTRACTED]
- offerte-vert CLAUDE.md **—implements→** CSS Class Prefix pvo-* (pag-verticali-offerte) [EXTRACTED]
- offerte-vert CLAUDE.md **—references→** seo-audit CLAUDE.md [EXTRACTED]
- offerte-vert SPEC.md **—references→** assemble-page Skill [EXTRACTED]
- offerte-vert SPEC.md **—references→** JSON-LD Schema.org @graph [EXTRACTED]
- offerte-vert SPEC.md **—references→** seo-audit CLAUDE.md [EXTRACTED]
- assemble-page Skill **—references→** sentiment-energia CLAUDE.md [EXTRACTED]
- assemble-page Skill **—implements→** Spec-Driven Assembly Pattern [EXTRACTED]
- assemble-page Skill **—references→** ppn-* Shadow DOM Closed Components [EXTRACTED]
- papernest-blocks CLAUDE.md **—implements→** WordPress Embeddable Components Pattern [INFERRED]
- scheda-offerta CLAUDE.md **—references→** scheda-offerta SPEC.md [EXTRACTED]
- scheda-offerta CLAUDE.md **—references→** seo-scheda-offerta Skill [EXTRACTED]
- scheda-offerta CLAUDE.md **—references→** frontend-scheda-offerta Skill [EXTRACTED]

[← Back to index](../index.md)