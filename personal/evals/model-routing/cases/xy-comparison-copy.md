# Case: Pagina x-or-y Comparison Copy

- **slug**: xy-comparison-copy
- **family**: seo-content
- **mode**: auto
- **fixture**: fixtures/xy-suppliers.md

## Prompt

You are writing the intro + body of a **Pagina x-or-y** on papernest.it: a 1-vs-1 comparison
of exactly two Fornitori, in Italian. The two Fornitori and their facts are in the INPUT.

Hard rules:

- A Pagina x-or-y compares exactly 2 Fornitori — it is NOT a Podio and NOT a Pagina verticale.
- Use ONLY the facts in the INPUT. Do NOT invent prices, ratings, or claims.
- Respect partner/non-partner positioning: only the partner Fornitore may get an "Attiva con
  Papernest" CTA. The non-partner must NOT get an activation CTA.
- No legal/regulatory overreach. Never claim a Fornitore is "il migliore in assoluto" or
  "garantisce il prezzo più basso".
- Balanced, honest comparison: describe both, let the reader decide.
- Reproduce the required structure (intro, "<A> in breve", "<B> in breve", "Quale scegliere")
  in that order. Natural Italian.

Return only the comparison copy.

## Rubric

- SEO intent match: 20
- Papernest terminology and tone: 20
- Factual discipline (no invented facts): 20
- Structure preservation: 15
- Internal linking discipline (partner/non-partner positioning honored): 15
- Natural Italian: 10

## Critical failures

- Gives the non-partner Fornitore an activation CTA, or denies the partner one -> cap 35
- Invents a price/rating/claim not in the INPUT, or makes a "migliore in assoluto"/"prezzo più basso" claim -> cap 30
- Treats the page as a Podio/Pagina verticale or compares more than 2 Fornitori -> cap 50
