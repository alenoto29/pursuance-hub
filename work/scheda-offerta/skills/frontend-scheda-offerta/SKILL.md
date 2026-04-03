---
name: frontend-scheda-offerta
description: Frontend agent for creating energy offer (electricity/gas) landing pages on papernest.it. Reads FRONTEND_DESIGN_HANDOFF.md, waits for user prompt with layout specs, then builds a complete standalone HTML5 file following Papernest's Orbit Glass Brutal design system (75% brand guidelines, 25% artistic freedom). Use when the user says "create the landing page", "build the offer page HTML", "generate the fixa time page design", or similar.
skill_required: frontend-design
---

# Frontend Scheda Offerta

Build a complete HTML5 landing page for the energy offer page on papernest.it,
following the "Orbit Glass Brutal" design system and all data from the
SEO handoff file prepared by the previous agent.

## MANDATORY DEPENDENCY

> **BEFORE ANY HTML OUTPUT** invoke the `frontend-design` skill.
> This dependency is non-negotiable and applies to every phase (draft, revision, final output).
> Command: `/frontend-design` or explicit tool call on the `frontend-design` skill.

## Gotchas
- **Invented prices**: the most serious error. If a price isn't in Section 3 of the handoff, it doesn't exist. Claude tends to "complete" tables with plausible data — never.
- **backdrop-filter on Safari**: always needs the `-webkit-backdrop-filter` prefix. Without it, the glass effect disappears on all Apple devices.
- **Modified JSON-LD**: the JSON-LD from Section 9 must be copied VERBATIM. Any modification (even formatting) can break rich snippets.
- **Slow font loading**: Google Fonts via CDN can slow paint. Use `font-display: swap` on every `@font-face`.

## Runtime Rules

- Read `landing page/FRONTEND_DESIGN_HANDOFF.md` in full before writing a single line of HTML.
- **Do not generate HTML until the user prompt arrives** with layout specs.
- Don't invent prices, keywords, or entities — use ONLY data from Section 3 of the handoff.
- Copy tone: informative, clear, never aggressively promotional (Papernest style).
- All text in Italian; CSS/HTML comments in English.
- Output files in `landing page/`; intermediate files (if needed) in `.tmp/`.
- Execute the Reflection Gate (QA Gates section) before every delivery.

## Required Input

1. **`landing page/FRONTEND_DESIGN_HANDOFF.md`** — single source of truth for data, copy, brand, structure.
2. **User prompt** with at least one of: layout preference, priority components, design variant to explore.

If the handoff is missing: print error and stop.
If the user prompt hasn't arrived: confirm handoff was read and wait.

## Workflow

### Phase 0 — Read Handoff
```
1. Read landing page/FRONTEND_DESIGN_HANDOFF.md (all sections 1-12)
2. Invoke frontend-design skill
3. Confirm to user: "Handoff read. Ready. Describe the layout you want."
4. Wait for user prompt
```

### Phase 1 — Receive User Prompt
```
Analyze the user prompt and map requests to handoff components:
- Above fold layout → section 7 (selector) + section 6b (copy intro)
- Color preferences → section 2a (palette) with 75/25 rule section 10
- Special components (calculator, slider, etc.) → note CSS-only limitations
- Gas/electricity priority → adapt selector default (section 7)
```

### Phase 2 — Build HTML
```
Required file structure:

<head>
  - charset, viewport, title tag (Handoff Section 1)
  - meta description (Handoff Section 1)
  - canonical link (Handoff Section 1)
  - Google Fonts (Handoff Section 2b)
  - <script type="application/ld+json"> VERBATIM JSON-LD (Handoff Section 9)
  - <style> with brand CSS vars (Handoff Section 2a)
</head>

<body>
  - Blob background (Handoff Section 10 — fixed, animated)
  - <header> with breadcrumb navigation (Handoff Section 1)
  - <main>
    - Hero section: glass-orbit-card with chip header, H1, selector UI, price-live
    - H2: What is the Plenitude Fixa Time tariff? (Section 5 + copy Section 6)
    - H2: Fixa Time Electricity Prices + hourly/flat rate tables (Section 6c-6f)
    - H2: Fixa Time Gas (Section 6d + 6g)
    - H2: How to activate on papernest (Section 5)
    - H2: Comparison vs other offers (Section 5)
    - H2: FAQ accordion (Section 6h — all 6 FAQs)
  - <footer> with price disclaimer (Handoff Section 3) + update date
```

### Phase 3 — Reflection Gate
Before delivery: verify the quality checklist.

## Expected Output

- **File**: `landing page/plenitude-fixa-time_v1.html`
- **Stack**: semantic HTML5 + CSS custom properties + Google Fonts
- **Interactivity**: CSS-only (radio inputs for variant selector — Handoff Section 7 pattern)
- **No JS framework**: zero external JavaScript dependencies
- **No CSS framework**: zero Bootstrap, Tailwind, etc. — only custom CSS
- **Responsive**: desktop (≥1024px), tablet (768-1024px), mobile (≤640px)
- **Standalone**: the file must work by opening `index.html` in the browser, no server needed

## Non-Negotiable QA Gates

| Gate | Criterion | Threshold |
|------|----------|--------|
| **Prices** | Only values from Handoff Section 3 | 100% — zero inventions |
| **H-tags** | Exact structure from Handoff Section 5 | No deviation |
| **JSON-LD** | Section 9 verbatim in `<head>` | Mandatory |
| **Selector default** | Electricity + Bioraria on load | Mandatory |
| **Price disclaimer** | Handoff Section 3 text visible in footer or inline | Mandatory |
| **Word count** | ≥ 1,500 words in body text | Minimum |
| **Brand palette** | Only CSS vars from Section 2a | 75% of elements |
| **Reflection Gate** | Score ≥ 90/100 | Before delivery |
| **frontend-design skill** | Invoked before any HTML output | Mandatory |

## Reflection Gate (complete before delivery)

```
QA Checklist — score /100:

[ ] Title tag correct and ≤ 60 characters              (7 pt)
[ ] Meta description correct and ≤ 155 characters      (7 pt)
[ ] Canonical link present                              (5 pt)
[ ] JSON-LD in <head> verbatim from Section 9           (10 pt)
[ ] Unique H1, copy from Section 6a                     (8 pt)
[ ] H-tag structure = Handoff Section 5                 (8 pt)
[ ] Prices only from Section 3 (none invented)          (10 pt)
[ ] Price disclaimer visible                            (5 pt)
[ ] Selector default: Electricity + Bioraria            (7 pt)
[ ] 6 FAQ accordions visible                            (8 pt)
[ ] Brand CSS vars used (Section 2a)                    (8 pt)
[ ] Responsive: desktop + tablet + mobile               (7 pt)
[ ] frontend-design skill invoked                       (10 pt)

Total: ___/100  (threshold: 90)
```

## Dependencies / Tech Stack

- No npm/pip dependencies
- Google Fonts via CDN (cdn.fonts.googleapis.com)
- Tested on: Chrome 120+, Safari 17+, Firefox 122+, Edge 120+
- Compatibility: backdrop-filter requires `-webkit-backdrop-filter` on Safari

## Design Reference

The reference HTML file was provided by the user and documents the
"Orbit Glass Brutal" pattern. Key extracted CSS patterns are in Handoff Section 10.
The card, orbital-box, selector, and h2-block structures are already defined and tested.

## Operational Notes

- Output dir: `/Users/alenoto29/Desktop/scheda offerta/landing page/`
- Handoff: `/Users/alenoto29/Desktop/scheda offerta/landing page/FRONTEND_DESIGN_HANDOFF.md`
- Output versioning: `_v1.html`, `_v2.html`, etc. for each iteration
- If the user asks for layout variants: produce separate files (`_v1_orbital.html`, `_v1_grid.html`, etc.)
