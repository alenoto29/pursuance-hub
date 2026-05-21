# Spam & AI Detection — Quantitative Scoring

Rules for identifying headings and content that are spam (over-optimized for SEO) or AI-generated. Produces numeric scores, not just binary flags. Use with `scripts/score_headings.py` for automated scoring, then layer human judgment on top.

## Two scores per heading

Each H1/H2 gets:

- **`ai_score` (0-100)** — probability of AI/templated origin
- **`spam_score` (0-100)** — SEO spam markers (stuffing, superlatives, query-like)

**Verdict bands**:
- `GREEN` : max(ai, spam) < 30
- `YELLOW` : 30 <= max(ai, spam) < 60
- `RED` : max(ai, spam) >= 60

**Page-level aggregates**:
- `page_avg_ai`, `page_avg_spam` (mean across H1 + H2s)
- `repeated_h2_starter` (flag if >= 40% of H2s start with same word and count >= 3)

---

## AI_score signals (weights)

| Signal | Weight | Detection |
|---|---|---|
| Known AI filler phrase | +25 each | Match from `AI_PHRASES` list below |
| Vague intensifier ("davvero", "proprio", "veramente") | +8 each | Normalize + substring |
| Query-like starter ("come ", "cosa ", "quando ", "perche ", "quali ") | +5 | First 2 words |
| Double structure (`?` + `:` + two clauses) | +10 | Regex |
| Hedging ("forse", "probabilmente", "potrebbe" in H1) | +15 each | H1 only |

### AI_PHRASES (non-exhaustive, grows with usage)

Hard blacklist — each hit = +25 ai_score:

```
e importante sottolineare
e fondamentale
e essenziale
e necessario sottolineare
nell attuale panorama
in un contesto [in continua evoluzione | energetico | italiano]
non e un segreto
a 360 gradi
gioca un ruolo [cruciale | fondamentale | chiave]
al fine di [garantire | ottimizzare | massimizzare]
innanzitutto
da un lato ... dall altro
a tal proposito
gli esperti consigliano
in questo articolo esploreremo
in questo articolo vedremo
se ti stai chiedendo
in sintesi
in conclusione
ricordiamo che

### Strutturali e Formattazione

| Pattern | Detection |
|---|---|
| H2 Domanda Retorica + Risposta | Penalizzare quando un H2 (es. "Cambio residenza: come funziona?") è seguito immediatamente da "Il cambio residenza funziona in modo semplice...". Consigliare la riscrittura dell'H2 (es. "Come funziona il cambio di residenza?"). |
| Elenchi puntati superflui | Penalizzare liste create per spiegare concetti banali che non richiedono un elenco, tipico metodo AI per allungare il brodo. |
secondo recenti studi
come confermano i dati
e ampiamente riconosciuto
lasciapassare
mondo di agevolazioni
opportunita concreta
scelta smart
in modo consapevole
scelta consapevole
primo passo fondamentale
```

### Structural AI signals (content-level, not heading-level)

| Signal | Detection |
|---|---|
| All sentences 15-20 words | No outliers short (<8) or long (>25) |
| Every paragraph exactly 3-4 sentences | Uniformity |
| "Non solo ... ma anche" + motivational closer | Cluster in same paragraph |
| Synonym cycling in sequence | "risparmiare/economizzare/ridurre costi/contenere spese" |
| List dependency | >60% of sections have a bullet list |
| Zero specificity | Claims without numbers, dates, sources, names |

**Per-section scoring for content** (under each H2):
- 0-1 signal → Clean
- 2-3 signals → Yellow, flag for review
- 4+ signals → Red, rewrite needed

---

## Spam_score signals (weights)

| Signal | Weight | Detection |
|---|---|---|
| Superlative stack (2+ roots: migliori/top/best/assoluti) | +25 | Dedupe by 6-char stem |
| Single superlative | +10 | One match |
| Keyword stuffing (density > 50% of heading words) | +30 | Primary keyword tokens / total words |
| Keyword heavy (density > 35%) | +15 | Ditto |
| Too long (>80 chars) | +15 | Length |
| Too short (<15 chars) | +10 | Length |
| Title Case excess (>70% Capitalized words, n>4) | +15 | Word caps ratio |
| Heading duplication (two H2s with same first 5 words) | +20 per dup | Prefix match |

---

## Anti-complacency rule

If a page returns `page_avg_ai < 10` **and** `page_avg_spam < 10` **and** no YELLOW/RED verdicts, **run a second pass with lowered thresholds**:

- Re-check for *subtle* filler ("strumento utile", "guida completa", "soluzione efficace")
- Re-check for rhythm monotony (all H2s same length ±3 chars)
- Re-check for topic drift between H2s and H1

If still clean after pass 2 → genuinely clean. But document each pass in the report so the reader sees the double-check was done.

**Never** output "all good" without showing the pass 2 was executed.

---

## Immunization (rewrite proposals)

For every heading with verdict YELLOW or RED, the report MUST include a concrete rewrite. Format:

```
Original (SCORE/VERDICT):
  "Le migliori offerte luce e gas per la seconda casa: risparmia davvero in bolletta"
  ai=8 spam=40 verdict=YELLOW
  reasons: superlative_stack, too_long, vague_intensifier

Rewrite:
  "Tariffe seconda casa: confronto tra le offerte piu convenienti del mese"
  ai=0 spam=10 verdict=GREEN
  changes: removed "migliori" + "davvero", shortened to 68ch, keyword preserved
```

Always score the rewrite to prove it's better. If rewrite still YELLOW → propose a second rewrite.

---

## H2 structural checks (beyond scoring)

Inspect as a set:

| Check | Fail condition | Severity |
|---|---|---|
| Repeated H2 starter | >= 3 H2s start with same word AND >= 40% of H2s | Medio |
| Near-duplicate H2s | Two H2s share first 5 words normalized | Critico |
| Hierarchy skip | H2 followed by H4 without H3 | Medio |
| Missing H2 | H1 + H3s but no H2 | Medio |
| Only one H2 | Long page (>1000 words) with just 1 H2 | Medio |

---

## Output contract

Every page-checker report MUST include a "Heading Quality" section with:

1. **Per-heading table** with columns: heading, chars, words, ai_score, spam_score, verdict, reasons
2. **Page aggregates**: `page_avg_ai`, `page_avg_spam`, `page_verdict`
3. **Structural findings** (repeated starter, near-duplicates, hierarchy violations)
4. **Rewrite proposals** for every YELLOW/RED heading with scored comparison
5. **Pass 2 confirmation** if pass 1 was all GREEN
