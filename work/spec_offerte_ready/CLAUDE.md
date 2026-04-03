# CLAUDE.md — spec_offerte_ready

Production-ready pipeline for generating energy offer landing pages on papernest.it.
Each page outputs two HTML files: `codice_intro.html` + `codice_testo.html`.

**Design System mandatory**: before generating HTML, read `personal/skills/ppn-design-system/SKILL.md` and consult `work/landing-risparmio/design-system/DESIGN_SYSTEM_SPEC.md` for colors, fonts, spacing, components.

---

## Mandatory pipeline (Pattern: Gate)

```
skill_pre_analisi.md → Differentiation Report → [human approval] → skill_offerta.md → HTML
```

**Do not skip the pre-analysis.** Without the Differentiation Report, headings, FAQs, and internal links converge across pages and cannibalize each other.

**Output Contract**: the Differentiation Report has 9 mandatory sections (see `skill_pre_analisi.md § Output Contract`). `skill_offerta.md` validates them BEFORE starting — if a section is missing, STOP.

---

## The two skills

### 1. `skill_pre_analisi.md` — Keyword pre-analysis + differentiation
- **Trigger**: new offer page to generate
- **User input**: offer name + 5 target keywords with volume
- **Output**: Differentiation Report (9 sections: cannibalization, H2/H3/FAQ directives, internal links, content angle, competitor table, self-evaluation)
- **Internal pipeline**: 5 phases (keyword validation → GSC check → pattern extraction → SERP analysis → report generation)
- **Final gate**: report shown to user for approval before proceeding

### 2. `skill_offerta.md` — Offer Page Generator (Level 4)
- **Trigger**: after approval of the Differentiation Report
- **Input**: offer name (+ report from pre-analysis as context)
- **Output**: `codice_intro.html` + `codice_testo.html` + 7 FAQ + Yoast documentation
- **Internal pipeline**: 5 phases (data collection → validation → changeset → generation → reflection)
- **Mandatory changeset**: show user every substitution before generating (Grigorev principle)

---

## File structure

```
data/
  gsc/
    Queries.csv          # GSC queries for supplier cluster (cannibalization check)
    Pages.csv            # GSC pages for supplier cluster
  template/*/           # Already generated HTML pages (one folder per offer)
  page_registry.md      # Cross-page registry: H2, H3, FAQ, links, angles for each page
  PO_Offerte_E_MLIBERO_*.xml  # ARERA electricity prices (free market)
  PO_Offerte_G_MLIBERO_*.xml  # ARERA gas prices (free market)

references/
  codice_intro_reference.html   # Gold standard template (Fixa Time Plenitude) — intro section
  codice_testo_reference.html   # Gold standard template (Fixa Time Plenitude) — text section
  link_pool.md                  # 633+ papernest.it internal URLs for internal linking

Agentic_Design_Patterns_Riassunto_IT 2.pdf  # Reference book (Antonio Gulli) on applied patterns
contesto_iniziale.md            # Context on Alessandro and role at Papernest
```

---

## Absolute guardrails (skill_offerta)

- **NEVER invent prices, dates, or conditions** — zero creativity on factual data
- **NEVER modify HTML/CSS structure** of the template — data substitution only
- **NEVER overwrite existing files** without explicit confirmation
- **NEVER include Schema JSON-LD** (removed by manager's decision)
- **NEVER use `<ppn-cta>`** in cards (use `<a class="pn-btn-cta">`)
- **NEVER reuse identical or near-identical H2s from already generated pages** — each page must have original H2 wording to avoid copy-paste effect; always consult `data/page_registry.md` and the Pattern Registry before choosing. Keyword optimization and SEO must be maintained, but with different phrasing.
- **NEVER include `<link>` Google Fonts**
- If a required field is missing: immediate STOP with list of missing items

---

## Implemented Agentic Design Patterns

Both skills implement 6 patterns from Gulli's book: **Prompt Chaining, Reflection, Tool Use, Parallelization, Evaluation, Human-in-the-Loop**. See the skills for detailed per-phase application.

---

## Updating the page_registry

After every approved HTML generation, update `data/page_registry.md` with:
- Offer name + supplier
- Assigned H2/H3 per section
- FAQs used
- Internal links included
- Chosen content angle

This file is the source of truth for cross-page differentiation. Keeping it up to date is mandatory.
