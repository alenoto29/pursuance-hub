# Social Comment Selection

Use this file when choosing the comments to display inside the H2 review-summary block.

## Required Mix

Desktop:

- 3 real visible comment cards.
- 1 blurred CTA card.

Mobile:

- 2 real visible comment cards.
- 1 blurred CTA card.
- Hide the third real card with `is-mobile-hidden`.

When possible, use at least 2 different social sources among:

- YouTube
- Facebook
- Reddit
- X

Good default mix:

1. One comment showing an appreciated aspect.
2. One comment showing a risk or friction.
3. One comment from another platform or category, shown only on desktop.
4. One real but blurred teaser card pointing to the most relevant cluster anchor.

If all available comments come from one platform, vary by author and topic instead.

## What Makes A Good Comment

Prefer comments that:

- mention a concrete experience with bills, support, app, activation, costs, renewal, tariff, switching or trust;
- are easy to understand without extra context;
- represent the same strengths/risks mentioned in the summary copy;
- come from different authors;
- include a source link.

Avoid comments that are too generic when better alternatives exist, e.g. only asking where to find a price without explaining any experience.

## Platform Mapping

| Platform | Source class | Visible label | Link label |
|---|---|---|---|
| YouTube | `youtube` | `YouTube` | `Leggi commento` |
| Facebook | `facebook` | `Facebook` | `Vedi post originale` |
| Reddit | `reddit` | `Reddit` | `Apri thread` |
| X | `x` | `X` | `Vedi post` |

Use the same label already present in the provider body file when it differs.

## Short Comment Card

Use `snippets/comment-card-short.html` when the visible quote can be shown fully inside the card.

Guideline:

- usually under 180-220 characters;
- no `Scopri di più`;
- no hidden full quote needed.

Set `{{mobile_hidden_class}}` to:

- empty string for the first two visible real cards;
- ` is-mobile-hidden` for the third real card, so it appears on desktop and disappears on mobile.

## Long Comment Card With Popup

Use `snippets/comment-card-long-popup.html` when the original quote is longer than the visible space.

Rules:

- The visible quote can be truncated with `...`.
- Add `Scopri di più` immediately after the truncated quote.
- The popup contains the full original quote.
- The full quote is not rewritten, summarized or corrected.
- Use a unique ID such as `ppn-enel-comment-01`.
- Keep the source bar, author and original link inside the popup.
- Set `{{mobile_hidden_class}}` exactly as for short cards: empty for cards 1-2, ` is-mobile-hidden` for card 3.

The popup must use both:

- CSS fallback with `input.pn-modal-toggle`;
- JS portal from the main template.

## Blurred CTA Card

Use `snippets/comment-card-blurred-cta.html` for the fourth card.

Rules:

- Use a real platform, real author and real quote preview from the provider page.
- The card content is blurred, but not generic.
- The whole card is clickable through `.pn-more-card-link`.
- The overlay text is:

```html
Per vedere tutti i commenti e la nostra analisi, clicca qui per consultare la pagina recensioni {provider_name}
```

- Link to the best cluster anchor, not only to the generic review page, unless no anchors exist.

## Modal ID Checklist

For every long comment:

- `id="ppn-{provider_slug}-comment-XX"` exists once.
- `label.pn-more for="ppn-{provider_slug}-comment-XX"` exists once.
- `label.pn-modal-backdrop for="ppn-{provider_slug}-comment-XX"` exists once.
- `label.pn-modal-close for="ppn-{provider_slug}-comment-XX"` exists once.
- IDs do not collide with existing page IDs.
