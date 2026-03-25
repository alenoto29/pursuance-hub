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

**Offerte consigliate**: 3 card offerta per set (luce/gas/entrambi), toggleate via CSS radio gate in base alla scelta step 1. Prezzi calcolati via JS: riduzione 11-17% rispetto alla spesa dichiarata. I 3 fornitori raccomandati sono Illumia, Sorgenia, Edison. Ogni card ha link "Scopri di piu" → pagina offerte papernest.

### Sezione 2: Grafico barre — Confronto costo annuale

**Dinamico via JS**:
- **Stato iniziale**: 8 barre a larghezza 0, testo "Inserisci la spesa nel quiz per vedere il confronto"
- **Live update**: `ck-spesa` (input/change) e `ck-forn` (change) aggiornano le barre in tempo reale con animazione CSS (`transition:width .7s`)
- **Animazione**: innerHTML inserito con `width:0`, poi `requestAnimationFrame` doppio imposta `data-w` per triggerare la transizione
- Fornitore attuale evidenziato con tag "Tu"; Illumia, Sorgenia, Edison sempre tra i piu economici
- Fallback statico: se JS fallisce, barre restano a 0 (nessun dato fuorviante)

### Sezione 3: Callout — Perche i prezzi variano

Box informativo con border-left purple. Spiega che la differenza tra fornitori puo superare i 200€/anno.

### Sezione 4: Accordion fornitori (8 fornitori)

`<details>/<summary>` con **layout orizzontale**:
- Card recensione (40% larghezza): rating, stelle, piattaforme (**X**, **Reddit**, **YouTube** — NO Trustpilot), pro/con, commento con username realistico
- Card offerta (60% larghezza): nome offerta, prezzi, vantaggi, link "Scopri di piu"

**Commenti espandibili**: 1 commento visibile (es. da X), poi una freccia che espande un secondo commento (da Reddit o YouTube) tramite `<details>/<summary>` nativo CSS.

### Sezione 5: Callout — Cambio fornitore gratis

Box informativo. Il cambio fornitore e un diritto gratuito dal 2007.

### Sezione 6: Mappa Italia — Prezzi per macro-area

**5 macro-aree** (NON regioni singole), SVG realistico (viewBox `0 0 420 560`):
- Nord-Ovest (#00C5AF) — Piemonte, VdA, Lombardia, Liguria
- Nord-Est (#33d4c2) — Veneto, FVG, Trentino, Emilia-Romagna
- Centro (#f5c842) — Toscana, Umbria, Marche, Lazio
- Sud (#ff9f43) — Abruzzo, Molise, Campania, Puglia, Basilicata, Calabria
- Isole (#ff6b6b) — Sicilia, Sardegna

**Highlight**: JS mappa la regione scelta nel quiz alla macro-area e aggiunge classe `.rg-hl`.

**Tabella laterale**: prezzi medi per macro-area. Container con `overflow-x:auto` per evitare testo tagliato su mobile.

### Sezione 7: Torta 3D — Composizione bolletta

**Canvas 3D pie chart** (no SVG donut). Disegnato con Canvas API, nessuna libreria esterna.
Configurazione: `cx=200, cy=112, rx=162, ry=64, depth=36` (ellisse prospettica + pareti laterali).

**5 segmenti** (stessi colori di prima):
- Materia energia 44% (#5a51ff, dark #3d2ed4)
- Trasporto 20% (#00c5af, dark #008f7e)
- Oneri di sistema 19% (#d9f247, dark #a8bc20)
- IVA 10% (#ff7a5c, dark #cc4a30)
- Accise 7% (#f59e0b, dark #b87208)

**Centro canvas**: testo €100/mese.

**Interattivita**:
- Click su fetta canvas → identifica segmento via angolo → attiva radio gate `tk-dn-X` → segmento si alza e si evidenzia (`drawPie3dHighlight(idx)`)
- Click su legenda (CSS radio gate con `<label>`) → evento `change` sul radio → `drawPie3dHighlight(idx)`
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
  italia.gif                  ← asset
  skills/
    wp-page-builder/SKILL.md  ← skill per generare/modificare il file
```
