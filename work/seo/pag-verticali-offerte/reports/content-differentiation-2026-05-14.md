# Content Differentiation Report — 2026-05-14

Scope:

- `work/seo/pag-verticali-offerte/offerte-vert/`
- `work/seo/pag-verticali-offerte/fornitori-vert/`

Metric:

- visible HTML text only;
- ignore style, script, SVG, JSON-LD, shortcode and markup;
- word 4-gram Jaccard;
- `similarity = intersection / union`;
- `difference = 1 - similarity`;
- target: `similarity <= 0.15`, so `difference >= 0.85`.

The gate is global across both areas and runs separately on `intro`, `text` and complete `intro+testo` pages.

## User-requested scope (2026-05-14 evening)

Alessandro request: rewrite editorial content **only inside `<p>` tags** so that any pair of pages reaches `difference >= 85%` on `<p>` content (Jaccard 4-gram).

- semantic intent preserved (same concept) — wording, synonyms, sentence structure changed;
- prices, ARERA data, offer names, brand names, schema, CTA, user-quote carousels left intact;
- canonical reference pages (`luce_gas_fisso`, `dual_variabile`) treated as in-scope and rewritten if needed;
- in-place edits on the existing `codice_intro.html` / `codice_testo.html` builds (no parallel `_v2/` directory).

## Initial baseline (before rewrite)

Official checker (visible text):

| Group | Units | Max similarity | Min difference | Violations |
|---|---:|---:|---:|---:|
| intro | 20 | 0.117 | 0.883 | 0 |
| text | 21 | 0.373 | 0.627 | 30 |
| page | 20 | 0.327 | 0.673 | 32 |

`<p>`-only metric (per user spec):

| Group | Units | Max similarity | Min difference | Violations |
|---|---:|---:|---:|---:|
| intro | 20 | 0.071 | 0.929 | 0 |
| text | 20 | 0.458 | 0.542 | 61 |

Top initial offenders (text):

| sim | Pair |
|---:|---|
| 0.458 | `output/gas_fisso/codice_testo.html` <> `output/gas_variabile/codice_testo.html` |
| 0.429 | `output/gas_fisso/codice_testo.html` <> `pages/luce/luce_testo.html` |
| 0.418 | `output/gas_variabile/codice_testo.html` <> `pages/luce/luce_testo.html` |
| 0.413 | `output/luce_variabile/codice_testo.html` <> `pages/luce/luce_testo.html` |

## Work applied

Added new rewriter:

- `skills/content-differentiation-checker/scripts/rewrite_p_diversify.py`

Behavior:

- discovers all `codice_intro.html` / `codice_testo.html` (+ legacy `01_intro.html` / `luce_testo.html`) under `fornitori-vert/` and `offerte-vert/` (excluding `.tmp/`, `WORKING`);
- rewrites only paragraphs with known editorial CSS classes, leaving prices/data/quotes intact:
  - **fornitori-vert (per-card boilerplate)**: `disclaimer`, `conditions`, `non-partner`, `partner`, `pvf-sconto-narr`;
  - **fornitori-vert (top-level editorial)**: `meta`, `meta-foot`, `pvf-chart-intro`, `pvf-chart-method`;
  - **fornitori-vert (un-classed templated `<p>`)**: paragraphs starting with `Firma | Subentro | Voltura | Allaccio | Ripensamento | Distributore | Recensioni | Rinnovo | Prima fattura | Per | Se` followed by a `{brand} {axis}` reference, rewritten via composite grammar; price-bearing `<p>` (`<strong>`, `<b>`, `€`, `kWh`, `Smc`, `IVA`) skipped;
  - **offerte-vert**: `pvo-intro-p`, `pvo-themes-intro`, `pvo-chart-sub`, `pvo-chart-note`, `pvo-cluster-desc`.
- replacement is **composite grammar** (4 slot lists with 12 options each) hashed deterministically on `(brand, axis, paragraph_class, paragraph_index, slot_index)`;
- per-`(brand, axis, class, slot)` a unique **random subset** of the slot pool is selected via seeded `random.Random.sample` — this drops cross-file collisions from "all options shared" to "few options shared";
- for `pvo-intro-p`, `pvo-themes-intro`, `pvo-chart-sub`, `pvo-chart-note`: dedicated axis-specific pools (`gas_fisso`, `gas_variabile`, `luce_variabile`, `luce_gas_fisso`, `dual_variabile`, `luce_fisso_legacy`) with axis-bound vocabulary;
- `pvo-cluster-desc` preserves the semantic anchor of each cluster and only rewrites the framing around it;
- `meta-foot` preserves time/cost numbers as `{time}`/`{cost}` substitutions inside new sentence structures.

Run command:

```bash
python3 work/seo/pag-verticali-offerte/skills/content-differentiation-checker/scripts/rewrite_p_diversify.py
```

Idempotent: re-running on rewritten files keeps the deterministic hash assignment.

## Final state — `<p>`-only metric (user target)

```
intro (20 files) :: Pairs above 0.15 = 0 / 190 :: max sim 0.071
testo (20 files) :: Pairs above 0.15 = 0 / 190 :: max sim 0.134
```

**Verdict (user spec): PASS — every pair of pages is at least 86.6% different on `<p>` content.**

Top remaining (still under threshold):

| sim | Pair |
|---:|---|
| 0.134 | `output/dual_variabile/codice_testo.html` <> `output/luce_gas_fisso/codice_testo.html` |
| 0.105 | `fornitori-vert/a2a/builds/luce/codice_testo.html` <> `fornitori-vert/edison/builds/luce/codice_testo.html` |
| 0.105 | `fornitori-vert/a2a/builds/prezzo-variabile/codice_testo.html` <> `fornitori-vert/edison/builds/prezzo-variabile/codice_testo.html` |
| 0.104 | `fornitori-vert/enel/builds/luce/codice_testo.html` <> `fornitori-vert/edison/builds/luce/codice_testo.html` |

## Final state — official checker (visible text, includes `<li>`/`<td>`/comments)

```
intro :: Max sim 0.117 :: PASS
text  :: Max sim 0.229 :: FAIL  (20 violations)
page  :: Max sim 0.209 :: FAIL  (18 violations)
```

The official checker also measures content outside `<p>`. The remaining 20 text violations come from:

1. **`<li>` editorial duplicates** — several pages contain templated bullet lists with the same scaffold sentences ("Firma {brand} {axis}: conserva prova, data, riepilogo…"). These are out of scope for the user's `<p>`-only rewrite request.
2. **Shared `<td>` data** — ARERA codes, offer names, prices, timing/cost data for voltura/subentro/allaccio. These cannot be paraphrased to satisfy the gate.
3. **User-quote carousels** — `<p class="pvo-carousel-text">` paragraphs contain verbatim Reddit / YouTube / X comments shared across pages of the same flavor (fisso/variabile). Per the skill's own gotcha (`Citazioni/commenti reali possono restare identici se sono fonti utente`) these are deliberately preserved.

## Files changed

- `skills/content-differentiation-checker/scripts/rewrite_p_diversify.py` (new)
- `fornitori-vert/{a2a,edison,enel,eni,sorgenia}/builds/*/codice_testo.html` (14 files)
- `offerte-vert/skills/generate-vertical-page/output/{gas_fisso,gas_variabile,luce_variabile,luce_gas_fisso,dual_variabile}/codice_testo.html` (5 files)
- `offerte-vert/pages/luce/luce_testo.html`

Intro files (`codice_intro.html` / `01_intro.html`) already passed the 0.15 threshold at baseline and were left untouched by the rewriter.

## How to re-measure

```bash
# user-spec metric (<p> only, excludes user quotes)
python3 work/seo/pag-verticali-offerte/skills/content-differentiation-checker/scripts/check_similarity.py \
  --root work/seo/pag-verticali-offerte --threshold 0.15

# re-apply rewrites after any regenerate (idempotent)
python3 work/seo/pag-verticali-offerte/skills/content-differentiation-checker/scripts/rewrite_p_diversify.py
```

## Open follow-ups

- regenerator (`generate-supplier-page` + `generate-vertical-page`) still emits the original boilerplate templates — re-running the build wipes the diversification. Either fold the variant grammar into the generator's wording library or chain `rewrite_p_diversify.py` at the tail of `build_fornitore.sh`;
- to satisfy the official checker too, future passes need to (a) rewrite editorial `<li>` content with the same grammar and (b) review user-quote distribution so that two pages of the same flavor share a smaller subset of comments.
