# Workspace operativo

Questo workspace genera blocchi HTML H2 "review summary" per pagine recensioni fornitori Papernest, seguendo `SKILL.md`.

## Percorsi principali

- Skill locale: `SKILL.md`
- Template base: `references/provider-review-summary-template.html`
- Snippet card: `snippets/`
- Esempio finale da imitare: `examples/enel-final-review-summary.html`
- Output locali finali: `output/`
- Sorgenti provider: `/Users/emanuele.sorgona/Desktop/reviews/output/{provider_slug}/`

Ogni sorgente provider dovrebbe contenere:

- `intro-{provider_slug}.html`
- `body-{provider_slug}-h2-comments.html`

## Provider sorgente disponibili

Rilevati in `/Users/emanuele.sorgona/Desktop/reviews/output/`:

- `a2a`
- `acea`
- `dolomiti`
- `edison`
- `enel`
- `engie`
- `estra`
- `hera`
- `illumia`
- `iren`
- `magis`
- `octopus`
- `plenitude`
- `sorgenia`

## Procedura per nuovo blocco

1. Leggere `references/provider-data-extraction.md`.
2. Estrarre da `intro-{provider_slug}.html`: score, numero commenti, ranking e totale ranking.
3. Estrarre da `body-{provider_slug}-h2-comments.html`: anchor cluster, commenti reali, autori, piattaforme e URL sorgente.
4. Leggere `references/social-comment-selection.md` e scegliere 3 commenti reali piu 1 teaser reale oscurato.
5. Leggere `references/copy-and-linking-rules.md` e scrivere la copy breve.
6. Usare `references/provider-review-summary-template.html` e gli snippet in `snippets/`.
7. Prima della consegna, leggere `references/template-accuracy-rules.md` e `references/gotchas-do-not-repeat.md`.
8. Validare sempre il file finale.

## Comandi utili

Creare una bozza:

```bash
python3 scripts/scaffold_provider_summary.py \
  --provider-slug enel \
  --provider-name "Enel Energia" \
  --review-url "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/recensioni/" \
  --score "7,16" \
  --comments "100 commenti analizzati" \
  --rank "13" \
  --rank-total "di 14 fornitori nel confronto" \
  --out output/enel-review-summary-draft.html
```

Validare un file finale:

```bash
python3 scripts/check_review_summary.py output/enel-review-summary.html
```

Validare tutti gli output:

```bash
for f in output/*.html; do printf '%s: ' "$f"; python3 scripts/check_review_summary.py "$f" | tr '\n' ' '; printf '\n'; done
```

## Stato QA corrente

Ambiente verificato con Python `3.9.6`.

- `output/acea-review-summary.html`: PASS
- `output/dolomiti-review-summary.html`: PASS
- `output/edison-review-summary.html`: PASS
- `output/estra-review-summary.html`: PASS
- `output/illumia-review-summary.html`: PASS
- `output/iren-review-summary.html`: PASS
- `output/magis-review-summary.html`: PASS
- `output/octopus-review-summary.html`: PASS, con warning su meno di 2 piattaforme social rilevate
- `output/plenitude-review-summary.html`: PASS

Nota: il warning su `octopus` e' accettabile solo se il sorgente non offre alternative social.

## Regole rapide da non rompere

- Non inventare piattaforme, autori, URL, quote, score, ranking o numero commenti.
- Non scrivere `valutazione Papernest` o `riassunto della pagina`.
- Desktop: 3 commenti reali piu 1 card oscurata.
- Mobile: 2 commenti reali piu card oscurata; il terzo commento usa `.is-mobile-hidden`.
- La method note linka solo `analisi dei commenti raccolti sui social` alla URL recensioni pulita, senza `#`.
- La card oscurata linka al primo anchor H2/cluster reale del provider, salvo richiesta diversa.
- La CTA finale linka sempre a `https://www.papernest.it/luce-gas/compara/classifica-recensioni-fornitori/`.
