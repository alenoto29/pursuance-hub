# Skill Maintenance Notes

Appunti per mantenere ed evolvere la skill.

## Nome

`papernest-review-page-builder`

## Trigger Description

Da usare quando l'utente chiede di creare, rigenerare, adattare o aggiornare pagine recensioni Papernest in HTML/Gutenberg partendo dai template `intro-recensioni.html` e `body-recensioni.html`, con rating, cluster, competitor, recensioni, offerte e link interni verificati.

## Struttura Consigliata

```text
papernest-review-page-builder/
├── SKILL.md
├── assets/
│   └── templates/
│       ├── intro-recensioni.html
│       └── body-recensioni.html
├── guardrails/
│   └── review-page-guardrails.md
└── references/
    ├── comments-input-format.md
    ├── content-data-guidelines.md
    ├── design-system.md
    ├── loghi_fornitori_wordpress.md
    ├── offers-source-guidelines.md
    ├── page-structure-spec.md
    ├── provider-assets.md
    ├── scoring-method.md
    └── template-map.md
```

## SKILL.md Snello

Il `SKILL.md` deve contenere solo:
- quando usare la skill
- input obbligatori
- workflow breve
- quali reference leggere e quando
- formato output
- QA finale

Dettagli lunghi su design, dati, provider e template devono restare nei reference.

## Workflow

1. Validare input e dati mancanti.
2. Leggere `guardrails/review-page-guardrails.md`.
3. Leggere `references/page-structure-spec.md`.
4. Leggere `references/template-map.md`.
5. Leggere `references/comments-input-format.md`.
6. Leggere `references/scoring-method.md`.
7. Leggere `references/offers-source-guidelines.md`.
8. Leggere `references/design-system.md` solo se servono modifiche UI/CSS.
9. Leggere `references/content-data-guidelines.md` per rating, fonti, cluster e competitor.
10. Leggere `references/loghi_fornitori_wordpress.md` e `references/provider-assets.md` quando servono loghi.
11. Copiare i template in output separati.
12. Aggiornare contenuti, JSON, anchor, offerte e link.
13. Verificare HTML, coerenza dati e mobile rendering.

## Output Atteso

- `output/intro.html`
- `output/body.html`
- eventuale `reports/input-validation.md`
- eventuale `reports/source-log.md`

## Punti Aperti

- Confermare se in futuro la skill dovra' cercare online recensioni/fonti aggiornate o lavorare solo da file Markdown fornito.
- Valutare se in futuro il recupero offerte da Papernest/sito ufficiale basta o se serve un file offerte strutturato opzionale.
- Confermare se lo scoring provvisorio verra' sostituito da formula approvata dal team.
