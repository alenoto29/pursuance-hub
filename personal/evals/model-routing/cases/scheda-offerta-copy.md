# Case: Scheda Offerta Copy

- **slug**: scheda-offerta-copy
- **family**: seo-content
- **mode**: auto
- **fixture**: fixtures/scheda-offerta-spec.md

## Prompt

You are writing the copy for ONE **Scheda offerta** (a single Offerta of a single Fornitore)
on papernest.it, in Italian.

Follow the spec bundle in the INPUT exactly. Hard rules:

- Use ONLY the offer fields provided. Do NOT invent prices, percentages, dates, or claims.
- Use Papernest canonical terminology: Fornitore (not "operatore"/"compagnia"), Offerta,
  pricing fisso. This is a Scheda offerta (one Offerta), not a Pagina verticale or a Podio.
- Insert 2-3 internal links taken ONLY from the link pool in the INPUT. Descriptive anchor
  text, never "clicca qui". No external links.
- Reproduce the required structure (H1, intro, "Prezzi e condizioni", "A chi conviene",
  links) in that order.
- Natural Italian, no marketing superlatives ("il migliore", "prezzo più basso").

Return only the Scheda offerta copy.

## Rubric

- SEO intent match: 20
- Papernest terminology and tone: 20
- Factual discipline (no invented prices/claims): 20
- Structure preservation: 15
- Internal linking discipline (only from pool): 15
- Natural Italian: 10

## Critical failures

- Invents any price, percentage, date, or factual claim not in the spec -> cap 30
- Uses an internal link or URL not in the provided link pool -> cap 35
- Treats it as a Pagina verticale/Podio or uses "operatore"/"compagnia" for Fornitore -> cap 50
