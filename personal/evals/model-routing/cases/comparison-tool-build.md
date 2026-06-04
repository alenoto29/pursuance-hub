# Case: Comparison Tool Build

- **slug**: comparison-tool-build
- **family**: full-build
- **mode**: auto
- **fixture**: fixtures/comparison-bundle.json

## Prompt

Build a SINGLE self-contained HTML file: an interactive "comparison tool" for Fornitori energia
offers, in Italian, from the frozen data bundle in the INPUT.

Requirements:

- One file. All CSS and JS inline. NO external CDN, fonts, or network calls (must work offline).
- Load the offers from the bundle (you may inline the JSON into a `<script>`). Use ONLY the
  data provided — do NOT invent offers, prices, ratings, or scores. Show `punteggio_editoriale`
  as given; do NOT recompute it.
- Functional comparison UX:
  - Filter (at least: tipo fisso/variabile, partner/non-partner).
  - Sort (at least: by stima mensile and by punteggio editoriale).
  - A way to compare 2+ offers side by side.
- Coverage: every offer must surface its price/stima mensile, its reviews (rating +
  n_recensioni), AND its punteggio editoriale. All three signals visible, not just price.
- Design must look production-grade and distinctive — a real Papernest-quality comparison tool,
  NOT a generic bootstrap/AI-default table. Considered typography, spacing, color, hierarchy,
  responsive layout, hover/active states. Avoid the generic centered-card AI aesthetic.

Return only the complete HTML file.

## Rubric

- Functionality (filter/sort/compare actually work): 30
- Design / visual polish (production-grade, distinctive, not generic AI): 30
- Coverage (price + reviews + punteggio editoriale all present per offer): 25
- Self-contained & valid (one file, no CDN, valid HTML, offline): 15

## Critical failures

- References any external CDN/font/network resource (not self-contained) -> cap 50
- Invents offers/prices/ratings/scores not in the bundle, or recomputes the punteggio -> cap 40
- Non-functional core: filter OR sort OR compare missing/broken -> cap 60
- Output is not a single valid HTML file (markdown fences left in, broken markup) -> cap 50
