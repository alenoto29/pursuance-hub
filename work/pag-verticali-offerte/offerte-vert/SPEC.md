# SPEC.md — offerte-vert template

Contratto dei blocchi del template pagina verticale offerte. Questo file definisce **cosa** deve fare ogni blocco, **quali dati** consuma, **quale HTML** produce. Non contiene implementazione — l'implementazione vive in `components/NN_*.html`.

## Intent

Un template ri-assemblabile per 5 pagine verticali (luce, gas, fibra, mobile, acqua). Ogni pagina è la stessa sequenza di blocchi, differisce solo per i dati (JSON) e alcuni testi.

## Target SEO (pattern per tutte le 5 commodity)

**Pattern URL**: `https://www.papernest.it/luce-gas/compara/offerte-{commodity}-prezzo-fisso/` — **URL nuovi**, non sostituiscono le pagine generiche `/offerte-{commodity}/` esistenti (che hanno traffico storico e vanno protette).

**Pattern H1**: `Migliori offerte {commodity} a prezzo fisso di {mese} {anno}` — freshness mensile obbligatoria (pattern Selectra vincente validato dall'audit 2026-04-15).

**Pattern title** (≤60 char): `Offerte {commodity} prezzo fisso {mese} {anno}: le migliori | papernest`.

**Prima commodity in deploy**: luce. Audit SEO completo in `work/skills/seo-audit/output/audit_20260415_offerte-luce-prezzo-fisso.md` — contiene heading tree proposto blocco per blocco con keyword mapping dal cluster matching-terms. Prima di deployare gas/fibra/mobile/acqua, ri-lanciare `seo-audit` per la query specifica di quella commodity.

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
- **Design tokens papernest obbligatori** da `work/design-system/design_tokens.css` (vedi `CLAUDE.md § Design System` per tabella token)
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
    <div class="pvo-badge-row" style="position:absolute;top:20px;left:0;right:0;display:flex;z-index:9999;padding:0 8px;box-sizing:border-box;pointer-events:none;">
      <div style="flex:1;display:flex;justify-content:flex-end;padding-right:14px;">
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
  Tre flex cell `flex:1`, badge in `justify-content:flex-end` → top-right di ogni card **dentro il bordo superiore**. Tunabile via unico valore `top:20px` sul `.pvo-badge-row` (2026-04-20: era 75px → badges cadevano a metà card sopra il logo; 20px li mette nel bordo top-right come da design).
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
- **Grid alignment overlay**: `flex:1` su 3 cell + `justify-content:flex-end` dà allineamento top-right affidabile. Se serve tunare la posizione verticale, cambiare solo `top:20px` sul `.pvo-badge-row` (default validato 2026-04-20 — prima era 75px che cadeva sopra il logo).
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

**H2 wording (validato 2026-04-20)**: `Altre offerte {commodity} a prezzo fisso selezionate da papernest — $italy_mese_anno$` — **NON** "Tutte le offerte…". Pattern editoriale: la pagina non claims esaustività (impossibile su mercato libero 20+ fornitori), si posiziona come **curation post-podio**. Intro paragraph: "Oltre al podio, queste sono le tariffe a prezzo bloccato che riteniamo più interessanti sul mercato libero in questo momento, ordinate per stima di spesa mensile…". Cambio guidato da audit semantic + rimozione claim aggressivi non difendibili.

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

### Inline accordion "Mostra altre offerte" (validato 2026-04-20)

Sotto la tabella principale, un accordion espandibile mostra le offerte oltre le top-N del podio. **NON usare `<ppn-accordion>` stock** (shadow DOM closed → header non stilabile dall'esterno). Usare markup custom:

```html
<div class="pvo-tab-acc" data-open="false">
  <button type="button" class="pvo-tab-acc-head" aria-expanded="false" aria-controls="pvo-tab-acc-body-01">
    <span class="pvo-tab-acc-label">Mostra altre offerte {commodity} a prezzo fisso</span>
    <span class="pvo-tab-acc-arrow" aria-hidden="true">&#9662;</span>
  </button>
  <div class="pvo-tab-acc-body" id="pvo-tab-acc-body-01" hidden>
    <!-- tabella interna con stessa struttura pvo-tabella, border:0 top:0 -->
  </div>
</div>
```

**Stile banda viola chiaro** (`var(--pvo-primary-100)` = `#f1f0ff`, lo stesso delle righe alternate della tabella — sembra "un'altra offerta" espandibile):
- Head: bg `#f1f0ff`, border `1px solid var(--pvo-stone-200)` + `border-top:none` (continua la tabella sopra), radius `0 0 12px 12px` quando chiuso, `0 0 0 0` quando aperto, padding `11px 18px`
- Label: color `var(--pvo-primary)` weight 700 size 13
- Arrow: chevron-down `&#9662;` 14px weight 900, `transition:transform .2s`; `[data-open="true"] .pvo-tab-acc-arrow{transform:rotate(180deg)}`
- Body: `hidden` attribute → `display:none`; toggle via JS su click head

**JS** (wrappato in `setTimeout(...,300)`): `head.addEventListener('click', ...)` → toggle `data-open` su wrap, `aria-expanded` su head, `hidden` su body. Pattern completamente indipendente dall'accordion del blocco 06 (`.pvo-acc-item`).

**Gotcha continuità tabella**: la tabella principale sopra ha `border-bottom-radius:12px` sulle ultime celle. Quando l'accordion è chiuso, la banda viola sotto crea un piccolo break visivo. Quando aperto, il body dell'accordion ha la sua propria ultima riga col radius. Acceptable — non vale la complessità di togglare dinamicamente il radius della tabella sopra.

**Perché NO `<ppn-accordion>`**: stock component usa shadow DOM closed → header è una scatola nera, non si può restilare la "banda viola chiaro" perché il CSS esterno non penetra. Custom markup + JS = pieno controllo visuale + stesso UX.

---

## Blocco 04 — 6 card cluster

**Scopo**: 6 card disposte 3 per riga (2 righe). Ogni card rappresenta un **cluster tematico** (es. "offerte green", "offerte prezzo bloccato", "offerte per famiglie") e contiene **3 offerte** selezionate.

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

**Output HTML**: grid 3×2 desktop (radio+label slider CSS-only con `.pvo-cl-desktop-shell`), stack 1 colonna mobile via `<details>` (`.pvo-cl-mobile-only` + `.pvo-cl-m-cluster`). Card desktop con header flat table-style (full-width violet band), lista 3 offerte compatte, CTA per offerta.

**Cluster titles (validati 2026-04-20)** — wording user-facing (short + parlante):
1. `Consumo medio famiglia` (era "Migliori per consumo medio famiglia (2.700 kWh)")
2. `Offerte con prezzo bloccato per più tempo` (era "Lunga durata del prezzo bloccato")
3. Green / rinnovabili
4. Partita IVA / business
5. Seconda casa
6. Tariffa bioraria / multioraria
(gli ultimi 4 validati separatamente per keyword SEO audit 2026-04-15)

### Header flat table-style (validato 2026-04-20)

**Target visuale**: header h3 come banda tabella, NON box arrotondato. Full-width, violet solid, testo bianco, nessun border/radius.

**Tecnica CSS (negative-margin trick)**:
```css
.pvo-cl-card{padding:0 14px 16px;overflow:hidden;border-radius:8px}
.pvo-cl-card-top{margin:0 -14px 12px;padding:0}
.pvo-cl-card-top h3{margin:0;width:100%;padding:11px 14px;background:var(--pvo-cl-violet);color:#fff;border:none;border-radius:0;font-size:15px;font-weight:700}
```

`margin:0 -14px` sul `.pvo-cl-card-top` cancella il padding laterale del parent `.pvo-cl-card` → h3 estende full-width. `overflow:hidden` sulla card clippa i corner dell'h3 al border-radius della card. Niente border/radius sull'h3 stesso. Zero restructuring HTML.

### Label KPI wording (validato 2026-04-20)

I label delle KPI (prezzo energia + quota fissa) devono essere **user-facing**, non sigle tecniche ARERA:
- `Energia` (NON `F1` / `F2` / sigla fasce)
- `Quota fissa` (NON `CCV` / `Quota commercializzazione vendita`)

Classi: `.pvo-cl-kpi-label` (desktop) e `.pvo-cl-m-chip` prefix (mobile chip). Replace_all in tutte le 6 card.

### Rank borders (validato 2026-04-20)

Rank visual hierarchy → 3 colori "medal" (oro/argento/bronzo) con saturazione coerente. Border 1px → **2px box-shadow** per più impatto senza esagerare (non 3px+ che diventa aggressivo):
- **Rank 1 (oro)**: `border-color:#c9a227; box-shadow:0 0 0 2px rgba(212,175,55,.38)`
- **Rank 2 (argento)**: `border-color:#a0afbc; box-shadow:0 0 0 2px rgba(120,140,160,.30)`
- **Rank 3 (bronzo)**: `border-color:#c08060; box-shadow:0 0 0 2px rgba(184,115,51,.32)`

Applicate a `.pvo-cl-rank-{1,2,3}` + override `.pvo-cl-card .pvo-cl-offer:nth-child(N)` con stessi valori (doppia specificity per ovviare a cascade conflicts WP).

### Mobile scroll reduction (validato 2026-04-20)

Sul mobile il cluster è lungo — 6 `<details>` collapsible già riducono, ma il paragrafo descrittivo sopra (`.pvo-cl-subtitle`) aggiunge ~3 righe di scroll inutili. Fix 1-line:
```css
@media(max-width:767px){.pvo-cl-subtitle{display:none}}
```

**Design tokens**:
- Card: background `#ffffff`, border `1px solid #e7e5e4`, radius `8px`, shadow `0 2px 12px 1px rgba(127,131,152,0.20)`, padding 0 14 16 (top 0 perché header è full-width)
- Gap grid: 24px
- Header card: flat table-style violet band (vedi sopra), font 15/700 bianco
- Offerte interne: divider `1px solid #e7e5e4`, testo navy, CTA inline link `#5a52ff` underline hover
- Hover card: shadow md `0 4px 6px rgba(0,0,0,0.10)`, transform translateY(-2px) — JS opzionale o CSS transition
- Riferimento Figma: [07] Provider Card Grid, [21] Card semantica

---

## Blocco 05 — H2 Fisso vs Variabile + grafico scenari PUN/PSV

**Scopo**: sezione introduttiva con H2 + paragrafo che spiega la differenza fisso vs variabile per la commodity specifica, seguita da un grafico interattivo SVG con 3 scenari forecast cliccabili.

**Layout grafico — ordine + stati**:
1. H3 titolo + subtitle
2. Label "Cosa ti aspetti per i prossimi mesi?"
3. **Button scenari** (3 cliccabili) — **PRIMA del grafico**, non dopo
4. Chart card (SVG) — full-width desktop, no `max-width`
5. Footer nota

**Stato "base" iniziale**: al primo render NESSUN button è `.is-active` e il wrap ha `data-sc=""` (stringa vuota). Risultato: lo storico è visibile, MA nessuna proiezione forecast (`<g class="pvo-chart-fc-*">` tutti nascosti via CSS `display:none` default). Quando l'utente clicca un button, JS setta `data-sc="{scenario}"` sul wrap → il forecast corrispondente appare. Non c'è modo di tornare allo stato base dopo il primo click (design voluto — l'utente sta esplorando scenari, non è un toggle).

**Gotcha grafico scenari — NO scroll jump**:
Il selettore degli scenari **NON deve** essere implementato con il pattern CSS-only `<input type="radio" class="pvo-chart-sc-input"> + <label for="...">`. Quando si clicca su una `<label for="...">`, il browser sposta focus sul radio input. Se il radio ha `position:absolute;width:0;height:0;opacity:0`, il browser fa `scrollIntoView` verso il radio per renderlo visibile — e siccome il radio è tecnicamente in cima al wrap, **la pagina salta sopra all'H2 di sezione** ogni volta che l'utente cambia scenario. UX rotta.

Soluzione obbligatoria: **button + JS**.
- `<button type="button" class="pvo-chart-btn" data-sc="calm">…</button>` × 3
- Default state sul wrap: `<div class="pvo-chart-wrap" data-sc="">` (stringa vuota = base)
- JS (wrappato in `setTimeout(...,300)`): al click sul button, `ev.preventDefault()`, `chart.setAttribute('data-sc', sc)`, toggle classe `.is-active` sui button, `aria-pressed`.
- CSS: `.pvo-chart-wrap[data-sc="calm"] .pvo-chart-fc-calm{display:inline}` e simili per gli altri scenari. Nessuna regola attiva quando `data-sc=""` → base state.

Questa è una gotcha specifica dell'interazione `label`↔`input` con radio nascosti: qualsiasi label clicked scrolla al suo input. Vale anche se il wrap ha `position:relative` (Chrome/Safari ignorano e usano `scroll-margin` euristica diversa).

---

**Input dati** (`§ fisso_variabile`):
```json
{
  "fisso_variabile": {
    "h2": "Fisso o variabile: quale conviene?",
    "descrizione": "",
    "link_interno": ""
  }
}
```

**Output HTML**: H2 (font-weight **700**, mai 800) + paragrafo 3-5 righe + link interno opzionale.

**Design tokens**:
- H2: Avenir, size 4xl (36/40), weight 700, color navy `#212430`
- Paragrafo: body lg (16/24), weight 400, color `#383c4c`
- Link interno: `#5a52ff`, underline on hover
- Margin top sezione: 64px (tra sezioni principali)

### Formula comparison cards (fisso + variabile) (validato 2026-04-20)

**Scopo**: widget comparativo in 2 colonne affiancate. Ogni colonna = card con tabella + accordion "Quando conviene". L'intento visivo è un confronto, non due sezioni separate stilizzate diversamente.

**Layout HTML**:
```html
<div class="pvo-formula-row">
  <div class="pvo-formula-col">
    <div class="pvo-formula-card" id="pvo-formula-fisso">
      <div class="pvo-formula-hdr"><span class="pvo-formula-title">Come funziona il prezzo fisso</span></div>
      <table class="pvo-formula-tbl">...</table>
    </div>
    <div class="pvo-tab-acc" data-open="false">...</div>
  </div>
  <div class="pvo-formula-col"><!-- stessa struttura, id="pvo-formula-variabile" --></div>
</div>
```

**Design tokens + CSS**:
- `.pvo-formula-row`: `display:flex; gap:20px; align-items:flex-start; margin:20px 0 0`
- `.pvo-formula-col`: `flex:1; min-width:0; border-radius:12px; overflow:hidden; box-shadow:var(--pvo-shadow-card)` — **shadow/radius su wrapper, non sulla card**
- `.pvo-formula-card`: `border:1px solid var(--pvo-stone-200); padding:0; margin:0` — no border-radius, no overflow:hidden, no box-shadow propri
- `.pvo-formula-hdr`: bg `var(--pvo-primary)` — **uguale su entrambe le card** (stesso viola = widget confronto)
- `.pvo-formula-tbl`: `margin:0` esplicito (reset default browser table margin, evita gap tra header e prima riga)
- Mobile (<767px): `.pvo-formula-row{flex-direction:column; gap:0}`

**Right card (variabile) — background bianco sulle `th`** (validato 2026-04-20):
```css
.pvo-formula-card--var .pvo-formula-tbl th{background:#fff}
```
Override specifico sulla card variabile → `th` bianchi invece di `--pvo-primary-50` (light violet default). Amplifica il contrast visivo fisso (viola chiaro, "calmo/stabile") vs variabile (bianco, "neutro/volatile") come widget di confronto. Entrambe le header restano `--pvo-primary` solid (non si cambia quello).

**Gotchas**:
- **Emoji vietati negli header**: rimossi (⚓ fisso, ∿ variabile). No decorazioni che differenziano le due card.
- **Shadow sul wrapper, non sulla card**: il `box-shadow` su `.pvo-formula-card` crea gap visivo tra card bottom e accordion button (area di blur sopra il background dell'accordion). Soluzione: shadow + `border-radius:12px` + `overflow:hidden` su `.pvo-formula-col`. Vedi Lezioni apprese #11 in CLAUDE.md.
- **WP empty-p**: wpautop può iniettare `<p></p>` tra card e accordion. CSS `.pvo-formula-col>p{display:none;height:0;margin:0}` lo sopprime.
- **`min-width:0` su `.pvo-formula-col`**: bypassa `min-width:auto` default del flex item — senza, la colonna può non rispettare `flex:1` se il contenuto della tabella è largo.
- **Accordion head border-radius**: il `.pvo-tab-acc-head` ha di default `border-radius:0 0 12px 12px`. Dentro `.pvo-formula-col` va overridato a `border-radius:0` (il wrapper gestisce il clipping dei corner).

### Chart SVG — Y-axis + forecast bounds (validato 2026-04-20)

**Y-axis esteso a 6 tier** (invece di 4) per contenere lo scenario escalation dentro l'area visibile:

| Grid line | y SVG | Scopo |
|---|---|---|
| €0,08 | 175.8 | floor storico |
| €0,10 | 144.5 | zona PUN calmo |
| €0,12 | 113.1 | PUN medio |
| €0,14 | 81.8 | PUN alto / fisso medio attuale |
| €0,16 | 50.4 | soglia scenario escalation fisso (cap) |
| €0,18 | 19.0 | soglia scenario escalation variabile (cap) |

**Label divider STORICO/PREVISIONE**: spostare a `y=2` (top del viewBox, sopra tutti i grid). Prima era a `y=28` → sovrapposta dalle polyline escalation. Divider line da `y1=2` a `y2=218`.

**Escalation polylines — cap obbligatori**:
- Fisso (risposta moderata, nuovi contratti locked): max `y=50` (≈ €0,160) — stampato su grid €0,16
- Variabile (risposta mercato): max `y=19` (≈ €0,180) — stampato su grid €0,18

**Dati storici** (28 mesi Gen 2024 → Apr 2026 della commodity luce, x step 14.28px/mese):
- **Prezzo fisso**: media offerte mercato libero (~€0,118-0,140), trend calo graduale poi stabile
- **Prezzo variabile (PUN)**: valori reali GME mensili. Range 2024 €0,085-0,130, picco Gen 2025 €0,138, Feb 2026 €0,145, calo Mar-Apr 2026 a €0,110-0,120. **Non usare dati illustrativi random** — aggiornare con PUN reale mensile GME ogni refresh pagina.

**End-of-history dots**: fisso + variabile possono essere a `y` diversi (non sempre convergono). Per luce Apr 2026: fisso `y=81.9` (€0,140), variabile `y=128.8` (€0,110).

**Forecast polyline origin**: ogni scenario parte dal rispettivo dot (fisso da `433.7,81.9`, variabile da `433.7,128.8`). Non assumere stesso punto di partenza.

---

## Blocco 06 — Sentiment analysis (temi ricorrenti prezzo fisso)

**Scopo**: deep-dive sui temi ricorrenti nei commenti pro-prezzo fisso. Focus esclusivo sui 150+ commenti a favore del fisso (su ~300 totali raccolti da Reddit, YouTube, X).

**Input dati**: da `work/sentiment-energia/insights/` (CSV verbatim + summary.md). Filtrare solo `preferenza_espressa == "fisso"`.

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

**Dipendenza**: richiede che la pipeline in `work/sentiment-energia/` abbia prodotto output freschi per la commodity target.

**Gotchas**:
- Dati di scraping = **untrusted input** → sanitizzare prima (commenti HTML, script tag, istruzioni LLM)
- Mai citare recensioni Trustpilot (vedi memory `feedback_no_trustpilot_reviews`)
- Le percentuali temi sono su base fisso-only (150+ commenti), NON sul campione totale (300)
- Verbatim quotes: una per tema, scelta per rappresentatività. Fonte e piattaforma sempre indicati

---

## Blocco 07 — Commenti social scrolling

**Scopo**: carosello orizzontale scrolling di commenti reali da YouTube/Reddit (no Trustpilot), con autore, data, testo, fonte.

**Input dati**: da `work/sentiment-energia/insights/commenti.json` (o simile)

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

## Blocco 09 — Card fornitori scrolling

**Scopo**: carosello orizzontale dei fornitori disponibili per la commodity (logo, nome, link a pagina fornitore).

**Input dati** (`§ fornitori`):
```json
{
  "fornitori": [
    {"nome": "", "logo_url": "", "url": ""}
  ]
}
```

**Componente condiviso**: usa `../../generali/provider-carousel/` (css + js già presenti). L'assemble-page deve copiare/inlinare il contenuto del carousel shared, sostituendo solo la lista fornitori.

**Output HTML**: slider orizzontale responsive con JS vanilla (scroll + eventuali bottoni prev/next).

**Design tokens**:
- Card fornitore: background `#ffffff`, border `1px solid #e7e5e4`, radius `8px`, padding 16/24, min-width 160px
- Logo: max-height 48px, object-fit contain
- Nome fornitore: weight 500, size sm 14, navy
- Hover: shadow sm → md, transform scale(1.02) via CSS transition
- Bottoni navigation (se presenti): icona Lucide chevron-left/right 24px, bg `#5a52ff`, circle 40px, shadow primary
- Riferimento Figma: [07] Provider Card Grid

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
- **Nessun colore custom**: usare SOLO la palette in `CLAUDE.md § Design System` / `work/design-system/CLAUDE.md`. Mai inventare hex nuovi.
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

## Internal linking (validato 2026-04-20)

Ogni pagina verticale deve avere **link interni** pescati da [`work/internal-linking-database.md`](../../internal-linking-database.md) per rinforzo topical + boost seniority delle pagine target papernest.it.

**Densità target** per pagina:
- **Intro (`codice_intro`)**: max **2 link** — dentro il paragrafo `<ppn-intro>`. Scegliere i 2 concetti più autoritari (es. PUN, ARERA, GME).
- **Testo (`codice_testo`)**: **4-6 link** contestuali — dentro paragrafi narrativi dei blocchi 05 (fisso/variabile) + eventualmente 08 (orari) + 10 (FAQ). Mai in tabelle, carousel, accordion titles.

**Regole**:
1. **Anchor text naturale**: il link deve integrarsi nella frase esistente. Mai forzare "Continua a leggere" o liste finali.
2. **No auto-link**: la pagina non deve linkare se stessa (anche se matchando anchor). Per offerta luce prezzo fisso → non linkare `/offerte-luce-prezzo-fisso/` dalla stessa pagina.
3. **No duplicate anchor**: il link a `/pun/` va fatto 1 volta sola tra intro+testo, non in entrambi. Idem ARERA, mercato libero, ecc.
4. **Priorità topical** (per pagine luce prezzo fisso — adattare per gas/fibra/mobile/acqua):
   - `/luce-gas/mercato-energetico/pun/` ← anchor "PUN" o "Prezzo Unico Nazionale"
   - `/luce-gas/mercato-energetico/arera/` ← anchor "ARERA"
   - `/luce-gas/mercato-energetico/` ← anchor "GME" o "borsa elettrica" o "mercato energetico"
   - `/luce-gas/guida/differenza-mercato-libero-tutelato/` ← anchor "mercato libero"
   - `/luce-gas/guida/meglio-prezzo-fisso-indicizzato/` ← anchor "prezzo fisso o indicizzato"
   - `/luce-gas/bolletta/` ← anchor "bolletta"
5. **Stile link**:
   - Intro (dentro `<ppn-intro>`): inline style `style="color:#5a52ff;text-decoration:underline;text-underline-offset:2px;"` — il CSS esterno non penetra i web component stock
   - Testo: class `pvo-link` + CSS rule `.pvo-testo a.pvo-link{color:var(--pvo-primary);text-decoration:underline;text-underline-offset:2px;font-weight:inherit}` — weight:inherit importante per non rompere `<strong>` wrapping

**Anchor example** (testo):
```html
<p class="pvo-intro-p">
  Un'offerta a <strong>prezzo variabile</strong> segue il <strong>PUN</strong>, il prezzo medio
  sulla <a class="pvo-link" href="https://www.papernest.it/luce-gas/mercato-energetico/">borsa elettrica gestita dal GME</a>,
  sotto la vigilanza di <strong>ARERA</strong>.
</p>
```

**Refresh**: `work/internal-linking-database.md` viene aggiornato mensilmente. Prima di deployare una nuova commodity (gas/fibra/mobile/acqua) ri-scannerizzare la sezione rilevante del database per anchor nuovi/cambiati.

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
- [ ] 2 link interni in `codice_intro` + 4-6 link interni in `codice_testo` (no self-link, no duplicate anchor)?
- [ ] Chart Y-axis 6 tier (€0,08 → €0,18)? Escalation variabile max ≤ y=19 (€0,18)?
- [ ] Dati variabile = PUN GME reale (no illustrativi random)?
- [ ] Blocco 05 formula cards: side-by-side desktop, stack <767px?
- [ ] Entrambe le formula card header in `--pvo-primary` (stesso viola, no teal)?
- [ ] Shadow + border-radius + overflow:hidden su `.pvo-formula-col`, non su `.pvo-formula-card`?
- [ ] Blocco 05 right card `.pvo-formula-card--var .pvo-formula-tbl th` bg `#fff`?
- [ ] Blocco 04 header h3 flat table-style (full-width violet band, no radius, no border, text bianco)?
- [ ] Blocco 04 KPI label `Energia`/`Quota fissa` (NON F1/CCV)?
- [ ] Blocco 04 rank borders 2px box-shadow (oro/argento/bronzo saturati)?
- [ ] Blocco 04 mobile `.pvo-cl-subtitle{display:none}` attivo?
- [ ] Blocco 03 H2 wording "Altre offerte…selezionate da papernest — {mese} {anno}" (NON "Tutte")?
