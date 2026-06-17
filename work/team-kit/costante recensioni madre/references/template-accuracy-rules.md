# Template Accuracy Rules

Use this file when the user asks to replicate the review-summary block accurately.

The reference block is `examples/enel-final-review-summary.html`. The template is `references/provider-review-summary-template.html`.

## Exact Structure

The final output must keep this order:

1. One scoped `<style>` for the review-summary component.
2. One H2.
3. One `.ppn-{provider_slug}-review-brief` wrapper.
4. Top score/ranking/copy area.
5. Comment carousel with arrows.
6. Modal portal script if any comment uses `Scopri di più`.
7. Final `CTA CLASSIFICA FORNITORI` block.

No text paragraph goes before the component.

## H2

Default H2:

```html
<h2>Recensioni {provider_name}: cosa emerge dalle opinioni dei clienti</h2>
```

Do not use:

- `la valutazione di Papernest`;
- `la nostra valutazione`;
- `riassunto della pagina recensioni`.

## Top Area Desktop

Desktop layout:

- 2 columns.
- Left column: comment count and score.
- Right column: white card with ranking, method note and short copy.

Desktop score rules:

- no white box around the score;
- score large and purple;
- `voto medio /10` below the score;
- `commenti analizzati` above the score;
- ranking does not sit under the score on desktop.

Desktop ranking/copy rules:

- white card on the right;
- rank formatted as `#{rank_number}` plus `di {rank_total} fornitori nel confronto`;
- method note small, italic, next to the rank;
- summary copy below, one compact paragraph.

## Top Area Mobile

Mobile layout:

- one column;
- score box first;
- summary text below, not inside a white card.

Mobile score box contains:

- comment count centered;
- score;
- `voto medio /10`;
- `#{rank_number}` and rank total;
- method note under the rank.

Mobile score box rules:

- compact vertical height;
- width fills the available content area;
- ranking and method note are inside the same white score box;
- no separate white box around the summary copy.

## Summary Copy

One paragraph only.

It must:

- mention concrete positives and risks from the comments;
- include 2-4 `<strong>` spans;
- avoid repeating the method note concept;
- avoid broad claims not supported by the comments.

Good pattern:

```html
Il marchio resta riconoscibile e i <strong>servizi digitali</strong> sono tra gli aspetti più apprezzati, mentre <strong>rinnovi, costi fissi e chiarezza delle comunicazioni</strong> sono elementi da valutare con attenzione.
```

Do not add another sentence explaining that comments were collected from social media: the method note already does that.

## Comments Carousel Desktop

Desktop must show:

- 3 real comment cards;
- 1 blurred CTA card;
- cards can be seen side by side;
- right arrow scrolls fully to the end to show the final cards;
- left arrow scrolls fully back to the start.

## Comments Carousel Mobile

Mobile must show:

- 2 real comment cards;
- 1 blurred CTA card;
- no cut-off neighboring card;
- one card at a time;
- arrows move one card at a time;
- the third real desktop card is hidden with `.is-mobile-hidden`.

The heading `Alcuni commenti analizzati` is centered on mobile.

## Long Comments

If a comment is not shown in full, it must use:

- visible truncated quote;
- `Scopri di più`;
- full original quote inside the popup;
- original author;
- original platform;
- original URL.

Never shorten a quote without adding the popup.

## Blurred CTA Card

The blurred card:

- is the fourth desktop card;
- is the third mobile card;
- uses real platform, real author and real quote preview;
- is visually blurred;
- has overlay text;
- is fully clickable through `.pn-more-card-link`;
- links to the first real H2/cluster anchor of the provider review page, unless the user explicitly requests another cluster.

Overlay text:

```html
Per vedere tutti i commenti e la nostra analisi, clicca qui per consultare la pagina recensioni {provider_name}
```

## Links

Method note link:

```text
{review_url}
```

The method-note link must be clean and must not contain `#`.

The linked text is exactly:

```text
analisi dei commenti raccolti sui social
```

Blurred CTA link:

```text
{review_url}#first-cluster-anchor
```

Bottom CTA link:

```text
https://www.papernest.it/luce-gas/compara/classifica-recensioni-fornitori/
```

## CSS/JS Namespace

Use provider-scoped class names:

```text
ppn-{provider_slug}-review-brief
```

Use a JS guard with no hyphens:

```text
window.__{JsGuard}ReviewModalPortalReady
```

Examples:

- `enel` -> `window.__EnelReviewModalPortalReady`
- `a2a` -> `window.__A2aReviewModalPortalReady`
- `dolomiti-energia` -> `window.__DolomitiEnergiaReviewModalPortalReady`

Do not reuse the Enel namespace for another provider.
