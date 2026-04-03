---
name: ppn-fe-validator
description: "FE sub-skill for technical HTML validation targeting WordPress Papernest. Verifies ppn-* component compatibility, inline style correctness, desktop/mobile card patterns, media queries, HTML nesting, and design system compliance. Trigger: invoked automatically by wp-page-modifier after every change, or manually for pre-deploy technical audit."
---

# PPN Front-End Validator

Validates that the HTML produced by wp-page-modifier is technically correct and compatible with the WordPress Papernest environment, with zero breakage on deploy.

## Intent
- Goal: catch technical errors that would break the page on WP — zero visible bugs post-paste
- Optimize for: WP Papernest compatibility (custom components, inline styles, no JS) > code cleanliness
- Sacrifice: purist HTML/CSS best practices — WP Papernest uses inline styles and specific patterns; it's not ideal code but it must work
- Success: every flagged error is a real bug that would have broken the page; no false positives
- Failure: the HTML passes validation but breaks on WP, or validation blocks HTML that would have worked fine

## Gotchas
- **Best practices ≠ WP reality**: inline styles, non-semantic tags, and unconventional patterns are NORMAL in WP Papernest. Don't flag them as errors.
- **CSS :has() is supported**: target browsers are modern, `:has()` works. Don't flag as incompatibility.
- **Custom ppn-* tags are not HTML errors**: `ppn-deal`, `ppn-cta` are valid web components in the WP environment. Standard HTML validators flag them — ignore.

## Runtime Rules
1. **Validate against the real environment, not ideal standards** — WP Papernest uses inline styles everywhere, custom `ppn-*` tags, and unconventional patterns. If it works on WP, it's valid
2. **Blocking errors vs warnings** — an unclosed tag is blocking (breaks the page). A slightly different color from the design system is a warning (doesn't break, but is inconsistent)
3. **Always check desktop AND mobile** — if a `.desktop-card` / `.mobile-card` pattern exists, verify that both versions are present and consistent
4. **Sacred placeholders** — `$IT_*$` and `$italy_*$` must be exactly as in the original. Even one extra space breaks them
5. **Don't modify, only report** — this skill doesn't produce corrected HTML, it reports errors to wp-page-modifier for fixing
6. **CSS :has() is supported** — WP Papernest runs on modern browsers, `:has()` works. Don't flag it as incompatibility

## Test Prompt

### Test 1 — Missing media query
Input: `<div class="desktop-card" style="display: flex; ...">` present in the code, but no media query for `.desktop-card { display: none !important; }` on mobile
Expected output: BLOCKING ERROR — "Desktop card present but media query for mobile hide is missing. The card will overlap the mobile version. Required: `@media (max-width: 768px) { .desktop-card { display: none !important; } .mobile-card { display: flex !important; } }`"

### Test 2 — ppn-podium with malformed JSON
Input: `<ppn-podium podium-items="[ { &quot;logo&quot;: &quot;url&quot;, &quot;title&quot;: &quot;nome, &quot;subtitle&quot;: ... }]">` (closing quote missing after "nome")
Expected output: BLOCKING ERROR — "Malformed JSON in ppn-podium podium-items attribute. Missing closing quote after 'title' value. The component will not render."

### Test 3 — All valid
Input: "Updated GME/ARERA" badge with consistent inline styles, `$IT_today_date$` placeholder intact, correct nesting
Expected output: "PASS — Valid HTML, placeholders intact, styles consistent with design system."

## Input
- **Modified HTML**: the HTML block produced by wp-page-modifier
- **Block type**: INTRO or TESTO
- **Context**: which media queries and `<style>` blocks already exist on the page (to avoid duplicates or conflicts)

If existing media query context is missing → ask or read the complete source file.

## Workflow

### Step 1 — HTML structure validation
Verify:
- [ ] All opened tags have a corresponding closing tag
- [ ] Nesting is correct (no `</div>` closing a `<p>`, no crossed tags)
- [ ] No `<br />` with syntax errors for WP (accepted: `<br>`, `<br/>`, `<br />`)
- [ ] No `<script>` tags (not allowed in offer pages)
- [ ] HTML comments `<!-- ... -->` are syntactically correct

### Step 2 — ppn-* component validation
For each `ppn-*` component present in the modified HTML, verify:

**ppn-intro**: text content present, tag closed
**ppn-cta**: required attributes → `call-href` or `app-text`, `cta-color`
**ppn-cta-block-double**: required attributes → `text-title`, `first-cta-text` (for call-opened) or `first-cta-icon` (for call-closed), `compliance-text`, class `show-call-opened` or `show-call-closed`
**ppn-podium**: `podium-items` attribute present and containing valid JSON (array of objects with `logo`, `title`, `subtitle`, `rating`)
**ppn-accordion**: required attributes → `title`, `as` (typically "div")
**ppn-highlight**: text content present, tag closed
**ppn-callout**: required attributes → `type` (info/warning), `title`
**ppn-cta-fullwidth**: required attributes → `title`, `info-text`

### Step 3 — Placeholder validation
Scan all `$...$` patterns in the HTML and verify:
- [ ] Every placeholder present in the original is still present in the output (not accidentally removed)
- [ ] No placeholder has been modified (even partially: `$IT_acea` ≠ `$IT_Acea`)
- [ ] No spaces added inside dollar signs (`$ IT_acea $` → broken)
- [ ] If new placeholders were added (from electricity): verify they follow the naming convention `$IT_fornitore_TIPO_NUM_Campo$`

### Step 4 — Desktop/mobile card pattern validation
If the HTML contains offer cards, verify:
- [ ] For each `.desktop-card` there is a corresponding `.mobile-card` (and vice versa)
- [ ] Information is consistent between the two versions (same offer name, same price, same CTA)
- [ ] A media query managing `display: none/flex` between the two versions exists
- [ ] The media query uses the correct breakpoint: `768px`
- [ ] The media query appears only once in the file (not duplicated)

### Step 5 — Inline style validation
Verify consistency with the Papernest design system:
- [ ] Primary color: `#5A51FF` or `#5a51ff` or `#5a52ff` (all variants accepted)
- [ ] Table header secondary color: `#6c75f4`
- [ ] CTA green: `#00c5af`
- [ ] Benefits card background: `#f5f5ff`
- [ ] Offer card border: `2px solid #5A51FF`
- [ ] Card border radius: `8px`
- [ ] Card box shadow: `0 0 15px rgba(0, 0, 0, 0.1)` or similar
- [ ] Card font family: `Arial, sans-serif`
- [ ] Desktop card max-width: `900px`
- [ ] Mobile card max-width: `340px`

**Note**: minor color variations (e.g., `#5A51FF` vs `#5a52ff`) are warnings, not errors. Both work.

### Step 6 — CSS conflict check
- [ ] No `<style>` block with selectors that can collide with existing page styles
- [ ] If adding a new `<style>`: class names don't conflict with already-used classes
- [ ] No `!important` on properties that could override global WP styles (e.g., `body`, `a`, `p`)

### Step 7 — Output
If all checks pass:
```
✅ FE Validation: PASS
[Optional note about non-blocking warnings]
```

If there are errors:
```
❌ FE Validation: FAIL — [N] errors, [M] warnings

BLOCKING ERRORS:
1. **[Category]**: [Description] → [How to fix]

WARNINGS:
1. **[Category]**: [Description] → [Suggestion]
```

## Output
- **Verdict**: PASS or FAIL
- **Blocking errors**: numbered list with category, description, fix. The HTML MUST NOT go to WP while blocking errors exist
- **Warnings**: numbered list with category and suggestion. Don't block deploy but should be evaluated

## QA Gates
- [ ] Every blocking error is actually a bug that would break the page on WP (no false positives)
- [ ] All 6 workflow checks were performed (structure, ppn-*, placeholders, cards, styles, CSS conflicts)
- [ ] If the verdict is PASS, the validator actually checked everything (didn't skip checks)
- [ ] The validator didn't flag a valid WP Papernest pattern as an error (e.g., inline styles, custom tags)

---

*v0.1 — this skill stabilizes after 3-5 real validations. After each use: false positives? Missed errors? Redundant checks? Update only with evidence.*
