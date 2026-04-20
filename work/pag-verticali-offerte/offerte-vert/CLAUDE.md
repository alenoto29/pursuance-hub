# CLAUDE.md — offerte-vert

Template e pipeline per le **pagine verticali offerte** Papernest (es. "migliori offerte luce a prezzo fisso", "migliori offerte gas a prezzo fisso", ecc.). Da questo template nasceranno **5 pagine**.

## Status deploy (2026-04-20 update)

**2026-04-20 — refinement round luce (batch 5, offer card template replaces KPI chips)**:
- **Blocco 4.5 body redesign**: sostituito layout `.pvo-pv-offer` (h3 + 3 KPI chip + CTA) con template card Alessandro: card desktop 3-col (logo+rating+label / prezzi+vantaggi-box / stima-mensile big) + card mobile 2-col top (logo+info / stima) + prezzi-full bottom. Classi `.pvo-off-card-d`, `.pvo-off-card-m`, toggle via media query 767px con `!important` sugli inline display (template originale aveva inline `display:flex`/`display:none` che serviva override)
- **1 offerta per accordion** (non più Enel raggruppata). Enel split in 3 accordion separati (Fix Luce e Gas, Fix Web Luce e Gas, Move Luce). Totale: 10 accordion
- **Summary accordion semplificato**: solo offer-name + partner badge (se applicabile) + chevron. Rimossi logo in summary (spostati dentro card body), rimosso count-offerte badge (obsoleto con 1 offer per accordion)
- **Valori reali** hardcoded su 8 card (Engie/Plenitude/Enel×3/A2A/Acea/Octopus): prezzo luce monoraria + quota fissa €/anno + stima mensile
- **TBD** su Iren Web Self + Edison Web Luce (pagine non ancora create). Placeholder `XX,XXXX`, `XX,XX`, durata `XX mesi`, CTA primary `#TBD-*`
- **Logo Plenitude**: `<img src="https://d11o8pt3cttu38.cloudfront.net/.../eni-plenitude-seeklogo.svg">` (URL fornita da Alessandro). Altri logo (Engie, Iren, Enel, A2A, Acea, Octopus, Edison): `.pvo-off-logo-text` fallback colored pill con brand color — **da richiedere URL SVG papernest CDN per sostituzione**
- **Rating/voti**: tutti `—, — / 5 (— voti)` placeholder (eccetto Plenitude `4,3 / 5 (180 voti)` dal template Alessandro) — da completare con valori reali per offerta
- **Vantaggi**: generici basati su naming offerta + marketing positioning conosciuto. Per Iren + Edison marcati `[Compilare vantaggi quando la pagina scheda offerta sarà creata]`
- H2 `Simula ora il tuo potenziale risparmio` sopra `$IT_NRJ0_simulatore_bolletta_fullwidth$` invariato dalla batch 3

**2026-04-20 — refinement round luce (batch 4, provider accordion — replaces batch 3 carousel)**:
- **Blocco 4.5 nuovo — Principali offerte dei fornitori (accordion per fornitore)**, inserito **subito dopo blocco 04 cluster** (prima di blocco 05 fisso/variabile). Sostituisce completamente il batch 3 carosello orizzontale `.pvo-oc-*` (rimosso). Pattern: H2 "Le principali offerte dei fornitori a prezzo fisso" + intro + 8 `<details>` native (1 per fornitore), default primo aperto (Engie Partner, miglior prezzo 0,1147 €/kWh). Ordine: partner prima (Engie, Plenitude, Iren) poi brand-recognition (Enel, A2A, Acea, Octopus, Edison)
- **Summary accordion** (pattern `.pvo-cl-m-cluster` mobile rielaborato): logo colorato brand + partner badge + count badge (n offerte) + chevron rotante. Bg `--pvo-primary-50`, hover `--pvo-primary-100`, `[open]` border `--pvo-primary`
- **Body offerta** (design "scheda orizzontale"): card `.pvo-pv-offer` con h3 nome offerta + 3 chip KPI (Energia / Quota fissa / Stima mensile — stima in chip viola evidenziato) + 2 CTA affiancati flex wrap: primary viola "Scopri di più sull'offerta" (link scheda offerta) + secondary outline "Vedi tutte le offerte <Fornitore>" (link pagina fornitore)
- **Enel unica con 3 offerte** (Fix / Fix Web / Move) stacked nello stesso accordion body. Tutte CTA secondary puntano a `/enel/offerte/`
- **Rimozione** Edison World Plus (variabile PUN+0, non fisso). Resta solo Edison Web Luce (TBD link + TBD valori)
- **Placeholder rimasti**: Iren Web Self + Edison Web Luce → link `#TBD-*` e valori `XX,XXXX`, da aggiornare quando pagine vengono create
- **Loghi**: colored pill span `.pvo-pv-logo` con brand color approssimativo (#009de0 Engie, #ff5c27 Plenitude, #0066a0 Iren, #007ac2 Enel, #0f3557 A2A, #e1001a Acea, #ec4ba2 Octopus, #ed1c24 Edison) — sostituire con `<img>` CDN quando disponibili
- **Min-height 44px su CTA** per touch target ux-pro-max compliance, flex-wrap:wrap per responsive (1 colonna mobile, 2 colonne desktop)
- **H2 "Simula ora il tuo potenziale risparmio"** aggiunto sopra costante `$IT_NRJ0_simulatore_bolletta_fullwidth$` (blocco 08 prima del `<ppn-callout>` consigli pratici)

**2026-04-20 — refinement round luce (batch 2, copy + linking)**:
- Blocco 04 cluster cards: aggiunto `.pvo-cl-info-chip` (viola chiaro) + variante `--green` sui cluster "Offerte con prezzo bloccato per più tempo" (durata 7 anni / 12 mesi / 36 mesi) e "Energia sostenibile" (100% rinnovabile, chip verde). Chip renderizzati su mobile (dentro m-kpis o inline flat) e desktop (top-left rank-1 + inline rank-2/3)
- Blocco 04 cluster CTA: sostituiti tutti i 6 link `https://www.papernest.it/luce-gas/compara/offerte-luce-gas/prezzo-fisso/` (pagina 4xx) con URL cluster-specifici: `offerte-luce/` (family + durata), `offerte-luce-placet-economiche/` (PLACET), `offerte-luce-gas/seconda-casa/`, `offerte-green/` (rinnovabili), `luce-gas/business/`
- Blocco 05 chart scenario buttons: wording nuovo → `Ritorno alla normalità` (era "Si calma tutto"), `Escalation` (era "Torna l'escalation"), `Imprevedibilità` (era "Su e giù"). data-sc values (`calm`/`escalation`/`volatile`) invariati — solo label UI
- Blocco 06 sentiment: intro riscritto (no più "Non cosa dicono in media le persone"), callout themes-intro riscritto con motivazioni esplicite (certezza / risparmio / volatilità / competitività), accordion "Prezzo" theme ampliato per chiarire le due soglie (0,10 €/kWh + 90 €/anno quota fissa)
- Blocco 08 orari: link interno su `smart working` → `/luce-gas/compara/offerte-piu-convenienti-lavoratori/`, link su `bioraria` → `/luce-gas/compara/offerte-luce/biorarie/`. Costante WP `$IT_NRJ0_simulatore_bolletta_fullwidth$` iniettata tra H3 "Come passare da una tariffa all'altra?" e il `<ppn-callout>` consigli pratici (CTA simulatore JS)
- Humanization pass: rimossi em-dash "—" stile ChatGPT dai paragrafi user-facing (sostituiti con virgole / due punti / parentesi). Em-dash conservati solo in commenti HTML/CSS/JS e nella H2 "Altre offerte luce a prezzo fisso selezionate da papernest — $italy_mese_anno$" (approvata precedentemente)

**2026-04-20 — refinement round luce (batch 1)**:
- Podio desktop: badge row `top:75px → 20px` + `padding-right:18px → 14px` (badges ora nel bordo top-right card, prima cadevano a metà sopra il logo)
- Tabella accordion: sostituito `<ppn-accordion>` stock con markup custom `.pvo-tab-acc` — banda viola chiaro `#f1f0ff` che continua visivamente la tabella + freccia ▾ rotante 180° (shadow DOM closed di `ppn-accordion` non permetteva styling)
- Chart fisso/variabile: Y-axis esteso 4→6 tier (€0,08 → €0,18) + STORICO/PREVISIONE labels a `y=2`. Escalation fisso cap a y=50 (€0,16), variabile a y=19 (€0,18). Dati variabile riscritti su PUN GME reale (2024-2026 Q1): end-dot variabile separato dal fisso (€0,110 vs €0,140)
- Internal linking: 2 link in `codice_intro` (PUN + ARERA) + 8 link in `codice_testo` (mercato libero /guida/, GME, bolletta, guida fisso/indicizzato, seconda casa, offerte green/rinnovabili, fasce orarie ARERA, mercato libero /mercato-energetico/) → **10 totali**, target page-checker v2 raggiunto (2026-04-20) — sorgente [`work/internal-linking-database.md`](../../internal-linking-database.md)
- Blocco 05 formula cards: tabelle fisso+variabile affiancate su desktop (`.pvo-formula-row` flex + `.pvo-formula-col`), impilate su mobile <767px — widget comparativo. Entrambe le card header in `--pvo-primary` (stesso viola = design confronto). Rimossi emoji dagli header. Shadow + `border-radius:12px` + `overflow:hidden` spostati su `.pvo-formula-col` → wrapper unifica card+accordion come unica unità visiva, elimina gap da shadow tra card e accordion button
- **Blocco 05 right card bg bianco** (`.pvo-formula-card--var .pvo-formula-tbl th{background:#fff}`): override specifico sulla card variabile → `th` bianchi invece di `--pvo-primary-50`, amplifica contrast fisso (viola chiaro) vs variabile (bianco) come widget di confronto

**2026-04-20 — block 04 card cluster + block 03 H2 wording**:
- Blocco 04 card cluster desktop: header h3 cambiato da box-rounded a **flat table-style band** (full-width violet `--pvo-cl-violet`, no border, no radius, text bianco) — tecnica `margin:0 -14px` sul `.pvo-cl-card-top` + `overflow:hidden` sulla card per negative-margin trick che estende l'header oltre il padding laterale
- Blocco 04 label F1/CCV → **Energia/Quota fissa** (linguaggio più chiaro user-facing; desktop `.pvo-cl-kpi-label` + mobile `.pvo-cl-m-chip` prefix)
- Blocco 04 rank borders: 1px → **2px box-shadow** con colori più saturati (rank-1 `#c9a227` + shadow `rgba(212,175,55,.38)`, rank-2 `#a0afbc` + shadow `rgba(120,140,160,.30)`, rank-3 `#c08060` + shadow `rgba(184,115,51,.32)`) → più impatto visivo senza esagerare
- Blocco 04 mobile: `.pvo-cl-subtitle{display:none}` via media query `<768px` → riduce ~3 righe di scroll cancellando il paragrafo viola descrittivo sopra i cluster
- Blocco 04 header rinaming (entrambi desktop+mobile):
  - "Migliori per consumo medio famiglia (2.700 kWh)" → **"Consumo medio famiglia"** (shorter, cleaner)
  - "Lunga durata del prezzo bloccato" → **"Offerte con prezzo bloccato per più tempo"** (più parlante)
- Blocco 03 H2: "Tutte le offerte luce a prezzo fisso di $italy_mese_anno$" → **"Altre offerte luce a prezzo fisso selezionate da papernest — $italy_mese_anno$"** + intro paragraph riscritto "Oltre al podio, queste sono le tariffe che riteniamo più interessanti sul mercato libero in questo momento" (non più claim "tutte", posizionato come curation editoriale post-podio)

**Prima commodity in deploy**: luce → URL `/luce-gas/compara/offerte-luce-prezzo-fisso/` (**URL nuovo**, non in-place, non sostituisce la vecchia `/offerte-luce/`).

**Target keyword primaria**: `offerte luce prezzo fisso` (2.300 vol IT, KD 11).

**Audit SEO completo disponibile**: leggere PRIMA di lavorare sulla pagina luce.
- `work/skills/seo-audit/output/audit_20260415_offerte-luce-prezzo-fisso.md` — audit principale (gap matrix, piano P0/P1/P2, H1/title/meta, heading tree con keyword mapping per blocco)
- `work/skills/seo-audit/output/audit_20260415_cannibalization_offerte-luce-existing.md` — mini-audit cannibalizzazione pagina vecchia `/offerte-luce/` (**non toccare** prima del monitor 4-6 settimane post go-live nuova)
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
    └── assemble-page/         ← skill che prende components + data → produce pages/
        └── SKILL.md
```

> **Gap al 02**: il blocco 02 (accordion standalone) è stato assorbito dentro `01_intro.html`. La numerazione 03-10 è conservata per minimizzare il refactor dei file esistenti; la gap è intenzionale.

## Template — i blocchi (ordine fisso)

| # | Blocco | File component | Sezione WP | Fonte dati |
|---|---|---|---|---|
| 01 | **Intro** (ppn-intro + ARERA badge + podium + accordion + CTA block x2) | `01_intro.html` | `codice_intro` | `data/{commodity}.json § podio` + `§ accordion` |
| 03 | Tabella altre offerte | `03_tabella-offerte.html` | `codice_testo` | `data/{commodity}.json § tabella` |
| 04 | 6 card cluster (3×2, 3 offerte/card) | `04_card-cluster.html` | `codice_testo` | `data/{commodity}.json § cluster` |
| 05 | H2 "Fisso vs variabile" + descrizione | `05_h2-fisso-variabile.html` | `codice_testo` | `data/{commodity}.json § fisso_variabile` |
| 06 | Sentiment: donut 150+ commenti fisso + accordion 4 temi + callout metodologia | `06_sentiment.html` | `codice_testo` | `work/sentiment-energia/insights/` |
| 07 | Commenti YT/Reddit scrolling | `07_commenti-social.html` | `codice_testo` | `work/sentiment-energia/insights/` |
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

- **Sentiment (blocchi 6-7)** ← `work/sentiment-energia/insights/` (scraping Reddit/YouTube già attivo)
- **Provider carousel (blocco 9)** ← `../generali/provider-carousel/` (componente shared, usato anche da `fornitori-vert/`)
- **Design system** ← `work/design-system/` (gate obbligatorio per HTML/CSS — leggere `work/design-system/CLAUDE.md` prima di scrivere qualsiasi componente)
- **Tabella esistente** ← `components/03_tabella-offerte.html` (ex `tabella-offerte-luce.html`, base già scritta da rifinire)

## Vincoli WordPress + Design System

Tutti i componenti devono essere embeddabili nei campi `codice_intro` / `codice_testo` WP Flavor **e** rispettare il design system papernest. Leggere `work/design-system/CLAUDE.md` **prima** di scrivere qualsiasi HTML/CSS.

### WordPress
- **Single-file HTML per componente**: CSS + JS inline nello stesso file, no dipendenze esterne
- **No inline handlers** (`onclick`, `onchange`) — solo `addEventListener`
- **JS è permesso** — serve per accordion, slider, filtri, scroll carousel. Va wrappato in `setTimeout(function(){try{...}catch(e){}}, 300)` per compat WP. Preferire CSS-only quando fa lo stesso lavoro, ma non forzare (un accordion con JS è più pulito di hack CSS con checkbox nascoste).
- **Classi CSS prefissate** per evitare collisioni (`.pvo-podio-*`, `.pvo-tabella-*`, ecc. — `pvo` = pag-verticali-offerte)
- **No plugin, no fetch cross-origin**

### Design System — token obbligatori

Usare le custom properties da `work/design-system/design_tokens.css`. Valori rapidi:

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

1. **Design ref**: leggere `work/design-system/CLAUDE.md` + eventualmente il PNG del componente in `work/design-system/FIGMA/` (es. accordion = [10], table = [23], provider card = [07], partner offer card = [22])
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
- Blocchi **03, 04, 05, 06, 07, 08, 09** implementati in `pages/luce_testo.html` (non ancora estratti in `components/` singoli)
  - **Blocco 03** (2026-04-20): tabella 3 col + accordion `.pvo-tab-acc` inline "Mostra altre offerte" + H2 wording `Altre offerte luce a prezzo fisso selezionate da papernest — $italy_mese_anno$` (curation editoriale post-podio, non "tutte").
  - **Blocco 04** (2026-04-20): 6 card cluster (3×2 desktop slider, stack mobile `<details>`). Header h3 in flat table-style band `--pvo-cl-violet` (negative-margin + overflow:hidden trick). Label `Energia`/`Quota fissa` (non F1/CCV). Rank borders 2px box-shadow saturati (1=gold, 2=silver, 3=bronze). Mobile `.pvo-cl-subtitle{display:none}` per ridurre scroll. Header cluster text: "Consumo medio famiglia" + "Offerte con prezzo bloccato per più tempo" + 4 altri.
  - **Blocco 05** (2026-04-20): tabelle confronto fisso+variabile in `.pvo-formula-row` (flex desktop, stack <767px). Shadow/radius/overflow:hidden su `.pvo-formula-col` (card+accordion = unica unità visiva). Entrambe le header `--pvo-primary`. Right card `th` bg bianco (`.pvo-formula-card--var .pvo-formula-tbl th{background:#fff}`). Accordion `.pvo-tab-acc` sotto ogni card per "quando conviene".
  - **Blocco 06** (2026-04-16): donut SVG 150+ commenti fisso (left) + accordion 4 temi con deep-dive + verbatim (right) + callout metodologia sotto. Layout mobile: donut 150px + legend affiancati in riga, accordion sotto.
  - **Blocco 08** (2026-04-15): H2 orari + mini-tabella comparativa (monoraria/bioraria/multioraria).
- Blocco **10 FAQ** ancora `TO PASTE` placeholder (unico rimasto)
- Questo CLAUDE.md + `SPEC.md` (scaffolding)
- `skills/assemble-page/SKILL.md` — scheletro (non implementato)

Prossimo step: blocco 10 FAQ (unico mancante) + ottimizzazione pagina WP (menu plugin viola mobile da nascondere — TBD). La skill `assemble-page` va scritta **dopo** aver validato almeno 3 componenti (evitare premature abstraction).

## Lezioni apprese (blocchi macro `codice_testo` in WP)

Validate su `pages/luce_testo.html` (2026-04-15 + 2026-04-16 + 2026-04-20):

8. **Inline accordion NO `<ppn-accordion>` quando serve restyle** (2026-04-20). Shadow DOM closed del componente stock blocca qualsiasi customizzazione dell'header (banda viola chiaro, freccia, etc.). Custom markup `<div class="pvo-tab-acc"><button class="pvo-tab-acc-head">...<span class="pvo-tab-acc-arrow">&#9662;</span></button><div class="pvo-tab-acc-body" hidden>...</div></div>` + JS toggle `data-open`/`hidden`/`aria-expanded` = pieno controllo visuale, stesso UX. Usare `ppn-accordion` solo quando il default styling va bene (come nel blocco 01 "Come scegliamo").

9. **Chart SVG Y-axis scaling deve anticipare lo scenario peggiore** (2026-04-20). Se un forecast proietta a y<0 (fuori viewBox), le polyline escono dall'area disegnabile e sovrascrivono label/divider. Regola: calcolare il punto massimo di TUTTI gli scenari forecast → scegliere Y-axis top tier in modo che quel punto abbia ≥20px di clearance dal top del viewBox. Per escalation variabile che cappa a €0,18, grid line a `y=19` e label STORICO/PREVISIONE a `y=2` (non `y=28` come default). Escalation polylines devono cappare esplicitamente dentro il range.

10. **Dati PUN storici: usare valori GME reali, non random illustrativi** (2026-04-20). Previous data con mismatch >3 cent/kWh su mesi specifici (es. Mar 2025 €0,135 vs reale €0,107). La pagina verticale fa claim SEO forti ("dati aggiornati ARERA/GME") → dati sballati = trust erosion. Fix: polyline variabile ricompilata da PUN mensile reale GME, end-dot variabile separato dal fisso (in genere €0,020-0,030 più basso nei periodi di calma).

0. **⚠️ CRITICO: zero righe vuote dentro `<style>` — wpautop inietta `<p>` nel CSS**. WP applica il filtro `wpautop` anche dentro i blocchi `<style>`. Ogni **riga vuota** (blank line) dentro `<style>` viene trasformata in `</p><p>` — il browser vede tag HTML invalidi dentro il CSS e smette di parsare le regole successive. Risultato: tutte le regole CSS dopo la prima riga vuota non si applicano. Sintomi: mobile podium invisibile, layout rotto, immagini enormi, accordion non styled. **Fix: nessuna riga vuota dentro `<style>`. Commenti CSS OK, blank lines NO.** Testato su `papernest.it/luce-gas/test-6/` il 2026-04-16 — curl della pagina live confermava `</p><p>` iniettati nel CSS.

1. **Font: `inherit !important`, mai hardcoded**. Dentro `<div class="pvo-testo">` il tema WP applica il suo font con specificità alta sui `<h2>/<p>/<span>/<td>`. Dichiarare `font-family:'Avenir',...` sul wrapper **non basta** — WP override vince e il blocco `codice_testo` appare in font diverso da `codice_intro` (dove `ppn-intro` eredita dal root correttamente). Fix definitivo: `font-family:inherit !important` su tutti i tag testuali dentro `.pvo-testo`. Così entrambi i blocchi ereditano dallo stesso body WP e matchano. **Mai hardcodare `'Avenir'`**: accoppia il blocco al nome del font, si rompe se WP cambia.

2. **No `max-width` sui paragrafi**. `ppn-intro` del codice_intro occupa tutta la content area WP. Se nel codice_testo i paragrafi hanno `max-width:720px` si vedono più stretti → sintomo "testo tronca prima del container dell'intro". Fix: togliere `max-width` da `.pvo-intro-p`/`.pvo-chart-sub`/`.pvo-chart-wrap`, lasciare che il container WP faccia da constraint.

3. **Clamp/ellipsis involontari sui paragrafi lunghi**. Alcuni temi WP applicano `-webkit-line-clamp` globalmente. Fix: override `line-clamp:none; overflow:visible; white-space:normal` solo sulle classi dei paragrafi testuali, **NON** sui `*` globali (romperebbe carousel/tabelle `nowrap`/provider logo).

3. **Radio + label = scroll jump**. Il pattern CSS-only `<input type="radio"> + <label for="...">` per tab/scenari/filtri causa un bug UX grave: cliccando la label, il browser fa `scrollIntoView` verso il radio (che tipicamente è nascosto in cima al wrap con `position:absolute;w:0;h:0`). Risultato: ogni click salta sopra all'H2 di sezione. Anche `position:relative` sull'ancestor non risolve (Chrome/Safari usano scroll heuristics indipendenti). **Soluzione**: `<button type="button" data-sc="...">` + JS `ev.preventDefault()` + `setAttribute('data-sc', sc)` sul wrap + toggle `.is-active`. CSS state via attribute selector `[data-sc="calm"]`.

5. **Grafico scenari: button sopra il chart, stato base iniziale**. I 3 button (`Si calma tutto` / `Torna l'escalation` / `Su e giù`) vanno **prima** del chart-card SVG, non dopo. Allo stato iniziale nessun button è `.is-active` e il wrap ha `data-sc=""` → il grafico mostra lo storico ma nessuna proiezione forecast. Al primo click lo scenario si attiva e resta attivo (non è un toggle — l'utente sta esplorando). Chart-card full-width sul desktop (nessun `max-width`), su mobile comportamento invariato.

6. **Mobile podium custom (< 768px)**. `<ppn-podium>` stock impila le 3 card in colonna verticale su mobile e i badge overlay absolute si pigiano sulla prima card → layout rotto. Soluzione: un **podium mobile-only** custom (`.pvo-podio-mobile`) emesso come sibling di `.pvo-podio-outer`, con la stessa data hardcoded. Media query hide/show tra i due. Layout: CVA highlighted full-width sopra, Magis+Engie in flex 50/50 sotto. Badge inside card con inline styles. Ogni volta che cambi il JSON `podium-items` desktop, **devi aggiornare a mano anche il markup mobile** — fino a quando `assemble-page` non automatizza il mirroring.

4. **Tabella header: banner + th stesso viola, zero bordi**. Se la tabella ha un mini-banner sopra il thead (riga con `colspan="3"` + claim commodity), **il colore deve matchare** la riga dei `<th>` sottostanti. Mai `--pvo-primary-700` sui th e `--pvo-primary` sul banner — produrrebbe "header spezzato". Uniformare a `var(--pvo-primary)` (`#5a52ff`). Inoltre: **nessun `border` sulle th** — bordi interni bianchi tra le celle dell'header si vedono come righe verticali che spezzano visivamente il blocco viola. Usare `border:0` sulle th, font-size 17 per peso visivo, `text-align:center` su tutte le colonne (inclusa "Offerta").

7. **Carousel commenti mobile: card troppo larga copre le frecce**. Su mobile (<768px) la card `min(88vw,520px)` centrata con `left:50%; transform:translate(-50%,-50%)` si estende sotto i nav arrows (40px, `left/right:4px`). Le frecce coprono il testo del commento. Fix: media query `width:calc(100vw - 104px)` + `padding:16px 14px` sulla card mobile. A 375px → card 271px, 8px di clearance per lato tra bordo card e bordo arrow.

12. **Full-width header su card con padding: negative-margin + overflow:hidden** (2026-04-20). Se la card ha `padding:0 14px 16px` (per il contenuto offerte) ma l'header h3 deve essere flat table-style edge-to-edge (violet band, no inset), NON restructurare HTML. Tecnica: `.pvo-cl-card-top{margin:0 -14px}` cancella il padding laterale, l'h3 va full-width a 100%. `.pvo-cl-card{overflow:hidden}` clippa l'h3 al border-radius della card (altrimenti l'h3 esce dai corner rounded). Zero modifiche al markup HTML, solo 2 proprietà CSS. Pattern riutilizzabile per qualsiasi componente "card con header a banda full-width".

11. **Shadow card+accordion: `box-shadow` va sul wrapper, non sulla card** (2026-04-20). Se una card ha `box-shadow` e un accordion è attaccato sotto (margin-top:0), il shadow della card crea un gap visivo sopra l'accordion (l'area di blur è nel territorio del background dell'accordion). Fix: spostare `box-shadow` + `border-radius` + `overflow:hidden` dalla `.pvo-formula-card` al wrapper `.pvo-formula-col`. Il wrapper diventa l'unità visiva; la card non ha shadow/radius propri. I corner arrotondati vengono clippati dall'overflow:hidden del wrapper su tutti i figli (card + accordion). Aggiungere `.pvo-formula-col>p{display:none;height:0;margin:0}` per sopprimere `<p>` vuoti iniettati da wpautop tra card e accordion.

## Lezioni apprese (componenti stock papernest in WP)

Validato sul blocco 01, vale per tutti i `ppn-*` stock components:

1. **Shadow DOM closed = scatola nera**. `<ppn-podium>`, `<ppn-cta-block-double>` e simili usano shadow DOM mode closed. CSS dall'esterno **non penetra** il loro DOM interno, `querySelector` e `shadowRoot` da JS **non vedono** i figli. Puoi solo passare attributi (`podium-items`, ecc.).
2. **Niente `transform: scale()` sui loghi interni**. Se vuoi un logo più grande, **cambia l'URL** del logo nel JSON degli attributi del componente (es. carica un asset più pieno su WP Media). Il CSS transform da fuori non ha effetto.
3. **Inline styles > `<style>` block per positioning critico**. WP Flavor ha problemi di applicazione col `<style>` block per classi nuove (sanitizzazione, specificity, cascade conflicts con tema). Tutto ciò che è **`position:absolute`, `z-index`, `flex/grid layout`** deve essere inline direttamente sull'elemento via `style="..."`. Gli stili **visivi** (colori, padding, font, border-radius) possono vivere nel `<style>` block senza problemi — è solo il layout positioning che fallisce silenziosamente.
4. **Budget inline**: regola papernest `inline style < 500 char` sempre rispettata. Badge tipici 300-450 char, OK.
5. **Overlay per fake-injection**: dato che non puoi entrare nel componente, posizioni gli elementi extra (badge, pill, callout) come **siblings** di `<ppn-podium>` dentro un wrapper `position:relative`. Poi con flex row + `justify-content: flex-end` per cella simuli perfettamente l'effetto "inside card top-right". Indistinguibile a occhio.
6. **Debug workflow quando qualcosa non si vede**: non inventare fix. Apri DevTools, Inspect sull'area, verifica: (a) l'HTML è presente nel DOM? (b) ha dimensioni non-zero? (c) `position` computato è quello atteso? (d) z-index / stacking context corretto? Se (a) manca → WP ha strippato. Se (b) zero → parent non positioned. Se (d) sotto altro elemento → alzare z-index.

## Regola assoluta

**Prima di scrivere HTML/CSS di qualsiasi componente**: leggere `work/design-system/CLAUDE.md` e rispettare il gate `ppn-design-system`. Non c'è eccezione — il template deve parlare il linguaggio visivo Papernest o verrà buttato.
