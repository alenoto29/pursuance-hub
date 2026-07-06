# Component Vocabulary (controlled `applies_to` tags)

Fixed kebab-case list. Distill (`01_distill.py`) MUST assign `applies_to` tags ONLY from this list. Unknown tags → flagged for review, never auto-accepted.

**Design intent:** category-level, not per-variant. UX rules apply to a *kind* of component (all CTAs share Fitts's Law), so one tag covers every ppn/library variant of that kind. Keep this list tight — too many tags = noise at surface time.

**Status: APPROVED (2026-06-17, as-is — 30 tags).** Distill assigns `applies_to` ONLY from this list.

Seeded from: `work/seo/design-system/FIGMA/` (24), `work/seo/components-library/` (21 picks), ppn-* shortcodes + SEO_GUIDELINES custom HTML list.

---

## Inputs & forms
| tag | covers (production components) |
|---|---|
| `form` | overall forms, ppn-form-wcb-popin, multi-field flows |
| `input` | input-field, ppn-input-name/phone/scheduler, textarea |
| `checkbox-radio` | checkbox, ppn-input-radio |
| `select` | select, combobox, native-select |
| `slider` | slider / range |

## Feedback & status
| tag | covers |
|---|---|
| `alert` | alert-banner, alert-inline, info-banner |
| `progress` | progress-bar, skeleton/placeholder |
| `helper-text` | helper/info text |
| `rating` | star-rating |
| `tag-chip` | tag |

## Navigation & layout
| tag | covers |
|---|---|
| `nav` | navbar / anchor-link nav (button-nav), button-group |
| `hero` | hero section |
| `accordion` | accordion (ppn-accordion, details/summary) |
| `divider` | divider |
| `carousel` | ppn-carousel |
| `modal` | popins / overlays (ppn-form-wcb-popin shell) |

## Actions
| tag | covers |
|---|---|
| `cta` | ppn-cta, cta-block-single/double, cta-fullwidth, cta-download, promotion CTA |
| `button` | standalone buttons |

## Content & data
| tag | covers |
|---|---|
| `card` | generic card, icon-cards, flex-cards, news cards, expert-opinion |
| `table` | table, table-colored (time bands), table-contacts, ppn-tables-tool |
| `chart` | charts / dual price charts, ppn-chart |
| `steps` | step-cards, step-list (numbered/styled), "main steps" |
| `callout` | ppn-callout, styled-box, color-block, highlight, help box |
| `intro` | ppn-intro lead blocks |

## Business / domain (energy offers)
| tag | covers |
|---|---|
| `pricing-table` | comparison-boxes, offer-table, tariff comparison |
| `offer-card` | deal, deal-detail, offer-card v1/v2, ppn-deal |
| `deals-list` | deals-list, ppn-deals-list |
| `podium` | podium-deals, ppn-podium (top-3 esagonale) |
| `provider-grid` | provider-card-grid, supplier-cards, "main providers" |
| `reviews` | reviews module |

---

**Total: 30 tags.** A component can carry multiple (a podium IS-A pricing-table + podium).

**Approval needed on:** (1) granularity — merge/split any? (2) missing kind? (3) any tag too vague to match rules against?
