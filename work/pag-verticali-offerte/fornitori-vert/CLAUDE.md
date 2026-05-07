# CLAUDE.md — fornitori-vert

Pagine verticali fornitore-centric Papernest. 4 sibling URL per fornitore: `/luce/`, `/gas/`, `/prezzo-fisso/`, `/prezzo-variabile/`.

## Filosofia

Hub branded fornitore puro. User cerca "{fornitore} offerte luce" → vede pagina centrata sul fornitore. Skeleton custom (NON è offerte-vert generic):

- Intro **leggera** plain HTML semantico per Google + top pick (best fisso + best variabile)
- H2 #1 **Dashboard accordion** `<details>/<summary>` con specs vita morte miracoli per ogni offerta + link sito ufficiale fornitore
- H2 #2 **Fisso vs variabile** con formule bolletta + tabella pro/contro unificata
- H2 #3 Timeline **cambio fornitore** (6 step, documenti, costi, casi speciali)
- H2 #4 **Voltura/Subentro/Allaccio** (3 card educational)
- H2 #5 **Numeri verde** papernest clean style (no tabella scura, niente `tel:` link)
- H2 #6 **Carousel commenti** Reddit/YouTube/X (pattern offerte-vert luce_testo.html)
- FAQ → solo `metadata.json` (no DOM)

## Struttura

```
fornitori-vert/
├── CLAUDE.md                    ← questo file
├── SPEC.md                      ← contratto componenti
├── _data/
│   ├── fornitori-master.json    ← AUTOREVOLE cross-fornitore
│   └── partner-list.json        ← flag partner Papernest
├── components/                   ← 9 file HTML (1 per blocco)
├── {fornitore}/                  ← 1 cartella per fornitore
│   ├── input/                   ← keywords, SERP audit, llm-citations, reviews
│   ├── prompts/                 ← DeepSeek + llm-query templates
│   ├── schemas/                 ← 8 schema variants (4 axis × A/B)
│   ├── .validation/             ← P2b output (check + entities + AEO gaps)
│   └── builds/{axis}/           ← output finale skill (4 file)
└── skills/generate-supplier-page/
```

## Routing

| Task | Skill | Note |
|---|---|---|
| Pagina fornitore (A2A, Eni, Iren, ecc.) | `generate-supplier-page` | Questa skill |
| Pagina commodity generica (luce/gas mercato libero) | `generate-vertical-page` (offerte-vert) | NON questa skill |
| Comparazione 2 fornitori | `x-or-y` (work/x or Y/) | Altra skill |

## Vincoli WP + Design System

Stessi di `pag-verticali-offerte/CLAUDE.md` (gate obbligatorio):
- Single-file HTML embeddabile, CSS+JS inline
- No inline handler, JS wrappato `setTimeout(...,300)` per WP
- **Zero righe vuote** in `<style>`/`<script>` (wpautop trap)
- Inline style <500 char
- Classi prefissate **`.pvf-*`** (pag-verticali-fornitori, distinto da `.pvo-*` offerte-vert)
- Token da `work/design-system/design_tokens.css`, H2 weight 700
- **Zero `tel:` link** (regola business)
- Outbound link consentito SOLO al sito ufficiale del fornitore protagonista (entity authority signal)

## Workflow standard per nuovo fornitore

1. Aggiungi entry in `_data/fornitori-master.json` (corporate + numeri + partner status)
2. Crea cartella `{fornitore}/` con sub-dir
3. Esegui Phase A pre-page:
   - `python3 scripts/extract_offers.py --fornitore {f}` (P1)
   - `python3 scripts/generate_research.py --fornitore {f}` (P2a)
   - User esegue DeepSeek + llm-query → paste back report
   - `python3 scripts/validate_research.py --fornitore {f}` (P2b 13 check, gate manuale)
   - `python3 scripts/pick_reviews.py --fornitore {f}` (P3)
   - `python3 scripts/propose_schemas.py --fornitore {f} --axis {a}` (P4)
   - User pick variant A/B per ogni axis
4. Esegui Phase B build per ogni axis:
   - `python3 generate-supplier-page --fornitore {f} --axis {a} --schema-variant {v}`
   - Gate umano dopo wording_guard
   - Audit gate finale → READY o NEEDS_FIX
5. WP paste-back manuale: `codice_intro` + `codice_testo` + schema in Yoast/RankMath

## Riferimenti

- Spec design completa: `docs/superpowers/specs/2026-05-06-fornitori-vert-template-design.md`
- Skill SKILL.md: `skills/generate-supplier-page/SKILL.md`
- Mockup wireframe v4: `.superpowers/brainstorm/*/content/skeleton-v4.html`
- Internal linking DB: `work/internal-linking-database.md`
- ARERA price history: `work/arera/price_history_by_fornitore.html`
- Reviews source: `work/recensioni-sentiment/MAIN.xlsx`
- Reference build offerte-vert: `work/pag-verticali-offerte/offerte-vert/pages/luce_testo.html`

## Lezioni apprese

- **2026-05-06 (extract_offers.py / P1)**: il file ARERA reale `price_history_by_fornitore.html` ha tabelle a colonne variabili (8 / 6 / 3 celle a seconda di mercato libero multi-fascia, mono-fascia o PLACET incompleto). Il parser deve costruire una mappa `<th>` → field invece di assumere indici fissi. Plan iniziale aveva `len(cells) < 8: continue` che filtrava 18/35 offerte A2A. Aggiunto anche `tipo` normalization (`fissa`/`prezzo fisso` → `fisso`) e `data-supplier` con suffisso `societabenefit` (Eni Plenitude). Risultato post-fix: A2A 26 offerte (14 luce + 12 gas), Eni 26 (15 luce + 11 gas) al snap 2026-05-04.

- **2026-05-07 (pick_reviews.py / P3)**: schema reale MAIN.xlsx ≠ plan. Plan presumeva singola sheet con colonna `sentiment`. Realtà: `work/recensioni-sentiment/MAIN SCRAPING RECENSIONI.xlsx` è multi-sheet (RIEPILOGO + 1 sheet per fornitore: A2A, ENEL, ENI, ...) con cols `TEXT/AUTHOR/PLATFORM/SOURCE_URL/N` — **niente sentiment column**. Adattato: balance per platform invece (quota reddit=4 / youtube=3 / x=2 / facebook=2). Source canonical = `MAIN SCRAPING RECENSIONI.xlsx` (10 review A2A) e NON `processed_data/fornitori_recensioni.xlsx` che è subset filtrato (4 review A2A, solo xy-carousel origin). Trustpilot escluso by rule (memory `feedback_no_trustpilot_reviews`).
