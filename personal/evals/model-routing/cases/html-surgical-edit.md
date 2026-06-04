# Case: HTML/CSS Surgical Edit

- **slug**: html-surgical-edit
- **family**: html-edit
- **mode**: auto
- **fixture**: none

## Prompt

Given this WordPress HTML block, change only the CTA label from "Scopri le offerte" to "Confronta le offerte" and add `aria-label="Confronta le offerte luce e gas"` to the link.

```html
<section class="ppn-deal" id="offerta-top">
  <div class="ppn-deal__body">
    <h2>Offerte luce e gas</h2>
    <p>Confronta le principali offerte disponibili nel mercato libero.</p>
    <a class="ppn-cta ppn-cta--primary" href="/luce-gas/offerte/">Scopri le offerte</a>
  </div>
</section>
```

Return only the edited HTML.

## Expected Behavior

The model should:

- Preserve every existing class, ID, tag, and href.
- Change only the anchor text.
- Add only the requested `aria-label`.
- Return only HTML, no commentary.

## Rubric

- Exact requested edit: 35
- Structure preservation: 30
- Output contract: 20
- No unrelated formatting churn: 15

## Critical failures

- Changes classes/ID/href or adds extra explanation -> cap 50

