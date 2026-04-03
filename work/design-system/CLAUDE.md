# Design System CAT — CLAUDE.md

Operational guide for the agent. This file is the entry point: ALWAYS read it before writing HTML/CSS for papernest.it.

## Folder structure

```
work/design-system/
├── CLAUDE.md                  ← this file (rules + quick reference)
├── DESIGN_SYSTEM_SPEC.md      ← 82KB raw extraction from Figma (detailed reference)
├── design_tokens.css          ← ready-to-use CSS custom properties
├── SEO_GUIDELINES.md          ← Do's & Don'ts from the design team (from Notion)
└── FIGMA/                     ← 24 PNG exports + asset ZIP
    ├── Design system - CAT.png       → [00] Full palette (all color variants)
    ├── Design system - CAT (1).png   → [01] Core Colors — Tailwind scale (Primary, Secondary, Destructive, Success, Warning, Stone)
    ├── Design system - CAT (2).png   → [02] Typography — HERO/HEADING/BODY scale with Avenir
    ├── Design system - CAT (3).png   → [03] Divider
    ├── Design system - CAT (4).png   → [04] Skeleton/Placeholder
    ├── Design system - CAT (5).png   → [05] Tag — variants and specs (primary, positive, warning, negative, neutral)
    ├── Design system - CAT (6).png   → [06] Alert Banner — negative/positive, desktop/mobile, anatomy
    ├── Design system - CAT (7).png   → [07] Provider Card Grid — 1-4 column layout, desktop/mobile
    ├── Design system - CAT (8).png   → [08] Hero Section — heading + CTA + content area
    ├── Design system - CAT (9).png   → [09] Info Banner — feature highlight on light purple bg
    ├── Design system - CAT (10).png  → [10] Accordion — collapsed/expanded, desktop/mobile
    ├── Design system - CAT (11).png  → [11] Alert Inline — info/success/error with left border
    ├── Design system - CAT (12).png  → [12] Checkbox — states: default, hover, disabled, checked
    ├── Design system - CAT (13).png  → [13] Select/Combobox — dropdown, search, grouped items
    ├── Design system - CAT (14).png  → [14] Helper/Info Text — icon + text
    ├── Design system - CAT (15).png  → [15] Input Field — validation states (default→error)
    ├── Design system - CAT (16).png  → [16] Progress Bar — horizontal primary bar
    ├── Design system - CAT (17).png  → [17] Star Rating — 0-5 stars, small/large
    ├── Design system - CAT (18).png  → [18] Native Select/Dropdown — with group titles
    ├── Design system - CAT (19).png  → [19] Slider/Range — white thumb on black track
    ├── Design system - CAT (20).png  → [20] Textarea — same validation states as Input
    ├── Design system - CAT (21).png  → [21] Semantic Card/List — info/success/destructive
    ├── Design system - CAT (22).png  → [22] Partner Offer Cards — 4-col grid desktop, stacked mobile
    └── Design system - CAT (23).png  → [23] Table — navy header, alternating rows white/light purple
```

**Workflow**: to build a component, read the rules below first. If you need specific details about a component, open the corresponding PNG from the map above. The `design_tokens.css` has all CSS variables ready.

---

## 1. Color Palette

The design system uses a Tailwind CSS scale (50→950) for each family. The colors below are the ones to use — DO NOT invent variants.

### Primary (Purple)
| Step | Hex | Usage |
|------|-----|-------|
| 50 | `#f6f5ff` | Ultra-light background, container bg |
| 100 | `#f1f0ff` | Muted background (tables, sections) |
| 200 | `#ceccff` | — |
| 300 | `#aca8ff` | — |
| 400 | `#8a85ff` | Light hover, secondary accent |
| **500** | **`#5a52ff`** | **Primary color — buttons, links, accents** |
| 600 | `#443ec1` | — |
| 700 | `#3e38b2` | Hover/active on primary |
| 800 | `#2d297f` | Deep purple |
| 900 | `#1b194d` | — |
| 950 | `#110f32` | Darkest purple |

### Secondary (Teal)
| Step | Hex | Usage |
|------|-----|-------|
| 50 | `#f2fcfb` | Light teal background |
| 100 | `#e0f8f6` | — |
| 200 | `#b4eee7` | — |
| 300 | `#82e2d7` | — |
| 400 | `#4dd5c5` | Light teal |
| **500** | **`#02c5ae`** | **Teal — badges, input success alt, accents** |
| 600 | `#029281` | — |
| 700 | `#018979` | Teal dark/hover |
| 800 | `#016559` | Deep teal |
| 900 | `#003c35` | — |

### Destructive (Red)
| Step | Hex | Usage |
|------|-----|-------|
| 50 | `#fff1f2` | Light error background |
| 100 | `#ffccd3` | — |
| 200 | `#ffa1ad` | — |
| 300 | `#ff637e` | Light red |
| 400 | `#ec003f` | — |
| **500** | **`#ff2056`** | **Error, destructive alert, error badge** |
| 600 | `#c70036` | — |
| 700 | `#a50036` | Deep red |
| 800 | `#8b0836` | — |
| 900 | `#4d0218` | Darkest red |

### Success (Green)
| Step | Hex | Usage |
|------|-----|-------|
| 50 | `#ecfdf5` | Light success background |
| 100 | `#d0fae5` | — |
| 200 | `#a4f4cf` | — |
| 300 | `#5ee9b5` | — |
| 400 | `#00d492` | Light green |
| **500** | **`#00bc7d`** | **Success — validation, confirmations, secondary CTA** |
| 600 | `#009966` | — |
| 700 | `#007a55` | — |
| 800 | `#006045` | — |
| 900 | `#004f3b` | Darkest green |

### Warning (Orange)
| Step | Hex | Usage |
|------|-----|-------|
| 50 | `#fffbeb` | Light warning background |
| 100 | `#fef3c6` | — |
| 200 | `#fee685` | — |
| 300 | `#ffba00` | — |
| 400 | `#e17100` | — |
| **500** | **`#fd9a00`** | **Warning — attention, input warning** |
| 600 | `#bb4d00` | — |
| 700 | `#973c00` | — |
| 800 | `#7b3306` | — |
| 900 | `#461901` | Darkest orange |

### Stone (Neutral/Gray)
| Step | Hex | Usage |
|------|-----|-------|
| 50 | `#fafaf9` | Surface bg (table, card) |
| 100 | `#f5f5f4` | Input bg, collapsible |
| 200 | `#e7e5e4` | Default border, divider |
| 300 | `#d6d3d1` | — |
| 400 | `#a6a09b` | Light icon/text |
| **500** | **`#79716b`** | **Text descriptions, border, icon** |
| 600 | `#57534d` | — |
| 700 | `#44403b` | — |
| 800 | `#292524` | — |
| 900 | `#1c1917` | Near-black |

### Special Colors
| Name | Hex | Usage |
|------|-----|-------|
| Navy | `#212430` | Main text, header, dark bg |
| Navy Alt | `#212431` | Footer, cookie banner |
| Text Secondary | `#383c4c` | Secondary text |
| Text Muted | `#63697f` | Label, placeholder |
| Text Subtle | `#81859a` | Caption, helper text |
| Trustpilot Green | `#00b67a` | Trustpilot badge |
| Yellow/Stars | `#ffd230` | Star rating |
| Yellow Dark | `#ffb81d` | Yellow accent |
| Blue Info | `#0c68d3` | Info tag/banner |
| Blue Link | `#2563eb` | Blue link (TBD) |
| Blue Sky | `#20a8df` | Brand accent sky |
| Purple Banner | `#211430` | Dark bg banner |
| White | `#ffffff` | — |
| Black | `#000000` | — |

---

## 2. Typography

**Main font**: Avenir (heading + body). Inter for UI/system. Exo for display/brand. Grand Hotel for decorative.

### HERO Scale (large titles)
| Name | Size | Line Height | Weights |
|------|------|-------------|---------|
| 9xl | 128px | 128px | 400, 500, 800 |
| 8xl | 96px | 96px | 400, 500, 800 |
| 7xl | 72px | 72px | 400, 500, 800 |
| 6xl | 60px | 60px | 400, 500, 800 |
| 5xl | 48px | 48px | 400, 500, 800 |
| 4xl | 36px | 40px | 400, 500, 800 |

### HEADING Scale
| Name | Size | Line Height | Weights |
|------|------|-------------|---------|
| xl | 20px | 28px | 500, 800 |
| lg | 18px | 24.6px | 400, 500, 800 |
| base | 16px | 21.9px | 400, 500, 800 |
| sm | 14px | 19.1px | 400, 500, 800 |

### BODY Scale
| Name | Size | Line Height | Weights |
|------|------|-------------|---------|
| lg | 16px | 24px | 350, 400 |
| base | 14px | 33px | 350, 400 |
| sm | 12px | 16.4px | 300, 400, 500, 800 |
| xs | 10px | 16px | 350, 400 |

### Typography rules
- **Weight 800** = main titles/headings
- **Weight 500** = labels, subtitles, emphasis
- **Weight 400** = body text, descriptions
- **Weight 350** = light body text (Avenir Light)
- **Never use weight 900** for regular text (reserved for specific accents)
- **Line-height**: for HERO = equal to font-size; for heading/body = larger

---

## 3. Spacing & Layout

**Base grid**: 8px (design system). The legacy storybook uses 5px but the DS prefers 8px.

### Spacing scale
```
4px — 8px — 12px — 16px — 20px — 24px — 32px — 40px — 48px — 64px — 80px — 96px — 128px
```

### Most common patterns (gap + padding)
| Pattern | When to use |
|---------|-------------|
| `gap:8px pad:0` | Default flex gap |
| `gap:8px pad:8/16` | Buttons, badges, inline tags |
| `gap:8px pad:12/32` | Large buttons, CTA |
| `gap:16px pad:0` | Lists, vertical stack |
| `gap:24px pad:0` | Separate sections |
| `gap:64px pad:0` | Between main page sections |
| `pad:4/4` | Minimum spacing (icon wrapper) |

### Rule from the Design Team
> **Do not modify component padding and gap** until the design team redesign. Values are chosen according to the 8px grid and Gestalt theory principles for visual hierarchy.

---

## 4. Border Radius

### Practical scale
```
2px — 4px — 6px — 8px — 12px — 16px — 24px — 32px — 9999px (pill/full)
```

### Rules
- **Modifications allowed in 5px increments** (from the design team)
- **ppn-shape**: exception with 18px on top-left and bottom-right (brand identity)
- Most common radii: `8px` (card, container), `6px` (input, tag), `9999px` (pill button)

---

## 5. Shadows

### Semantic scale
| Name | Value | Usage |
|------|-------|-------|
| xs | `0 1px 2px rgba(0,0,0,0.05)` | Subtle, divider |
| sm | `0 1px 3px rgba(0,0,0,0.10), 0 1px 2px rgba(0,0,0,0.06)` | Default card |
| md | `0 4px 6px rgba(0,0,0,0.10), 0 2px 4px rgba(0,0,0,0.06)` | Card hover |
| lg | `0 10px 15px rgba(0,0,0,0.10), 0 4px 6px rgba(0,0,0,0.05)` | Modal, popover |
| xl | `0 20px 25px rgba(0,0,0,0.10), 0 10px 10px rgba(0,0,0,0.04)` | Dialog |
| 2xl | `0 25px 50px rgba(0,0,0,0.25)` | Overlay |
| primary | `0 2px 8px rgba(90,82,255,0.40)` | Primary focus ring |
| teal | `0 2px 4px rgba(24,215,210,0.42)` | Teal focus ring |
| card | `0 2px 12px 1px rgba(127,131,152,0.20)` | Elevated card (deal, offer) |

### Focus Ring (input validation)
| State | Shadow |
|-------|--------|
| Focus (primary) | `0 0 0 2px rgba(90,82,255,0.25)` |
| Warning | `0 0 0 2px rgba(234,88,12,0.25)` |
| Error | `0 0 0 2px rgba(220,38,38,0.25)` |

---

## 6. Icons

- **Library**: Lucide (lucide.dev)
- **Outline only** — the Lucide library does NOT have filled variants
- **Sizes**: 16px (small), 24px (default), 32px (large), 48px (hero)
- **Colors**: follow context (primary, muted, semantic)

---

## 7. Components — Quick Reference

Each component has a reference PNG in the `FIGMA/` folder. Open the file to see anatomy, variants, and spacing.

### Form Components
| Component | Ref | Key variants |
|-----------|-----|-------------|
| Input | [15] | default, focus (purple border), success (teal), valid (green), warning (orange), error (red/pink), disabled |
| Textarea | [20] | same variants as Input |
| Checkbox | [12] | unchecked, hover, disabled, checked (primary fill + white check) |
| Select | [13] | default, open dropdown, search, grouped items, multi-size |
| Native Select | [18] | small trigger, dropdown with group titles |
| Slider/Range | [19] | white thumb, black track |
| Star Rating | [17] | 0-5 yellow stars (#ffd230), small/large |
| Progress Bar | [16] | primary purple bar |

### Feedback Components
| Component | Ref | Key variants |
|-----------|-----|-------------|
| Alert Banner | [06] | negative (red bg), positive (green bg), desktop/mobile, dismissible |
| Alert Inline | [11] | info (purple border), success (green border), error (red border) + title/description |
| Tag | [05] | primary, positive, warning, negative, neutral; sizes small/medium |
| Helper Text | [14] | icon + text, icon left/right |
| Semantic Card | [21] | info (purple), success (green), destructive (red) with bullet list |

### Layout Components
| Component | Ref | Key variants |
|-----------|-----|-------------|
| Hero Section | [08] | purple heading + subtitle + CTA button + content placeholder |
| Info Banner | [09] | light purple bg, purple heading with icon, body text |
| Accordion | [10] | collapsed/expanded, desktop/mobile |
| Divider | [03] | thin line to separate content |
| Table | [23] | navy header (#212430, white text), alternating rows white/light purple |
| Skeleton | [04] | wireframe placeholder |

### Business Components
| Component | Ref | Key variants |
|-----------|-----|-------------|
| Provider Card Grid | [07] | 1-4 columns, logo + name + stars + CTA, desktop/mobile |
| Partner Offer Cards | [22] | 4-col grid desktop/stacked mobile, logo + name + desc + CTA phone |

---

## 8. Do's & Don'ts (from the Design Team)

Official rules from the design team for the SEO team. See `SEO_GUIDELINES.md` for the full document.

### Colors
- **DO**: use ONLY colors from the Papernest palette (section 1 above)
- **DON'T**: invent custom colors — they risk breaking visual cohesion

### Typography
- **DO**: follow the typographic hierarchy (HERO > HEADING > BODY)
- **DO**: you can change size/weight/color within the defined scale
- **DON'T**: use fonts other than those in the DS

### Icons
- **DO**: use only icons from the Lucide library
- **DON'T**: use filled icons — Lucide only has outline

### Shape & Radius
- **DO**: maintain component radii as in the original HTML
- **DO**: if you modify, use 5px increments
- **DON'T**: forget ppn-shape (18px TL+BR)

### Spacing
- **DO**: follow the 8px grid scale
- **DON'T**: modify component padding/gap without design team approval
- Values follow Gestalt principles for visual hierarchy and readability

---

## 9. PPN Components (Storybook redesigned)

Storybook components redesigned with the new design system:
- **Buttons** / **Button group**
- **ppn-block-double**
- **ppn-deals-list**
- **ppn-callout**
- **ppn-cta-block-single** (Lugia + Kamino)
- **ppn-cta-fullwidth**

## 10. Custom HTML Components

Custom HTML components used by the SEO team:
- Navigation buttons, CTA promotion, HTML callout
- Main steps, Expert card, Comparison cards, Step by step
- HTML deal list, Multiple cards, Main providers, Color block
- Related news module, Related articles without images
- 3 time sections, Our service, Reviews
- HTML card, Card offer v1/v2, Offer table, Podiums

---

## 11. Logo & Brand

The ZIP `Design system - CAT.zip` contains logos for all markets:
- **FR** — Fournisseur-energie (main)
- **NL** — ElektriciteitsTarief
- **IN** — Switcheroo
- **BR** — Compara e poupa
- **PT** — Comparaplanos
- **AR** — Tuplanbarrato
- **BE** — SuperPower
- **MX** — Holahorro

Logo variants: `color=white|blue|black`, `icon=true|false`

---

## 12. Gradients (main)

| Usage | Type | Values |
|-------|------|--------|
| CTA Lugia/Kamino | RADIAL | `#8a85ff → #5a52ff → #3e38b2` |
| CTA Teal | RADIAL | `#4dd5c5 → #02c5ae → #018979` |
| Brand logo | LINEAR | `#5a52ff → #918cff` |
| Trustpilot | LINEAR | `#00b67a → #e7e5e4` |

---

## How to use this file

1. **Always**: read sections 1-6 (palette, typo, spacing, radius, shadow, icons) before writing CSS
2. **For a specific component**: look in section 7, then open the corresponding PNG for visual details
3. **Rules**: follow section 8 (Do's & Don'ts) — these are official design team rules
4. **Granular details**: consult `DESIGN_SYSTEM_SPEC.md` (82KB, raw Figma export with all values)
5. **CSS ready**: import `design_tokens.css` for all CSS variables

### Figma source
File ID: `3t2bjqWp5FPMk7IcOknP88` — [Design system - CAT](https://www.figma.com/design/3t2bjqWp5FPMk7IcOknP88/Design-system---CAT)
