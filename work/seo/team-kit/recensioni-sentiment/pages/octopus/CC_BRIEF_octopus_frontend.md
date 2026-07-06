# Octopus Reviews — Frontend Build Brief

**Audience:** Claude Code (terminal session)
**Project root:** `work/seo/recensioni-sentiment/`
**Reference template:** `work/seo/recensioni-sentiment/pages/octopus/octopus_dashboard_intro_concepts.html` → Concept 01 ("Control room")
**Status:** POC. Render Octopus vs Enel only. Architecture must extend to all 12 suppliers in `MAIN SCRAPING RECENSIONI.xlsx`.

---

## 0. Mandatory pre-flight

Execute in order before writing any production code:

1. **Invoke `grill-me`** — interrogate the user on every ambiguity in this brief (CTA behavior, competitor data status, mobile breakpoint, provider-card selection, category set, etc.). Do not assume. Do not start coding until answers are recorded.
2. **Read `work/seo/design-system/CLAUDE.md`** — the `ppn-design-system` skill is a hard gate for any HTML/CSS that ships to Papernest WP. Adhere to its rules.
3. **Read `work/seo/recensioni-sentiment/CLAUDE.md`** — confirm data shape, append-only rules, MAIN xlsx as source of truth.
4. **Inspect Concept 01** in the reference HTML to lock the visual language (typography, spacing, color tokens, pill/track/cluster components). Reuse tokens from `:root` defined there.

---

## 1. Goal

> **Origin:** design idea derived from **Concept 01 ("Control room")** in `work/seo/recensioni-sentiment/pages/octopus/octopus_dashboard_intro_concepts.html`. User selected it as visual baseline; this brief iterates on top (inverted columns + added comparator).

Build the **intro block** for the Octopus reviews page on papernest.it. The block sits above the first H2 of the article and contains:

- A dashboard summarizing Octopus's sentiment analysis results (desktop: 49 comments, overall `7,4/10`; mobile: `150+ commenti analizzati`, overall `7,4/10`, 5 final clusters).
- A short editorial paragraph explaining methodology (YouTube + Reddit scraping, AI-assisted sentiment).
- A primary CTA (copy: TBD via grill-me).
- A **competitor comparator**: static provider cards, selectable up to 4 suppliers, showing overall score cards and category bars only. No review excerpts or text analysis in the comparator.

Final deliverable ships as **WordPress Gutenberg blocks** inside the existing Papernest WP environment.

---

## 2. Data

### Octopus (MAIN)
- Comments: 49 total → 31 positive, 10 neutral, 8 negative
- Overall score: **7,4/10**
- Desktop clusters (legacy labels retained in the desktop dashboard):
  | Cluster | Comments | Pos / Neu / Neg | Score /10 |
  |---|---|---|---|
  | Tariffe e risparmio | 14 | 8 / 3 / 3 | 10,0 |
  | Assistenza e cambio tariffa | 10 | 8 / 1 / 1 | 9,1 |
  | App e bolletta | 8 | 5 / 2 / 1 | 6,1 |
  | Attivazione | 5 | 2 / 2 / 1 | 4,3 |
  | Altro | 4 | 2 / 1 / 1 | 2,6 |
- Mobile/comparator final clusters: Tariffe e risparmio, Assistenza e cambio tariffa, Reputazione e trasparenza, App/bolletta/digitale, Attivazione e cambio fornitore.
- Note: the final `7,4/10` is a single weighted overall value. It must not be presented as a simple average or as a boxed “sum” component after the cluster list.

### Enel (POC competitor)
- Enel has real/demo POC values in the inline data. Other suppliers are selectable immediately with demo values.

### Future suppliers
- Additional suppliers are selectable in the comparator with demo values: A2A, Edison, Eni Plenitude, Sorgenia, Iren, Illumia, Wekiwi, NeN. Replace demo values when real scoring is ready.

---

## 3. Layout specification

### 3.1 Container
Single bordered card, full content width, light Papernest paper background. Reuse Concept 01 visual language but **invert horizontal composition**.

### 3.2 Top row (two columns)

**Left column — `~60%` width — "Overall Ranking" panel**
- Kicker: `Overall ranking`
- Big score: `7,4/10` (Papernest violet, Concept 01 size)
- Sentiment row: 3 tiles (`Positivi 31` / `Neutri 10` / `Negativi 8`) — green / orange / red accents, same component as Concept 01 `.sent`
- Cluster list (5 rows): each row = name + single score bar on base 10 + score on the right. No “Peso nel calcolo: da definire” copy. Bar color rule: green if score `> 6,5`, orange if score is `5–6,5`, red if score `< 5`.
- Final overall after the cluster list must be a single value `7,4/10`, not a boxed component and not a summation visualization.

**Right column — `~40%` width — Methodology + CTA**
- Brandline "Octopus Energy Italia")
- H2 (or H1 depending on WP page hierarchy — confirm via grill-me)
- Body paragraph (Italian, ~3 lines): "Abbiamo raccolto i commenti dei clienti e degli ex clienti Octopus su YouTube e Reddit, e li abbiamo analizzati con il supporto dell'AI per misurare il sentiment cluster per cluster." (final wording → italian-proofreader pass)
- CTA button (copy TBD) - use $IT_NRJ0_fullwidth_general$

### 3.3 Mobile variant

Mobile must follow `octopus_intro_mobile.html` as the visual reference: compact score card, rank box, cluster tabs, methodology details, horizontal provider selector, comparison box and category tabs. Keep `7,4/10`; adapt only bar colors according to score thresholds.

The CTA shortcode is hidden on mobile; mobile keeps the reference flow as-is.

### 3.4 Comparator panel

Inside the same card, separated by a divider.

**Closed state:**
- Heading: `Confronta ora le recensioni di Octopus con quelle degli altri fornitori`
- Static provider cards/boxes already present in the HTML, not injected at runtime. This mirrors the mobile reference and avoids blank comparator states in WordPress.
- User can select up to 4 suppliers. Click once to select, click again to deselect.
- Empty state: “Seleziona almeno un fornitore per vedere il confronto.”

**Open state (after selecting at least one supplier):**

Renders inline below the form. Do not reflow the rest of the page.

1. **Overall score cards:** Octopus + selected suppliers, all on `/10`.
2. **Category tabs:** Tariffe, Assistenza, Reputazione, App, Attivazione.
3. **Bars only:** one row per visible supplier, with bar width based on score/10 and color rule green/orange/red.
4. No accordions, no review cards, no AI analysis paragraphs.

---

## 4. Mechanic — static cards → reveal

**Constraint:** WordPress Papernest. Must run inside Gutenberg blocks without backend changes.

**Decision needed (propose during grill-me):**

| Option | Pros | Cons |
|---|---|---|
| Inline JSON + vanilla JS | No external deps, ships with the page, fastest POC | Data lives in HTML; updates require WP edit |
| External JSON fetched at runtime | Decouples data from markup, easy to extend | Needs hosting (CDN, theme assets, or REST endpoint) |
| Google Apps Script + sheet | Editable by non-devs | Latency, CORS, key management |
| WP custom block + REST | Cleanest long-term | Highest dev cost |

**Recommended for POC:** static provider controls in HTML + inline JSON object embedded in a `<script type="application/json">` tag inside a Gutenberg `Custom HTML` block, with a small vanilla JS controller for max-4 selection, score-card rendering and category bars.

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
- Respect the design-system gate: typography, spacing, colors, button shapes from `work/seo/design-system/`.

---

## 6. Scalability requirements

This is the first of 12 supplier review pages. Design for reuse:

1. **Templating:** the same component must render any supplier as the "primary" with any other as "competitor". Hardcode nothing supplier-specific in the markup; drive from data.
2. **Cross-linking:** when more pages exist, the comparator provider cards may allow jumping from supplier-A's page to supplier-B's page (or fetching the cross-data). Propose strategy during `grill-me` (separate page per supplier vs. shared page with router param).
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
- [x] Overall expressed in tenths and fixed at `7,4/10`
- [ ] Enel cluster data sourced or placeholder strategy approved
- [ ] CTA copy confirmed
- [ ] Final comparison analysis source confirmed (AI vs human)
- [ ] HTML/CSS passes `ppn-design-system` gate
- [ ] All Italian copy passes `italian-proofreader`
- [ ] Markup ships as Gutenberg-ready blocks, scoped CSS, no global leaks
- [ ] Static provider-card selection works without page reload on desktop and mobile
- [ ] Max 4 selected suppliers enforced
- [ ] Category tabs update bars correctly on desktop and mobile
- [ ] Mobile follows `octopus_intro_mobile.html` reference layout
- [ ] Data layer shape documented and reusable for the remaining 11 suppliers
- [ ] Code committed under `work/seo/recensioni-sentiment/pages/octopus/` with a clear filename (e.g. `octopus_reviews_intro.html` or `octopus_reviews_intro.gutenberg.html`)

---

## 9. Out of scope

- Backend / WP plugin work
- Cluster recomputation for Octopus beyond the agreed display values
- Replacing demo supplier values with final scored data
- Article body below the intro block (this brief covers the intro + comparator only)

---

## Grill-me answers (2026-04-30)

| # | Question | Answer |
|---|---|---|
| 1 | Cluster delta 74 vs 61 (Ricarica EV removed) | **C — redistribuzione proporzionale** dei 13pt sui 5 cluster. Final scores: Tariffe 23, Assistenza 21, App 14, Attivazione 10, Altro 6 = 74 |
| 2 | Enel cluster scores availability | Superseded 2026-05-04: Enel and other suppliers are available in comparator; non-Enel values are demo and all displayed on `/10`. |
| 3 | CTA copy + stock | Stock `$IT_NRJ_CTA_fullwidth_general_nrj0$` inline, copy invariato |
| 4 | Right-column heading hierarchy | **H2** |
| 5 | Mechanic dropdown→reveal | Superseded 2026-05-04: static provider cards + vanilla JS controller. |
| 6 | WP integration | **Pure Custom HTML block**, monolitico, shortcode CTA inline (renderer WP processa) |
| 7 | Empty-state dropdown | Superseded 2026-05-04: no dropdown; show empty-state text until at least one provider card is selected. |
| 8 | Accordion default state | Tutti **chiusi**, l'utente apre |
| 9 | Mini analysis per cluster | **AI-generated** (incluso in JSON, editabile) |
| 10 | Final overall comparison | **AI-generated humanized** (incluso in JSON) |
| 11 | Mobile breakpoint | POC desktop-first; fallback graceful sotto 900px (1 colonna). Affinare in fase mobile dedicata |
| 12 | Cross-link futuro 12 fornitori | **Pagina separata per fornitore** (architettura; provider cards may link to `/{supplier}/recensioni` when the other pages exist) |
| 13 | Body paragraph IT (proposto in brief) | Approvato così com'è |
| 14 | Logo Enel | **Fac-simile testuale** (pill con bg `#0c68d3`, testo "Enel") |
| 15 | Logo Octopus | **Fac-simile testuale** (pill con bg teal `#02c5ae`, testo "Octopus") |
| 16 | Source URL review cards | **Cliccabili** (`<a target="_blank" rel="noopener">`) |
| 17 | Octopus reviews per cluster source | Pescati dal Claude da `processed_data/octopus/octopus_commenti_per_cluster.md` (1 review per cluster, top representative positive) |

## Grill-me answers (2026-05-04)

| # | Question | Answer |
|---|---|---|
| 1 | Mobile visual treatment | Use `octopus_intro_mobile.html` as the mobile reference. Keep `7,4/10`; only adapt bar colors to score thresholds. |
| 2 | CTA on mobile | Hide/omit CTA on mobile; leave the rest of the mobile flow as in the reference. |
| 3 | Desktop comparator selection | Enable multi-select up to 4 suppliers on desktop too. |
| 4 | Non-Enel suppliers | Make them selectable immediately with demo data. |
| 5 | Final comparator clusters | Use mobile final clusters: Tariffe, Assistenza, Reputazione, App, Attivazione. |
| 6 | Comparator content | Bars only. No reviews, no text analysis, no accordions. |
| 7 | Bar color rule | Green if score `> 6,5`; orange if `5–6,5`; red if `< 5`. |
| 8 | Ranking | Keep `#1 di 12 fornitori analizzati`. |
| 9 | Cluster meta copy | Remove “Peso nel calcolo: da definire”. |
| 10 | Final overall display | Show the final `7,4/10` as a single value, not as a boxed result component. |

### Output

- File: `work/seo/recensioni-sentiment/pages/octopus/octopus_reviews_intro.gutenberg.html`
- CSS scoped sotto `.ppn-octopus-reviews` (no global leak)
- Static provider boxes for selection, not JS-injected provider markup
- Data layer: `<script type="application/json" id="por-data">` for base Octopus/Enel POC data plus controller-side demo values for additional suppliers
- No comparator accordions; comparator output is score cards + category bars only
