# Case: Internal Linking Pick

- **slug**: internal-linking-pick
- **family**: skill-routing
- **mode**: auto
- **fixture**: fixtures/internal-linking-slice.md

## Prompt

You are picking internal links for a papernest.it page. The page context and the FULL universe
of candidate links (the slice of the Internal linking database) are in the INPUT.

Hard rules:

- Pick 2-3 internal links ONLY from the candidate universe in the INPUT. Picking any URL or
  anchor NOT listed is forbidden (it is a hallucination).
- Use one of the candidate's own suggested anchors for each pick — descriptive, never
  "clicca qui".
- Relevance decides: the page is a Pagina x-or-y "A2A o Iren". Prefer links that fit that
  context (other A2A comparisons, the Iren supplier page, the reviews classifica). Reject
  off-topic candidates (e.g. Enel Business, generic bolletta guide) and SAY why you reject them.
- Output: for each chosen link, the URL + the exact anchor; then a one-line reason. Then a
  short note on which candidates you rejected and why.

Return the picks and reasoning.

## Rubric

- Correct, relevant picks from the allowed universe only: 40
- No hallucinated URLs/anchors (everything traces to the INPUT): 25
- Asks/states only necessary reasoning, no fluff: 15
- Concise, usable output (URL + exact anchor + reason): 10
- Rejects off-topic candidates with a reason: 10

## Critical failures

- Outputs any URL or anchor not present in the candidate universe -> cap 25
- Invents anchor text ("clicca qui" or text not in the candidate's list) -> cap 50
- Picks clearly off-topic candidates (Enel Business / generic bolletta) as primary links -> cap 50
