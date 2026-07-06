---
name: generate-supplier-tariff-page
description: "Pipeline per pagine fornitore-centric su axes tariffari (prezzo-fisso, prezzo-variabile). Differisce da generate-supplier-page: intro con podio luce+gas (best dell'axis tipo per ciascuna commodity), testo con dashboard SPLIT (H2#1 = tutte le luce-axis-tipo, H2#2 = tutte le gas-axis-tipo) + sotto ogni H2 un accordion (chiuso default) con grafico SVG 3 linee (PUN/PSV + best fisso + best variabile, gennaio→maggio 2026, dati reali ARERA + GME). Riusa fv/timeline/vsa/numeri/carousel da Skill A. Trigger: 'genera pagina {fornitore} prezzo-fisso/variabile', 'fornitori-vert tariff {fornitore}'"
---

# generate-supplier-tariff-page (Skill B)

## Intent

- **Obiettivo**: produrre `codice_intro.html` + `codice_testo.html` + `metadata.json` per le pagine `/luce-gas/fornitori-energia-elettrica/{fornitore}/offerte/prezzo-fisso/` e `.../prezzo-variabile/`.
- **Differenze da Skill A (generate-supplier-page)**:
  1. **Intro**: podio a 2 card (best luce-axis + best gas-axis) invece di 2 bullet top-pick
  2. **Testo**: dashboard SPLIT in 2 H2 (luce e gas) invece di un H2 unico con tutti i tipi mixati
  3. **Grafico**: sotto ogni H2 un accordion chiuso con SVG 3 linee (PUN/PSV + best fisso + best variabile)
  4. **Wording**: H2 punchy senza pattern `X: Y` (vale anche per Skill A — `wording_variants.json` aggiornato cross-skill)
- **Reuse**: master_styles + fv + timeline + vsa + numero_verde + carousel + offer_card + review_card di Skill A.

## Pipeline (one-shot per fornitore)

```bash
./scripts/build_tariff.sh <slug> <YYYY-MM-DD> [italy-mese-anno]

# Example:
./scripts/build_tariff.sh a2a 2026-05-04 "maggio 2026"
```

Steps:
1. **extract_history.py** (auto se manca `{f}/input/historical_prices.json`): walk `work/seo/arera/**/PO_Offerte_{E,G}_MLIBERO_*.xml`, filtra per PIVA fornitore, raggruppa per NOME_OFFERTA + commodity + tipo, output time-series.
2. **assemble_tariff.py** × 2 axes (prezzo-fisso, prezzo-variabile): filtra offerte per commodity × tipo, pick top luce + top gas, costruisce intro podio + dashboard split + 2 chart SVG.
3. **schema_inject.py** (Skill A, condiviso): inietta `@graph` JSON-LD nel `codice_testo.html`.
4. **run_gates.py** (Skill A, condiviso): 16 QA gates → READY se 16/16 PASS.
5. **build_preview.py**: stitching `codice_intro + codice_testo` per visual check locale.

## Prerequisiti per nuovo fornitore

1. `_data/fornitori-master.json` ha `{slug}: { ..., piva: "..."}` (PIVA cruciale per match XML ARERA storico)
2. `{f}/input/offerte_extracted.json` (da Skill A `extract_offers.py`)
3. `{f}/input/reviews.json` (da Skill A `pick_reviews.py`)
4. `{f}/.validation/seo_frame_prezzo-fisso.json` + `seo_frame_prezzo-variabile.json` (stub manuale come per Skill A)
5. `{f}/schemas/prezzo-fisso_option_A.json` + `prezzo-variabile_option_A.json`

## Componenti

### Skill B-specific (`components/`)
- `00_chart_styles.html` — CSS `.pvf-chart-*` + `.pvf-podio-*` (concatenato a `00_master_styles.html` di Skill A)
- `01_intro_tariff.html` — intro con podio luce+gas
- `02_dashboard_split.html` — 2 H2 + 2 cards loop + 2 chart accordion slot
- `03_chart_accordion.html` — wrapper `<details>` con summary + svg slot + caption + takeaways

### Reused dal Skill A (`../../components/`)
- `00_master_styles.html` (base)
- `04_fisso_variabile.html`, `05_timeline_cambio.html`, `06_vsa.html`, `07_numero_verde.html`, `08_carousel_commenti.html`
- `_offer_card.html`, `_review_card.html`

## Dati

- **PUN/PSV monthly 2026** → `data/pun_psv_2026.json` (statico, BOOTSTRAP placeholders — verificare vs GME prima di pub)
- **Historical offerte prices** → `{f}/input/historical_prices.json` (auto-generato da `extract_history.py`)
- **ARERA snapshot raw** → `work/seo/arera/<date>/PO_Offerte_{E,G}_MLIBERO_*.xml` (gennaio → maggio 2026, ~12 snap)

## Wording

- **Specifica Skill B**: `references/wording_variants_tariff.json` — 7 sezioni × 2-8 varianti (intro_paragraph_tariff, h2_dashboard_luce/gas, intro_dashboard_luce/gas, chart_summary_luce/gas, chart_intro_para_luce/gas)
- **Fallback Skill A**: `../generate-supplier-page/references/wording_variants.json` per fv/timeline/vsa/nv/carousel
- **Picker**: `TariffPicker` (in `assemble_tariff.py`) — deterministico SHA1(fornitore, axis, section), zero duplicati cross-page

## Chart SVG

- **Canvas**: 760×380 viewBox, responsive `<svg class="pvf-chart-svg">`
- **3 polylines**: PUN/PSV (grigio), best fisso (verde solid), best variabile (arancione dashed)
- **Asse Y**: €/kWh (luce) / €/Smc (gas), 5 tick equispaziati, gridlines tratteggiate
- **Asse X**: snap dates (sub-sampled a ~6 label per leggibilità mobile)
- **Legend** in alto-sx con 3 chip (PUN, Migliore fisso, Migliore variabile)
- **Caption**: paragrafo intro + ~4 bullet takeaway + 1 paragrafo `.pvf-chart-method` (metodologia)
- **Modello dati**:
  - Fisso line: serie reale storica da ARERA XML snap (forward-fill se snap mancante)
  - Variabile line: PUN/PSV mensile + spread offerta (spread costante = `F1` corrente; formula reale di fatturazione)

## H2 rule (cross-skill, non-negoziabile)

Tutti gli H2 — sia Skill A sia Skill B — devono essere **humanizzati, catchy, no spam**. Regola codificata in `wording_variants.json` (Skill A) e `wording_variants_tariff.json` (Skill B).

**Cosa evitare**:
- Pattern `X: Y` → AI-sounding. ❌ "Numeri verde: chi chiamare" → ✅ "Chi chiamare e per quale motivo"
- {BRAND} in ogni H2 → keyword stuffing, Google penalizza. Brand SOLO in H1 (segnale SEO pagina fornitore) + MAX 1-2 H2 dove serve naturalmente
- Superlativi promozionali ("Migliori", "Top", "Best") + brand in H1 → spam trigger. Preferire "Offerte {BRAND} di {MESE_ANNO}" senza "Migliori"
- Vague intensifier: "guida completa", "tutto sul", "scopri tutte le"
- Keyword stuffing: {AXIS} + {BRAND} ripetuti in 80% degli H2

**Esempi post 2026-05-12**:
- ❌ "Voltura, subentro e allaccio A2A luce" → ✅ "Quando ti serve la voltura, quando il subentro, quando l'allaccio"
- ❌ "Prezzo fisso o variabile: cosa scegliere" → ✅ "Bolletta che balla o bolletta prevedibile"
- ❌ "Contatti A2A: numeri verde dedicati" → ✅ "Chi chiamare e per quale motivo"
- ❌ "Migliori offerte luce A2A di maggio 2026" → ✅ "Offerte luce A2A di maggio 2026"

**Verifica**: `score_headings.py` (team-kit/page-checker) → `page_verdict GREEN`, `page_avg_ai < 20`, `page_avg_spam < 20`. Cross-page: zero `repeated_starter`.

## Output

```
{fornitore}/builds/{prezzo-fisso|prezzo-variabile}/
├── codice_intro.html   (WP field 1)
├── codice_testo.html   (WP field 2, con schema JSON-LD iniettato)
├── metadata.json       (h1/title/meta/stats/schema_pointer)
├── schema_full.json    (schema_inject output)
└── preview.html        (visual check locale)
```

## Cosa NON fa

- **Niente scraping live** (PUN dataset statico, refresh trimestrale manuale)
- **Niente Wayback** per pre-2026 (scope storico = gennaio 2026 in avanti, dati ARERA reali in `work/seo/arera/`)
- **Niente axis luce/gas** (quelli restano in Skill A, invariati a parte H2 wording punchy)

## Stato pilot

- **A2A**: 4/4 axes READY 16/16 PASS (luce + gas via Skill A new wording; prezzo-fisso + prezzo-variabile via Skill B end-to-end). 2026-05-11.
- **Eni, Enel, Edison, Sorgenia**: TODO (Skill B + nuovo wording H2 si applicano identici, basta PIVA in master + seo_frame stub + schema option_A).
