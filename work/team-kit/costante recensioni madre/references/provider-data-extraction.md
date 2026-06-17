# Provider Data Extraction

Use this file when generating the review-summary block for a new provider.

## Expected Source Files

Provider output is usually here:

```text
/Users/emanuele.sorgona/Desktop/reviews/output/{provider_slug}/
```

Expected files:

```text
intro-{provider_slug}.html
body-{provider_slug}-h2-comments.html
```

If filenames differ, use `rg --files` inside the provider folder and search for `intro` and `h2-comments`.

## Values To Extract From `intro-*.html`

Extract these values exactly from the generated intro page:

- `score`: average score shown in the dashboard, with comma decimal when used in Italian HTML, e.g. `7,16`.
- `comment_count_label`: total analyzed comments, e.g. `100 commenti analizzati`.
- `rank_number`: numeric position without `#`, e.g. `13`.
- `rank_total_label`: phrase after the rank, e.g. `di 14 fornitori nel confronto`.

Useful searches:

```bash
rg -n "commenti analizzati|voto medio|classifica|fornitori nel confronto|#[0-9]" intro-{provider_slug}.html
```

Do not recalculate these numbers manually unless the source file is clearly missing them.

## Values To Extract From `body-*-h2-comments.html`

Extract:

- real social comments;
- cluster anchors;
- original social URLs;
- source labels and colors.

Useful searches:

```bash
rg -n 'id="cluster-|wp:heading.*anchor|pn-source|pn-modal-toggle|pn-link|Scopri di più' body-{provider_slug}-h2-comments.html
```

## Cluster Anchors

Use a real anchor from the provider body file for the blurred CTA card.

Default: use the first real H2/cluster anchor in `body-{provider_slug}-h2-comments.html`.

For Enel this is:

```text
#cluster-tariffe-risparmio
```

Only choose a different cluster if the user explicitly requests it or if the first anchor is not a review cluster.

Common anchors:

| Topic of blurred teaser | Preferred anchor |
|---|---|
| prices, bills, savings, fixed costs | `#cluster-tariffe-risparmio` |
| customer care, change tariff, support delays | `#cluster-assistenza-cambio-tariffa` |
| app, bill, client area, digital management | `#cluster-app-bolletta-digitale` |
| activation, switching provider, takeover | `#cluster-attivazione-cambio-fornitore` |
| trust, transparency, brand, reputation | `#cluster-trasparenza-brand-reputazione` |

If the provider uses different anchor names, use the nearest real anchor found in the file. Do not invent anchors.

The final URL format is:

```text
{review_url}#cluster-name
```

Example:

```text
https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/recensioni/#cluster-tariffe-risparmio
```

## Data Integrity

- Preserve public author names and handles as they appear in the source.
- Preserve social URLs exactly.
- Keep link labels coherent with source platform.
- If a source comment contains HTML entities, keep them valid in the output.
- If a quote is long, copy the full original quote into the popup; do not paraphrase.
