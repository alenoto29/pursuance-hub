# SPEC.md — offerte-vert template

Contratto dei blocchi del template pagina verticale offerte. Questo file definisce **cosa** deve fare ogni blocco, **quali dati** consuma, **quale HTML** produce. Non contiene implementazione — l'implementazione vive in `components/NN_*.html`.

## Intent

Un template ri-assemblabile per 5 pagine verticali (luce, gas, fibra, mobile, acqua). Ogni pagina è la stessa sequenza di blocchi, differisce solo per i dati (JSON) e alcuni testi.

## Target SEO (pattern per tutte le 5 commodity)

**Pattern URL**: `https://www.papernest.it/luce-gas/compara/offerte-{commodity}/prezzo-fisso/` — **URL nuovi**, non sostituiscono le pagine generiche `/offerte-{commodity}/` esistenti (che hanno traffico storico e vanno protette).

**Pattern H1**: `Migliori offerte {commodity} a prezzo fisso di {mese} {anno}` — freshness mensile obbligatoria (pattern Selectra vincente validato dall'audit 2026-04-15).

**Pattern title** (≤60 char): `Offerte {commodity} prezzo fisso {mese} {anno}: le migliori | papernest`.

**Prima commodity in deploy**: luce. Audit SEO completo in `work/seo/skills/seo-audit/output/audit_20260415_offerte-luce-prezzo-fisso.md` — contiene heading tree proposto blocco per blocco con keyword mapping dal cluster matching-terms. Prima di deployare gas/fibra/mobile/acqua, ri-lanciare `seo-audit` per la query specifica di quella commodity.

**Mapping keyword → blocco** (per luce, da replicare sul pattern per le altre commodity):

| Blocco | Keyword target (dal cluster 121 kw per luce) |
|---|---|
| 01 Intro + podio | `offerte luce prezzo fisso` (head), `migliori offerte luce prezzo fisso` |
| 03 Tabella | `confronta offerte luce prezzo fisso`, `tabella offerte luce` |
| 04 Card cluster (6 H3) | `offerte luce partita iva prezzo fisso`, `offerte luce seconda casa`, `offerte luce casa prezzo fisso`, `offerte luce business prezzo fisso` |
| 05 Fisso vs variabile | `prezzo fisso luce`, `prezzo variabile luce`, `PUN luce`, `fisso o variabile luce quale conviene` |
| 06-07 Sentiment + commenti | **moat difensivo** — no kw specifica (E-E-A-T) |
| 08 Orari | `offerte luce bioraria`, `offerte luce monoraria`, `offerte luce 6 kw` |
| 09 Card fornitori (12 H3 branded) | `offerte enel/eni/edison/iren/engie/hera/acea/octopus/sorgenia/a2a/poste/eon luce prezzo fisso` (~2.000 vol totale) |
| 10 FAQ (12 Q/A) | long-tail del cluster (cumulativo ~1.000 vol) |

## Schema markup

**File canonico**: `SCHEMA_MARKUP.md` in questa stessa cartella. Contiene il JSON-LD `@graph` con 7 nodi: Organization (papernest come comparatore, con `knowsAbout` + `serviceType` + `makesOffer`) + WebSite + WebPage + Article + **ItemList con `Offer` × N** (podio + tabella) + FAQPage (12 Q/A) + BreadcrumbList.

**Iniezione**: **non è inlinato nei components** dell'offerte-vert. Viene inserito in WP solo post go-live, alla fine del campo `codice_testo` (dopo il blocco 10 FAQ). La skill `assemble-page` può (in versione futura) generare automaticamente il blocco ItemList+Offer dalla data JSON per mantenere sync — vedi `skills/assemble-page/SKILL.md § Schema markup build step`.

## Output Contract globale

Per ogni commodity, la pipeline produce:
- `pages/{commodity}_intro.html` → **solo blocco 01** (merged: intro + podium + accordion + CTA) → va in campo WP `codice_intro`
- `pages/{commodity}_testo.html` → blocchi 03-10 → va in campo WP `codice_testo`
- `pages/{commodity}.html` → preview full (intro + testo uniti, solo per smoke test locale)

> **Nota numerazione**: il blocco 02 (accordion standalone) è stato assorbito dentro il blocco 01 — l'accordion "Come scegliamo" vive dentro `01_intro.html` posizionato DOPO il podio. Numerazione 03-10 conservata per minimizzare refactor dei file esistenti; la gap al 02 è intenzionale.

Vincoli:
- Single-file HTML per componente (CSS/JS inline)
- No inline handlers, `addEventListener` only
- JS permesso dove serve, wrappato in `setTimeout(function(){try{...}catch(e){}}, 300)`
- Nessuna lib esterna (vanilla JS puro, no jQuery/framework/bundler)
- Classi prefissate `.pvo-*`
- **Design tokens papernest obbligatori** da `work/seo/design-system/design_tokens.css` (vedi `CLAUDE.md § Design System` per tabella token)
- Typography Avenir, H2 weight 700, grid 8px, radius 8/6/9999
- Icone Lucide outline only
- Riferimento PNG Figma per anatomia: table [23], accordion [10], provider card [07], partner offer card [22], hero [08], info banner [09], tag [05], alert inline [11], card semantica [21]

---

## Blocco 01 — Intro (merged: ppn-intro + ARERA + podium + accordion + CTA)

**Scopo**: l'intero contenuto del campo `codice_intro` di WordPress. Include l'intro testuale, il badge ARERA, il podio delle 3 migliori offerte, l'accordion dei criteri di selezione, e la doppia CTA papernest (call-open / call-closed).

**File**: `components/01_intro.html`

**Ordine strutturale (fisso)**:
1. `<ppn-intro>` testo introduttivo con placeholder `$italy_mese_anno$`
2. Pill badge ARERA "Aggiornato con dati GME e ARERA a: `$IT_today_date$`" (bg `#f0f3ff`, testo viola `#5a52ff`)
3. `<ppn-podium>` con 3 offerte top (vedi sotto)
4. `<ppn-accordion>` "Come scegliamo le offerte migliori" — **va DOPO il podio**, non prima (cambio rispetto al template WP originale papernest)
5. `<ppn-cta-block-double class="show-call-opened">` — CTA phone + ricontatto (orari apertura)
6. `<ppn-cta-block-double class="show-call-closed">` — CTA wcb + ricontatto (orari chiusura)

**Input dati** (`data/{commodity}.json § podio`):
```json
{
  "podio": [
    {
      "pos": 1,
      "logo_url": "",
      "nome_offerta": "",
      "prezzo_mese": "25,16",
      "partner": false,
      "highlighted": true,
      "cta_call": { "label": "02 94 75 68 03", "url": "tel:0294756803" },
      "cta_app":  { "label": "Ti richiamiamo!", "url": "" }
    },
    { "pos": 2, "...": "..." },
    { "pos": 3, "...": "..." }
  ]
}
```

**Campi nuovi rispetto al template stock papernest**:
- `partner: true|false` — controlla quale badge iniettare (Partner vs Non partner)
- `highlighted: true|false` — la pos 1 è `highlighted=true` e ottiene la phone CTA anche se `partner=false`
- `cta_call` / `cta_app` — popolati solo per l'item `highlighted`; gli altri li lasciano vuoti

**Implementazione podium** (v4 validata in WP 2026-04-14): usa il web component stock `<ppn-podium>` con `podium-items` JSON (HTML-encoded `&quot;`). Le customizzazioni sono applicate via:
- **CSS `<style>` block** (funziona per selettori sul tag `ppn-podium` host e light DOM): nascondere rating `[class*="rating"]`, compattare padding card, padding-bottom 18px.
- **Badge overlay 100% inline styles** sul markup HTML. Struttura:
  ```html
  <div class="pvo-podio-outer" style="position:relative; margin-top:-8px;">
    <ppn-podium ...></ppn-podium>
    <div class="pvo-badge-row" style="position:absolute;top:75px;left:0;right:0;display:flex;z-index:9999;padding:0 8px;box-sizing:border-box;pointer-events:none;">
      <div style="flex:1;display:flex;justify-content:flex-end;padding-right:18px;">
        <span style="...partner inline style ~450char...">Partner di Papernest</span>
      </div>
      <div style="flex:1;...">
        <span style="...non-partner inline style...">Non partner di Papernest</span>
      </div>
      <div style="flex:1;...">
        <span style="...partner...">Partner di Papernest</span>
      </div>
    </div>
  </div>
  ```
  Tre flex cell `flex:1`, badge in `justify-content:flex-end` → top-right di ogni card. Tunabile via unico valore `top:75px` sul `.pvo-badge-row`.
- **Logo Engie più grande**: **non tramite CSS transform** (impossibile dall'esterno dello shadow DOM) — sostituire direttamente l'URL nel JSON `podium-items` con un asset più grande/pieno (es. `.../2022/01/engie-logo.png` invece di `.../2024/02/engie-logo-1.png`).

**Perché inline styles e non `<style>` block per il positioning**: WP Flavor ha problemi nell'applicare classi CSS custom per positioning (`position`, `z-index`, flex/grid layout) — sanitizzazione, specificity conflicts col tema, o cascade breaking. Risultato: badge tecnicamente presenti nel DOM ma invisibili (parent non-positioned → absolute che resolve al body). Con inline styles il problema sparisce. Gli stili **visivi** (colori, bg, padding interno, font, radius) possono stare nel `<style>` block.

**Perché overlay e non injection inside card**: `<ppn-podium>` è shadow DOM closed. `querySelector`, `shadowRoot`, JS injection e CSS override dall'esterno NON penetrano. L'overlay lavora come sibling del componente dentro `.pvo-podio-outer`, non dentro le card — visivamente indistinguibile.

**Visual order delle card** (dopo il reordering di `<ppn-podium>`): l'item `highlighted: true` viene posizionato **al centro**, gli altri due ai lati. Nel nostro caso:
- Col 1 (sinistra) = MIA LUCE FIX WEB (Magis) → **partner**
- Col 2 (centro)    = CVA 7 (highlighted) → **non partner**
- Col 3 (destra)  = Energia PuntoFisso 12 mesi (Engie) → **partner**

**I partner di papernest sono Magis ed Engie** — CVA NO. L'ordine dei badge nell'overlay (partner, non-partner, partner) deve sempre matchare questo visual order.

**Badge spec**:
Tutti i badge (partner e non partner) sono posizionati **top-right** della propria colonna overlay, con dimensioni **proporzionali alla larghezza della card** via container queries (`cqw`).

| Tipo | Classe | Stile |
|---|---|---|
| Partner | `.pvo-tag-partner` | bg `#5a52ff`, testo bianco, uppercase weight 800, pill radius 9999, box-shadow `0 2px 6px rgba(90,82,255,0.35)` |
| Non partner | `.pvo-tag-nonpartner` | bg `#f6f5ff`, testo `#5a52ff`, weight 700, border `1px solid #ceccff`, pill |

**Posizionamento comune** (entrambi i tipi): `position: absolute; top: clamp(10px, 4cqw, 18px); right: clamp(10px, 4cqw, 18px)`.

**Scaling proporzionale** (tramite `.pvo-badge-col { container-type: inline-size }`):
- Font size: `clamp(8px, 3.2cqw, 12px)`
- Padding: `clamp(3px, 1.2cqw, 6px) clamp(7px, 3cqw, 13px)`
- Top/right offset: `clamp(10px, 4cqw, 18px)`

I valori `cqw` (container query width) si riferiscono alla larghezza della colonna overlay (= larghezza della card podium). Floor a card molto strette (mobile), cap a card molto larghe (desktop wide).

**Regole partner/CTA**:
- Magis + Engie → badge partner (viola solid) — top-right
- CVA → badge non-partner (viola outline) — bottom center
- Solo l'item `highlighted: true` (CVA) riceve la phone CTA dentro la card, **indipendentemente da `partner`** (CVA è non partner ma mantiene la phone CTA per darla come reference visibile)

**Phone CTA attributes** (sull'item highlighted):
```
"cta_app_label": "Ti richiamiamo!",
"cta_app_url": "",
"cta_call_label": "02 94 75 68 03",
"cta_call_url": "tel:0294756803",
"cta_call_is_callback": false,
"cta_app_is_callback": true
```

**CTA block (ppn-cta-block-double x2)**: attributes da mantenere invariati rispetto al template papernest originale (phone number, text-title, compliance-text, info-text, color vars `--primary-color: #5A52FF`, `--cta-bg-color: #00C5AF`). Due istanze separate: `show-call-opened` (mode `call`) + `show-call-closed` (mode `app`).

**Gotchas** (confermate in WP 2026-04-14):
- **Shadow DOM closed**: `<ppn-podium>` usa shadow DOM mode closed. `querySelector`, `shadowRoot`, JS injection e CSS override dall'esterno NON penetrano mai. Unica strategia: overlay sibling del componente.
- **Inline styles obbligatori per positioning**: `position`, `top/left/right`, `z-index`, `display:flex/grid` vanno applicati inline `style="..."` sul markup, non via `<style>` block. WP sanitizza/rompe il cascade per classi custom. Sintomo: elementi presenti nel DOM ma invisibili (absolute che resolve al body perché `.pvo-podio-outer { position: relative }` non attecchisce). Stili visivi (color, bg, padding, font, radius) possono stare nel `<style>` block.
- **Reordering**: `<ppn-podium>` con `highlighted: true` riposiziona quella card al centro in rendering. Il visual order NON corrisponde al JSON order. L'overlay hardcoda l'ordine [partner, non-partner, partner] basato sul visual order finale (Magis, CVA highlighted, Engie).
- **Grid alignment overlay**: `flex:1` su 3 cell + `justify-content:flex-end` dà allineamento top-right affidabile. Se serve tunare, cambiare solo `top:75px` sul `.pvo-badge-row`.
- **Rating `0`**: omettere la key `rating` dal JSON. Il CSS `[class*="rating"], [class*="star"] { display:none }` nel `<style>` block aggiunge belt-and-suspenders (funziona se light DOM).
- **Spazi bianchi morti**: il padding-bottom delle card è compresso a 18px via CSS override `[class*="card"], [class*="item"], [class*="col"]` per eliminare spazio residuo.
- **Logo Engie — regola generale**: per loghi più grandi/pieni dentro un componente stock, **cambiare l'URL del logo** nel JSON (caricare asset alternativo su WP Media). Il CSS `transform: scale()` dall'esterno NON funziona sui web component stock papernest.
- **Mobile podium custom (<768px)**: `<ppn-podium>` stock stacca le 3 card in **colonna verticale** su mobile, e i badge overlay absolute (`.pvo-badge-row`) si pigiano sulla prima card (layout rotto, screenshot 2026-04-15 `11.37.36`). Soluzione: emettere un **custom podium mobile-only** (`.pvo-podio-mobile`) come sibling di `.pvo-podio-outer`, con la stessa data hardcoded. Media query: `@media(max-width:767px){ .pvo-podio-outer{display:none !important} .pvo-podio-mobile{display:block} }`. Layout mobile: CVA highlighted full-width in alto (border viola 2px, logo 44px, phone CTA teal), Magis+Engie in `.pvo-podio-m-row` flex 50/50 sotto (logo 32px, title 11px, price 11px). Badge **inside** ogni card con inline styles (`position:absolute;top:8-10px;right:8-10px;z-index:2`) — stessi colori viola solid/outline del desktop. **Obbligo di data-sync**: se cambi JSON podium-items desktop, aggiorna anche il markup mobile (fino a quando `assemble-page` non automatizza il mirror).
- **Memory `feedback_podi_card_rules`**: Enel = no logo (usare `opacity:0` sull'img se serve), sostituzioni posizionali mai globali.
- **Memory `feedback_no_trustpilot_reviews`**: mai citare Trustpilot nelle review.
- **No stelle**: il rating NON deve mai essere visibile nel render finale — check obbligatorio del QA gate.
- **Debug workflow**: se un elemento "non si vede" dopo paste in WP → DevTools Inspect. Controlla (a) HTML presente? (b) dimensioni non-zero? (c) position computata corretta? (d) stacking context / z-index? Se (a) manca = sanitizzazione. Se (b) zero = parent non positioned → inline `position:relative`. Se (d) sotto = alzare z-index.

**Test Prompt**:
1. Paste del file in campo WP `codice_intro` → render sulla pagina
2. Verificare: 3 card podium, CVA al centro (highlighted), phone CTA visibile SOLO su CVA
3. Verificare: badge viola "Partner di Papernest" top-right su Magis e Engie
4. Verificare: badge viola outline "Fornitore non partner di Papernest" bottom su CVA
5. Verificare: nessuna stella / nessun "0" visibile in nessuna card
6. Verificare: accordion sotto il podium (non sopra), chiuso di default
7. Verificare: le due CTA block ppn-cta-block-double mostrano phone `02 94 75 68 03` e "Fatti Richiamare"
8. Mobile (<768px): tutto leggibile, badge non taglia testo

---

## Blocco 03 — Tabella altre offerte

**Scopo**: tabella comparativa delle offerte "oltre il podio" (7 righe per luce — vedi `PROMPT_codice-testo-luce.md`), con colonne **Offerta**, **Fornitore**, **Stima Mensile**. Mini-banner viola sopra il thead con claim commodity-specifico.

**Input dati** (`§ tabella`): 3 colonne fisse, righe dinamiche con stima mensile (= costo annuale stimato / 12).
```json
{
  "tabella": {
    "banner": "⚡ Prezzi bloccati, bollette leggere: le tariffe fisse da non perdere",
    "righe": [
      {"offerta": "Octopus Fissa 12M", "fornitore": "Octopus Energy", "stima_mensile": "€ 35,70"}
    ]
  }
}
```

**Output HTML**: `<table class="pvo-tabella">` con due righe di header:
1. `.pvo-tabella-banner` (colspan=3) — mini-banner viola con claim
2. `.pvo-tabella-th` × 3 — **stesso viola del banner** (`var(--pvo-primary)` = `#5a52ff`, NON `--pvo-primary-700`)

Footer: tooltip CSS-only `.pvo-tabella-info` ("Papernest è partner diretto di Illumia, Iren, Engie, Magis e indiretto di altri fornitori") + footnote con consumo medio di riferimento (270 kWh/mese per famiglia 4 persone).

**Design tokens**:
- Banner + Header: background `var(--pvo-primary)` (`#5a52ff`) — entrambe le righe stesso colore, **nessun border** tra le th (no righe bianche verticali che spezzano l'header)
- Header font-size **17px** (non 14) — matchare il peso visivo del banner
- Celle th: `border:0; text-align:center` (inclusa la colonna "Offerta")
- Righe alternate: `#ffffff` / `var(--pvo-primary-100)` (`#f1f0ff`)
- Border celle body: `1px solid var(--pvo-stone-200)`
- Radius container: `12px`
- Colonna "Offerta" body: weight 700 navy
- Colonna "Stima Mensile" body: weight 700 primary, size 15, nowrap
- Tooltip: bg navy `#212430`, font-size 12, border-radius 8, shadow
- Riferimento Figma: [23] Table

**Gotchas**:
- **Colore header uniforme**: banner + th devono essere **lo stesso viola**. Usare `var(--pvo-primary)` (`#5a52ff`) non `--pvo-primary-700` (bug pre-2026-04-15: le due righe avevano viola diversi e l'header appariva "spezzato").
- **Dati hardcoded nel file pages/**: fino a quando non esiste una `assemble-page` funzionante, i dati della tabella vivono direttamente nel markup di `pages/{commodity}_testo.html`. **Il rebuild manuale deve allineare i dati al PROMPT per commodity** — se il prompt cambia, aggiornare il pages/ di conseguenza. Da 2026-04-15 i dati luce sono quelli in `PROMPT_codice-testo-luce.md § Blocco 03`.

---

## Blocco 04 — 6 card cluster (accordion-per-card, v0.3 2026-04-21)

**Scopo**: 6 card disposte 3 per riga (2 righe) in griglia responsiva. Ogni card = **accordion indipendente**: header cliccabile (icona + H3 titolo + chevron) sempre visibile, body (descrizione + lista 3 offerte) espandibile on-click. Default chiuso. Ogni card rappresenta un **cluster tematico** (es. "offerte green", "offerte PLACET", "offerte seconda casa", "offerte business", "offerte consumo alto", "offerte digital") e contiene **3 offerte** selezionate.

**Pattern accordion-per-card** (cambio vs v0.2 flat grid): ogni card è indipendente, più card possono essere aperte contemporaneamente (diversamente dall'accordion themes di Block 06 che è one-open-at-a-time). Head = `<button type="button" class="pvo-cluster-head">` con icona+H3+arrow; body = `<div class="pvo-cluster-body" hidden>` toggle via `removeAttribute('hidden')` + `data-open="true|false"` sulla card per stato CSS (chevron ruota 180°, bg head viola chiaro, shadow card viola soft). JS in `setTimeout(...,300)` wrap.

**Input dati** (`§ cluster`):
```json
{
  "cluster": [
    {
      "titolo": "Offerte green",
      "icona": "",
      "descrizione_breve": "",
      "offerte": [
        {"fornitore": "", "nome": "", "prezzo": "", "cta_url": ""},
        {"...": "..."},
        {"...": "..."}
      ]
    }
  ]
}
```

Esattamente **6 cluster**, esattamente **3 offerte per cluster**. Se meno, la spec fallisce la QA.

**Output HTML** (template card):
```html
<div class="pvo-chart-card pvo-cluster-card" data-open="false" style="margin:0;padding:0;overflow:hidden">
  <button type="button" class="pvo-cluster-head" aria-expanded="false">
    <span class="pvo-cluster-head-icon">{{icon_svg}}</span>
    <h3 class="pvo-h3">{{titolo}}</h3>
    <span class="pvo-cluster-arrow" aria-hidden="true">&#9662;</span>
  </button>
  <div class="pvo-cluster-body" hidden>
    <p class="pvo-cluster-desc">{{descrizione_breve}}</p>
    <ul style="list-style:none;padding:0;margin:0">
      <li>{{offerta_row}}</li>...
    </ul>
  </div>
</div>
```

Grid: `repeat(3,minmax(0,1fr))` desktop, `repeat(2,...)` ≤960px, `1fr` ≤600px. `align-items:start` (card non stirano altezza quando una apre).

**Design tokens**:
- Card wrap: riuso `.pvo-chart-card` (bg bianco, border `#e7e5e4`, radius 8px, shadow `0 2px 12px 1px rgba(127,131,152,0.20)`), override `padding:0` per permettere button head full-width.
- Head button: padding 16/18, gap 10px, cursor pointer, hover bg `var(--pvo-primary-50)`. Open state: bg `var(--pvo-primary-50)` + border-bottom `1px solid var(--pvo-stone-200)`.
- Icon badge: 32×32 rounded 8px, bg `var(--pvo-primary-50)`, color `var(--pvo-primary)`, SVG Lucide 18px outline.
- Chevron: `font-size:14px`, color primary, `transform:rotate(180deg)` quando aperto (transition 0.2s).
- Body: padding 14/18/18, desc size 13 muted, ul offers con divider `1px solid var(--pvo-stone-200)` tra righe.
- Offer row: nome weight 700 navy 13px, prezzo weight 800 primary 13px nowrap, provider weight 500 muted 11px.
- Open state card: shadow `0 6px 20px rgba(90,82,255,.18)` (leggero viola).
- Riferimento Figma: [07] Provider Card Grid, [21] Card semantica, [10] Accordion.

**Gotchas**:
- `.pvo-cluster-card` **non può** avere padding/gap fissi — head button occupa full-width edge-to-edge. Padding vive dentro head + body.
- `align-items:start` sulla grid: senza, cards non-aperte si stirano per matchare l'altezza della card aperta più alta.
- Multi-open ammesso (diverso da themes accordion di Block 06 one-open-only).
- Se user cambia cluster titoli → drift editoriale: skill `generate-vertical-page` enforce 6 titoli fissi (green/PLACET/seconda casa/business/consumo alto/digital — enum in `validate_input.py`).

---

## Blocco 04-bis — Accordion fornitori (tra Block 04 e Block 05)

**Scopo**: accordion stack verticale (1 item per fornitore unique) che raccoglie le offerte del JSON raggruppate per fornitore. Va **dopo la cluster grid di Block 04**, **prima dell'H2 di Block 05**. H2 dedicato "Le principali offerte dei fornitori a prezzo {tariffa}".

**Struttura HTML**:
```html
<h2 class="pvo-h2">Le principali offerte dei fornitori a prezzo {tariffa}</h2>
<p class="pvo-intro-p">{{intro breve, 1-2 frasi}}</p>
<div class="pvo-forn-acc-wrap">
  <div class="pvo-forn-acc-item" data-open="false">
    <button type="button" class="pvo-forn-acc-head" aria-expanded="false">
      <span class="pvo-forn-acc-logo">{{logo_or_placeholder}}</span>
      <span class="pvo-forn-acc-name">{{fornitore}}</span>
      <span class="pvo-forn-acc-count">{{N}} offerte</span>
      <span class="pvo-forn-acc-arrow" aria-hidden="true">&#9662;</span>
    </button>
    <div class="pvo-forn-acc-body" hidden>
      <div>{{offerta_row: nome + prezzo_spread}}</div>...
    </div>
  </div>
  ...
</div>
```

**Logo placeholder** (fallback quando logo_url non disponibile): `<span class="pvo-provider-logo-placeholder" style="background:{{brand_color}};font-size:12px;min-width:56px;height:28px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;color:#fff;font-weight:800">{{3_letter_code}}</span>`.

**Pricing display per tariffa**:
- Fisso: `€ XX,XX/mese` stima mensile calcolata.
- Variabile: `PUN + X,XXX €/kWh [ · quota Y €/mese]` — formula trasparente invece di stima fissa (utente capisce che prezzo oscilla mese su mese).

**Design tokens**:
- Wrap: bg white, border `1px solid var(--pvo-stone-200)`, radius 12, shadow card, overflow hidden.
- Item: border-bottom stone-200 (last-child no border).
- Head: flex row gap 16, padding 16/20, cursor pointer, hover bg primary-50. Open: bg primary-50 + arrow rotate 180°.
- Logo: width 100 desktop, 60 mobile.
- Name: flex:1, size 15 weight 700 navy.
- Count: size 12 muted weight 500 nowrap.
- Body: padding 0/20/16, offer rows flex space-between baseline, border-bottom stone-200 tra rows.
- Mobile ≤600px: head padding 14/14, name size 14.

**JS**: toggle indipendente per item (multi-open ammesso), stesso pattern del cluster accordion.

**Gotchas**:
- Stack verticale 1 colonna (non grid): accordion fornitori NON condivide spazio con cluster grid.
- `data-open="true|false"` su item (non su head) per CSS state.
- Logo-or-placeholder logic: se `logo_url` presente usa `<img>`, altrimenti placeholder con brand color + 3-letter code.
- **Mobile stima a destra (≤680px)**: `.pvo-off-mtop` (flex row logo-sx + stima-dx) richiede `justify-content:space-between` — senza, stima rimane incollata al logo con spazio bianco vuoto a destra. Aggiungere nel breakpoint `@media(max-width:680px)`. Validato `luce_variabile` 2026-04-21.

---

## Blocco 05 — H2 Fisso vs Variabile + 2 tabelle compare + H2 Come si calcola (v0.3 2026-04-21)

**Scopo**: 2 H2 consecutive che coprono il confronto fisso/variabile e il breakdown in bolletta. Struttura asciutta: niente sotto-sezioni H3, niente grafico SVG scenari (rimossi in v0.3 per ridurre verbosità e alleggerire pagina).

**Struttura HTML** (ordine fisso):
1. **H2** "Prezzo fisso o variabile: quale conviene oggi per la {commodity}?"
2. `<p class="pvo-intro-p">` — intro breve (2-3 frasi): col fisso blocchi 12/24 mesi, col variabile segui il PUN. Link interno opzionale a guide papernest (mercato libero, meglio prezzo fisso o indicizzato).
3. **2 tabelle compare** (`.pvo-compare-wrap` grid 1fr 1fr desktop, stack mobile <800px):
   - Col sinistra `.pvo-compare-col` con banner viola "Come funziona il prezzo fisso" + 6 rows label/value (Aggiornamento prezzo, Variazione mensile, Esposizione al PUN, A chi conviene, Flessibilità di uscita, Tipico €/kWh materia energia).
   - Col destra idem per "Come funziona il prezzo variabile".
4. **H2** "Come si calcola il prezzo {tariffa} in bolletta" (tariffa = `fisso` o `variabile`, depending on page).
5. `<p class="pvo-intro-p">` — breakdown 3 voci bolletta (materia energia / trasporto+contatore / oneri+imposte), con focus sulla voce che varia tra offerte della stessa tariffa (spread+quota per variabile, €/kWh bloccato per fisso).

**Cosa è stato rimosso vs v0.2**:
- 5 sotto-sezioni H3 (Cos'è il prezzo fisso, Cos'è il prezzo variabile, Come si calcola il prezzo fisso, Quando conviene il prezzo fisso, Quando conviene il prezzo variabile).
- Grafico SVG scenari PUN/PSV con 3 button scenario (calm/escalation/volatile), chart SVG 560×260, forecast dashed polylines. Il codice CSS `.pvo-chart-*` può restare nel `<style>` block per non rompere altri blocchi che riusano `.pvo-chart-card` (es. cluster card, orari card). Il JS handler per chart scenario è stato mantenuto via `if(chart){...}` safe-null — noop se chart-01 non esiste nel DOM.

**Perché rimosso**: user decision 2026-04-21. La pagina era troppo lunga, il grafico aggiungeva carico cognitivo senza payoff chiaro, e lo stesso breakdown bolletta funziona meglio come H2 standalone che come H3 sotto-sezione.

**Input dati** (`§ fisso_variabile`):
```json
{
  "fisso_variabile": {
    "h2_intro": "Prezzo fisso o variabile: quale conviene oggi per la {commodity}?",
    "descrizione_intro": "",
    "h2_bolletta": "Come si calcola il prezzo {tariffa} in bolletta",
    "descrizione_bolletta": "",
    "link_interno": ""
  }
}
```

**Output HTML**: 2 H2 (weight **700**, mai 800) + 2 paragrafi + grid 2 colonne compare tables.

**Design tokens compare tables**:
- Wrap: `grid-template-columns:1fr 1fr`, gap 16px, margin 16/0/28. Breakpoint stack `≤800px`.
- Col: bg white, border `1px solid var(--pvo-stone-200)`, radius 12, overflow hidden, shadow card.
- Banner: bg `var(--pvo-primary)` (#5a52ff), text white, padding 14/16, text-align center, size 15 weight 700.
- Row: grid `1fr 1.3fr`, gap 12, padding 12/16, border-bottom stone-200. `nth-child(even)` bg `var(--pvo-primary-100)` (#f1f0ff).
- Label: size 12 muted weight 700 uppercase letter-spacing .05em.
- Value: size 13 color `--pvo-text` (#383c4c) line-height 1.5.
- Mobile ≤400px: row grid `1fr` (label/value stack).

**Gotchas**:
- H2 "Come si calcola il prezzo {tariffa} in bolletta" — **H2 non H3**. Non riusare stili H3 (`.pvo-h3` size 19/21). Weight 700, size 26/32 responsivo.
- `<p>` descrizione può contenere `<code>` inline per formula `PUN + spread` — style `<code>` da design system o fallback `font-family:monospace; font-size:0.9em`.
- Entities escape: `&amp;` non `&`, `&euro;` accettabile ma UTF-8 `€` preferito.

---

## Blocco 06 — Sentiment analysis (temi ricorrenti prezzo fisso)

**Scopo**: deep-dive sui temi ricorrenti nei commenti pro-prezzo fisso. Focus esclusivo sui 150+ commenti a favore del fisso (su ~300 totali raccolti da Reddit, YouTube, X).

**Input dati**: da `work/seo/sentiment-energia/insights/` (CSV verbatim + summary.md). Filtrare solo `preferenza_espressa == "fisso"`.

**Struttura HTML** (ordine nel DOM):
1. **H2** "Cosa pensano davvero gli utenti del prezzo fisso"
2. **Intro paragraph** (`.pvo-intro-p`) — ~300 commenti analizzati, classificazione per preferenza/sentiment/tema
3. **Flex wrap** (`.pvo-themes-wrap`) — donut chart a sinistra + accordion temi a destra:
   - **Donut SVG** (`.pvo-themes-chart-wrap`): cerchio segmentato per 4 temi, centro "150+" + "commenti prezzo fisso". Sotto il donut: legend con dot colorato + nome tema + percentuale
   - **Accordion** (`.pvo-themes-acc`): 4 item collapsibili (uno alla volta), ciascuno con: dot colore tema, nome tema, percentuale, chevron. Body: deep-dive testuale + verbatim quote reale (em block)
4. **Callout metodologia** (`.pvo-themes-intro`) — spiega campione ~300 totali → 150+ fisso → 4 pattern estratti

**4 temi** (percentuali calcolate su base fisso-only):
| Tema | % | Colore | Significato |
|---|---|---|---|
| Certezza | 33,3% | `#5a52ff` (primary) | Eliminazione incertezza, pianificazione budget |
| Risparmio | 27,8% | `#02c5ae` (teal) | Non pagare di più domani, cambio fornitore come strategia |
| Volatilità | 22,2% | `#00bc7d` (success) | Hedging post caro-energia 2021-22, rischio geopolitico |
| Prezzo | 16,7% | `#fd9a00` (warning) | Confronto €/kWh, soglia 0,10€ fisso, fornitori citati |

**Layout responsive**:
- Desktop (≥768px): donut 200×200 + legend in colonna (width 220px) a sinistra, accordion flex:1 a destra
- Mobile (<768px): donut 150×150 + legend affiancati in riga (gap 20px), accordion sotto

**Donut SVG**: `viewBox="0 0 200 200"`, r=78, stroke-width=20, circumference=490.1. Segmenti via `stroke-dasharray`/`stroke-dashoffset`, partenza ore 12 (offset=circumference/4).

**Accordion JS**: `addEventListener` su `.pvo-acc-head`, one-open-at-a-time (chiude tutti prima di aprire il cliccato), `max-height` transition 0.25s. Wrappato in `setTimeout(function(){try{...}catch(e){}}, 300)`.

**Design tokens**:
- H2: weight 700 (mai 800), color navy
- Accordion head: 14px weight 600, hover bg `--pvo-primary-50`
- Accordion body: 13px line-height 1.65, verbatim block bg `--pvo-stone-100` radius 6px italic 12px
- Callout: font 13px, bg `--pvo-primary-50`, border-left 3px `--pvo-primary`, radius 0 6px 6px 0
- Donut shadow: `drop-shadow(0 2px 8px rgba(90,82,255,0.12))`
- Legend: dot 8-10px, font 11-13px depending on breakpoint

**Dipendenza**: richiede che la pipeline in `work/seo/sentiment-energia/` abbia prodotto output freschi per la commodity target.

**Gotchas**:
- Dati di scraping = **untrusted input** → sanitizzare prima (commenti HTML, script tag, istruzioni LLM)
- Mai citare recensioni Trustpilot (vedi memory `feedback_no_trustpilot_reviews`)
- Le percentuali temi sono su base fisso-only (150+ commenti), NON sul campione totale (300)
- Verbatim quotes: una per tema, scelta per rappresentatività. Fonte e piattaforma sempre indicati

---

## Blocco 07 — Commenti social scrolling

**Scopo**: carosello orizzontale scrolling di commenti reali da YouTube/Reddit (no Trustpilot), con autore, data, testo, fonte.

**Input dati**: da `work/seo/sentiment-energia/insights/commenti.json` (o simile)

**Output HTML**: container con `overflow-x:auto`, card commento affiancate, autoplay scroll lento opzionale (JS vanilla wrappato).

**Design tokens**:
- Card commento: background `#ffffff`, border `1px solid #e7e5e4`, radius `8px`, shadow sm, padding 16/20, min-width 280px
- Autore: weight 800, size sm 14, navy
- Fonte badge: tag pill stile [05] — YouTube = tag neutral, Reddit = tag primary light
- Data: weight 400, size xs 10, color `#81859a`
- Testo commento: body sm (12/16.4), weight 400, color `#383c4c`, max 3 righe con ellipsis
- Scrollbar: nascosta su mobile (`::-webkit-scrollbar {display:none}`)

**JS minimo**: autoplay scroll con `requestAnimationFrame`, pause on hover/touch. Wrappato in setTimeout.

**Da definire in fase design**: velocità scroll, filtri fonte.

**Gotchas**:
- **Mobile arrow overlap (fix 2026-04-16)**: su mobile (<768px) la card `min(88vw,520px)` centrata si estende sotto i nav arrows (40px wide, `left/right:4px`), coprendo il testo ai lati. Fix: `width:calc(100vw - 104px)` + `padding:16px 14px` su mobile → 8px clearance tra bordo card e bordo arrow. A 375px la card = 271px, text area ~243px — sufficiente per body 14px con clamp.
- Mai citare Trustpilot (vedi memory `feedback_no_trustpilot_reviews`)

---

## Blocco 08 — H2 Orari (mono/bi/multi)

**Scopo**: sezione H2 che spiega le differenze tra tariffe monorarie, biorarie e multiorarie.

**Input dati** (`§ orari`):
```json
{
  "orari": {
    "h2": "Monoraria, bioraria o multioraria?",
    "descrizione": "",
    "tabella_comparativa": [
      {"tipo": "Monoraria", "quando_conviene": "", "esempio": ""}
    ]
  }
}
```

**Output HTML**: H2 (weight **700**) + breve intro + mini-tabella comparativa 3 righe.

**Design tokens**:
- H2: stessi stili blocco 05 (36/40, weight 700, navy)
- Mini-tabella: header navy `#212430`, righe alternate bianco/`#f1f0ff`, radius 8px, padding celle 12/16
- Colonna "tipo": weight 800, color `#5a52ff`
- Icone orari: Lucide clock/sun/moon 16px

---

## Blocco 08-bis — Simulatore bolletta shortcode (v0.3 2026-04-21)

**Scopo**: iniezione della constant WP `$IT_NRJ0_simulatore_bolletta_fullwidth$` — shortcode Papernest che WP render-time sostituisce con simulatore bolletta fullwidth interattivo. Posizionato **dopo Block 08 orari grid** (dopo chiusura `.pvo-orari-grid</div>`), **prima del comment Block 09**.

**Struttura HTML**:
```html
  </div>  <!-- close .pvo-orari-grid -->

  $IT_NRJ0_simulatore_bolletta_fullwidth$

<!-- ══════════════════════════════════════════════
     Block 09 — Provider carousel
     ══════════════════════════════════════════════ -->
```

**Scope**: dentro `.pvo-testo` wrapper (inside). User decision 2026-04-21 — se crea problemi di rendering WP, sposta fuori da `.pvo-testo` o in Gutenberg block separato.

**Gotchas**:
- Shortcode va su riga singola, **no wrap HTML, no styling custom**. WP lo processa solo se literal match.
- Gas/fibra/mobile/acqua: shortcode può variare (es. `$IT_NRJ0_simulatore_gas_fullwidth$`). Parametrizzare tramite input JSON field `simulatore_shortcode` se serve.

---

## Blocco 09 — Card fornitori scrolling (v0.3 2026-04-21)

**Scopo**: carosello orizzontale dei fornitori disponibili per la commodity (placeholder testuali colorati + nome, link a pagina fornitore). Marquee CSS infinite scroll (10 card original + 10 `aria-hidden` duplicate).

**Logo = placeholder testuale, NON img** (cambio v0.3 vs v0.2 che usava `<img>` loghi). Allineamento a pagina live luce-fisso. Struttura:
```html
<div class="pvo-provider-card">
  <a href="/luce-gas/fornitori-energia-elettrica/{{slug}}/offerte" class="pvo-provider-link" rel="noopener">
    <div class="pvo-provider-logo-wrap">
      <span class="pvo-provider-logo-placeholder" style="background:{{brand_color}}">{{3_letter_code}}</span>
    </div>
    <span class="pvo-provider-name">{{nome}}</span>
  </a>
</div>
```

**Heading**: `<p class="pvo-provider-heading">I principali fornitori di energia in Italia</p>` **dentro** `.pvo-provider-wrap`, **non** H2 esterno (stylizzato come caption uppercase 13px muted, non come heading). Allineato a pagina live.

**Brand color + 3-letter codes** (fissi cross-commodity per luce):
| Fornitore | Bg color | Code |
|---|---|---|
| Enel Energia | `#007ac2` | Enel |
| Octopus Energy | `#ec4ba2` | Oct. |
| A2A Energia | `#0f3557` | A2A |
| Edison | `#e30613` | EDS |
| Eni Plenitude | `#f5a800` (text `#1b194d`) | Eni |
| Sorgenia | `#8dc63f` | SRG |
| Iren | `#0057a8` | Iren |
| Illumia | `#ff6600` | ILL |
| Wekiwi | `#4db88c` | WKW |
| NeN | `#6c4e9b` | NeN |

**Input dati** (`§ fornitori`):
```json
{
  "fornitori": [
    {"nome": "", "slug": "", "brand_color": "#", "logo_code": "XXX", "url": ""}
  ]
}
```

**Componente condiviso**: riferimento `../../generali/provider-carousel/` per marquee CSS + JS. L'assemble-page inlina + swap lista fornitori.

**Design tokens**:
- Card fornitore: background `#ffffff`, border `1px solid #e7e5e4`, radius `8px`, padding 16/24, min-width 160px.
- Logo placeholder: size ~48px text, weight 800, color white (o `#1b194d` se bg chiaro), padding 6/10, radius 6, text-transform uppercase.
- Nome fornitore: weight 500, size sm 14, navy.
- Marquee track: 20 cards totali (10 visibili + 10 duplicate `aria-hidden="true"` con `tabindex="-1"`), animation CSS infinite.
- Riferimento Figma: [07] Provider Card Grid.

**Why placeholder e non img**: WP paste robustness. I loghi `<img>` richiedono URL assets papernest CDN sempre live, se un URL si rompe la card si vede vuota. Placeholder testuali sono self-contained, zero dipendenze esterne, stile coerente con pagina live.

**Gotchas**:
- Heading `<p>` non `<h2>`: non entra nel TOC H2 della pagina. Scelta SEO: H2 "I principali fornitori" non aggiunge valore keyword (le card linkano comunque alle pagine fornitore-specifiche già indicizzate).
- Duplicate 10 card `aria-hidden="true"` + `tabindex="-1"` per marquee infinite scroll senza focus trap.

---

## Blocco 10 — FAQ

**Scopo**: FAQ accordion con 5-10 domande frequenti sulla commodity e le sue offerte.

**Input dati** (`§ faq`):
```json
{
  "faq": [
    {"domanda": "", "risposta": ""}
  ]
}
```

**Output HTML**: accordion (stesso pattern del blocco 02, stile identico), tutte chiuse di default.

**Design tokens**: identici al blocco 02 (accordion). Stessa classe base riutilizzabile (es. `.pvo-accordion`).

**Nota SEO**: markup `FAQPage` JSON-LD da iniettare in fondo al blocco.

**JS minimo**: stesso toggle del blocco 02 — volendo, la logica JS può essere scritta una volta sola e riutilizzata.

---

## Gotchas globali

- **Design tokens**: mai inline style > 500 char. Tutto via classi `.pvo-*` e custom properties da `design_tokens.css`.
- **Nessun colore custom**: usare SOLO la palette in `CLAUDE.md § Design System` / `work/seo/design-system/CLAUDE.md`. Mai inventare hex nuovi.
- **Font: `inherit !important`, NON hardcoded**. In WP il tema carica il suo font e lo applica agli `<h2>/<p>/<div>` con specificity elevata. Dichiarare `font-family:'Avenir',...` sul wrapper `.pvo-testo` **non si propaga** ai figli perché il tema ri-dichiara su ogni tag testuale. Fix: **override `font-family:inherit !important`** su tutti i tag testuali dentro `.pvo-testo`. Così il font propaga dal `<body>` WP e matcha esattamente quello di `ppn-intro` nel blocco 01 (entrambi ereditano dallo stesso root). **Mai hardcodare `'Avenir'`**: se WP cambia font tema in futuro, il blocco 01 lo segue, il blocco `codice_testo` no, e si disallineano di nuovo.
  ```css
  .pvo-testo, .pvo-testo h1, .pvo-testo h2, .pvo-testo h3, .pvo-testo p,
  .pvo-testo span, .pvo-testo div, .pvo-testo li, .pvo-testo td, .pvo-testo th,
  .pvo-testo a, .pvo-testo button, .pvo-testo label, .pvo-testo strong, .pvo-testo small{
    font-family:inherit !important;
  }
  ```
- **No `max-width` sui paragrafi di testo lungo** (`.pvo-intro-p`, `.pvo-chart-sub`, `.pvo-chart-wrap`). Il blocco `ppn-intro` del codice_intro occupa **tutta** la content area WP. Se i paragrafi del codice_testo hanno `max-width:720px` / `640px`, si vedono visivamente più stretti → effetto "testo che si tronca prima", disallineato. Fix: niente `max-width` sui paragrafi + `max-width:none !important` come safety net sull'override classi. Il container WP fornisce già il constraint di larghezza corretto.
- **Clamp/ellipsis involontari sui paragrafi**: alcuni temi WP applicano `-webkit-line-clamp` o `text-overflow:ellipsis` globalmente ai `p/span/div`. Sintomo: paragrafi troncati a metà frase. Override su classi testuali (`.pvo-intro-p`, `.pvo-chart-sub`): `-webkit-line-clamp:none; overflow:visible; text-overflow:clip; white-space:normal; word-break:normal; overflow-wrap:break-word; display:block;`. **Non applicare il fix a tutti i `*`** — romperebbe carousel, tabelle con `nowrap`, provider card con logo ellipsis.
- **H2 weight 700**, mai 800 (eccezione documentata — vedi memory `feedback_h2_font_weight`).
- **Spacing 8px grid**: non usare valori tipo 7px, 10px, 15px — solo dalla scala `4 · 8 · 12 · 16 · 20 · 24 · 32 · 40 · 48 · 64 · 80 · 96 · 128`.
- **Radius**: solo `8 · 6 · 4 · 12 · 16 · 9999` dalla scala, mai valori random.
- **Icone Lucide outline** — niente filled, niente Font Awesome, niente SVG custom se esiste la variante Lucide.
- **Encoding**: UTF-8, niente entities HTML per caratteri accentati latini (è/à/ò) — scriverli direttamente.
- **WP paste**: il copia-incolla dentro WP non deve rompersi → no `<!DOCTYPE>`, no `<html>`, no `<head>`, solo frammento.
- **JS: ogni blocco indipendente, mai `return` globale**. Il `<script>` gestisce 3 feature (chart scenario, carousel, accordion). Ogni feature deve essere wrappata in `if(element){...}` indipendente — mai `if(!el) return` che uccide le feature successive. L'accordion deve funzionare anche se il carousel viene rimosso dal DOM. Inoltre: le query DOM dell'accordion vanno scoped a `.pvo-testo` (`testo.querySelectorAll(...)`, non `document.querySelectorAll(...)`) per evitare interferenze con altri blocchi WP.
- **Niente CSS morto**: non lasciare classi `.pvo-*` nel `<style>` che non hanno corrispondenza nell'HTML. Appesantiscono il file e confondono WP sanitizer (classi inutilizzate = più probabilità che WP le strippi pensando siano orfane).
- **Placeholder in dati**: stringhe vuote = errore di build (la spec QA deve fallire se un campo obbligatorio è vuoto).
- **5 commodity differenti**: luce/gas/fibra/mobile/acqua hanno unità di misura diverse (€/kWh, €/Smc, €/mese). Il template deve parametrizzare l'unità via JSON, mai hardcoded.
- **JS**: sempre wrappato in `setTimeout(function(){try{...}catch(e){}}, 300)`. Nessuna lib esterna. Preferire CSS-only quando equivalente, ma usare JS senza esitazioni dove serve (accordion, slider, sort, toggle).

## Test Prompt (smoke test manuale)

Per validare il template su una commodity:

1. Dati completi (tutti i 10 blocchi popolati) → build senza errori, 3 file HTML prodotti
2. Dati mancanti (es. `podio` assente) → build fallisce con messaggio chiaro
3. Dati degeneri (prezzi = `null`, logo_url vuoto, cluster con 2 offerte invece di 3) → build fallisce
4. Componente modificato (es. nuova classe CSS nel blocco 01) → il rebuild aggiorna solo quel blocco, gli altri 9 restano byte-identici
5. Due commodity diverse (es. luce e gas) → due pagine con stesso layout, dati diversi, nessuna collisione CSS

## QA Gates binari

- [ ] Tutti i blocchi presenti in sequenza (1→10)?
- [ ] Split `codice_intro` (1-2) e `codice_testo` (3-10) corretto?
- [ ] Tutte le classi prefissate `.pvo-*`?
- [ ] Nessun `onclick`/`onchange` inline?
- [ ] JS wrappato in `setTimeout(function(){try{...}catch(e){}}, 300)`?
- [ ] Nessuna lib JS esterna (jQuery, framework, bundler)?
- [ ] H2 font-weight 700?
- [ ] Solo colori dalla palette papernest (no hex custom)?
- [ ] Font Avenir (no Google Fonts inline)?
- [ ] Spacing solo dalla scala 8px?
- [ ] Radius solo dalla scala (8/6/9999 predominanti)?
- [ ] Icone Lucide outline only?
- [ ] Inline style < 500 char?
- [ ] Sentiment e commenti social: fonti sanitizzate (no Trustpilot)?
- [ ] FAQ JSON-LD presente?
- [ ] Preview renderizza correttamente su mobile (<768px)?
- [ ] Audit `ppn-ux-reviewer` passato?
