# Bill Simulator: what we built and why

## Context and problem
Our existing comparator already ranks for transactional energy keywords, but it has two limits we wanted to work around:

1. **Keyword gap**: the comparator targets "compara" / "confronta" intent, not "simulatore". The "simulatore bolletta" cluster is a separate SERP with its own competitors — different intent, different result types — and we were not present on it. Splitting these into two URLs also avoids self-cannibalization on the comparator's existing rankings.
2. **Funnel friction**: the comparator form is thorough but long, and **completion rate** drops the more steps we add. We wanted a lighter funnel optimized for time-to-result, not for breadth of input.

The simulator page is built to attack the "simulatore" keyword and, at the same time, give users a quicker path to a concrete number.

## Decision
We chose to launch a dedicated simulator page rather than restyling the comparator. Reasons:

- Different keyword intent deserves a different page (and a different template).
- The comparator stays intact for users who want deeper comparison; the simulator handles the fast-answer intent.
- A shorter form lets us optimize for completion rate, which is the leading metric for this page.

The target is a form the user can complete in roughly **6 to 7 clicks**, ending on a result screen that's understandable at a glance.

## How the simulator works
The simulator is powered by **Google AppScript** acting as a thin compute layer on top of a sheet that holds every in-scope partner offer. The sheet is the **single source of truth**: when Ops updates a price, the page reflects it on the next call — no redeploy, no WordPress edit.

- **Data source**: B2C partner offers, with values provided directly by the Ops team.
- **Update cadence**: each refresh of the Ops file propagates straight through to the live simulator — zero lag between business update and on-page result.
- **Compute layer**: AppScript handles offer lookup and the saving calculation. It effectively works as a lightweight pricing API, without needing backend infrastructure.
- **Frontend**: the WordPress page consumes the AppScript endpoint and renders the result client-side.

Getting AppScript to play cleanly with WordPress took some iteration at the start (CORS + endpoint latency on cold execution) — the integration is now stable.

## UX: fast funnel intent
This page is designed around **one user intent**: a user who wants the answer fast and doesn't want to read.

The flow is intentionally narrow:

1. User fills the form in ~6/7 clicks.
2. The page returns:
   - the price level of each relevant partner offer,
   - the potential saving,
   - which supplier delivers that saving.
3. A **bar chart** sits below the results so the comparison is readable at a glance, without needing to parse numbers row by row.

If a user wants a deeper comparison, they should land on the existing comparator instead. The two pages are complementary, not redundant — and each one matches a distinct search intent cluster, which is also how Google reads them.

## Reusable mini-simulator
We also built a **compact version of the simulator** that uses the same AppScript logic and runs as an embeddable widget. The intent is to drop it into other pages where we want to make the experience more engaging without committing the user to a full form. Same data source, same calculation, lighter UI footprint.

## What is JavaScript (and what is not)
JavaScript on this page is concentrated in three places:

- **The simulator widget** — form state, AppScript call, result rendering, bar chart.
- **The Italy map** — interactive region selection further down the page.
- **The final pie chart** — visualization at the bottom of the page.

Everything else is:
- HTML content structure,
- CSS styling and layout,
- simple navigation interactions (anchors, scroll).

## Roadmap: building the content moat
The simulator answers the transactional question. To make this page genuinely unique on the "simulatore" SERP, we plan to fold in elements from three sibling projects:

- **Comparison X vs Y** — head-to-head supplier matchups, embedded as a section below the simulator result.
- **Offer pages** — detailed breakdowns of the specific deals the simulator surfaces.
- **Reviews** — social-comment evidence per supplier, sourced from the review pages project.

Specs for each live in their respective folders. Combining them on a single page gives us a result no competitor on this SERP currently offers: one URL that answers *how much can I save*, *which deal*, *vs whom*, and *what real users say* — without the user having to leave the page. That breadth also supports a richer schema markup footprint (multiple entities on one URL), which compounds the SEO upside on top of the content one.
