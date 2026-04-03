---
name: wp-page-modifier
description: "Primary skill for structural HTML modifications on the Papernest WP gas offers page. Receives instructions from Alessandro, uses the electricity page as reference, produces paste-ready HTML for WP without breaking anything. Trigger: any structural modification request for the gas page."
---

# WP Page Modifier

Executes structural modifications on the Papernest WP gas offers page, producing safe HTML for deployment in 2 blocks (intro + text).

## Intent
- Goal: produce modified HTML that Alessandro pastes into WP and works on the first attempt, zero fix iterations
- Optimize for: WP safety (no breakage) > fidelity to electricity page style > execution speed
- Sacrifice: decision-making autonomy — every change comes from Alessandro, never inferred or proactively suggested
- Success: Alessandro pastes the output into WP, the page renders correctly on desktop and mobile without manual intervention
- Failure: the pasted HTML breaks the layout, `$IT_*$` placeholders don't work, or manual post-paste editing is needed

## Gotchas
- **Broken placeholders**: `$IT_*$` and `$italy_*$` are dynamic WP variables. Even a single added space breaks them. Copy them character-by-character.
- **Desktop/mobile cards misaligned**: modifying only the desktop version and forgetting the mobile one is the most frequent mistake. Every change = 2 blocks.
- **Gas ≠ Electricity**: when copying patterns from the electricity page, change ALL units (kWh→Smc, PUN→PSV, 270 kWh→80 Smc). One missed conversion ruins credibility.
- **Non-standard ppn-* components**: `ppn-deal`, `ppn-cta`, `ppn-callout` have WP-specific syntax. Don't invent attributes — use only those present in existing code.

## Runtime Rules
1. **ALWAYS read the current gas code before modifying** — never work from memory, the code may have changed
2. **Preserve all placeholders** `$IT_*$`, `$italy_*$` — they are dynamic WP variables, touching them = broken page
3. **Never touch `KEEP AS-IS` blocks** — these are validated WP components that must not be altered
4. **Every offer card = desktop + mobile** — if you modify one version, modify the other with the same info
5. **Labeled output** — always indicate whether the block goes in the INTRO or TESTO field of WP
6. **Adapt to gas context** — when taking from electricity: Smc not kWh, PSV not PUN, 80 Smc not 270 kWh, "Solo Gas" not "Solo Luce"
7. **Tracking comments** — add `<!-- MODIFIED: brief description -->` above every modified block
8. **No inline JS** — only CSS (:has, :hover, media query) or native `ppn-*` components for interactivity

## Test Prompt

### Test 1 — Adding element from electricity page
Input: "Add the 'Updated with GME and ARERA data' badge in the gas intro, like the electricity one"
Expected output: HTML block of the badge with style identical to electricity (pill with purple dot, font 11px, border-radius 50px) but with text adapted to gas context. Labeled INTRO. Placeholders `$IT_today_date$` preserved. Positioned after `</ppn-intro>` and before navigation buttons.

### Test 2 — Moving internal element
Input: "Move the expert review card after the FAQ section"
Expected output: the review card (full HTML + CSS) removed from current position and inserted after the last `</h3>` + `</p>` of the FAQ section. No attributes or styles altered. Labeled TESTO.

### Test 3 — Edge case: different pattern replacement
Input: "Change the nav buttons to pill-buttons like the electricity page"
Expected output: the inline `<button>` elements with `onmouseover` replaced by `<a class="ppn-pill-button" href="#anchor">Label</a>`. Added `<style>` block with `.ppn-pill-button` and `.ppn-pill-button:hover` classes. Labeled INTRO. Anchor hrefs kept identical.

## Input
- **Alessandro's instruction**: textual description of the structural modification to apply
- **Current gas code**: read from `work/audit/migliori gas/output/codice_intro.html` and/or `codice_testo.html`
- **Electricity reference code**: provided in conversation as clean HTML (intro + text separated)
- If instruction is missing → ask Alessandro what to modify and stop
- If gas code is unreadable or files don't exist → report error and stop

## Workflow

### Step 1 — Understand the instruction
Read Alessandro's instruction and classify:
- **Type**: addition (new element), move (reposition existing), replacement (swap pattern), removal (delete element)
- **Scope**: intro, text, or both
- **Electricity dependency**: need to take inspiration/code from electricity? If yes, which section?

### Step 2 — Read the code
Read the relevant gas file (intro and/or text). If electricity reference is needed, locate the corresponding block.

### Step 3 — Present plan
Show Alessandro:
```
**Change**: [1-2 line description]
**File**: intro / text / both
**Position**: [after/before which element, referencing HTML comment or H2/H3]
**Electricity source**: [yes/no — if yes, which block]
**Gas adaptations**: [list of what changes from electricity: text, units, placeholders]
**WP risk**: low / medium / high + reasoning
```

### Step 4 — Await approval
Do not proceed without explicit OK from Alessandro. If he requests changes to the plan, update and re-present.

### Step 5 — Execution
Produce the modified HTML:
1. Copy the existing gas block as base (or the electricity block if it's an addition)
2. Apply the requested modification
3. Adapt to gas context (units, placeholders, text)
4. Add `<!-- MODIFIED: ... -->` comment
5. Verify that both desktop and mobile are updated (if card)

### Step 6 — Internal validation
Quick check before delivery:
- [ ] All HTML tags are properly closed
- [ ] All `$IT_*$` and `$italy_*$` placeholders are intact
- [ ] No `KEEP AS-IS` block has been touched
- [ ] If card: both desktop and mobile are updated
- [ ] Inline styles consistent with Papernest design system
- [ ] `<!-- MODIFIED -->` comment present

### Step 7 — Pass to review
Invoke ppn-ux-reviewer and ppn-fe-validator on the output. If both pass → deliver. If warnings/errors → fix and re-validate.

### Step 8 — Delivery
Present to Alessandro:
```
## Output: [INTRO / TESTO]

[Modified HTML]

**What changed**: [bullet list of applied modifications]
**Where to paste**: [WP intro field / WP text field]
```

## Output
- **Modified HTML**: HTML block(s) ready for copy-paste into WP, labeled INTRO or TESTO
- **Changelog**: bullet list of what changed from the previous version
- **Warnings**: any notes from ppn-ux-reviewer or ppn-fe-validator

## QA Gates
- [ ] The HTML renders correctly in a browser (closed tags, valid nesting)
- [ ] All `$IT_*$` placeholders present in the original code are preserved in the output
- [ ] No KEEP AS-IS block has been altered
- [ ] If the change involves offer cards: both desktop AND mobile are updated
- [ ] The output is correctly labeled (INTRO / TESTO)
- [ ] The output contains only the modified part + enough context for positioning, not the entire file

---

*v0.1 — this skill stabilizes after 3-5 real modifications. After each use: what worked, what broke, what was ambiguous. Update only with evidence.*
