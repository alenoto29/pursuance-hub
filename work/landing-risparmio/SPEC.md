# SPEC — Landing Page "Check-up Bollette"

Pagina verticale ad alta conversione per papernest.it. Combina quiz interattivo + tool visivi + confronto fornitori per portare l'utente da "sto pagando troppo?" a chiamata con team sales.

## Architettura Single-File

Tutto il codice vive in **`codice_testo`**. Il campo `codice_intro` resta vuoto (l'H1 lo aggiunge Alessandro direttamente in WP). Questa scelta permette al JS di leggere i dati del quiz e passarli alle sezioni successive senza problemi di scope DOM.

```
codice_intro  → VUOTO (H1 manuale in WP)
codice_testo  → Quiz + Contenuti + JS + CTA
```

## Vincoli Ambiente (non negoziabili)

| Vincolo | Dettaglio |
|---------|-----------|
| CMS | WordPress con tema Flavor |
| Campo output | Solo `codice_testo` (single-file) |
| JavaScript | Flavor esegue `<script>` — usare JS per calcoli e aggiornamenti DOM dinamici. Wrappare SEMPRE in `setTimeout(fn, 300) + try/catch`. Navigation quiz = CSS radio gate |
| Plugin | ZERO — non si possono installare |
| Tema | ZERO accesso a functions.php / child theme |
| GTM | Esiste (GTM-TM2LTF8) ma Alessandro non ha accesso |
| Pattern CSS sicuro | Radio gate (`:checked ~ sibling`), `<details>/<summary>`, inline styles |
| Pattern JS sicuro | `setTimeout(fn, 300)` + `try/catch`, `getElementById` / `querySelector`, `addEventListener` (NO handler inline) |
| Componenti WP | `<ppn-cta-block-double>` per CTA finale. Card offerta usano link "Scopri di piu" (NO `<ppn-cta>`) |
| WP autoparagraph | WP aggiunge `<p>` attorno a elementi orfani. I radio gate DEVONO stare dentro un `<div>` contenitore |

## Target

Italiani 35-75 anni, mercato energia. Font grande (15px+ body), touch target 44px+, linguaggio semplice, zero gergo tecnico.

## Palette Papernest

| Colore | Hex | Uso |
|--------|-----|-----|
| Purple | #5A51FF | Primary, CTA, accenti |
| Purple light | #6C75F4 | Gradient, header |
| Teal | #00C5AF | Success, secondary CTA, ppn-cta |
| Green | #49C5AE | Conferme, risultati positivi |
| Navy | #1f2340 | Testo, header scuri |
| Border | #DDE2F7 | Bordi card/box |
| BG | #F8F9FF | Background callout/box |

## Database Google Sheet

La landing è alimentata da un Google Sheet come unica fonte di verità per prezzi e card fornitori.

**Architettura**:
```
XML Arera (luce + gas)
      ↓
tools/xml_extractor.py → output_luce.csv / output_gas.csv
      ↓
Google Sheet (3 tab: Fornitori, Offerte, Config)
      ↓
Apps Script Web App → JSON endpoint (google-sheets-setup/apps_script.gs)
      ↓
codice_testo.html (fetch → updateBars() + buildAccordion())
```

**Tab "Config"**: PUN e PSV correnti (aggiornamento manuale mensile), consumo medio (2.600 kWh/anno luce, 1.400 Smc/anno gas).

**Tab "Fornitori"**: una riga per fornitore con `avg_f0_luce`, `avg_CCV_luce`, `avg_f0_gas`, `avg_CCV_gas`, logo, gradient, flag rec/visible.

**Tab "Offerte"**: una riga per fornitore con `accordion_html` = contenuto completo del `<div class="acc-body">` (fornito da Alessandro).

**Setup**: vedere `google-sheets-setup/sheet_structure.md`.

**Aggiornamento prezzi**: eseguire `tools/xml_extractor.py` quando arriva nuovo XML Arera → aggiornare tab Fornitori.

**Fallback**: se fetch fallisce, `updateBars()` usa logica random e le card accordion restano statiche (hardcoded nel file HTML).

## Fornitori (ordine fisso, 8 totali)

| # | Fornitore | Slug URL papernest |
|---|-----------|-------------------|
| 1 | Enel Energia | enel-energia |
| 2 | Iren Luce Gas | iren-luce-gas |
| 3 | Acea Energia | acea-energia |
| 4 | Eni Plenitude | eni-plenitude |
| 5 | A2A Energia | a2a-energia |
| 6 | Edison Energia | edison-energia |
| 7 | Sorgenia | sorgenia |
| 8 | Illumia | illumia |

URL pattern pagina offerte: `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/{slug}/offerte/`

## Struttura Pagina (codice_testo)

### Sezione 1: Quiz "Il tuo check-up energia"

**Quiz 5 step** (CSS radio gate per navigazione, zero JS per step):
1. **Cosa vuoi analizzare?** — Luce / Gas / Entrambi. Il quiz parte direttamente da qui (nessuna schermata intro). Pulsante "Avanti" nascosto finche l'utente non seleziona (`:checked ~ .ckq-nx`). Le card mostrano feedback visivo alla selezione via CSS sibling `~` (NON `:checked + label`, perche i radio tipo sono siblings delle step divs, non delle label).
2. **Tipo casa** — Monolocale / Appartamento / Casa / Villa
3. **Persone** — 1 / 2-3 / 4+ / 5+
4. **Uso energia** — checkbox: Cottura, Acqua calda, Riscaldamento, Condizionatore, Asciugatrice, Piano induzione
5. **Spesa + Regione + Fornitore** — Spesa mensile (input number), Regione (select 20 regioni), Fornitore attuale (select 8 fornitori + "Altro / Non lo so")

**Risultati con delay 1 secondo**: dopo il click su "Vedi i risultati", appare uno spinner di caricamento. Dopo 1s i risultati si rivelano con fade-in (CSS transition `opacity` + `transform`).

**Profilo energetico**: consumo stimato kWh/Smc + spesa annua + confronto media italiana.

**Offerte consigliate**: 3 card offerta per set (luce/gas/entrambi), toggleate via CSS radio gate in base alla scelta step 1. Ogni card mostra: logo + nome offerta + **Prezzo luce** (€/kWh, bold) + **Prezzo gas** (€/Smc, bold) + **Prezzo fisso mensile** (CCV media €/mese, bold) + stima mensile combinata (luce+gas) + CTA "Scopri →". Dati calcolati da Sheet (`avg_f0 × consumo + CCV`). I 3 fornitori raccomandati sono quelli con `rec:true`: Edison, Sorgenia, Illumia.

### Sezione 2 (integrata nel quiz): Grafico barre — Confronto costo annuale

**Posizione**: il grafico è dentro `.ckq-sr` (risultati quiz), dopo le offerte consigliate. NON è una sezione standalone separata.

**Label**: "📈 Confronto con il mercato" (piccolo titolo, non H2).

**Dinamico via JS**:
- **Stato iniziale**: 8 barre a larghezza 0, testo "Inserisci la spesa nel quiz per vedere il confronto"
- **Trigger**: le barre si caricano SOLO al click "Vedi i risultati" (via `runCalc()` → `updateBars()`). Nessun listener live su spesa/fornitore.
- **Animazione**: innerHTML inserito con `width:0`, poi `requestAnimationFrame` doppio imposta `data-w` per triggerare la transizione CSS (`transition:width 1.8s` — lenta per effetto visivo)
- **Dati reali (Sheet disponibile)**: formula `avg_f0_effettivo × consumo_medio + avg_CCV`
  - `avg_f0_effettivo` = valore fisso dal Sheet, oppure `spread + PUN/PSV` per offerte variabili
  - `consumo_medio` = 2.600 kWh/anno (luce) o 1.400 Smc/anno (gas) dalla tab Config
  - Barra "Tu" = `ck-spesa × 12` (spesa reale dichiarata dall'utente)
- **Fallback (Sheet non disponibile)**: random ±6-16% sulla spesa utente (comportamento originale)
- Fornitore attuale evidenziato con tag "Tu"
- Fallback statico: se JS fallisce, barre restano a 0 (nessun dato fuorviante)

### Sezione 3: Callout — Perche i prezzi variano

Box informativo con border-left purple. Spiega che la differenza tra fornitori puo superare i 200€/anno.

### Sezione 3 (risultati quiz): Offerte consigliate dinamiche

**Trigger**: appaiono con i risultati quiz (`.ckq-sr`).

**Fonte**: quando `_landingData` è disponibile, `buildQuizOffers()` costruisce card standardizzate per ogni fornitore con `rec: true` dal Sheet e le inietta nelle 3 div:
- `.ckq-off-luce` (set luce)
- `.ckq-off-gas` (set gas)
- `.ckq-off-both` (set entrambi)

**Contenuto card**: logo (da Sheet HTML o initial con brand color) + nome offerta (primo bold nella desktop-card) + **Prezzo luce**: X €/kWh + **Prezzo gas**: X €/Smc + **Prezzo fisso mensile**: CCV €/mese + stima mensile combinata + CTA "Scopri →".

**Calcolo stima**: `(avg_f0_effettivo_luce × consumo_luce + CCV_luce + avg_f0_effettivo_gas × consumo_gas + CCV_gas) / 12`. Per offerte variabili (`var_luce`/`var_gas = true`), `avg_f0_effettivo = PUN/PSV + spread`.

**CTA su ogni card**: link alla pagina `/offerte/` del fornitore su papernest (mappa in `_offerteUrl` nel JS).

**CSS toggle**: `display:flex` applicato SOLO con radio checked (no regola normalize separata — evita duplicazione 3x dei set).

**Fallback**: se `_landingData` non è caricato, le card hardcoded rimangono visibili.

**Fornitori rec:true** (Sheet tab Fornitori, colonna J): Edison, Sorgenia, Illumia.

### Sezione 4: Accordion fornitori (8 fornitori)

`<details>/<summary>` con **layout 50/50**:
- **Summary** (header accordion): solo nome fornitore (17px bold) + chevron. Nessuna icona `.alo` nella summary. Rating stelle rimosso.
- **Card recensione** `.rv` (50% larghezza): icona `.alo` + piattaforme (**X**, **Reddit**, **YouTube** — NO Trustpilot), pro/con, commento con username realistico. Rating e conteggio recensioni nascosti (`.rv-rt{display:none}`)
- **Card offerte** `.acc-offers` (50% larghezza): max 2 card compatte `.ofc` stacked verticalmente (una luce + una gas, oppure una fisso + una variabile). Ogni `.ofc` ha: titolo, sottotitolo, dettagli prezzo, prezzo stimato, CTA "Scopri →". `buildAccordion` auto-appende CTA su card Sheet senza link papernest

**Commenti espandibili**: 1 commento visibile (es. da X), poi una freccia che espande un secondo commento (da Reddit o YouTube) tramite `<details>/<summary>` nativo CSS.

**Iniezione da Sheet**: il JS chiama `buildAccordion(data)` dopo il fetch. Il contenuto del `<div class="acc-body">` viene sostituito con `data.offerte[nome_fornitore]` (HTML fornito da Alessandro nel tab "Offerte"). Max 2 card per fornitore. Se una card non ha link papernest, il JS auto-appende CTA. Se il fornitore non è nel Sheet, il contenuto statico hardcoded rimane invariato.

**Nesting HTML critico**: `.rv` DEVE essere chiuso con `</div>` PRIMA di `.acc-offers`. I due div sono **siblings** dentro `.acc-body`, non nested. Errore ricorrente (10+ tentativi falliti): `.acc-offers` annidato dentro `.rv` → layout rotto.

### Sezione 5: Callout — Cambio fornitore gratis

Box informativo. Il cambio fornitore e un diritto gratuito dal 2007.

### Sezione 6: Mappa Italia — Prezzi per macro-area

**5 macro-aree** con SVG reale (simplemaps.com, 20 regioni, viewBox `0 0 1000 1000`, max-width 476px):
- Nord-Ovest (#00C5AF) — IT21 (Piemonte), IT23 (VdA), IT25 (Lombardia), IT42 (Liguria)
- Nord-Est (#33d4c2) — IT32 (Trentino), IT34 (Veneto), IT36 (FVG), IT45 (Emilia-Romagna)
- Centro (#f5c842) — IT52 (Toscana), IT55 (Umbria), IT57 (Marche), IT62 (Lazio)
- Sud (#ff9f43) — IT65 (Abruzzo), IT67 (Molise), IT72 (Campania), IT75 (Puglia), IT77 (Basilicata), IT78 (Calabria)
- Isole (#ff6b6b) — IT82 (Sicilia), IT88 (Sardegna)

Regioni raggruppate in `<g class="rg" data-area="...">` con stroke bianco (#fff, 0.8px). File sorgente SVG: `it.svg` (simplemaps, free commercial license).

**Highlight**: JS mappa la regione scelta nel quiz alla macro-area e aggiunge classe `.rg-hl` al `<g>` corrispondente.

**Tabella laterale** (280px): prezzi medi per macro-area. Container con `overflow-x:auto` per evitare testo tagliato su mobile.

### Sezione 7: Torta 3D — Composizione bolletta

**Canvas 3D pie chart enhanced** (no SVG donut). Disegnato con Canvas API, nessuna libreria esterna.
Configurazione: `cx=200, cy=108, rx=155, ry=62, depth=44, gap=3` (ellisse prospettica + pareti con gradiente + gap tra fette).

**5 segmenti** (con colore mid per gradiente pareti):
- Materia energia 44% (#5a51ff, dark #3d2ed4, mid #4c3fe6)
- Trasporto 20% (#00c5af, dark #008f7e, mid #00a997)
- Oneri di sistema 19% (#d9f247, dark #a8bc20, mid #c0d734)
- IVA 10% (#ff7a5c, dark #cc4a30, mid #e66246)
- Accise 7% (#f59e0b, dark #b87208, mid #d88a0a)

**Effetti 3D**: drop shadow sotto la torta (`blur 8px, rgba 0.08`), gradiente sulle pareti laterali (mid→dark), gloss highlight sulla superficie superiore, gap 3px tra fette (ognuna offset dal centro), explode 10px sulla fetta attiva.

**Centro canvas**: vuoto (nessun testo).

**Interattivita** — funzione unificata `drawPie3dFull(activeIdx)`:
- Click su fetta canvas → identifica segmento via angolo → attiva radio gate `tk-dn-X` → `drawPie3dFull(idx)` (segmento explode + altri dimmed)
- Click su legenda (CSS radio gate con `<label>`) → evento `change` sul radio → `drawPie3dFull(idx)`
- Senza argomento: render base con tutte le fette colorate
- Definizioni: pannello `.ip` con `.dn-def-X` toggleati dal CSS radio gate (fallback statico invariato)

**Fallback**: se Canvas non disponibile, le definizioni nel pannello `.ip` restano accessibili via legenda (radio gate CSS).

### Sezione 8: CTA finale

`<ppn-cta-block-double>` (show-call-opened + show-call-closed). Invariato.

## Flusso Dati Quiz → Sezioni

Tutto in un unico DOM — il JS legge direttamente con `getElementById`.

| Dato quiz | ID/name | Usato in | Come |
|-----------|---------|----------|------|
| Tipo (luce/gas/entrambi) | name: `ck-tipo` | Offerte post-quiz | CSS radio gate toggle dei 3 set |
| Spesa mensile | id: `ck-spesa` | Offerte + Grafico barre | JS: prezzo offerte (-11/17%), valore barra utente (×12) |
| Fornitore attuale | id: `ck-forn` | Grafico barre | JS: evidenzia barra con tag "Tu" |
| Regione | id: `ck-reg` | Mappa Italia | JS: mappa regione → macro-area → highlight SVG |

**Timing JS**: quiz completion → calcolo risultati (150ms) → delay 1s → reveal risultati + `updateBars()` + `highlightRegion()`.

**Trigger reveal**: doppio meccanismo anti-failure:
1. `click` su `#ck-calc-btn` (label) → `runCalc()`
2. `change` su `#ck-gr` (radio) → `runCalc()` (più affidabile su WP)
3. CSS animation fallback: `.ckq #ck-gr:checked ~ .ckq-sr .ckq-res` con `animation: ckq-appear 0.5s ease 1.4s both` → i risultati si rivelano automaticamente anche senza JS.

**Fallback**: se JS fallisce, contenuti statici visibili (offerte con prezzi default, grafico con valori medi, mappa senza highlight, donut con panel info CSS-only).

## Link "Scopri di piu" (card offerta)

In TUTTE le card offerta (quiz + accordion):

```html
<a href="https://www.papernest.it/luce-gas/fornitori-energia-elettrica/{slug}/offerte/"
   target="_blank" rel="noopener"
   style="display:inline-block;background:#5A51FF;color:#fff;padding:10px 20px;border-radius:8px;font-size:13px;font-weight:700;text-decoration:none;text-align:center;transition:background .2s">
   Scopri di piu &rarr;
</a>
```

## Skills

| Skill | Path | Quando usare |
|-------|------|-------------|
| wp-page-builder | `skills/wp-page-builder/SKILL.md` | Qualsiasi modifica a codice_testo.html |
| italian-proofreader | `skills/italian-proofreader/SKILL.md` | Gate finale prima di pubblicare — revisione accenti, grammatica, sintassi |
| landing-validator | `skills/landing-validator/SKILL.md` | Pre-publish e dopo modifiche sostanziali — audit completo su 8 check |

**Workflow di pubblicazione**: modifica con wp-page-builder → **landing-validator** → revisione con italian-proofreader → copia in WP.

## Markup ppn-cta-block-double (CTA finale)

```html
<ppn-cta-block-double class="show-call-opened" style="--primary-color:#5A52FF;--cta-txt-color:white;--cta-hover-color:#5A52FF;--cta-bg-color:#00C5AF" type="default" first-cta-active-mode="call" text-title="TITOLO" first-cta-text="02 94 75 68 03" first-cta-href="tel:0294756803" first-cta-icon="phone" first-cta-color="custom" first-cta-custom-color="#00C5AF" first-cta-custom-color-hover="#5A52FF" second-cta-text="Fatti Richiamare" second-cta-color="primary" second-cta-icon="wcb" second-cta-is-wcb="true" info-direction="reverse" active-mode="call">TESTO</ppn-cta-block-double>
```

## Regola CSS Radio Gate per WP

I radio gate DEVONO essere **dentro** lo stesso contenitore dei div che controllano (siblings diretti). Mai fuori da un div wrapper.

**Caso speciale Step 1**: i radio `ck-tipo` sono siblings delle step divs in `.ckq-wb` (non siblings delle label). Il feedback visivo sulle card usa selettori discendenti: `#ck-t-luce:checked ~ .ckq-s1 label[for="ck-t-luce"]`.

## Prefissi CSS

| Contesto | Prefisso | Esempio |
|----------|----------|---------|
| Quiz | `.ckq-` | `.ckq-stp`, `.ckq-ol`, `.ckq-nx` |
| Contenuti | `.tk-` o `.tk ` | `.tk .bars`, `.tk .rv`, `.tk .dc` |
| Radio gate quiz | `ck-` | `ck-g1`, `ck-tipo`, `ck-spesa` |
| Radio gate donut | `tk-dn-` | `tk-dn-1`, `tk-dn-2` |

## File del Progetto

```
work/landing-risparmio/
  SPEC.md                     ← questo file
  BRAINSTORMING.md            ← contesto iniziale
  codice_intro.html           ← VUOTO (H1 manuale in WP)
  codice_testo.html           ← output unico: quiz + contenuti + JS + CTA
  it.svg                      ← SVG mappa Italia (simplemaps)
  tools/
    xml_extractor.py          ← parser XML Arera → CSV per Google Sheet
    output_luce.csv           ← output generato (gitignore)
    output_gas.csv            ← output generato (gitignore)
  google-sheets-setup/
    apps_script.gs            ← codice Apps Script Web App (deploy su Google)
    sheet_structure.md        ← guida setup Sheet con struttura colonne
  skills/
    wp-page-builder/SKILL.md  ← skill per generare/modificare il file
    italian-proofreader/SKILL.md ← gate linguistico pre-publish
```
