---
name: ppn-design-system
description: >
  Mandatory gate for any HTML/CSS output destined for papernest.it.
  Reads the CAT Design System (colors, typography, spacing, components, shadows)
  and validates output conformity before delivery.
  Trigger: HTML creation, CSS, landing page, offer page, interactive tool,
  any visual content for papernest.
---

## Intent

- **Goal**: ensure every HTML/CSS output for papernest.it conforms to the corporate CAT Design System
- **Optimize for**: cross-page visual consistency + WordPress compatibility
- **Sacrifice**: arbitrary visual creativity — follow the design system tokens
- **Success**: output passes all QA gates without manual overrides
- **Failure**: hardcoded colors not in the design system, unauthorized fonts, invented spacing

## Gotchas

To be populated after 3-5 real uses. Initial candidates:
- Figma colors include hundreds of shades from SVG logos — use ONLY core tokens, not raw colors
- The `Avenir` font has no standard web fallback — font-stacks with fallback are needed
- WordPress strips some inline CSS — prefer classes with prefix
- `#5A51FF` and `#5a52ff` are the same color (case-insensitive) — the design system uses lowercase

## Runtime Rules

1. **ALWAYS read** `work/landing-risparmio/design-system/DESIGN_SYSTEM_SPEC.md` before writing any CSS
2. **Colors**: use ONLY tokens documented in the spec. Core colors are in `design-system/design_tokens.css`
3. **Fonts**: `Avenir` (heading/body), `Inter` (system/UI), `Exo` (display). No other fonts without approval
4. **Spacing**: follow the gap scale (4, 8, 12, 16, 20, 24, 32, 40, 48, 64px). No arbitrary values
5. **Border radius**: standard scale (4, 6, 8, 12, 16, 24px). `99px` or `9999px` for pill/full-round
6. **Shadows**: use shadow tokens from the spec (xs → 2xl). No invented `box-shadow`
7. **PPN Components**: for `ppn-callout`, `ppn-cta-block-single`, `ppn-deal`, etc. → check variants in the spec before creating custom HTML
8. **CSS prefixes**: mandatory to avoid WP conflicts. Pattern: `.ckq-` (quiz), `.tk-` (content), `.ppn-` (native WP components)

## Test Prompt

1. "Crea un banner promozionale per papernest.it" → must use `--cat-primary` (#5a52ff), Avenir font, 8px radius, shadow from spec. NO invented colors.
2. "Fammi un bottone CTA verde" → must use `--cat-teal` (#02c5ae) or `--cat-success` (#00bc7d), not any random green. Hover state consistent with the design system.
3. "Crea una card per confronto fornitori" → must follow the existing card pattern (border `#DDE2F7`, 10px radius, shadow `--cat-shadow-card`), not invent a new style.

## Input

No specific input required — the skill is an **automatic gate** that activates on any task producing HTML/CSS for papernest.it.

The main reference files are:
```
work/landing-risparmio/design-system/DESIGN_SYSTEM_SPEC.md   # full spec (colors, fonts, spacing, components)
work/landing-risparmio/design-system/design_tokens.css        # ready-to-use CSS variables
```

## Workflow

### Pre-production (before writing code)

1. Read `design-system/DESIGN_SYSTEM_SPEC.md` — sections relevant to the task:
   - Colors → section 1
   - Typography → section 2
   - Spacing → section 3
   - Radius → section 4
   - Shadows → section 5
   - UI Components → sections 7-8
   - CSS Variables → section 9

2. If the task involves a PPN component (callout, CTA, deal, form, etc.):
   - Check section 8 (PPN Components) for available variants
   - Respect documented dimensions and structure

3. If the task involves a landing/WP page:
   - Apply the specific project's WP constraints (read the project's CLAUDE.md)
   - Use appropriate CSS prefixes

### Production

4. Write HTML/CSS using design system tokens
5. For colors: reference CSS variables (`--cat-primary`, `--cat-navy`, etc.)
6. For spacing: use multiples of the base scale (4px)
7. For fonts: use the documented typographic stack

### Post-production (validation)

8. Run the QA gates checklist before delivery

## Output

The skill's output is not a file — it's the **conformity** of the HTML/CSS produced by the main task.

The skill adds to any HTML/CSS task's process:
- Color conformity to the design system
- Typographic conformity
- Spacing and radius conformity
- Compatibility with existing PPN components

## QA Gates

| # | Check | Pass | Fail |
|---|-------|------|------|
| 1 | All colors used are in the design system | Every HEX is in the SPEC or is a CSS token | Undocumented color |
| 2 | Correct font stack | Avenir/Inter/Exo with fallback | Unauthorized font or missing fallback |
| 3 | Spacing from the scale | All gap/padding values are multiples of 4px | Arbitrary value (e.g. 13px, 37px) |
| 4 | Border radius from the scale | Values in the scale (4,6,8,12,16,24,99px) | Non-standard value |
| 5 | Shadow from spec | Uses documented shadow tokens | Invented box-shadow |
| 6 | CSS prefix present | Classes with project prefix | Generic classes without prefix |
| 7 | No conflict with PPN components | Custom HTML doesn't override PPN styles | Overrides of `ppn-*` styles |
| 8 | Consistent responsive | Breakpoints aligned with design system | Invented breakpoints |

## Quick Reference — Core Tokens

```
Brand colors:     #5a52ff (primary), #212430 (navy), #02c5ae (teal), #00bc7d (success)
State colors:     #ff2056 (error), #fd9a00 (warning), #ffd230 (yellow/stars)
Background:       #f6f5ff (primary-bg), #f7f5ff (subtle), #fafaf9 (surface)
Border:           #e7e5e4 (default), #DDE2F7 (light-blue — used in cards)
Font heading:     Avenir 800/900
Font body:        Avenir 400/500
Font display:     Exo 500/700
Standard radius:  8px (base), 10px (card), 6px (tag/badge)
Shadow card:      0 2px 12px 1px rgba(127, 131, 152, 0.20)
Shadow primary:   0 2px 8px rgba(90, 82, 255, 0.40)
```
