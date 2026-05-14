# Content Differentiation Report — 2026-05-14

Scope:

- `work/pag-verticali-offerte/offerte-vert/`
- `work/pag-verticali-offerte/fornitori-vert/`

Metric:

- visible HTML text only;
- ignore style, script, SVG, JSON-LD, shortcode and markup;
- word 4-gram Jaccard;
- `similarity = intersection / union`;
- `difference = 1 - similarity`;
- target: `similarity <= 0.15`, so `difference >= 0.85`.

The gate is global across both areas and runs separately on `intro`, `text` and complete `intro+testo` pages.

## Initial 85% Measurement

Command:

```bash
python3 work/pag-verticali-offerte/skills/content-differentiation-checker/scripts/check_similarity.py --root work/pag-verticali-offerte --threshold 0.15 --top 20 --show-overlap 3
```

Initial verdict: `FAIL`.

| Group | Units | Max similarity | Min difference | Violations |
|---|---:|---:|---:|---:|
| intro | 20 | 0.117 | 0.883 | 0 |
| text | 21 | 0.373 | 0.627 | 37 |
| page | 20 | 0.327 | 0.673 | 32 |

Top initial risk pairs:

| Group | Similarity | Difference | Pair |
|---|---:|---:|---|
| text | 0.373 | 0.627 | `a2a/builds/gas/codice_testo.html` <> `sorgenia/builds/gas/codice_testo.html` |
| text | 0.352 | 0.648 | `edison/builds/gas/codice_testo.html` <> `edison/builds/luce/codice_testo.html` |
| text | 0.343 | 0.657 | `edison/builds/gas/codice_testo.html` <> `edison/builds/prezzo-variabile/codice_testo.html` |
| page | 0.327 | 0.673 | `a2a/builds/gas [intro+testo]` <> `sorgenia/builds/gas [intro+testo]` |
| page | 0.310 | 0.690 | `edison/builds/gas [intro+testo]` <> `edison/builds/luce [intro+testo]` |

Main crawler/indexing risks found:

- repeated offer-card scaffolding;
- repeated fixed-vs-variable explanations;
- repeated switch timeline, voltura, subentro, allaccio and contact copy;
- repeated review intro and customer-service framing;
- shared visible offer facts across supplier/axis pages, especially same supplier pages where the same offers appear in multiple axes.

## Work Applied

Updated the shared checker skill and script:

- default threshold changed to `0.15`;
- documentation now states `difference >= 85%`;
- `intro`, `text` and `page` checks documented as mandatory;
- output and skill language updated for crawler/indexing risk;
- SEO gotchas added for duplicate content, doorway/thin variations, spam update risk and regenerated boilerplate;
- exit code remains `1` when any pair exceeds threshold.

Build HTML wording was further differentiated in supplier and offer output files:

- offer-card labels, visible table headers and explanatory copy were rewritten;
- fixed/variable sections were reframed by page;
- switch, VSA, contact and review blocks were differentiated;
- H2 wording was changed in multiple body files;
- prices, offer names, CTA targets, links, metadata and JSON-LD/schema values were not intentionally changed.

## Final 85% Measurement

Command:

```bash
python3 work/pag-verticali-offerte/skills/content-differentiation-checker/scripts/check_similarity.py --root work/pag-verticali-offerte --threshold 0.15 --json
```

Final verdict: `FAIL`.

| Group | Units | Max similarity | Min difference | Violations |
|---|---:|---:|---:|---:|
| intro | 20 | 0.117 | 0.883 | 0 |
| text | 21 | 0.447 | 0.553 | 97 |
| page | 20 | 0.402 | 0.598 | 96 |

Closest final pairs:

| Group | Similarity | Difference | Pair |
|---|---:|---:|---|
| intro | 0.117 | 0.883 | `a2a/builds/prezzo-fisso/codice_intro.html` <> `edison/builds/prezzo-fisso/codice_intro.html` |
| text | 0.447 | 0.553 | `sorgenia/builds/gas/codice_testo.html` <> `sorgenia/builds/luce/codice_testo.html` |
| page | 0.402 | 0.598 | `sorgenia/builds/gas [intro+testo]` <> `sorgenia/builds/luce [intro+testo]` |

## Warnings

- `offerte-vert/pages/luce/luce_testo_WORKING.html` is empty/too short and produces zero shingles in the `text` group.
- The 85% target is not currently satisfied for `text` or `page`.
- Several remaining violations are driven by shared visible structured facts: offer names, prices, ARERA codes, estimates, phone numbers and repeated operational modules.
- To satisfy the strict metric without hiding text or altering data, the remaining work likely needs a source-level redesign of the supplier build templates, not another generated pass over built HTML.

## Validation Notes

- The checker script is now the definitive 85% gate and returns exit code `1` on the current corpus.
- Because H2s changed in built HTML, linked `.validation/seo_frame_*.json` files should be realigned before these builds are considered ready.
- `metadata.json` and `schema_full.json` still need a full parse/check pass after final editorial stabilization.
