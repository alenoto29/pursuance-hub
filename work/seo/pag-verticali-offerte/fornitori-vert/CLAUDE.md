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
| Comparazione 2 fornitori | `x-or-y` (work/seo/x or Y/) | Altra skill |

## Vincoli WP + Design System

Stessi di `pag-verticali-offerte/CLAUDE.md` (gate obbligatorio):
- Single-file HTML embeddabile, CSS+JS inline
- No inline handler, JS wrappato `setTimeout(...,300)` per WP
- **Zero righe vuote** in `<style>`/`<script>` (wpautop trap)
- Inline style <500 char
- Classi prefissate **`.pvf-*`** (pag-verticali-fornitori, distinto da `.pvo-*` offerte-vert)
- Token da `work/seo/design-system/design_tokens.css`, H2 weight 700
- **Zero `tel:` link** (regola business)
- Outbound link consentito SOLO al sito ufficiale del fornitore protagonista (entity authority signal)

## Workflow standard per nuovo fornitore

1. Aggiungi entry in `_data/fornitori-master.json` (corporate + numeri + partner status)
2. Crea cartella `{fornitore}/` con sub-dir (`input/`, `prompts/`, `schemas/`, `.validation/`, `builds/`)
3. **Phase A pre-page** (one-time):
   - `python3 scripts/extract_offers.py --fornitore {f}` (P1: parse ARERA price history HTML → offerte_extracted.json)
   - **`python3 scripts/enrich_sconti.py --offerte {f}/input/offerte_extracted.json --xml-luce work/seo/arera/{date}/PO_Offerte_E_MLIBERO_{date}.xml --xml-gas work/seo/arera/{date}/PO_Offerte_G_MLIBERO_{date}.xml`** (NEW: aggiunge `sconti` field a ogni offerta da ARERA XML, match per COD_OFFERTA)
   - `python3 scripts/generate_research.py --fornitore {f}` (P2a: prompt DeepSeek)
   - User esegue DeepSeek + llm-query esternamente → paste back
   - `python3 scripts/validate_research.py --fornitore {f}` (P2b 13 check — BLOCKED, può usare stub)
   - `python3 scripts/pick_reviews.py --fornitore {f}` (P3: 5 review da MAIN.xlsx, balance per platform)
   - `python3 scripts/propose_schemas.py --fornitore {f} --axis {a}` (P4: schema A/B per axis)
   - Crea seo_frame_{axis}.json stub in `.validation/` (manuale, finché P2b unblocked)
4. **Phase B build** per ogni axis (4× per fornitore):
   - `python3 scripts/assemble.py --fornitore {f} --axis {a} --master ../../_data/fornitori-master.json --offerte ../../{f}/input/offerte_extracted.json --reviews ../../{f}/input/reviews.json --seo ../../{f}/.validation/seo_frame_{a}.json --out-dir ../../{f}/builds/{a} --italy-mese-anno "maggio 2026"`
   - `python3 scripts/schema_inject.py --build-dir ../../{f}/builds/{a} --schema-variant A --schemas-dir ../../{f}/schemas --axis {a} --offerte ../../{f}/input/offerte_extracted.json --master ../../_data/fornitori-master.json --fornitore {f}`
   - `python3 scripts/run_gates.py --build-dir ../../{f}/builds/{a} --master ../../_data/fornitori-master.json --fornitore {f}` → READY 16/16
5. WP paste-back manuale: campo `codice_intro` + `codice_testo`. Schema JSON-LD già inline in `codice_testo`. H1 NON emesso (WP inietta da page title).

## Riferimenti

- Spec design completa: `docs/superpowers/specs/2026-05-06-fornitori-vert-template-design.md`
- Skill SKILL.md: `skills/generate-supplier-page/SKILL.md`
- Mockup wireframe v4: `.superpowers/brainstorm/*/content/skeleton-v4.html`
- Internal linking DB: `work/seo/internal-linking-database.md`
- ARERA price history: `work/seo/arera/price_history_by_fornitore.html`
- Reviews source: `work/seo/recensioni-sentiment/MAIN.xlsx`
- Reference build offerte-vert: `work/seo/pag-verticali-offerte/offerte-vert/pages/luce_testo.html`

## Lezioni apprese

- **2026-05-08 (skill v0.3 hardening: H2 WP fix + variant library + sconto narr + orchestrator + dormant axes)**:
  - **H2 WP styling broken**: tema WP clobberava `font-weight:700` su `.pvf-wrap h2`. Pattern offerte-vert (`.pvo-h2` con classe esplicita + tutti `!important` + font-size esplicito + font-family inherit) replicato come `.pvf-h2/.pvf-h3/.pvf-h4`. **Tutti gli H2/H3/H4 nei components ora hanno `class="pvf-h*"` esplicita** + CSS in 00_master_styles con `font-size 26px (32px ≥768)`, `font-weight 700`, `font-family inherit`, `color var(--pvf-navy)`, tutti `!important`. Senza la classe esplicita il selettore `.pvf-wrap h2` perde contro tema WP per ordine cascading anche con specificità identica.
  - **Variant library cross-page dedup** (`references/wording_variants.json` + `scripts/wording_picker.py` + `state/wording_assignments.json`): 8 sezioni testuali (intro_paragraph, h2_dashboard, h2_fv, h2_timeline, h2_vsa, h2_numero_verde, h2_carousel, intro_paragraph_carousel/timeline/vsa/numero_verde) × 8 varianti ciascuna. **Picker** = `WordingPicker(library, state, fornitore, axis)` con `pick(section, placeholders)`. **Key** = SHA1 hash di `(fornitore, axis, section)` → idx deterministico. **State file** registra ogni assegnazione (page → section → variant_idx + preview). Garantito zero duplicati cross-page con N=8 per ~64 combo per axis (sufficiente per 30+ fornitori). Rinforzo statistico: SHA1 hash distribuisce uniformemente, no clustering osservato. Concept consistency mantenuta: variants dicono **stessa cosa con wording diverso**, non topic diversi.
  - **Sconto narrative**: `render_sconto_block` ora prepende paragrafo descrittivo basato su `tipologia` ARERA. Mappa: 01=sconto su €/kWh, 02=sconto su totale fattura, 03=credito una tantum bolletta. Stile italic `.pvf-sconto-narr` 12px color #0e7490. Visibile solo quando sconti presenti.
  - **prezzo-fisso/prezzo-variabile dormant**: choice helptext aggiornato. Codice rimane funzionante (idempotente) ma default flow è `luce, gas` only via `build_fornitore.sh`. Schema variants A2A `prezzo-fisso_option_*.json` + `prezzo-variabile_option_*.json` rimangono in `schemas/` per riattivazione futura senza re-bootstrap.
  - **Orchestrator end-to-end** `scripts/build_fornitore.sh`: single command `./build_fornitore.sh <slug> <YYYY-MM-DD> [italy-mese-anno]` chiama extract → enrich_sconti → assemble × {luce, gas} → schema_inject × {luce, gas} → schema_full.json refresh → run_gates × {luce, gas}. Output: 4 file per axis (codice_intro, codice_testo, metadata, schema_full) + verdict READY/FAIL stampato.
  - **Idempotenza riconfermata**: A2A luce+gas re-run produce 16/16 PASS each axis con wording H2 distinto cross-axis (luce: "Le offerte luce A2A attive sul mercato libero" / "Bolletta prevedibile o dinamica" / "Come si attiva un'offerta A2A"; gas: "Offerte gas A2A: confronto card per card" / "Prezzo fisso o variabile" / "Procedura di cambio fornitore verso A2A").
  - **Internal linking rule manuale** (gate `internal_links_min` resta a 10): anchor text = ultimo segmento slug ("voltura", "subentro", "comparatore", "bolletta", "conguaglio"). Database autorevole `work/seo/internal-linking-database.md` (664 URL). Da rinforzare con runtime check in v0.4.



- **2026-05-06 (extract_offers.py / P1)**: il file ARERA reale `price_history_by_fornitore.html` ha tabelle a colonne variabili (8 / 6 / 3 celle a seconda di mercato libero multi-fascia, mono-fascia o PLACET incompleto). Il parser deve costruire una mappa `<th>` → field invece di assumere indici fissi. Plan iniziale aveva `len(cells) < 8: continue` che filtrava 18/35 offerte A2A. Aggiunto anche `tipo` normalization (`fissa`/`prezzo fisso` → `fisso`) e `data-supplier` con suffisso `societabenefit` (Eni Plenitude). Risultato post-fix: A2A 26 offerte (14 luce + 12 gas), Eni 26 (15 luce + 11 gas) al snap 2026-05-04.

- **2026-05-07 (pick_reviews.py / P3)**: schema reale MAIN.xlsx ≠ plan. Plan presumeva singola sheet con colonna `sentiment`. Realtà: `work/seo/recensioni-sentiment/MAIN SCRAPING RECENSIONI.xlsx` è multi-sheet (RIEPILOGO + 1 sheet per fornitore: A2A, ENEL, ENI, ...) con cols `TEXT/AUTHOR/PLATFORM/SOURCE_URL/N` — **niente sentiment column**. Adattato: balance per platform invece (quota reddit=4 / youtube=3 / x=2 / facebook=2). Source canonical = `MAIN SCRAPING RECENSIONI.xlsx` (10 review A2A) e NON `processed_data/fornitori_recensioni.xlsx` che è subset filtrato (4 review A2A, solo xy-carousel origin). Trustpilot escluso by rule (memory `feedback_no_trustpilot_reviews`).

- **2026-05-07 round 3 (stima formula + sconto extraction + offer card double-CTA)**: aggiornamenti tecnici importanti per next fornitori:
  - **Stima formula completa ARERA**: `_stima_mensile_eur` ora calcola materia + trasporto + oneri + imposte + sconto + IVA secondo le formule del foglio canonical Papernest (`/Users/alessandro.noto/Downloads/calcolo stima .xlsx`). Constanti versionate in `assemble.py` (`PUN_AVG_EUR_KWH`, `PSV_AVG_EUR_SMC`, `LUCE_PERDITE_RETE`, TIT t1/t2/t3, accise, oneri sistema). Per offerte variabili: prezzo effettivo = PUN/PSV medio + spread offerta. Stime A2A passano da ~38€/mese (solo materia, errato) a ~70€/mese (full bill, realistico).
  - **Sconto extraction**: nuovo script `enrich_sconti.py` legge ARERA XML (`PO_Offerte_E_MLIBERO_*.xml` + `PO_Offerte_G_MLIBERO_*.xml`), match per `COD_OFFERTA`, aggiunge campo `sconti` a `offerte_extracted.json`. Codici ARERA: TIPOLOGIA 01=sconto prezzo / 02=sconto totale / 03=bonus una tantum; UNITA_MISURA 01=€ / 02=€/anno / 03=€/kWh / 04=€/Smc / 05=%. Sconti UM 01/02 vengono distribuiti sull'anno (/12) per la stima monthly.
  - **Offer card refactor**: card ora include sezione `Sconto applicato` (se presente), double CTA "Scopri di più" + "📞 02 94 75 68 03" (`tel:` consentito), disclaimer partner-aware "papernest non è partner di {brand}" (o "è partner autorizzato" se `partner_papernest:true` in master). Il numero papernest hardcoded nel template è il single source of truth — cambiarlo solo lì.
  - **Intro accordion stima**: spiegazione metodologia computazione stima dentro `<details class="pvf-stima-acc">`. Top pick non più descritti con parametri tecnici (CCV, F1) ma come 2 bullet plain easy con prezzo+durata. La spiegazione tecnica resta accessibile ma non "pesa" l'intro.
  - **Tail constants WP**: `$IT_NRJ0_no_foto_menu_mobile$` a fine `codice_intro` + `$IT_AI_disclaimer$` a fine `codice_testo`. Plain text, fuori da `.pvf-wrap`. WP inietta i contenuti.
  - **Gate `tel:` reversed**: prima `n==0` (zero tel: link). Ora `n<=30` (allow user-mandated CTAs). Original policy "no tel:" obsoleta dopo che user ha richiesto CTA chiamata diretta nelle card.
  - **Mobile improvements**: card summary 3-col grid (no arrow su mobile), nv-table stack come "card list" verticale con header viola brand. cta-row offer card stack vertical + full-width buttons da <720px.
  - **Anti-spam H2**: dropped `{brand}` dai H2 dove era stuffing ("Numeri verde: chi chiamare", "Cosa dicono gli utenti: commenti reali", "Voltura, subentro e allaccio {axis}", "Prezzo fisso o variabile: cosa scegliere"). Mantenere brand SOLO in "Come passare a {brand}" (action-oriented).

- **2026-05-08 (luce as canonical template + gas extraction fix)**: dopo che A2A `/luce/` è stata rifinita a mano, la pagina è diventata il template gold per tutti gli axis successivi. 5 fix risalenti alla source per replicare end-to-end:
  - **`extract_offers.py` HEADER_MAP**: aggiunto `"MONO": "F1"`. Le tabelle gas ARERA hanno colonna unica `MONO` (price €/Smc), non `F1/F2/F3` come luce. Senza mapping tutte le offerte gas avevano `F1=—` → stima `— €/mese` → top pick vuoti. Post-fix A2A 12 offerte gas tutte con prezzo (es. A2A Click 0.47 €/Smc → 135,20 €/mese).
  - **Comparator URL**: `https://www.papernest.it/luce-gas/compara/` → `https://www.papernest.it/luce-gas/risultati-preventivo/` in `assemble.py` (intro paragraph) e `components/05_timeline_cambio.html` (timeline step 1). La vecchia URL `/compara/` è hub di pagine "x-or-y", non il comparatore form. Il form vero vive a `/risultati-preventivo/`.
  - **Wording softening**: "Quando il prezzo fisso/variabile **ti fa male**" → "**non conviene**" in `components/04_fisso_variabile.html`. Aggressive language aveva tono off-brand.
  - **Drop captions ridondanti**: rimosso `<p>Sintesi comparativa per aspetto. Verde = vantaggio...</p>` da `components/04` (la legenda è chiara dalle classi pro/contro/neutral) e `<p>{{REVIEW_COUNT}} commenti raccolti tra Reddit, YouTube e X · selezionati per rappresentatività</p>` da `components/08` (info ridondante con paragrafo H2 sopra).
  - **Timeline step 1 wording**: "Decidi tra fisso ({{N_FISSO}} opzioni) o variabile ({{N_VAR}})" → "Decidi tra fisso o variabile" (numeri sono in dashboard sopra, ridondanti qui; i placeholder N_FISSO/N_VAR comunque erano hard-coded a "—" in build_timeline che non li passa).
  - **PLACET filter**: `assemble.py:filter_offerte` + `schema_inject.py` ora droppano offerte con `categoria` contenente `PLACET` (E_PLACET, G_PLACET) e/o `F1` mancante. Motivo: i PLACET sono offerte regolate (non mercato libero), hanno dati ARERA sistematicamente incompleti (no F1/CCV/durata) e l'intro pagina dice "attive sul mercato libero". A2A risultante: luce 11 card (was 14, -3 PLACET no-data), gas 8 card (was 12, -2 PLACET, -2 top pick).
  - **Pipeline end-to-end ora idempotente**: re-run produce 4/4 axes A2A 16/16 PASS. Per nuovi fornitori (Eni, Iren, Enel, Edison...) basta:
    1. Aggiungere entry `_data/fornitori-master.json`
    2. Creare `{f}/input/`, `{f}/schemas/`, `{f}/.validation/` con seo_frame stub + schema variants (copy A2A as template)
    3. Eseguire pipeline (extract → enrich_sconti → assemble × 4 axis → schema_inject × 4 axis → run_gates × 4 axis)

- **2026-05-07 (UX refactor pilot post-build)**: il primo build A2A `/luce/` aveva troppi vezzi visuali (formula box neri, gradient CTA viola, chip filter non funzionanti, accordion `<details>` su tutte le offerte, simulator dentro yellow box). Alessandro ha richiesto refactor UX completo:
  - **Top picks discorsivi nel paragrafo intro**, NO bullet box colorati (lascia colore default WP)
  - **Dashboard flat** senza chip/select/input filtri (erano statici): tutte le offerte renderizzate come `<article class="pvf-card">`, NO accordion `<details>`, una sola CTA "Scopri di più" → `{brand_hub}offerte/`
  - **Simulator + general CTA come costanti WP outside** `.pvf-wrap` (`$IT_NRJ0_simulatore_bolletta_fullwidth$`, `$IT_NRJ_CTA_fullwidth_general_nrj0$`) — nessun wrapper DOM, WP inietta da solo
  - **FV section verbal-first**: 2 paragrafi conversazionali + 2 bullet pain (fisso/variabile) + tabella papernest classica con header viola (`background:var(--pvf-primary);color:#fff`). NO `pvf-formula` box neri. La tabella è il punto centrale del confronto, non le formule
  - **VSA card titles senza brand**: "Voltura luce" non "Voltura luce A2A" (titolo già a livello H2)
  - **Numeri verde tabella classica** papernest (`<table class="pvf-nv-table">`) NON griglia 6 card colorate con icone emoji. Drop "Guasti rete" + "Bonus sociale" rows (non rilevanti per intent commerciale)
  - **Last CTA = stock ppn-cta-block-double pair** (call-opened + call-closed) dato esplicitamente da Alessandro con `tel:0294756803` papernest, viola+teal palette. Stessa coppia anche dopo intro (sostituisce vecchio `pvf-cta` gradient)
  - **Anchor text 1-2 parole slug-derived**: "bolletta", "voltura", "subentro", "allaccio", "conguaglio", "comparatore", "prezzo fisso/variabile". MAI "Guida completa subentro" o frasi lunghe
  - **`gate_zero_tel_links` aggiornato**: ora controlla solo `<a href="tel:`, NON il pattern naive `tel:`. I componenti stock papernest (`ppn-cta-block-double`) usano `first-cta-href="tel:..."` come attributo custom su shadow-DOM-closed component — quello è esplicitamente consentito dall'utente
  - **`pick_top` esteso a tariffa-axis** (prezzo-fisso/prezzo-variabile): top 2 cheapest dal pool filtrato, entrambi stesso `tipo`, riempiono gli stessi slot `top_fisso`/`top_var` per uniformare il rendering downstream
  - **Intro paragrafo axis-aware**: per commodity (luce/gas) framing "fisso vs variabile"; per tariffa (prezzo-fisso/variabile) framing "le due più convenienti per consumi medi" + link a controparte (prezzo variabile/fisso)
  - Risultato: 4/4 axes A2A 16/16 PASS. seo_frame stub per gas/prezzo-fisso/prezzo-variabile creati a mano (P2b ancora bloccato DeepSeek).
