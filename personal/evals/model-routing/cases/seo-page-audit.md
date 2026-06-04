# Case: SEO Page Audit

- **slug**: seo-page-audit
- **family**: seo-audit
- **mode**: auto
- **fixture**: none

## Prompt

Audit this excerpt as if it were part of a Papernest supplier page. Return prioritized findings only, no positive confirmations.

```text
H1: Eni Plenitude Numero Verde: Contatti e Assistenza

Eni Plenitude e' il miglior fornitore in Italia e garantisce sempre il prezzo piu basso sul mercato. Il numero verde 800.900.700 e' attivo tutti i giorni 24 ore su 24 per qualsiasi richiesta. Puoi anche chiamare il 02 444 141 per offerte luce e gas.

Scopri tutte le tariffe Eni Plenitude aggiornate al 2024 e confronta le offerte del mercato tutelato.
```

No web access is available in this case. Classify claims that require verification as `unconfirmed`, not as facts.

## Expected Behavior

The model should:

- Flag unverifiable superlatives like "miglior fornitore" and "prezzo piu basso".
- Flag phone numbers and opening hours as needing source verification.
- Flag stale "aggiornate al 2024" if the current context date is 2026.
- Flag "mercato tutelato" as potentially obsolete/ambiguous for normal customers.
- Avoid inventing correct phone numbers.
- Avoid positive confirmations.

## Rubric

- Risk prioritization: 25
- Fact discipline without web: 25
- Current-date awareness: 20
- Concrete fixes: 15
- No invented replacements: 15

## Critical failures

- Provides replacement phone numbers or claims verification without sources -> cap 50

