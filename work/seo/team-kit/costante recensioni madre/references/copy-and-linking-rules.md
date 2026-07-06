# Copy And Linking Rules

Use this file when writing the text for the review-summary block.

## Tone

Use Papernest article tone:

- practical;
- neutral;
- clear;
- compact;
- useful before choosing a provider.

Do not use marketing language or defensive wording.

Avoid:

- `valutazione Papernest`;
- `riassunto della pagina`;
- `abbiamo dato i voti`;
- direct references to Trustpilot unless the user explicitly asks for it;
- long intro text before the graphic component.

## H2

Default:

```html
<h2>Recensioni {provider_name}: cosa emerge dalle opinioni dei clienti</h2>
```

Alternatives only when needed:

```html
<h2>{provider_name}: recensioni, commenti e aspetti da valutare</h2>
<h2>Recensioni {provider_name}: voto medio, commenti e classifica</h2>
```

## Summary Copy

The summary is inside the ranking card, not before the component.

Default pattern:

```html
Il marchio resta riconoscibile e i <strong>{positive_aspect}</strong> sono tra gli aspetti più apprezzati, mentre <strong>{risk_1}, {risk_2} e {risk_3}</strong> sono elementi da valutare con attenzione.
```

Vary the sentence naturally by provider.

Examples:

```html
Le opinioni mettono in evidenza <strong>prezzi competitivi e gestione digitale</strong>, mentre <strong>tempi di risposta e chiarezza delle bollette</strong> sono aspetti da controllare prima dell'attivazione.
```

```html
Tra gli elementi più citati emergono <strong>semplicità dell'app e offerte riconoscibili</strong>; restano invece da valutare <strong>rinnovi, costi fissi e assistenza</strong>.
```

Keep it to one paragraph. Use 2-4 `<strong>` elements.

## Method Note

Use exactly this concept:

```html
In base all'<a href="{review_url}">analisi dei commenti raccolti sui social</a>
```

Only the words `analisi dei commenti raccolti sui social` are linked.

The `href` is the clean provider review page URL:

```text
{review_url}
```

Do not add `#cluster-...`, an H2 anchor, UTM parameters, or any other fragment to this method-note link.

Placement:

- desktop: next to `#{rank}` in the white ranking card;
- mobile: below `#{rank}` inside the compact score box.

Do not repeat the same concept in the main copy.

## Link Rules

Method note:

```text
{review_url}
```

Blurred CTA card:

```text
{review_url}#first-cluster-anchor
```

Default behavior: the blurred CTA card links to the first H2/cluster anchor found in the provider review body file. Use another cluster only if the user explicitly asks or if the first anchor is not a real review cluster.

Bottom CTA:

```text
https://www.papernest.it/luce-gas/compara/classifica-recensioni-fornitori/
```

If the user gives a provider URL, derive the recensioni URL from it only when obvious. Otherwise ask or search local files.

## Text In Blurred CTA

Use:

```html
Per vedere tutti i commenti e la nostra analisi, clicca qui per consultare la pagina recensioni {provider_name}
```

Do not make the blurred card generic: use the real hidden platform and author in the source bar.

## Visual Rules

- Desktop: no white box around the score; white box only around ranking/copy.
- Mobile: score, rank and method note inside the compact white box; summary copy below without its own white box.
- Comment heading: `Alcuni commenti analizzati`.
- Mobile comment heading must be centered.
- Desktop arrows scroll to start/end.
- Mobile arrows scroll one card at a time and show no cut-off neighboring cards.
