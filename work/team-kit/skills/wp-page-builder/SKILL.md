---
name: wp-page-builder
description: "Generates or modifies WordPress Gutenberg-compatible HTML for papernest.it. Handles WP constraints, custom blocks, Design System CAT. Trigger: 'html wordpress', 'modify wp page', 'gutenberg code', 'wp-page'"
---

# WP Page Builder

## Intent

- **Goal**: Produce HTML that works 100% when copy-pasted into WordPress Gutenberg, no manual modifications needed
- **Optimize for**: WP compatibility, first-attempt success, maintainability
- **Sacrifice**: Code elegance (WP has its constraints, respecting them > beautiful code)
- **Success**: Copy-paste into WP, save, preview = everything works
- **Failure**: Broken layout, JS not executing, lost styles, missing elements

## Gotchas

- **WP autoparagraph** (`wpautop`): Auto-wraps text in `<p>`. If an `<input>` or `<radio>` is a direct child of root, WP wraps it in `<p>` and layout breaks. ALWAYS put in `<div>` wrapper
- **Inline handler stripping**: WP removes `onclick`, `onchange`, `onsubmit`. Use ONLY `addEventListener` via `<script>`
- **JS execution timing**: DOM might not be ready when the script runs. ALWAYS wrap in `setTimeout(fn, 300)` + `try/catch`
- **CSS class collision**: The WP theme has generic classes (`.card`, `.btn`, `.container`). ALWAYS use prefixes (`.ckq-`, `.tk-`, `.ppn-`)
- **CSS `~` selector**: Works ONLY between direct siblings of the same parent. If elements are nested differently, it won't work
- **Missing Gutenberg comments**: Without `<!-- wp:paragraph -->` and `<!-- wp:heading -->`, Gutenberg treats everything as a single HTML block
- **External fonts**: Can't load fonts via `<link>` — use only those in the theme (Avenir, Inter, Exo)
- **Plugins**: Can't install any. Everything must work with pure HTML/CSS/JS
- **Style injection from Google Sheet**: If the page loads Sheet data, the HTML may contain unexpected `<style>` tags. ALWAYS sanitize with `.replace(/<style>.*?<\/style>/gi, '')`

## Runtime Rules

1. **Mandatory pre-step**: activate `ppn-design-system` to verify Design System CAT conformity
2. **One file = one WP block**: `codice_intro.html` (H1 + intro), `codice_testo.html` (full body)
3. **`codice_intro.html` = manual H1**: often managed directly in WP, don't overwrite unless requested
4. **Zero inline handlers**: only `addEventListener` in `<script>`
5. **All `<input>`/`<radio>`/`<checkbox>`** inside `<div>` wrapper — NEVER direct children of root
6. **JS wrapping**: `setTimeout(function(){ try { ... } catch(e) { console.warn(e); } }, 300);`
7. **Prefixed classes**: `.ckq-` (quiz), `.tk-` (content), `.ppn-` (components) — zero generic classes
8. **Gutenberg comments**: every block with `<!-- wp:paragraph -->`, `<!-- wp:heading {"level":N} -->`

## Available WP Components

| Component | Use | Example |
|-----------|-----|---------|
| `<!-- wp:paragraph -->` | Text paragraphs | `<!-- wp:paragraph --><p>Text</p><!-- /wp:paragraph -->` |
| `<!-- wp:heading -->` | Heading H2-H6 | `<!-- wp:heading {"level":2} --><h2>Title</h2><!-- /wp:heading -->` |
| `<ppn-deal>` | Supplier offer card | Custom block with offer data |
| `<ppn-cta-block-double>` | Double CTA (electricity + gas) | Block with 2 CTA buttons |
| `<ppn-callout>` | Highlighted box | Important info, tips |
| `<details><summary>` | FAQ/accordion | FAQ schema markup |

## Input

- Content to transform into WP HTML (text, brief, or existing HTML)
- Block type: intro or text
- Specific instructions (if modifying an existing file)

## Workflow

1. Read the instructions/content to transform
2. Activate pre-step `ppn-design-system`
3. Structure HTML with correct Gutenberg comments
4. Apply prefixed classes, theme fonts, token colors
5. If JS needed: wrap in setTimeout + try/catch, addEventListener only
6. If form elements present: verify `<div>` wrapper
7. Validate with QA checklist

## Output

HTML file ready for copy-paste into WordPress Gutenberg.

## QA Gates

| # | Check | Pass/Fail |
|---|-------|-----------|
| 1 | Valid HTML | No unclosed tags, correct nesting |
| 2 | Gutenberg comments | Present on every block |
| 3 | Zero inline handlers | No onclick/onchange/onsubmit |
| 4 | Input/radio in wrapper | All in `<div>`, never root children |
| 5 | JS wrapping | setTimeout + try/catch |
| 6 | Prefixed classes | .ckq- / .tk- / .ppn- on all |
| 7 | Design System | Colors, fonts, spacing from spec |
| 8 | No external fonts | Only Avenir, Inter, Exo from theme |
| 9 | No plugin dependencies | Pure HTML/CSS/JS only |
