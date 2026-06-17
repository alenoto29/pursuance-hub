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
├── data/
│   ├── raw/
│   └── clustered/
├── guardrails/
│   └── review-page-guardrails.md
├── instructions/
│   ├── linee_guida_clustering_commenti_fornitori.md
│   ├── linee_guida_sentiment_fornitori.md
│   └── metodo_punteggio_commenti_operativo.md
├── output/
│   └── {fornitore}/
├── references/
    ├── comments-input-format.md
    ├── content-data-guidelines.md
    ├── design-system.md
    ├── loghi_fornitori_wordpress.md
    ├── offers-source-guidelines.md
    ├── page-structure-spec.md
    ├── provider-assets.md
    ├── scoring-method.md
│   └── template-map.md
└── runs/
    └── {fornitore}/
        ├── clustering/
        ├── sentiment/
        └── scoring/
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
2. Se i commenti sono grezzi, clusterizzarli con `instructions/linee_guida_clustering_commenti_fornitori.md`.
3. Salvare export clustering per audit e per H2 commenti pagina.
4. Applicare sentiment con `instructions/linee_guida_sentiment_fornitori.md`.
5. Calcolare score cluster e overall con `instructions/metodo_punteggio_commenti_operativo.md`.
6. Leggere `guardrails/review-page-guardrails.md`.
7. Leggere `references/page-structure-spec.md`.
8. Leggere `references/template-map.md`.
9. Leggere `references/comments-input-format.md`.
10. Leggere `references/scoring-method.md`.
11. Leggere `references/offers-source-guidelines.md`.
12. Leggere `references/design-system.md` solo se servono modifiche UI/CSS.
13. Leggere `references/content-data-guidelines.md` per rating, fonti, cluster e competitor.
14. Leggere `references/loghi_fornitori_wordpress.md` e `references/provider-assets.md` quando servono loghi.
15. Fermarsi se l'utente ha chiesto solo analisi commenti o scoring.
16. Copiare i template in `output/{fornitore}/` solo dopo richiesta esplicita di generazione pagina e dopo aver ricevuto il numero commenti da dichiarare in pagina.
17. Aggiornare contenuti, JSON, anchor, offerte e link usando export clustering e score cluster.
18. Verificare HTML, coerenza dati e mobile rendering.

## Output Atteso

- `output/{fornitore}/intro-{fornitore}.html`
- `output/{fornitore}/body-{fornitore}.html`
- export clustering commenti
- export sentiment commenti
- report score cluster e overall
- eventuale `reports/input-validation.md`
- eventuale `reports/source-log.md`

## Punti Aperti

- Confermare se in futuro la skill dovra' cercare online recensioni/fonti aggiornate o lavorare solo da file Markdown fornito.
- Valutare se in futuro il recupero offerte da Papernest/sito ufficiale basta o se serve un file offerte strutturato opzionale.
- Allineare `references/scoring-method.md` alla formula approvata in `instructions/metodo_punteggio_commenti_operativo.md`, se non ancora aggiornato.
