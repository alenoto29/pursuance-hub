# CLAUDE.md — offerte-vert

Template e pipeline per le **pagine verticali offerte** Papernest (es. "migliori offerte luce a prezzo fisso", "migliori offerte gas a prezzo fisso", ecc.). Da questo template nasceranno **5 pagine**.

## Status deploy (2026-04-15)

**Prima commodity in deploy**: luce → URL `/luce-gas/compara/offerte-luce-prezzo-fisso/` (**URL nuovo**, non in-place, non sostituisce la vecchia `/offerte-luce/`).

**Target keyword primaria**: `offerte luce prezzo fisso` (2.300 vol IT, KD 11).

**Audit SEO completo disponibile**: leggere PRIMA di lavorare sulla pagina luce.
- `work/seo/skills/seo-audit/output/audit_20260415_offerte-luce-prezzo-fisso.md` — audit principale (gap matrix, piano P0/P1/P2, H1/title/meta, heading tree con keyword mapping per blocco)
- `work/seo/skills/seo-audit/output/audit_20260415_cannibalization_offerte-luce-existing.md` — mini-audit cannibalizzazione pagina vecchia `/offerte-luce/` (**non toccare** prima del monitor 4-6 settimane post go-live nuova)
- `SCHEMA_MARKUP.md` (in questa cartella) — JSON-LD `@graph` canonico (Organization + ItemList + Offer + FAQPage), da iniettare solo post go-live

**Pattern replicabile**: la pagina luce è il primo deploy → validata → clone 1:1 su `/offerte-luce-gas-prezzo-fisso/` (cluster head term 4.800 vol), poi gas/fibra/mobile/acqua. Il template offerte-vert è lo stesso per tutte — cambiano solo i JSON dati. **Ogni commodity richiede re-audit SEO specifico** prima del deploy (il SERP cambia).

## Filosofia

Architettura **spec-driven + build assemblato**: la pagina finale non è un singolo HTML scritto a mano, ma il risultato dell'assemblaggio di **blocchi indipendenti** (componenti) con dati separati (JSON). Alessandro cambia un file → la skill di build riassembla → l'output finale aggiorna solo quel blocco. Separazione netta tra **struttura** (components), **contenuto** (data), **output** (pages).

Obiettivo: modificare singoli componenti senza toccare gli altri, cambiare dati senza toccare l'HTML, riutilizzare lo stesso template su 5 commodity diverse (luce, gas, fibra, mobile, acqua) solo cambiando il JSON.

## Struttura cartella

```
offerte-vert/
├── CLAUDE.md                  ← questo file (entry point)
├── SPEC.md                    ← contratto dettagliato dei blocchi
├── SCHEMA_MARKUP.md           ← JSON-LD @graph canonico (Organization + ItemList + FAQPage) — non iniettato nei components, da WP post go-live
├── components/                ← blocchi HTML, 1 file per blocco
│   ├── 01_intro.html                  ← MERGED: intro + ARERA + podium + accordion + CTA (tutto il codice_intro WP)
│   ├── 03_tabella-offerte.html        ← già presente (ex tabella-offerte-luce.html)
│   ├── 04_card-cluster.html
│   ├── 05_h2-fisso-variabile.html
│   ├── 06_sentiment.html
│   ├── 07_commenti-social.html
│   ├── 08_h2-orari.html
│   ├── 09_card-fornitori.html         ← userà ../../generali/provider-carousel/
│   └── 10_faq.html
├── data/                      ← JSON per pagina (1 file per commodity)
│   ├── luce.json
│   ├── gas.json
│   ├── fibra.json
│   ├── mobile.json
│   └── acqua.json
├── pages/                     ← output finale assemblato (non editare a mano)
│   ├── luce.html
│   ├── gas.html
│   └── ...
└── skills/
    ├── assemble-page/         ← skill che prende components + data → produce pages/
    │   └── SKILL.md
    └── generate-vertical-page/ ← **pipeline end-to-end** (v0.1 2026-04-21) per le 4 pagine nuove (luce-var, gas-fisso, gas-var, dual-fisso)
        ├── SKILL.md           ← contratto: Input JSON → codice_intro + codice_testo + metadata + audit
        ├── references/        ← anti-AI banlist, copy-library varianti, sentiment mapping
        ├── schemas/input.json ← JSON Schema Draft-07 validation
        ├── scripts/           ← validate_input, pick_internal_links, check_banlist, run_gates
        └── examples/          ← luce_variabile_input.json reference
```

> **Gap al 02**: il blocco 02 (accordion standalone) è stato assorbito dentro `01_intro.html`. La numerazione 03-10 è conservata per minimizzare il refactor dei file esistenti; la gap è intenzionale.

## Template — i blocchi (ordine fisso)

| # | Blocco | File component | Sezione WP | Fonte dati |
|---|---|---|---|---|
| 01 | **Intro** (ppn-intro + ARERA badge + podium + accordion + CTA block x2) | `01_intro.html` | `codice_intro` | `data/{commodity}.json § podio` + `§ accordion` |
| 03 | Tabella altre offerte | `03_tabella-offerte.html` | `codice_testo` | `data/{commodity}.json § tabella` |
| 04 | 6 card cluster (3×2, 3 offerte/card) | `04_card-cluster.html` | `codice_testo` | `data/{commodity}.json § cluster` |
| 05 | H2 "Fisso vs variabile" + descrizione | `05_h2-fisso-variabile.html` | `codice_testo` | `data/{commodity}.json § fisso_variabile` |
| 06 | Sentiment: donut 150+ commenti fisso + accordion 4 temi + callout metodologia | `06_sentiment.html` | `codice_testo` | `work/seo/sentiment-energia/insights/` |
| 07 | Commenti YT/Reddit scrolling | `07_commenti-social.html` | `codice_testo` | `work/seo/sentiment-energia/insights/` |
| 08 | H2 "Monorarie / biorarie / multiorarie" | `08_h2-orari.html` | `codice_testo` | `data/{commodity}.json § orari` |
| 09 | Card fornitori scrolling | `09_card-fornitori.html` | `codice_testo` | `../../generali/provider-carousel/` + `data/{commodity}.json § fornitori` |
| 10 | FAQ | `10_faq.html` | `codice_testo` | `data/{commodity}.json § faq` |

**Split WordPress**: **solo il blocco 01 va in `codice_intro`**, blocchi 03-10 in `codice_testo`. Lo assemble-page produce **2 output HTML separati per pagina** (`pages/{commodity}_intro.html` = blocco 01, `pages/{commodity}_testo.html` = blocchi 03-10) oltre al full preview.

### Blocco 01 — dettaglio struttura interna

Il blocco 01 è l'unico blocco "macro" che contiene più sotto-elementi (non è un singolo widget). L'ordine interno è:

1. `<ppn-intro>` — testo introduttivo con `$italy_mese_anno$`
2. **Badge ARERA** — pill "Aggiornato con dati GME e ARERA a: `$IT_today_date$`" (bg `#f0f3ff`, testo viola `#5a52ff`)
3. `<ppn-podium>` — 3 offerte top, con:
   - Phone CTA nella card `highlighted: true` (pos 1)
   - Badge iniettati via JS:
     - **Partner di Papernest** (viola solido `#5a52ff`, top-right) per offerte partner
     - **Fornitore non partner di Papernest** (viola outline `#f6f5ff`/`#5a52ff`, bottom center) per non partner
   - NO star rating (omesso dal JSON + CSS/JS fallback)
4. `<ppn-accordion>` "Come scegliamo le offerte migliori" — **posizionato DOPO il podium** (cambio rispetto al template WP originale papernest dove era prima)
5. `<ppn-cta-block-double class="show-call-opened">` — mode `call` (phone + ricontatto)
6. `<ppn-cta-block-double class="show-call-closed">` — mode `app` (wcb + ricontatto)

La logica partner/non-partner + CTA è specificata in `SPEC.md § Blocco 01`. Il match badge → card usa **contenuto titolo**, non index, perché `<ppn-podium>` riordina l'item `highlighted` al centro.

## Dipendenze esterne

- **Sentiment (blocchi 6-7)** ← `work/seo/sentiment-energia/insights/` (scraping Reddit/YouTube già attivo)
- **Provider carousel (blocco 9)** ← `../generali/provider-carousel/` (componente shared, usato anche da `fornitori-vert/`)
- **Design system** ← `work/seo/design-system/` (gate obbligatorio per HTML/CSS — leggere `work/seo/design-system/CLAUDE.md` prima di scrivere qualsiasi componente)
- **Tabella esistente** ← `components/03_tabella-offerte.html` (ex `tabella-offerte-luce.html`, base già scritta da rifinire)

## Vincoli WordPress + Design System

Tutti i componenti devono essere embeddabili nei campi `codice_intro` / `codice_testo` WP Flavor **e** rispettare il design system papernest. Leggere `work/seo/design-system/CLAUDE.md` **prima** di scrivere qualsiasi HTML/CSS.

### WordPress
- **Single-file HTML per componente**: CSS + JS inline nello stesso file, no dipendenze esterne
- **No inline handlers** (`onclick`, `onchange`) — solo `addEventListener`
- **JS è permesso** — serve per accordion, slider, filtri, scroll carousel. Va wrappato in `setTimeout(function(){try{...}catch(e){}}, 300)` per compat WP. Preferire CSS-only quando fa lo stesso lavoro, ma non forzare (un accordion con JS è più pulito di hack CSS con checkbox nascoste).
- **Classi CSS prefissate** per evitare collisioni (`.pvo-podio-*`, `.pvo-tabella-*`, ecc. — `pvo` = pag-verticali-offerte)
- **No plugin, no fetch cross-origin**

### Design System — token obbligatori

Usare le custom properties da `work/seo/design-system/design_tokens.css`. Valori rapidi:

| Categoria | Token | Uso |
|---|---|---|
| **Primary** | `#5a52ff` (500), `#3e38b2` (700 hover) | CTA, link, badge primari, podio 1° posto |
| **Navy** | `#212430` | Testo principale, header tabella |
| **Text secondary** | `#383c4c`, `#63697f` (muted), `#81859a` (subtle) | Descrizioni, label, caption |
| **Stone** | `#e7e5e4` (200 border), `#f5f5f4` (100 bg input), `#fafaf9` (50 bg card) | Border, background neutri |
| **Success** | `#00bc7d` | Badge "green", conferme, checkmark |
| **Destructive** | `#ff2056` | Warning prezzi alti, badge negativi |
| **Warning** | `#fd9a00` | Attenzione, orari di punta |
| **Teal** | `#02c5ae` | Accenti secondari, badge info |
| **Primary bg** | `#f6f5ff` (50), `#f1f0ff` (100) | Background sezione, righe tabella alternate |

**Typography**: Avenir. Scala heading `xl 20 / lg 18 / base 16 / sm 14`. Body `lg 16 / base 14 / sm 12`. Weight: `800` titoli, `500` label, `400` body, `350` body leggero. **H2 sempre weight 700** (eccezione documentata — mai 800 — vedi memory `feedback_h2_font_weight`).

**Spacing**: grid 8px. Scala `4 · 8 · 12 · 16 · 20 · 24 · 32 · 40 · 48 · 64 · 80 · 96 · 128`. Non modificare padding/gap dei componenti (regola design team, Gestalt).

**Radius**: `8px` card/container, `6px` input/tag, `9999` pill/button. Modifiche solo in intervalli di 5px. ppn-shape `18px` top-left + bottom-right (accenti brand).

**Shadow card (offerte/deal)**: `0 2px 12px 1px rgba(127,131,152,0.20)`.

**Icone**: Lucide (outline only). Sizes 16/24/32.

**Gradienti**: CTA Lugia/Kamino `radial(#8a85ff → #5a52ff → #3e38b2)`, CTA Teal `radial(#4dd5c5 → #02c5ae → #018979)`.

**Regola**: nessun colore custom, nessun font diverso da Avenir/Inter, nessun padding/gap modificato senza approvazione. Tutto da palette e scala.

## Workflow "cambio file → controllo output"

Loop di sviluppo per ogni componente:

1. **Design ref**: leggere `work/seo/design-system/CLAUDE.md` + eventualmente il PNG del componente in `work/seo/design-system/FIGMA/` (es. accordion = [10], table = [23], provider card = [07], partner offer card = [22])
2. **UX guidance (opzionale ma consigliato)**: invocare skill **`ui-ux-pro-max`** (`personal/skills/ui-ux-pro-max/`) con domain `ux` per layout/hierarchy, `color` per combinazioni palette, `landing` per pattern conversione. È una reference BM25, non sostituisce il design system papernest — i token restano vincolanti.
3. **Edit** del componente in `components/NN_nome.html` (o del JSON in `data/{commodity}.json`) usando i token del design system
4. **Rebuild**: invocare la skill `assemble-page` con la commodity target (es. `luce`)
5. **Output**: la skill scrive `pages/luce.html` (preview full) + `pages/luce_intro.html` + `pages/luce_testo.html`
6. **Preview**: aprire `pages/luce.html` nel browser per smoke test (desktop + mobile <768px)
7. **Audit**: invocare `ppn-ux-reviewer` sul preview full per validare design system compliance

Ogni step del loop è **idempotente**: rilanciare la skill con gli stessi input produce lo stesso output.

## JS — policy

JS è **permesso e spesso necessario**, non un ultima spiaggia:
- Accordion (blocchi 02, 10): JS per toggle open/close + animazione height
- Carousel/slider (blocchi 07, 09): JS per scroll orizzontale, autoplay, pause on hover
- Tabella (blocco 03): JS opzionale per sort per prezzo
- Card cluster (blocco 04): JS opzionale per hover state complessi

**Regole**:
- Sempre wrappato in `setTimeout(function(){try{...}catch(e){}}, 300)`
- Solo `addEventListener`, mai inline `onclick`
- Nessuna lib esterna (no jQuery, no React, no bundler) — vanilla JS puro
- Preferire CSS-only quando il risultato è equivalente (es. checkbox hack per toggle), ma non forzare — se JS è più leggibile, usare JS

## Spec-driven — dove sta cosa

- **Contratto** (input/output/dati attesi per ogni blocco) → `SPEC.md`
- **Gotchas** (fallimenti noti, vincoli WP, trappole CSS) → `SPEC.md § Gotchas`
- **Build** (come i 10 blocchi diventano 1 pagina) → `skills/assemble-page/SKILL.md`
- **Routing** (quando invocare questa skill) → registrare in `personal/skills/ROUTING.md` una volta stabilizzata

## Stato attuale

In sviluppo. Presenti:
- `components/01_intro.html` — **v4 validata in WP** (2026-04-14). Merged intro + ARERA + podium + accordion + CTA.
  - **Badge overlay 100% inline styles** sul markup HTML (no dipendenza da `<style>` block): `.pvo-badge-row` absolute `top:75px` sopra `.pvo-podio-outer`, flex row di 3 cell `flex:1`, ogni badge in `justify-content:flex-end` → top-right di ogni card. `z-index: 9999`.
  - Partner (Magis + Engie) → pill viola pieno `#5a52ff`, uppercase. Non partner (CVA highlighted) → pill viola outline `#f6f5ff`/`#5a52ff`.
  - **Engie logo**: risolto cambiando URL nel `podium-items` JSON → `.../2022/01/engie-logo.png` (asset più grande/pieno). Nessun CSS transform usato.
  - Padding card compresso + rating hide tramite `<style>` block (funziona perché il CSS agisce sul tag `ppn-podium` host o classi light DOM, non sul contenuto shadow).
- `components/03_tabella-offerte.html` (ex `tabella-offerte-luce.html`, base da rifinire)
- Blocchi **03, 05, 06, 07, 09** implementati in `pages/luce_testo.html` (non ancora estratti in `components/` singoli)
  - **Blocco 06** (2026-04-16): donut SVG 150+ commenti fisso (left) + accordion 4 temi con deep-dive + verbatim (right) + callout metodologia sotto. Layout mobile: donut 150px + legend affiancati in riga, accordion sotto.
- Blocchi **04, 08, 10** ancora `TO PASTE` placeholder
- Questo CLAUDE.md + `SPEC.md` (scaffolding)
- `skills/assemble-page/SKILL.md` — scheletro (non implementato)

Prossimo step: blocchi 04/08. Blocco 10 rimosso dal codice_testo (decisione 2026-04-21) — FAQ vivono solo nel `metadata.json` prodotto da `generate-vertical-page`.

## generate-vertical-page (v0.3 2026-04-21)

Pipeline per **fotocopia fedele** della pagina live luce-fisso adattata alle 4 combo residue (luce-variabile, gas-fisso, gas-variabile, luce-gas-fisso). Template gold standard = `pages/luce_testo.html`.

5 step bloccanti con gate umano dopo wording:

1. `validate_input.py` → schema JSON + conteggi esatti (3 podio, 12 tabella, 6×3 cluster, ≥8 fornitori). Per tariffa=variabile: valida `pun_kwh`/`psv_smc` + `f1`+`ccv` per ogni offerta.
2. `seo-audit` skill chiamata in pipeline → H1/title/meta/heading tree + 7 FAQ candidates.
3. `assemble.py` → swap dati (tabella/cluster/fornitori/podio), cluster accordion-per-card, accordion fornitori tra Block 04 e 05, tabella comparativa fisso/var dentro Block 05 semplificato, simulatore shortcode dopo Block 08, carousel marquee Block 09 con placeholder testuali, FAQ H2+H3+P.
4. `wording_guard`: banlist AI + italian-proofreader + umanizzazione — **🛑 gate umano**
5. `run_gates.py`: page-checker 5 pilastri + WP hygiene (no blank lines in `<style>`/`<script>`) + palette whitelist + cluster/orari/accordion/FAQ presence check

### Variable pricing formula

`stima_mensile = ((F1 + PUN/PSV) × consumo_annuo + CCV) / 12`

Applicata a podio+tabella+cluster quando `tariffa=variabile`. F1=0 ammesso. Consumo default 2700 kWh/anno luce, 1400 Smc/anno gas.

### Breakdown strutturale (ordine finale pagina 2026-04-21 v0.3)

1. **Block 03 tabella** — H2 "Tutte le offerte {commodity} a prezzo {tariffa} di {mese} {anno}"
2. **Block 04 cluster (accordion-per-card)** — H2 "Offerte {commodity} a prezzo {tariffa}: stabilità e risparmio...". 6 card in grid (3/2/1 col), ogni card collapsable: head clickable (icon+H3+arrow) + body hidden (desc + 3 offerte). Default chiuso. Classi `.pvo-cluster-card[data-open]`, `.pvo-cluster-head`, `.pvo-cluster-body[hidden]`.
3. **Fornitori accordion** — H2 "Le principali offerte dei fornitori a prezzo {tariffa}". 1 item per fornitore (head + body toggle) con offerte del JSON raggruppate per fornitore.
4. **Block 05 fisso vs variabile (SEMPLIFICATO)** — H2 "Prezzo fisso o variabile: quale conviene oggi per la {commodity}?" + intro breve (1 paragrafo) + 2 tabelle compare (`.pvo-compare-wrap` fisso/var, 6 righe ciascuna). **NO chart SVG scenari**, **NO 5 H3 sotto-sezioni** (rimosse: Cos'è fisso, Cos'è variabile, Come si calcola fisso, Quando conviene fisso/variabile).
5. **NUOVA H2** "Come si calcola il prezzo {tariffa} in bolletta" + paragrafo spiegazione formula bolletta.
6. **Block 06 sentiment** — H2 "Cosa pensano davvero gli utenti del prezzo {tariffa}" + donut + accordion 4 temi.
7. **Block 07 carousel commenti** — H2 "Commenti reali da Reddit e YouTube".
8. **Block 08 orari** — H2 "Offerte {commodity} {tariffa}: monoraria, bioraria, multioraria" + 3 card. Skip per gas.
9. **Simulatore shortcode** — `$IT_NRJ0_simulatore_bolletta_fullwidth$` in riga propria **dentro `.pvo-testo`** dopo chiusura `.pvo-orari-grid`, prima di Block 09. Nessun wrapper, è una costante WP che a render produce l'iframe del tool.
10. **Block 09 carousel fornitori** — **NO H2**, solo `<p class="pvo-provider-heading">I principali fornitori di energia in Italia</p>` (stile small caps, uppercase). Card con **placeholder testuali colorati** (span con bg hex papernest + codice 3-4 lettere tipo "Enel"/"Oct."/"A2A"/"EDS"/"Eni"/"SRG"/"Iren"/"ILL"/"WKW"/"NeN"), **NO img loghi**. Marquee CSS infinite scroll (10 original + 10 `aria-hidden` duplicate).
11. **Block 10 FAQ** — H2 "Domande frequenti..." + 7 H3+P (plain, no accordion).

Output per pagina: `codice_intro.html` + `codice_testo.html` + `metadata.json` (incl. FAQ 7 Q/A 4+3).

Sentiment riuso cross-tariffa: luce-fisso↔gas-fisso (dataset A), luce-variabile↔gas-variabile (dataset B). Vedi `skills/generate-vertical-page/references/sentiment-mapping.md`.

Entry: `skills/generate-vertical-page/SKILL.md`.

Prima pagina buildata e validata: `skills/generate-vertical-page/output/luce_variabile/` (2026-04-21, v0.3 + audit 2026-04-21). Pronta per WP copy-paste. Vedi Lezioni apprese §8 per i bug trovati e fixati.

## Lezioni apprese (blocchi macro `codice_testo` in WP)

Validate su `pages/luce_testo.html` (2026-04-15 + 2026-04-16 + 2026-04-21):

0. **⚠️ CRITICO: zero righe vuote dentro `<style>` E `<script>` — wpautop inietta `<p>` nel CSS/JS**. WP applica il filtro `wpautop` anche dentro i blocchi `<style>` **e `<script>`**. Ogni **riga vuota** (blank line) dentro questi blocchi viene trasformata in `</p><p>`:
   - Dentro `<style>`: il browser vede tag HTML invalidi nel CSS e smette di parsare le regole successive. Sintomi: mobile podium invisibile, layout rotto, immagini enormi, accordion non styled. Testato su `papernest.it/luce-gas/test-6/` il 2026-04-16 — curl della pagina live confermava `</p><p>` iniettati nel CSS.
   - Dentro `<script>`: `</p><p>` produce **SyntaxError al parse time** → tutto lo script fallisce, nessun handler registrato (non solo quello vicino alla blank line). Sintomi: autoscroll carousel non parte, button chart scenario non reagiscono, accordion custom non si aprono — tutti silenziosi (il try/catch interno NON salva dagli errori di sintassi, che sono pre-esecuzione). Trovato su `luce_testo.html` il 2026-04-21: 5 blank lines nel `<script>` block rompevano carosello commenti blocco 07 + chart blocco 05 + accordion blocchi 03/06 in un colpo solo.
   
   **Fix: nessuna riga vuota dentro `<style>` e `<script>`. Commenti CSS/JS inline OK, blank lines NO.** Check automatico post-edit:
   ```bash
   awk '/<style>|<script>/{in=1} in && /^\s*$/{print "BLANK at "NR} /<\/style>|<\/script>/{in=0}' FILE.html
   ```

1. **Font: `inherit !important`, mai hardcoded**. Dentro `<div class="pvo-testo">` il tema WP applica il suo font con specificità alta sui `<h2>/<p>/<span>/<td>`. Dichiarare `font-family:'Avenir',...` sul wrapper **non basta** — WP override vince e il blocco `codice_testo` appare in font diverso da `codice_intro` (dove `ppn-intro` eredita dal root correttamente). Fix definitivo: `font-family:inherit !important` su tutti i tag testuali dentro `.pvo-testo`. Così entrambi i blocchi ereditano dallo stesso body WP e matchano. **Mai hardcodare `'Avenir'`**: accoppia il blocco al nome del font, si rompe se WP cambia.

2. **No `max-width` sui paragrafi**. `ppn-intro` del codice_intro occupa tutta la content area WP. Se nel codice_testo i paragrafi hanno `max-width:720px` si vedono più stretti → sintomo "testo tronca prima del container dell'intro". Fix: togliere `max-width` da `.pvo-intro-p`/`.pvo-chart-sub`/`.pvo-chart-wrap`, lasciare che il container WP faccia da constraint.

3. **Clamp/ellipsis involontari sui paragrafi lunghi**. Alcuni temi WP applicano `-webkit-line-clamp` globalmente. Fix: override `line-clamp:none; overflow:visible; white-space:normal` solo sulle classi dei paragrafi testuali, **NON** sui `*` globali (romperebbe carousel/tabelle `nowrap`/provider logo).

3. **Radio + label = scroll jump**. Il pattern CSS-only `<input type="radio"> + <label for="...">` per tab/scenari/filtri causa un bug UX grave: cliccando la label, il browser fa `scrollIntoView` verso il radio (che tipicamente è nascosto in cima al wrap con `position:absolute;w:0;h:0`). Risultato: ogni click salta sopra all'H2 di sezione. Anche `position:relative` sull'ancestor non risolve (Chrome/Safari usano scroll heuristics indipendenti). **Soluzione**: `<button type="button" data-sc="...">` + JS `ev.preventDefault()` + `setAttribute('data-sc', sc)` sul wrap + toggle `.is-active`. CSS state via attribute selector `[data-sc="calm"]`.

5. **Grafico scenari: button sopra il chart, stato base iniziale**. I 3 button (`Si calma tutto` / `Torna l'escalation` / `Su e giù`) vanno **prima** del chart-card SVG, non dopo. Allo stato iniziale nessun button è `.is-active` e il wrap ha `data-sc=""` → il grafico mostra lo storico ma nessuna proiezione forecast. Al primo click lo scenario si attiva e resta attivo (non è un toggle — l'utente sta esplorando). Chart-card full-width sul desktop (nessun `max-width`), su mobile comportamento invariato.

6. **Mobile podium custom (< 768px)**. `<ppn-podium>` stock impila le 3 card in colonna verticale su mobile e i badge overlay absolute si pigiano sulla prima card → layout rotto. Soluzione: un **podium mobile-only** custom (`.pvo-podio-mobile`) emesso come sibling di `.pvo-podio-outer`, con la stessa data hardcoded. Media query hide/show tra i due. Layout: CVA highlighted full-width sopra, Magis+Engie in flex 50/50 sotto. Badge inside card con inline styles. Ogni volta che cambi il JSON `podium-items` desktop, **devi aggiornare a mano anche il markup mobile** — fino a quando `assemble-page` non automatizza il mirroring.

4. **Tabella header: banner + th stesso viola, zero bordi**. Se la tabella ha un mini-banner sopra il thead (riga con `colspan="3"` + claim commodity), **il colore deve matchare** la riga dei `<th>` sottostanti. Mai `--pvo-primary-700` sui th e `--pvo-primary` sul banner — produrrebbe "header spezzato". Uniformare a `var(--pvo-primary)` (`#5a52ff`). Inoltre: **nessun `border` sulle th** — bordi interni bianchi tra le celle dell'header si vedono come righe verticali che spezzano visivamente il blocco viola. Usare `border:0` sulle th, font-size 17 per peso visivo, `text-align:center` su tutte le colonne (inclusa "Offerta").

7. **Carousel commenti mobile: card troppo larga copre le frecce**. Su mobile (<768px) la card `min(88vw,520px)` centrata con `left:50%; transform:translate(-50%,-50%)` si estende sotto i nav arrows (40px, `left/right:4px`). Le frecce coprono il testo del commento. Fix: media query `width:calc(100vw - 104px)` + `padding:16px 14px` sulla card mobile. A 375px → card 271px, 8px di clearance per lato tra bordo card e bordo arrow.

8. **Fornitori accordion mobile: stima mensile rimane incollata al logo senza `space-between`**. Il layout mobile (≤680px) `.pvo-off-mtop` è `display:flex` senza `justify-content` → default `flex-start` → logo + stima affiancati a sinistra, spazio bianco vuoto a destra. Fix: aggiungere `justify-content:space-between` al breakpoint `@media(max-width:680px)` su `.pvo-off-mtop`. Validato su `luce_variabile` 2026-04-21.

9. **Premature `</div>` chiude `.pvo-testo` in anticipo → tutti i token CSS --pvo-* non propagano**. Bug critico: se nel `codice_testo` il wrapper `<div class="pvo-testo">` viene chiuso prima dei Block 05-10 (es. un `</div>` extra post-Block 04), tutti i blocchi successivi sono fuori scope. Sintomi: colori sbagliati, font non ereditato, classi CSS `.pvo-*` prive di valori custom properties. Il `<style>` block scopa tutto verso `.pvo-testo` e i discendenti — se un blocco è fratello invece di figlio, non riceve nulla. Check post-build: contare aperture/chiusure di `.pvo-testo` nel file (deve essere esattamente 1+1) e verificare che tutti gli H2 siano dentro.

## Lezioni apprese (componenti stock papernest in WP)

Validato sul blocco 01, vale per tutti i `ppn-*` stock components:

1. **Shadow DOM closed = scatola nera**. `<ppn-podium>`, `<ppn-cta-block-double>` e simili usano shadow DOM mode closed. CSS dall'esterno **non penetra** il loro DOM interno, `querySelector` e `shadowRoot` da JS **non vedono** i figli. Puoi solo passare attributi (`podium-items`, ecc.).
2. **Niente `transform: scale()` sui loghi interni**. Se vuoi un logo più grande, **cambia l'URL** del logo nel JSON degli attributi del componente (es. carica un asset più pieno su WP Media). Il CSS transform da fuori non ha effetto.
3. **Inline styles > `<style>` block per positioning critico**. WP Flavor ha problemi di applicazione col `<style>` block per classi nuove (sanitizzazione, specificity, cascade conflicts con tema). Tutto ciò che è **`position:absolute`, `z-index`, `flex/grid layout`** deve essere inline direttamente sull'elemento via `style="..."`. Gli stili **visivi** (colori, padding, font, border-radius) possono vivere nel `<style>` block senza problemi — è solo il layout positioning che fallisce silenziosamente.
4. **Budget inline**: regola papernest `inline style < 500 char` sempre rispettata. Badge tipici 300-450 char, OK.
5. **Overlay per fake-injection**: dato che non puoi entrare nel componente, posizioni gli elementi extra (badge, pill, callout) come **siblings** di `<ppn-podium>` dentro un wrapper `position:relative`. Poi con flex row + `justify-content: flex-end` per cella simuli perfettamente l'effetto "inside card top-right". Indistinguibile a occhio.
6. **Debug workflow quando qualcosa non si vede**: non inventare fix. Apri DevTools, Inspect sull'area, verifica: (a) l'HTML è presente nel DOM? (b) ha dimensioni non-zero? (c) `position` computato è quello atteso? (d) z-index / stacking context corretto? Se (a) manca → WP ha strippato. Se (b) zero → parent non positioned. Se (d) sotto altro elemento → alzare z-index.

## Regola assoluta

**Prima di scrivere HTML/CSS di qualsiasi componente**: leggere `work/seo/design-system/CLAUDE.md` e rispettare il gate `ppn-design-system`. Non c'è eccezione — il template deve parlare il linguaggio visivo Papernest o verrà buttato.
