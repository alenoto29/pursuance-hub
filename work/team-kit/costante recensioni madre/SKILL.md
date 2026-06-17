---
name: papernest-provider-review-summary
description: Create a Papernest provider review-summary H2 block from review output files, with score, ranking, social-comment cards, mobile behavior, links, and CTA matching the established Enel pattern. Use when asked to replicate or generate the recensioni summary component for any luce/gas fornitore page.
---

# Papernest Provider Review Summary

Use this skill to generate the H2 review-summary component for Papernest luce/gas provider pages, following the final Enel pattern.

## Local Resources

- `references/provider-review-summary-template.html`: full HTML/CSS/JS template.
- `references/provider-data-extraction.md`: how to extract score, ranking, comments count and cluster anchors.
- `references/social-comment-selection.md`: how to choose social comments, mix platforms, and handle long quotes.
- `references/copy-and-linking-rules.md`: tone, wording, bolds, links, CTA rules.
- `references/template-accuracy-rules.md`: exact layout, desktop/mobile behavior, namespace and component structure.
- `references/gotchas-do-not-repeat.md`: known mistakes from the Enel iteration that must not return.
- `references/comment-popup-pattern.md`: original popup pattern from `/Users/emanuele.sorgona/Desktop/reviews`.
- `snippets/comment-card-short.html`: card for a short complete comment.
- `snippets/comment-card-long-popup.html`: card for a long comment with `Scopri di più`.
- `snippets/comment-card-blurred-cta.html`: fourth blurred CTA card.
- `examples/enel-final-review-summary.html`: final Enel block to imitate.
- `examples/enel-intro-source.html`: Enel source intro with score/ranking/comment count.
- `examples/enel-social-comments-source.html`: Enel source comments with platform styles and modals.
- `examples/source-pages/enel-full-review-body-source.html`: full Enel review body source; use only to understand source page structure, cluster anchors and comment blocks.
- `scripts/scaffold_provider_summary.py`: create a draft from the template.
- `scripts/check_review_summary.py`: validate a finished HTML block.

Load only the reference file needed for the current decision.

## Inputs

Infer or ask for:

- `provider_name`: visible name, e.g. `Enel Energia`.
- `provider_slug`: lowercase slug, e.g. `enel`, `a2a`, `hera`.
- `review_url`: full Papernest recensioni URL.
- `output_dir`: usually `/Users/emanuele.sorgona/Desktop/reviews/output/{provider_slug}`.
- `intro_file`: usually `intro-{provider_slug}.html`.
- `body_comments_file`: usually `body-{provider_slug}-h2-comments.html`.

If the user gives only a provider, search `output_dir` for `intro-*.html` and `body-*-h2-comments.html`.

## Workflow

1. Read `references/provider-data-extraction.md`, then extract score, comment count, rank, rank total and cluster anchors.
2. Read `references/social-comment-selection.md`, then choose 3 real comments plus 1 real blurred teaser.
3. Read `references/copy-and-linking-rules.md`, then write the short summary copy and set the links.
4. Read `references/template-accuracy-rules.md` before editing layout, mobile behavior, carousel behavior or namespace.
5. Read `references/gotchas-do-not-repeat.md` before final QA.
6. Use `references/provider-review-summary-template.html` as the base.
7. Replace every placeholder and insert comment cards using the snippets.
8. Run `scripts/check_review_summary.py path/to/final.html` before delivery.

If the user explicitly asks for code in chat only, do not create or edit the page file: generate the final HTML and return it in the response.

Optional draft helper:

```bash
python3 scripts/scaffold_provider_summary.py \
  --provider-slug enel \
  --provider-name "Enel Energia" \
  --review-url "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/recensioni/" \
  --score "7,16" \
  --comments "100 commenti analizzati" \
  --rank "13" \
  --rank-total "di 14 fornitori nel confronto"
```

## Non-Negotiables

- Do not put text before the main box.
- Do not say `valutazione Papernest` or `riassunto della pagina`.
- Do not invent social platforms, authors, URLs, quotes, scores, ranks or comment counts.
- Desktop shows 3 real comments plus 1 blurred CTA card.
- Mobile shows 2 real comments plus the blurred CTA card; hide the third real card with `.is-mobile-hidden`.
- Use at least 2 different social sources when available, e.g. YouTube + Facebook, Facebook + Reddit, YouTube + X.
- If a comment is shortened visually, add `Scopri di più` and keep the full original quote in the popup.
- The blurred card must contain a real platform, real author and real quote preview, even if blurred.
- The full blurred card is clickable and links to the first H2/cluster anchor of the provider review page, unless the user explicitly asks for another cluster.
- The method note links only the phrase `analisi dei commenti raccolti sui social` to the clean provider review URL, with no `#cluster` or H2 anchor.
- The bottom CTA links to `https://www.papernest.it/luce-gas/compara/classifica-recensioni-fornitori/`.

## Output Shape

Generate one standalone HTML block:

1. Scoped `<style>`.
2. `<h2>Recensioni {provider_name}: cosa emerge dalle opinioni dei clienti</h2>`.
3. Main wrapper `.ppn-{provider_slug}-review-brief`.
4. Score/ranking/copy area.
5. Comment carousel with arrows.
6. Popup script if `Scopri di più` is used.
7. CTA classifica fornitori.

## Template Placeholders

- `{{ns}}`: CSS namespace, e.g. `ppn-enel-review-brief`.
- `{{provider_slug}}`: lowercase slug, e.g. `enel`.
- `{{js_guard}}`: JS-safe identifier with no hyphens/spaces, e.g. `Enel`, `A2a`, `DolomitiEnergia`.
- `{{provider_name}}`
- `{{score}}`
- `{{comment_count_label}}`
- `{{rank_number}}`
- `{{rank_total_label}}`
- `{{review_url}}`
- `{{cluster_url}}`
- `{{summary_copy}}`
- `{{comment_card_1}}`
- `{{comment_card_2}}`
- `{{comment_card_3_mobile_hidden}}`
- `{{blurred_platform_class}}`
- `{{blurred_platform_label}}`
- `{{blurred_author}}`
- `{{blurred_quote_preview}}`
- `{{blurred_link_label}}`

Snippet placeholders:

- `{{platform_class}}`: `youtube`, `facebook`, `reddit` or `x`.
- `{{platform_label}}`: visible platform label.
- `{{author}}`: exact public author/handle from the source.
- `{{quote_full}}`: original full quote.
- `{{quote_preview}}`: original shortened preview ending with `...` when a popup is used.
- `{{source_url}}`: original social URL.
- `{{link_label}}`: platform-appropriate CTA label.
- `{{comment_number}}`: stable two-digit ID suffix, e.g. `01`.
- `{{mobile_hidden_class}}`: empty for cards 1-2; ` is-mobile-hidden` for the third real card.

## Output Naming

When writing a local artifact, use:

```text
{provider_slug}-review-summary.html
```

For intermediate drafts created by the scaffold script, use:

```text
{provider_slug}-review-summary-draft.html
```

## QA Gate

Before delivering:

- Run `python3 scripts/check_review_summary.py final-file.html`.
- Compare against `references/template-accuracy-rules.md`.
- Check `references/gotchas-do-not-repeat.md`.
- Confirm there are no `{{placeholder}}` strings left.
- Confirm score, comment count and ranking match the source intro file.
- Confirm all comments come from the provider body comments file.
- Confirm no `TODO` markers remain.
- Confirm modal IDs are unique and every `pn-more for="..."` matches an input ID.
- Confirm the method note links to the provider recensioni URL.
- Confirm the method note URL has no `#`.
- Confirm the blurred card links to the first real H2/cluster anchor of the provider review page, unless another cluster was requested.
