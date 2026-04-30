# Octopus Reviews — Frontend Build Brief

**Audience:** Claude Code (terminal session)
**Project root:** `work/recensioni-sentiment/`
**Reference template:** `work/recensioni-sentiment/pages/octopus/octopus_dashboard_intro_concepts.html` → Concept 01 ("Control room")
**Status:** POC. Render Octopus vs Enel only. Architecture must extend to all 12 suppliers in `MAIN SCRAPING RECENSIONI.xlsx`.

---

## 0. Mandatory pre-flight

Execute in order before writing any production code:

1. **Invoke `grill-me`** — interrogate the user on every ambiguity in this brief (CTA copy, Enel cluster scores availability, final-analysis source, mobile breakpoints, dropdown empty-state, accordion default state, etc.). Do not assume. Do not start coding until answers are recorded.
2. **Read `work/design-system/CLAUDE.md`** — the `ppn-design-system` skill is a hard gate for any HTML/CSS that ships to Papernest WP. Adhere to its rules.
3. **Read `work/recensioni-sentiment/CLAUDE.md`** — confirm data shape, append-only rules, MAIN xlsx as source of truth.
4. **Inspect Concept 01** in the reference HTML to lock the visual language (typography, spacing, color tokens, pill/track/cluster components). Reuse tokens from `:root` defined there.

---

## 1. Goal

> **Origin:** design idea derived from **Concept 01 ("Control room")** in `work/recensioni-sentiment/pages/octopus/octopus_dashboard_intro_concepts.html`. User selected it as visual baseline; this brief iterates on top (inverted columns + added comparator).

Build the **intro block** for the Octopus reviews page on papernest.it. The block sits above the first H2 of the article and contains:

- A dashboard summarizing Octopus's sentiment analysis results (49 comments, score 74/100, 5 clusters).
- A short editorial paragraph explaining methodology (YouTube + Reddit scraping, AI-assisted sentiment).
- A primary CTA (copy: TBD via grill-me).
- A **competitor comparator**: dropdown + reveal showing FIFA-stats-style head-to-head between Octopus and a chosen competitor, cluster by cluster, with real review excerpts.

Final deliverable ships as **WordPress Gutenberg blocks** inside the existing Papernest WP environment.

---

## 2. Data

### Octopus (MAIN)
- Comments: 49 total → 31 positive, 10 neutral, 8 negative
- Overall score: **74/100**
- Clusters (5 — `Ricarica EV` is REMOVED from this page):
  | Cluster | Comments | Pos / Neu / Neg | Score |
  |---|---|---|---|
  | Tariffe e risparmio | 14 | 8 / 3 / 3 | 19 |
  | Assistenza e cambio tariffa | 10 | 8 / 1 / 1 | 17 |
  | App e bolletta | 8 | 5 / 2 / 1 | 12 |
  | Attivazione | 5 | 2 / 2 / 1 | 8 |
  | Altro | 4 | 2 / 1 / 1 | 5 |
- Note: cluster scores must sum to overall score (19+17+12+8+5 = 61 ≠ 74). **Flag this discrepancy in `grill-me`** — likely missing cluster after removing Ricarica EV (was 13 pt). Decide with user: redistribute, recompute, or keep delta visible.

### Enel (POC competitor)
- Cluster scores: **availability TBD via grill-me**. If not yet computed, propose a placeholder strategy that the user can override later.

### Future suppliers
- 11 additional sheets in MAIN xlsx (Plenitude, Iren, Sorgenia, Edison, Acea, A2A, Hera, Estra, Illumia, Dolomiti, Dolomiti). All currently lack cluster scoring — out of scope for this POC, but the data layer must accept them when ready.

---

## 3. Layout specification

### 3.1 Container
Single bordered card, full content width, light Papernest paper background. Reuse Concept 01 visual language but **invert horizontal composition**.

### 3.2 Top row (two columns)

**Left column — `~60%` width — "Overall Ranking" panel**
- Kicker: `Overall ranking`
- Big score: `74/100` (Papernest violet, Concept 01 size)
- Sentiment row: 3 tiles (`Positivi 31` / `Neutri 10` / `Negativi 8`) — green / orange / red accents, same component as Concept 01 `.sent`
- Cluster list (5 rows, no Ricarica EV): each row = name + `N commenti — pos/neu/neg` meta + horizontal sentiment bar (pos/neu/neg widths) + score on the right

**Right column — `~40%` width — Methodology + CTA**
- Brandline "Octopus Energy Italia")
- H2 (or H1 depending on WP page hierarchy — confirm via grill-me)
- Body paragraph (Italian, ~3 lines): "Abbiamo raccolto i commenti dei clienti e degli ex clienti Octopus su YouTube e Reddit, e li abbiamo analizzati con il supporto dell'AI per misurare il sentiment cluster per cluster." (final wording → italian-proofreader pass)
- CTA button (copy TBD) - use $IT_NRJ0_fullwidth_general$

### 3.3 Bottom row — Comparator panel (full container width)

Inside the same card, separated by a divider.

**Closed state:**
- Heading: `Confronta ora le recensioni di Octopus con quelle degli altri fornitori
- Inline form: `<select>` dropdown (only "Enel" option enabled; other suppliers listed as `disabled` with a "Coming soon" suffix) + `Scopri subito` submit button to the right
- Empty-state message if user clicks without selecting (TBD via grill-me)

**Open state (after submit):**

Renders inline below the form. Do not reflow the rest of the page.

1. **Versus header:**
   `[Octopus fac-simile logo] [74/100] — vs — [Enel score/100] [Enel fac-simile logo]`
   Center-aligned, FIFA-stats-style. Both logos same size.

2. **5 cluster accordions** (one per Octopus cluster, no Ricarica EV):
   - **Collapsed:** `[Octopus score] · [Cluster name] · [Competitor score]` with a chevron indicating expandable. Octopus score on the far left, competitor score on the far right.
   - **Expanded:**
     - H3 = cluster name
     - Mini comparative analysis paragraph (2–4 sentences, AI-generated or user-provided — TBD via grill-me)
     - Two side-by-side review cards:
       - **Left:** Octopus review excerpt (text, author, platform, source link)
       - **Right:** Competitor review excerpt (same fields)
     - Cards must visually mirror each other.

3. **Final overall comparison block** below all accordions:
   - Headline + paragraph summarizing the full Octopus-vs-Enel comparison
   - Source TBD via grill-me (AI-generated from cluster analyses, or hand-written by user)

---

## 4. Mechanic — dropdown → reveal

**Constraint:** WordPress Papernest. Must run inside Gutenberg blocks without backend changes.

**Decision needed (propose during grill-me):**

| Option | Pros | Cons |
|---|---|---|
| Inline JSON + vanilla JS | No external deps, ships with the page, fastest POC | Data lives in HTML; updates require WP edit |
| External JSON fetched at runtime | Decouples data from markup, easy to extend | Needs hosting (CDN, theme assets, or REST endpoint) |
| Google Apps Script + sheet | Editable by non-devs | Latency, CORS, key management |
| WP custom block + REST | Cleanest long-term | Highest dev cost |

**Recommended for POC:** inline JSON object embedded in a `<script type="application/json">` tag inside a Gutenberg `Custom HTML` block, with a small vanilla JS controller. Justify choice (or override) with the user during `grill-me` before implementing.

**Data shape (proposed):**
```json
{
  "octopus": {
    "score": 74,
    "sentiment": { "pos": 31, "neu": 10, "neg": 8 },
    "clusters": [
      { "id": "tariffe", "name": "Tariffe e risparmio", "score": 19, "comments": 14, "mix": [8,3,3] }
    ]
  },
  "competitors": {
    "enel": {
      "score": 0,
      "clusters": [ { "id": "tariffe", "score": 0, "analysis": "...", "review": { "text": "...", "author": "...", "platform": "reddit", "url": "..." } } ],
      "overall_analysis": "..."
    }
  },
  "octopus_reviews_per_cluster": {
    "tariffe": { "text": "...", "author": "...", "platform": "reddit", "url": "..." }
  }
}
```

Adjust shape after grill-me confirms what data is actually available.

---

## 5. WordPress integration

- Final HTML must live inside Papernest Gutenberg blocks. Decide between:
  - **Pure `Custom HTML` block** with inline `<style>` + `<script>` — simplest, self-contained
  - **Mix:** `ppn-deal` / `ppn-cta` / `ppn-callout` for stock pieces (CTAs, callouts) + `Custom HTML` for the dashboard + comparator
- All styles must be **scoped** (prefix selectors with a unique class, e.g. `.ppn-octopus-reviews`) to avoid bleeding into surrounding article CSS.
- Respect the design-system gate: typography, spacing, colors, button shapes from `work/design-system/`.

---

## 6. Scalability requirements

This is the first of 12 supplier review pages. Design for reuse:

1. **Templating:** the same component must render any supplier as the "primary" with any other as "competitor". Hardcode nothing supplier-specific in the markup; drive from data.
2. **Cross-linking:** when more pages exist, the comparator dropdown must allow jumping from supplier-A's page to supplier-B's page (or fetching the cross-data). Propose strategy during `grill-me` (separate page per supplier vs. shared page with router param).
3. **Data layer:** keep the JSON contract (Section 4) supplier-agnostic. The page receives `{ primary, competitors[] }` and renders.

---

## 7. Skills to invoke

| Step | Skill | Trigger |
|---|---|---|
| Pre-coding alignment | `grill-me` | Before any implementation work |
| HTML/CSS production | `ppn-design-system` | Mandatory gate for all WP-bound markup |
| Italian copy QA | `italian-proofreader` | After all Italian copy is finalized, before delivery |

If any of these skills are missing or named differently in `personal/skills/ROUTING.md`, look them up and use the canonical names — do not invent.

---

## 8. Acceptance criteria

- [ ] `grill-me` session completed and answers recorded in this file (append a `## Grill-me answers` section)
- [ ] Cluster-score-vs-overall delta resolved with user (74 vs 61)
- [ ] Enel cluster data sourced or placeholder strategy approved
- [ ] CTA copy confirmed
- [ ] Final comparison analysis source confirmed (AI vs human)
- [ ] HTML/CSS passes `ppn-design-system` gate
- [ ] All Italian copy passes `italian-proofreader`
- [ ] Markup ships as Gutenberg-ready blocks, scoped CSS, no global leaks
- [ ] Dropdown → reveal mechanic works without page reload
- [ ] All 5 accordions expand/collapse independently and accessibly (keyboard, ARIA)
- [ ] Mobile responsive (breakpoint behavior to be agreed in `grill-me`)
- [ ] Data layer shape documented and reusable for the remaining 11 suppliers
- [ ] Code committed under `work/recensioni-sentiment/pages/octopus/` with a clear filename (e.g. `octopus_reviews_intro.html` or `octopus_reviews_intro.gutenberg.html`)

---

## 9. Out of scope

- Backend / WP plugin work
- Cluster recomputation for Octopus (use existing scores)
- Building cluster scores for the other 11 suppliers
- Article body below the intro block (this brief covers the intro + comparator only)

---

## Grill-me answers (2026-04-30)

| # | Question | Answer |
|---|---|---|
| 1 | Cluster delta 74 vs 61 (Ricarica EV removed) | **C — redistribuzione proporzionale** dei 13pt sui 5 cluster. Final scores: Tariffe 23, Assistenza 21, App 14, Attivazione 10, Altro 6 = 74 |
| 2 | Enel cluster scores availability | **B — placeholder numerico marcato `[demo]`**. Demo scores: Tariffe 14, Assistenza 9, App 12, Attivazione 11, Altro 12 = 58/100 [demo] |
| 3 | CTA copy + stock | Stock `$IT_NRJ_CTA_fullwidth_general_nrj0$` inline, copy invariato |
| 4 | Right-column heading hierarchy | **H2** |
| 5 | Mechanic dropdown→reveal | **Inline JSON `<script type="application/json">` + vanilla JS controller** in Custom HTML block |
| 6 | WP integration | **Pure Custom HTML block**, monolitico, shortcode CTA inline (renderer WP processa) |
| 7 | Empty-state dropdown | **B — submit disabled finché select vuoto** |
| 8 | Accordion default state | Tutti **chiusi**, l'utente apre |
| 9 | Mini analysis per cluster | **AI-generated** (incluso in JSON, editabile) |
| 10 | Final overall comparison | **AI-generated humanized** (incluso in JSON) |
| 11 | Mobile breakpoint | POC desktop-first; fallback graceful sotto 900px (1 colonna). Affinare in fase mobile dedicata |
| 12 | Cross-link futuro 12 fornitori | **Pagina separata per fornitore** (architettura, dropdown linkerà a `/{supplier}/recensioni` quando le altre 11 pagine esistono) |
| 13 | Body paragraph IT (proposto in brief) | Approvato così com'è |
| 14 | Logo Enel | **Fac-simile testuale** (pill con bg `#0c68d3`, testo "Enel") |
| 15 | Logo Octopus | **Fac-simile testuale** (pill con bg teal `#02c5ae`, testo "Octopus") |
| 16 | Source URL review cards | **Cliccabili** (`<a target="_blank" rel="noopener">`) |
| 17 | Octopus reviews per cluster source | Pescati dal Claude da `processed_data/octopus/octopus_commenti_per_cluster.md` (1 review per cluster, top representative positive) |

### Output

- File: `work/recensioni-sentiment/pages/octopus/octopus_reviews_intro.gutenberg.html`
- CSS scoped sotto `.ppn-octopus-reviews` (no global leak)
- Native `<details>/<summary>` per accordion (a11y keyboard + ARIA built-in)
- Data layer: `<script type="application/json" id="por-data">` con shape `{ primary, competitors }` riusabile per i restanti 11 fornitori
