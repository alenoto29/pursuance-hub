# X vs Y Pages: what we built and why

## Context and problem
On the "X vs Y" SERP (e.g. *Enel o Edison*, *Eni o Sorgenia*, *A2A o Hera*) there were almost no direct comparison pages from real publishers. The space was filled by forum threads and generic blog posts — easy ground to attack.

The user behind these searches already knows the two brands. They just want a clean, side-by-side read to decide which one fits them better.

## Decision
We built one **comparison page template** and used it to cover every relevant supplier pairing.

The page is intentionally **neutral**: we don't pick a winner. We lay out **pros and cons of each supplier** and let the user choose. This matches the user's intent (they're exploring, not buying) and feels less promotional.

## Content blocks (in page order)
1. **Intro** — short framing of the comparison.
2. **Pentagon chart** — side-by-side visual on 5 axes:
   - Notorietà brand
   - Servizio clienti
   - Profondità offerte luce
   - Profondità offerte gas
   - Ranking fornitore
3. **Methodology** — collapsed accordion that explains how the scores are built. Transparency for the user, coverage for legal.
4. **Verdetto neutrale** — short written comparison.
5. **Offerte luce / gas a confronto** — supplier offer cards side by side, each followed by a *"quando scegliere X / quando conviene Y"* note.
6. **Recensioni reali** — review carousels per supplier, with comments taken from YouTube, Reddit, Facebook, X (never Trustpilot).
7. **Expert verdict** — signed opinion from Daniele Pjetri that wraps up the comparison.
8. **Final CTA** — double CTA module (see below).

## Data sources
Every number on the page is fixed at publish time — no live calls:

- **Prices** → ARERA snapshot at the analysis date.
- **Pentagon scores** → built from public signals on each supplier.
- **Reviews** → real social comments from our internal review dataset.

This way the page is always auditable: each value has a source and stays stable until we refresh it on purpose.

## UX: user just wants to understand the difference
The page is built for **one type of user**: someone trying to figure out the difference between two suppliers — not someone ready to switch yet.

That's why:
- Pros and cons instead of "X wins".
- A pentagon (5 axes) instead of one overall score — more useful when you're still exploring.
- Real social comments instead of Trustpilot stars — feels more genuine.

## What is JavaScript (and what is not)
Almost the whole page is **plain HTML and CSS**. The only piece that uses JavaScript is:

- **The review carousel** — arrows to scroll between comments and a small counter.

Everything else is static:
- The pentagon is a **plain SVG image** drawn directly in the HTML.
- The methodology accordion is built with the native `<details>` tag.
- The final CTA is a reusable WordPress component (`ppn-cta-block-double`) — the page just drops it in.

Result: the page loads fast and Google sees all the content immediately.

## CTA refactor (May 2026)
The previous CTA on these pages wasn't converting well, so business asked to test a different setup. We shipped a **double CTA** with two paths:

- **Phone call** (`tel:0282953724`) — primary, brand-colored.
- **Web callback / form** — secondary path for users who prefer not to call.

The idea is simple: give users both options and see which one performs better on this kind of page.

## Editorial quality at scale
We publish a lot of these pages (one per supplier pairing), so every page goes through an **automated pre-publication check** before going live:

- Heading quality and length.
- Italian readability score (Gulpease).
- Typos and broken Italian.

No page ships without passing the check. This is how we keep editorial quality consistent across dozens of pairings without having to review each one by hand.

## How pages are built
We don't write each page from scratch. There's a small template + a script that fills it with the data of the two suppliers (offers, pentagon values, reviews). Adding a new pairing means preparing the inputs — the rest is generated. That's what lets us cover many combinations without losing quality.
