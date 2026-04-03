---
name: ppn-design-system
description: "Mandatory gate for any HTML/CSS output targeting papernest.it. Verifies Design System CAT conformity. Trigger: any task that produces HTML/CSS for papernest."
---

# PPN Design System Gate

## Intent

- **Goal**: Ensure every HTML/CSS output for papernest.it conforms to Design System CAT
- **Optimize for**: Visual consistency, maintainability, WP compatibility
- **Success**: Output visually identical to live papernest.it pages
- **Failure**: Off-spec colors, wrong fonts, arbitrary spacing

## Gotchas

- **Too many shades**: Figma has hundreds of shades — use ONLY core tokens from CSS (`design_tokens.css`), don't invent variations
- **Missing font fallback**: Avenir isn't available everywhere — always declare the full stack: `'Avenir', 'Helvetica Neue', Arial, sans-serif`
- **WordPress stripping**: WP removes some inline styles — use prefixed CSS classes, not `style="..."`
- **Case sensitivity**: Colors in CSS are case-insensitive but spec uses lowercase — maintain lowercase for consistency
- **Invented spacing**: Don't use arbitrary values (13px, 22px) — only values from the scale: 4, 8, 12, 16, 20, 24, 32, 40, 48, 64px
- **Wrong shadow**: Don't invent box-shadow — use only those defined in `design_tokens.css`

## Runtime Rules

1. **ALWAYS read** `design-system/DESIGN_SYSTEM_SPEC.md` and `design-system/design_tokens.css` before writing CSS
2. **Colors**: only tokens from CSS variables (`--cat-primary`, `--cat-navy`, etc.) — no hardcoded hex
3. **Fonts**: Avenir (heading/body), Inter (system/UI), Exo (display/numbers) — with fallback stack
4. **Spacing**: only values from the scale (4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96, 128px)
5. **Border radius**: standard scale (4, 6, 8, 12, 16, 24px, 9999px for pill)
6. **Shadow**: only from `design_tokens.css` (`--cat-shadow-sm`, `-md`, `-lg`, `-card`, etc.)
7. **PPN components**: use documented variants (`ppn-deal`, `ppn-cta`, `ppn-callout`, `ppn-cta-block-double`)
8. **CSS prefixes**: mandatory to avoid WP theme conflicts (`.ckq-`, `.tk-`, `.ppn-`)

## Test Prompt

**Test 1 — Off-spec color**
Input: "Use #3498db for the CTA button"
Expected output: Reject — suggest `--cat-primary` (#5a52ff) or `--cat-teal` (#02c5ae) as alternatives

**Test 2 — Teal CTA**
Input: "Create a teal CTA button with rounded border"
Expected output: `background: var(--cat-teal)`, `border-radius: var(--cat-radius-base)` (8px), Avenir font, padding from spacing scale

**Test 3 — Card pattern**
Input: "Card with shadow and border"
Expected output: `box-shadow: var(--cat-shadow-card)`, `border: 1px solid var(--cat-border-default)`, `border-radius: var(--cat-radius-lg)` (12px), padding 24px

## Input

No specific input — this skill activates as a pre-step of another skill producing HTML/CSS.

## Workflow

1. Read `design-system/DESIGN_SYSTEM_SPEC.md` (relevant sections)
2. Read `design-system/design_tokens.css` (complete tokens)
3. Verify that the main task respects the tokens
4. If the output contains violations, correct before producing the final result

## Output

Doesn't produce a file — ensures conformity of the output produced by the main skill.

## QA Gates

| # | Check | Pass/Fail |
|---|-------|-----------|
| 1 | Colors | All from spec (CSS tokens, no arbitrary hex) |
| 2 | Font stack | Avenir/Inter/Exo with full fallback |
| 3 | Spacing | All from scale (4-128px) |
| 4 | Border radius | From standard scale |
| 5 | Shadow | Only from design_tokens.css |
| 6 | CSS prefixes | Present on all custom classes |
| 7 | PPN components | Used correctly, no theme overrides |
| 8 | Responsive | Consistent with standard breakpoints |
