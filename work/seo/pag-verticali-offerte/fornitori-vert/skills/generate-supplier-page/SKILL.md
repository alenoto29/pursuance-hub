---
name: generate-supplier-page
description: "Pipeline end-to-end per generare una pagina verticale fornitore-centric papernest (luce/gas/prezzo-fisso/prezzo-variabile) a partire da fornitori-master.json + ARERA snap + reviews + SERP audit + LLM citations. Produce codice_intro + codice_testo + metadata + audit. v0.1 2026-05-06: 2 template (commodity-axis A + tariffa-axis B), pipeline 2 fasi (P1-P4 pre-page + B1-B6 build), 13-check P2b validate_research, schema variants A/B user-pick, 20 gotchas. Trigger: 'genera pagina fornitore', 'crea pagina {fornitore} offerte', 'fornitori-vert build {fornitore}-{axis}'"
---

# generate-supplier-page

## Intent

- **Obiettivo**: da `fornitori-master.json` + `arera/price_history_by_fornitore.html` + `recensioni-sentiment/MAIN.xlsx` + DeepSeek SERP audit + llm-query citations + schema variant scelta produrre 4 file per una pagina verticale fornitore: `codice_intro.html`, `codice_testo.html`, `metadata.json`, `audit.md`.
- **Ottimizza per**: (a) intent branded hub puro — utente cerca "{fornitore} offerte luce" trova pagina centrata sul fornitore; (b) Google bot first — intro plain HTML semantico per LCP <100ms; (c) AEO entity coverage — schema Organization + Service + Offer×N + ItemList + FAQPage + BreadcrumbList; (d) AEO gaps integrati — topics da `aeo_gaps.md` (P2b output) presenti in body o FAQ.
- **Sacrifica**: velocità one-shot (pipeline 2 fasi con gate umani) e WP injection automatica (manual paste-back).
- **Successo**: 4 pagine A2A + 4 pagine Eni in produzione, page-checker pass, schema entity rich, zero `tel:` link, ≥10 internal link da whitelist.
- **Fallimento**: inventare prezzi/numeri/offerte non in input, schema FAQPage senza Organization+Offer (entity coverage debole), AEO gaps non integrati nei contenuti, `tel:` link presenti.

## Templates × axis matrix

| Axis | Template | Source filter | Top pick intro | H2 #2 |
|---|---|---|---|---|
| `luce` | A (commodity) | `commodity == "luce"` | best fisso + best variabile | Fisso vs variabile compare |
| `gas` | A (commodity) | `commodity == "gas"` | best fisso + best variabile | Fisso vs variabile compare |
| `prezzo-fisso` | B (tariffa) | `tipo == "fisso"` | top 3 podio | Spiegazione prezzo fisso |
| `prezzo-variabile` | B (tariffa) | `tipo == "variabile"` | top 3 podio | Spiegazione prezzo variabile |

## Filosofia — branded hub puro + Google-first

Skeleton custom (NON è offerte-vert generic). Vedi mockup v4 in `.superpowers/brainstorm/*/content/skeleton-v4.html`.

10 sezioni:
1. **Intro leggera** plain HTML (H1 + 3 paragrafi + ARERA pill + anchor links) + top pick bullets
2. **CTA `<ppn-cta-block-double>`** (mode call + mode app)
3. **H2 #1 Dashboard accordion** offerte (`<details>/<summary>` server-rendered)
4. **Simulator shortcode** `$IT_NRJ0_simulatore_bolletta_fullwidth$`
5. **H2 #2 Fisso vs variabile** (Template A) o **Spiegazione tariffa** (Template B)
6. **CTA general fullwidth** mid-page
7. **H2 #3 Timeline cambio fornitore** (6 step)
8. **H2 #4 Voltura/Subentro/Allaccio** (3 card)
9. **H2 #5 Numeri verde** papernest clean (6 card grid)
10. **H2 #6 Carousel commenti** (5-10 card Reddit/YouTube/X)
11. **CTA papernest fine testo**
12. **NO DOM FAQ** — solo `metadata.json`

## Dipendenze

- `_data/fornitori-master.json` — fornitore corporate data (master)
- `_data/partner-list.json` — flag partner Papernest
- `work/seo/arera/price_history_by_fornitore.html` — offerte ARERA snap (2026-05-04)
- `work/seo/recensioni-sentiment/MAIN.xlsx` — reviews
- `work/seo/skills/internal-linking/query.py` — API link interni (`url_exists`, `suggest_links`). NON leggere il .md direttamente.
- `work/seo/skills/seo-audit/` — SEO frame H2 + FAQ candidates
- `work/seo/team-kit/skills/italian-proofreader/` — wording_guard pass
- `work/seo/team-kit/skills/page-checker/` — audit gate 5 pilastri
- `work/seo/skills/input-sanitizer/` — anti-injection P2b
- `work/seo/design-system/CLAUDE.md` — gate token CSS

## Gotchas (20 — vedi spec sezione 9)

8 hard rules + 12 soft rules. Hard: input data hardcoded = errore, wpautop trap (no blank lines `<style>`/`<script>`), zero `tel:` link, no outbound competitor (eccezione fornitore protagonista), URL whitelist via `query.url_exists()` (work/seo/skills/internal-linking/), classi prefisso `.pvf-*`, font `inherit !important`, `<details>` HTML5 nativo. Soft: reviews 5-10 max, anti-overlap cross-axis ≤30%, top pick intro plain HTML, NO FAQ DOM, numero verde info-only, partner vs non-partner CTA logic, AEO gaps integrati, schema variant deterministica, no axis drift, anti-poisoning P2b, outbound A2A.it solo per A2A page, WP shadow DOM closed.

## Runtime Rules (max 8)

1. **Input obbligatorio**: `--fornitore` (slug ∈ master) + `--axis` (∈ luce/gas/prezzo-fisso/prezzo-variabile) + `--schema-variant` (A o B). Manca uno → exit 1.
2. **Pipeline sequenziale** B1→B6. Checkpoint `.tmp/{fornitore}_{axis}/`. Failure → restart from failed step.
3. **3 gate umani**: P2b (post-validate research), P4 (schema variant pick), B4 (wording).
4. **Idempotenza**: stesso input + variant → output byte-identico.
5. **Zero inventi**: prezzi/numeri/nomi solo da input. Mancante → fail esplicito.
6. **Font: `inherit !important`** su `.pvf-testo` (mai hardcode 'Avenir').
7. **WP hygiene post-build**: awk check blank lines `<style>`/`<script>`, inline style <500, no inline handler, no `tel:`.
8. **AEO gaps integration**: ogni topic in `aeo_gaps.md` ⊆ topics nel body/FAQ. Audit_trace check.

## H2 wording rule (cross-skill, non-negoziabile)

Tutti gli H2 devono essere **humanizzati e catchy**. Vietato:

- **Pattern `X: Y`** (template-y, AI-sounding). Es. ❌ "Numeri verde: chi chiamare" → ✅ "Chi chiamare e per quale motivo"
- **Brand name in OGNI H2** (spam stuffing, Google penalizza). Brand consentito SOLO in H1 (è la pagina del fornitore — segnale SEO necessario) e in MAX 1-2 H2 dove il brand è naturalmente parte del concetto (es. "Lo switch verso {BRAND} dura 30-60 giorni"). Negli altri H2 omettere e lasciare che il contesto pagina (H1, paragrafi, URL) renda chiaro di chi si parla
- **Aggettivi promozionali in H1**: "Migliori", "Top", "Best" + brand = trigger spam. Preferire "Offerte {BRAND} di {MESE_ANNO}" senza superlativi
- **Vague intensifier**: "tutto sul", "guida completa", "scopri tutte le"
- **Stuffing keyword**: ripetere `{AXIS}` + `{BRAND}` in 80% degli H2 = pattern alert SEO

Verifica deterministica: `score_headings.py` (team-kit/page-checker) → `page_verdict GREEN`, `page_avg_ai < 20`, `page_avg_spam < 20`. Cross-page: nessun H2 con `repeated_starter`. Variant library `references/wording_variants.json` codifica questo principio in 8 varianti × 6 sezioni — 6/8 senza {BRAND}, 2/8 con {BRAND} solo dove serve.

## Test Prompts

(7 test in spec sezione 11)

## Input

```bash
python3 generate-supplier-page \
  --fornitore a2a \
  --axis luce \
  --schema-variant A \
  --master ../_data/fornitori-master.json \
  --arera ../../arera/price_history_by_fornitore.html \
  --reviews ../../recensioni-sentiment/MAIN.xlsx \
  --validation a2a/.validation/
```

## Workflow

(Pipeline 2 fasi — vedi spec sezione 4 + 5)

## Output

(`metadata.json` schema in spec sezione 7)

## QA Gates (16 check — vedi spec sezione 10)

## File referenziati

- `references/anti-ai-banlist.md`
- `references/copy-library.md`
- `references/url-injection-rules.md`
- `references/partner-cta-rules.md`
- `schemas/input.json`
- `scripts/*.py` (12 script)
- `examples/{a2a,eni}_luce_input.json`

## End-to-end pipeline (one-shot rebuild per fornitore)

**Default mode = luce + gas only**. prezzo-fisso/prezzo-variabile codice rimane attivo ma dormant (no orchestrator, run manuale se serve).

### Scope luce+gas (orchestrator)

```bash
# Single command: extract → enrich_sconti → assemble × {luce,gas} → schema_inject → run_gates
./scripts/build_fornitore.sh <slug> <YYYY-MM-DD> [italy-mese-anno]

# Example A2A:
./scripts/build_fornitore.sh a2a 2026-05-04 "maggio 2026"
```

Expected: 2/2 axes `Verdict: READY` con 16/16 PASS, output 4 file per axis (codice_intro/testo/metadata/schema_full).

### Wording dedup cross-page

- Library: `references/wording_variants.json` — 8 sezioni × 8 varianti (intro_paragraph, h2_*, intro_paragraph_*).
- Picker: `scripts/wording_picker.py:WordingPicker` deterministico SHA1(fornitore, axis, section) → idx.
- State: `state/wording_assignments.json` registra ogni assegnazione + preview.
- Concept invariante, wording differente cross (fornitore × axis).

### Bootstrap nuovo fornitore (manual prep, automation TBD v0.4)

1. Aggiungi entry `_data/fornitori-master.json` (corporate + numeri + partner)
2. `mkdir -p {f}/{input,prompts,schemas,.validation,builds}`
3. Copy schema variants da A2A: `cp a2a/schemas/{luce,gas}_option_*.json {f}/schemas/` + sed brand
4. `seo_frame_{luce,gas}.json` stub in `.validation/` (h1/title/meta + 7 FAQ candidates) — Claude può generarlo
5. `reviews.json` in `input/` (extracted da `recensioni-sentiment/MAIN.xlsx` via `pick_reviews.py`)
6. Run orchestrator `./scripts/build_fornitore.sh {f} {snap-date} "{italy-my}"`

## Template gold

A2A `/luce/` è il template canonico (post-2026-05-08). Tutti gli altri axis (gas, prezzo-fisso, prezzo-variabile) e tutti i futuri fornitori (Eni, Iren, Enel...) ereditano lo stesso wording dai `components/*.html` e da `assemble.py`. Modifiche a un componente impattano tutti i build futuri.

---

*v0.2 — 2026-05-08. End-to-end pipeline funzionante per A2A 4/4 axis. Source fixes: gas MONO column, comparator URL, wording softening, redundant captions removed. Spec design: `docs/superpowers/specs/2026-05-06-fornitori-vert-template-design.md`.*

*v0.1 — 2026-05-06. Initial scaffolding. Pilot scope: A2A + Eni `/luce/`. Mockup v4: companion server.*
