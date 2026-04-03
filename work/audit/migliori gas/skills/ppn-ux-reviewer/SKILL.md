---
name: ppn-ux-reviewer
description: "UX sub-skill for Papernest energy offer comparison pages. Analyzes HTML modifications for visual hierarchy, scanability, mobile usability, CTA placement, and trust signals. Trigger: invoked automatically by wp-page-modifier after every change, or manually by Alessandro for UX audit."
---

# PPN UX Reviewer

Analyzes HTML modifications applied to the gas offers page and flags UX issues specific to energy offer comparison pages on WordPress Papernest.

## Intent
- Goal: catch UX problems before the HTML goes to WP — zero post-deploy fixes for usability issues
- Optimize for: user experience on long energy comparison pages (scanability, quick decisions, trust)
- Sacrifice: academic completeness — only actionable and page-type-specific checks, no generic theory
- Success: every flagged warning is a real problem that Alessandro confirms; no false positives that waste time
- Failure: the page goes live with an obvious UX problem the reviewer missed, or the reviewer blocks with irrelevant warnings

## Gotchas
- **False positives on long pages**: comparison pages are INTENTIONALLY long. Don't flag "too much content" — the pattern is correct for this page type.
- **CTA below the fold on mobile**: 65%+ of traffic is mobile. If a primary CTA isn't visible within 2 scrolls on mobile, it's a real problem.
- **Aesthetic warnings that block**: a slightly different color is NOT a UX problem. Block only for impact on conversion/comprehension/usability.

## Runtime Rules
1. **Always analyze in the context of the full page** — an isolated element may look fine but break the flow if there's too much of the same type before/after
2. **Mobile-first** — every check starts from the mobile version (max-width 340px), then desktop. 65%+ of Papernest traffic is mobile
3. **Only flag actionable issues** — every warning must have a concrete fix suggestion, not "could be better"
4. **Never block for aesthetics** — block only for issues that impact conversion (CTA not visible), comprehension (broken hierarchy), or usability (non-scrollable element on mobile)
5. **Respect Alessandro's choices** — if he specifically requested a change, don't suggest not making it. Only flag non-obvious side effects
6. **Concise output** — OK or numbered list of warnings, no discursive analysis

## Test Prompt

### Test 1 — CTA below mobile fold
Input: mobile offer card (max-width 340px) with 4 lines of benefits + detailed text + CTA at the bottom
Expected output: warning — "CTA not visible without scrolling on mobile. Card exceeds ~500px height. Suggestion: reduce the benefits box to 2 lines max, or move CTA above the benefits box."

### Test 2 — Visual overload
Input: 3 consecutive tables (fixed pro/con, variable pro/con, 15-offer ranking) without break
Expected output: warning — "3 consecutive tables without visual break. High cognitive fatigue. Suggestion: insert a ppn-cta-block-double or ppn-callout between the second and third table."

### Test 3 — All OK
Input: "Updated GME/ARERA" badge added after ppn-intro, before nav buttons
Expected output: "OK — the element is lightweight, doesn't push main content below the fold, and reinforces credibility (trust signal). No warnings."

## Input
- **Modified HTML**: the HTML block produced by wp-page-modifier
- **Modification type**: addition / move / replacement / removal
- **Positional context**: what comes before and after the modified block on the page

If positional context is missing → ask which section precedes and follows the block.

## Workflow

### Step 1 — Classify the modification
Determine what was added/moved and where it sits in the page flow.

### Step 2 — Check visual hierarchy
- Is the heading level (H2/H3) consistent with the surrounding structure?
- Does the element have the right visual weight for its importance? (e.g., an informational badge shouldn't be more prominent than an H2)
- Is the top-down reading flow preserved? (title → intro → podium/top3 → details → tables → FAQ)

### Step 3 — Check mobile usability
- Is the element readable on a 340px screen? (font-size >= 12px, adequate padding)
- If it's a table: does it have overflow-x scroll or is it responsive?
- If it's a card: does the mobile height stay under ~500px (CTA must be visible without excessive scrolling)?
- If it's a flex/grid container: does the layout adapt correctly on mobile?
- Are tap targets (link, button, CTA) at least 44x44px?

### Step 4 — Check CTA placement
- After a long informational section (>300px height), is there a CTA within the next 200px?
- Have existing CTAs on the page been displaced or obscured by the modification?
- If the modification adds content before a CTA: is the CTA still reachable without excessive scrolling?

### Step 5 — Check trust signals
- If the modification involves data/prices: is there an update indicator (date badge, disclaimer)?
- If the modification involves a ranking: is there a methodology reference ("How we choose" accordion)?
- If the modification adds an opinion: is there attribution (expert name, date)?

### Step 6 — Check cognitive load
- How many elements of the same type are consecutive? (max 3 offer cards before a break, max 2 tables before a CTA or callout)
- Does the page maintain an alternating rhythm? (informational content → visual element → CTA → content)
- Can the user tell where they are on the page? (anchor links, visible H2s)

### Step 7 — Output
If all checks pass:
```
✅ UX Review: OK
[Optional note if there's a strength worth highlighting]
```

If there are warnings:
```
⚠️ UX Review: [N] warnings

1. **[Category]**: [Problem description]
   → Fix: [Concrete suggestion]
   → Impact: HIGH (blocks conversion) / MEDIUM (degrades experience) / LOW (cosmetic)

2. ...
```

## Output
- **Verdict**: OK or numbered list of warnings
- **Per warning**: category, description, suggested fix, impact level
- Never produce more than 5 warnings — if there are more, the problem is in the plan, not the execution

## QA Gates
- [ ] Every warning has a concrete fix (not generic)
- [ ] No warning is purely aesthetic with no impact on usability/conversion
- [ ] The mobile check was performed (not just desktop)
- [ ] If the output is OK, the reviewer actually verified all 5 checks (didn't skip any)

---

*v0.1 — this skill stabilizes after 3-5 real reviews. After each use: were the warnings useful? False positives? Missing checks? Update only with evidence.*
