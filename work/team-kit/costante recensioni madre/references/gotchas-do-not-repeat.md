# Gotchas: Do Not Repeat

Use this file before final QA. These are errors found during the Enel iteration.

## Copy Gotchas

- Do not write `valutazione Papernest`.
- Do not write that the block is a `riassunto`.
- Do not repeat the same idea twice, especially `commenti raccolti dai social`.
- Do not say `categorie` in the intro/copy when the category structure is not displayed.
- Do not mention Trustpilot unless the user explicitly requests it.
- Do not use generic wording for the blurred card.
- Do not write text before the component.
- Do not add a separate explanatory paragraph after the score/ranking area unless the user asks.

## Layout Gotchas

- Do not put a white box around the desktop score.
- Do not put the mobile summary copy inside a white box.
- Do not make the mobile score box narrow; it should fill the content width.
- Do not leave the mobile rank below the progress/bar area: rank belongs inside the top score box.
- Do not show category votes or accordions in this version.
- Do not show 4 comments on mobile.
- Do not show neighboring cards clipped on mobile.
- Do not make desktop carousel move only a little: one click should reveal the final cards.

## Comment Gotchas

- Do not use only one social platform if the source has alternatives.
- Do not choose a weak/generic comment if a more concrete one exists.
- Do not shorten original comments without a popup.
- Do not rewrite the full quote inside the popup.
- Do not hide fake/generic content behind blur: blurred card still uses real platform, author and quote preview.
- Do not make only the overlay text clickable; the whole blurred card must be clickable.
- Do not forget `.is-mobile-hidden` on the third real card.

## Link Gotchas

- Method note text `analisi dei commenti raccolti sui social` links to the provider review page.
- Method note URL must be clean: no `#cluster`, no H2 anchor.
- Blurred card links to the first H2/cluster anchor of the provider review page unless the user asks for another cluster.
- Bottom CTA always links to the complete supplier review ranking.
- Do not leave `#cluster-tariffe-risparmio` if that anchor does not exist for the provider.

## Popup Gotchas

- Every `pn-more for="..."` must match a `pn-modal-toggle id="..."`.
- Every popup must have a backdrop and close label using the same ID.
- The JS portal guard must be provider-specific.
- The portal styles must also apply outside the main wrapper because JS appends the modal to `document.body`.
- If WordPress blocks JS, the CSS checkbox fallback should still open the modal.
