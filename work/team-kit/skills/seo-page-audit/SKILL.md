---
name: seo-page-audit
description: "Complete on-page SEO audit: headings, keywords, content, UX, linking, meta tags, performance. Trigger: 'seo audit', 'analyze page', 'check seo', 'on-page audit'"
---

# SEO Page Audit

## Intent

- **Goal**: Identify all on-page SEO issues and provide concrete fixes sorted by impact
- **Optimize for**: Coverage (don't skip any area) + actionability (every finding has a specific fix)
- **Success**: Report that allows fixing the page without further analysis
- **Failure**: Generic problems ("improve content") with no concrete guidance

## Gotchas

- **Shallow audit**: Saying "heading structure needs improvement" without saying WHICH heading and HOW — useless. Be specific
- **Keyword density false positives**: 3% density isn't automatically stuffing if the text is natural. Evaluate in context
- **Ignoring mobile**: Papernest has significant mobile traffic. Always check breakpoints and responsive layout
- **Unverifiable broken links**: If you can't make HTTP requests, flag links but mark as "to verify manually"
- **Confusing SEO with UX**: The page can have perfect UX but poor SEO (or vice versa). Analyze separately

## Runtime Rules

1. **Read the complete HTML** of the page before any judgment
2. **9 check areas** in order (see Workflow) — don't skip any
3. **3 severity levels**: Critical (blocks ranking), Medium (impacts but doesn't block), Low (improvement)
4. **Every finding has**: specific problem + where (line/element) + proposed fix
5. **Don't modify the file** — report only
6. **If you have GSC/Ahrefs data**, integrate into the analysis (current queries, positions, CTR)
7. **Comparison with brief** (if provided): verify that all headings and keywords from the brief are present
8. **Final verdict**: Publishable / Publishable with minor fixes / Needs revision

## Input

**Required:**
- HTML of the page to audit

**Optional:**
- SEO brief for the page (for structure comparison)
- GSC export (queries, CTR, position)
- Ahrefs export (target keywords, volume, difficulty)
- Live page URL (for context)

## Workflow

### Check 1 — Meta Tags
- Title tag: present, max 65 chars, main KW front-loaded
- Meta description: present, max 145 chars, CTA + main KW
- Canonical: present and correct
- Hreflang: present if multilingual page

### Check 2 — Heading Structure
- H1: unique, contains main keyword
- Hierarchy: H1 > H2 > H3 without skips (no H1 > H3)
- Every H2/H3 contains a relevant keyword (main or secondary)
- No empty or duplicate headings
- Comparison with brief (if provided): all headings present

### Check 3 — Keyword Coverage
- Main keyword: present in H1, first paragraph, title, meta description
- Keyword density: 1-2% main, 0.5-1% secondary
- Secondary keywords: distributed in relevant sections
- Variations and synonyms: present for naturalness
- Semantic entities: topic-related terms

### Check 4 — Content
- Word count: appropriate for page type (informational 800-1500, comparative 1200-2000)
- Quality: no filler, no duplicate content, no empty paragraphs
- Structure: short paragraphs (max 3-4 sentences), bullet lists where appropriate
- FAQ: present with schema markup (`<details><summary>`)
- Freshness: current dates and information (not obsolete)

### Check 5 — Internal Linking
- Count: min 3 contextual internal links
- Anchor text: descriptive with keywords (no "click here")
- Distribution: spread throughout content, not clustered
- Working links: valid papernest.it URLs (flag suspects)
- Deep linking: links to relevant internal pages, not just homepage

### Check 6 — UX & Readability
- Mobile-friendly: breakpoints present, no overflow, readable text
- Layout: well-separated blocks, clear visual hierarchy
- CTA: present, visible, with actionable text
- Images: alt text with keywords, appropriate dimensions

### Check 7 — WordPress Compatibility
- Gutenberg comments: `<!-- wp:paragraph -->`, `<!-- wp:heading -->` present
- No inline handlers (`onclick`, `onchange`)
- Prefixed classes (`.ckq-`, `.tk-`, `.ppn-`)
- JS wrapped in `setTimeout` + `try/catch`
- Radio/checkbox in `<div>` wrapper

### Check 8 — Design System
- Colors: conforming to Design System CAT
- Fonts: Avenir/Inter/Exo (no external fonts)
- Spacing: from standard scale
- Components: `ppn-deal`, `ppn-cta`, `ppn-callout` used correctly

### Check 9 — Schema & Structured Data
- FAQ schema: markup present and valid
- Breadcrumb: present
- Organization: present (if main page)

## Output

Structured report:

```
## Summary
X critical issues | Y medium | Z low
Verdict: [Publishable / Minor fixes / Needs revision]

## Detail by Area

### 1. Meta Tags
[finding with severity + fix]

### 2. Heading Structure
[...]

... (all 9 areas)

## Priority Fixes (top 5)
1. [most impactful fix]
2. ...
```

## QA Gates

| # | Check | Pass/Fail |
|---|-------|-----------|
| 1 | All 9 areas verified | No area skipped |
| 2 | Every finding has specific fix | No generic problems |
| 3 | Severity assigned | Every finding has Critical/Medium/Low |
| 4 | Final verdict | Present and justified |
| 5 | Brief comparison | If brief provided, gaps flagged |
