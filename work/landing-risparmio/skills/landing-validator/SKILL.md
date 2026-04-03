---
name: landing-validator
description: "Audits codice_testo.html for the bill check-up landing. 9 checks: WP compat, JS binding, Sheet integration, CSS radio gate, pricing, canvas pie, CTA links, Sheet data quality, partner consistency. Activate before every publish or after substantial changes."
---

# Landing Validator — Bill Check-up

Control and debug skill for the landing page. Finds problems **before** they become production bugs.

## Intent

- Goal: identify all potential breakage points in `codice_testo.html`
- Success: the report lists every issue with severity, cause, and proposed fix
- Failure: reporting only superficial problems without root cause diagnosis

## Gotchas

- **WP strips inline handlers**: even if the code is correct, WP can remove `onclick`/`onchange`. ALWAYS search for these patterns in the HTML.
- **try/catch silently swallows errors**: if a function throws, `catch(e){}` hides it. Critical points must be checked logically, not just by looking for `console.error`.
- **buildAccordion/buildQuizOffers injection**: the match key is `.nm` textContent vs name in Sheet. A single character difference (e.g., "Iren Luce Gas" vs "Iren") causes silent injection failure.
- **Empty or wrong LANDING_DATA_URL**: if the URL is `''` or not HTTPS, the fetch won't start. Always check.
- **Malformed Sheet JSON**: if a Sheet cell contains HTML with unescaped quotes, the JSON may be invalid. The fetch fails silently (goes to `.catch`).
- **3D pie and canvas**: the canvas draws only if `document.getElementById('tk-pie3d')` finds the element. If the ID changed or the canvas is inside a `display:none` at draw time, it stays blank.
- **Radio gate and `~` siblings**: the CSS `~` selector works only between direct siblings of the same parent. Any HTML restructuring that moves a radio out of its container breaks quiz navigation.
- **`_quizDone` flag**: if `updateBars()` is called before `_landingData` loads, it uses the random fallback. If called after the Sheet doesn't respond (timeout), same thing. Verify the fetch has the right timeout.
- **Accordion `.nm` names**: after every `<summary>` modification, re-verify that names match EXACTLY the keys in the Sheet "Offerte" tab.
- **CSS `.tk` prefix**: bars and other components inside `.ckq` must have a `<div class="tk">` wrapper to maintain styles. Verify after every section move.

## Runtime Rules

1. Read `codice_testo.html` in full before producing the report (in 150-line chunks)
2. For each problem category, assign severity: 🔴 Critical / 🟡 Medium / 🟢 Low
3. Propose the exact fix (not generic) for every critical problem
4. Verify the 9 check categories in the order listed in the Workflow
5. If you find a critical problem, flag it immediately without waiting for the final report
6. Don't modify the file — only analyze and report
7. To verify Sheet integrity, read the JSON from the endpoint if available
8. Document cases you can't verify (e.g., WP runtime, live fetch)

## Test Prompt

### Test 1 — Post-modification
Input: "I moved the bar chart inside the quiz, verify nothing broke"
Expected behavior: checks that `id="tk-bars"` is unique, that the `.tk` wrapper is present, that `updateBars()` is still connected to `runCalc()`.

### Test 2 — Pre-publish
Input: "I'm about to publish on WP, run the validator"
Expected behavior: full report on all 9 checks, with prioritized fix list before publish.

### Test 3 — Sheet debug
Input: "The accordion offers aren't updating from the Sheet"
Expected behavior: verifies LANDING_DATA_URL, verifies `.nm` names vs Sheet keys, verifies JSON endpoint, proposes debug steps.

## Input

- `codice_testo.html` (always)
- Sheet endpoint URL (optional — to verify it responds with valid JSON)
- Symptom description (optional — to prioritize checks)

## Workflow

### Check 1 — WP Compatibility
- [ ] Zero `onclick`/`onchange`/`onfocus` inline in the HTML
- [ ] All `<input type="radio/checkbox">` inside `<div>` wrappers (not direct children of root)
- [ ] Zero generic CSS classes without prefix (`.card`, `.btn`, `.box`)
- [ ] Zero Google Fonts or external CSS `<link>`
- [ ] Zero unsupported plugin-specific markup

### Check 2 — JS Binding Integrity
- [ ] All IDs referenced in JS exist in HTML: `ck-spesa`, `ck-forn`, `ck-reg`, `ck-gr`, `ck-calc-btn`, `tk-bars`, `tk-pie3d`, `ck-res-body`
- [ ] All `name` references exist: `ck-tipo`, `ck-casa`, `ck-pers`, `ck-uso`, `tk-dn`
- [ ] `runCalc()` has DOUBLE listener: `click` on `#ck-calc-btn` + `change` on `#ck-gr`
- [ ] `updateBars()` called ONLY from `runCalc()`, not from live listeners
- [ ] `drawPie3dFull()` called both at init and on canvas click and radio `tk-dn` change

### Check 3 — Sheet Integration
- [ ] `LANDING_DATA_URL` is not empty string
- [ ] `buildAccordion()` injects into `.acc-offers`, NOT into `.acc-body`
- [ ] `buildQuizOffers()` injects into `.ckq-off-luce`, `.ckq-off-gas`, `.ckq-off-both`
- [ ] Names in `<div class="nm">` match EXACTLY the Sheet keys: "Enel Energia", "Iren", "Acea Energia", "Eni Plenitude", "A2A Energia", "Edison", "Sorgenia", "Illumia"
- [ ] The fetch has `.catch` with fallback (doesn't crash the page if Sheet is down)
- [ ] `offerte_db` array present in the JSON response (if Offerte_DB tab exists)
- [ ] `normalizeOffers()` called before `buildAccordion()` in the fetch callback

### Check 4 — CSS Radio Gate
- [ ] `#tk-bars` appears ONLY ONCE in the DOM
- [ ] The `#tk-bars` inside `.ckq-sr` has `<div class="tk">` wrapper to maintain styles
- [ ] The original (old) bars section has been removed
- [ ] Quiz radio gate: every radio is a sibling of the divs it controls (same parent)
- [ ] `~` selectors not used between elements of different parents

### Check 5 — Pricing & Estimates
- [ ] No hardcoded estimates in the main landing (excluding quiz fallback)
- [ ] `updateBars()` uses formula `calcEstimate()`: unit_price x consumption + monthly_CCV x 12 when `_landingData` is available
- [ ] Random fallback active only if `_landingData === null`
- [ ] Formula for variable offers uses `sf.var_luce`/`sf.var_gas` flag (not `< 0.05` heuristic)
- [ ] All estimates use `_userKwh`/`_userSmc` (not ISTAT defaults after quiz completion)

### Check 6 — Canvas Pie Chart
- [ ] `<canvas id="tk-pie3d">` exists in the HTML
- [ ] `drawPie3dFull()` called once at init (outside any `if`)
- [ ] The canvas is not inside an element with `display:none` at page load
- [ ] Canvas click handler and radio `tk-dn` change handler are registered

### Check 7 — CTA & Links
- [ ] No papernest link with `/offerte/` leading to 404 (verify URL pattern)
- [ ] `codice_intro.html` is still empty
- [ ] `<ppn-cta-block-double>` has all required attributes
- [ ] No broken links or unsubstituted URL placeholders

### Check 8 — Sheet Data Quality (if URL available)
- [ ] Endpoint responds with valid JSON (not HTML error)
- [ ] `config.PUN` and `config.PSV` are numbers, not null
- [ ] `fornitori` array has at least 8 elements
- [ ] At least 3 suppliers have `rec: true`
- [ ] "Offerte" tab has at least some non-empty `accordion_html`

### Check 9 — Partner Consistency
- [ ] `data-partner` attributes on `<details>` match the partner flag in the Fornitori tab
- [ ] Partners in Offerte_DB have corresponding rows in Fornitori
- [ ] `applyTipoFilter()` called after `buildAccordion()`

## Output

Structured report with:
- **Summary**: X critical / Y medium / Z low
- **Critical issues**: description, cause, exact fix
- **Medium issues**: description + suggestion
- **Low issues**: compact list
- **Ready to publish**: ✅ Yes / ❌ No (only if zero critical)

## QA Gates

- [ ] All 9 checks completed
- [ ] Every critical issue has a specific proposed fix
- [ ] No WP compatibility issue left open
- [ ] Sheet integration verified
- [ ] Clear final verdict: publish OK or what to fix first

---

v1.1 — Bill check-up landing. Covers WP compat, JS binding, Sheet integration, CSS radio gate, pricing, canvas pie, CTA links, Sheet data quality, partner consistency.
