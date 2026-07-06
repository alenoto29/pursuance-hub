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
Google Sheet (4 tab: Fornitori, Offerte_DB, Offerte [legacy], Config)
      ↓
Apps Script Web App → JSON endpoint (google-sheets-setup/apps_script.gs)
      ↓
codice_testo.html (fetch → buildQuizOffers() + updateBars() + buildAccordion() + applyTipoFilter())
```

**Tab "Config"**: PUN e PSV correnti (aggiornamento manuale mensile), consumo medio (2.600 kWh/anno luce, 1.400 Smc/anno gas).

**Tab "Fornitori"**: una riga per fornitore con `avg_f0_luce`, `avg_CCV_luce`, `avg_f0_gas`, `avg_CCV_gas`, logo, gradient, flag rec/visible.

**Tab "Offerte"**: una riga per fornitore con `accordion_html` = contenuto completo del `<div class="acc-body">` (fornito da Alessandro).

### Tab "Offerte_DB" (v1.0)

Nuova tab strutturata con 1 riga per offerta, 8 colonne:

| Colonna | Tipo | Note |
|---------|------|------|
| fornitore | string | Nome fornitore (match con tab Fornitori) |
| offer_name | string | Nome commerciale offerta |
| tipo | "luce" / "gas" | |
| pricing_type | "fisso" / "variabile" | |
| prezzo_unitario | number | €/kWh (luce) o €/Smc (gas). Per variabile = spread su PUN/PSV |
| CCV_mensile | number | Costo commercializzazione vendita €/mese |
| cta_url | string | URL pagina offerta papernest |
| ordine | number | Ordine visualizzazione (1 = primo) |

**Regola**: ogni fornitore partner ha 2-4 righe (2 per tipo energia: 1 fisso + 1 variabile). Magis ha solo 2 righe (entrambe variabili).

**Backward compat**: la vecchia tab "Offerte" (con `accordion_html`) è mantenuta per compatibilità. Le nuove funzioni leggono da Offerte_DB.

**Setup**: vedere `google-sheets-setup/sheet_structure.md`.

**Aggiornamento prezzi**: eseguire `tools/xml_extractor.py` quando arriva nuovo XML Arera → aggiornare tab Fornitori.

**Fallback**: se fetch fallisce, `updateBars()` usa `_fbPartnerCosts` hardcoded (Iren/Engie/Magis) e le card accordion restano statiche (hardcoded nel file HTML). Le card quiz fallback mostrano Iren/Sorgenia/Edison.

## Fornitori (ordine fisso, 9 totali — 3 partner + 6 non-partner)

| # | Fornitore | Slug URL papernest | Partner? | Offerte accordion |
|---|-----------|-------------------|----------|-------------------|
| 1 | Enel Energia | enel-energia | NO | Fix Web / Flex Web (luce+gas) |
| 2 | Acea Energia | acea-energia | NO | Fix / Sprint Web (luce+gas) |
| 3 | Eni Plenitude | eni-plenitude | NO | Fixa Time Smart / Trend Casa (luce+gas) |
| 4 | A2A Energia | a2a-energia | NO | Start / Easy (luce+gas) |
| 5 | Edison | edison-energia | NO | Web / Dynamic (luce+gas) |
| 6 | Sorgenia | sorgenia | NO | Smart / Sunlight (luce+gas) |
| 7 | Engie | engie | YES | Ok Punto Fisso (fisso) + Vedo Chiaro Smile (variabile) |
| 8 | Iren | iren | YES | Quick Web Luce/Gas Top (fisso) + 10x3 Verde Variabile |
| 9 | Magis | magis | YES | Scudo Casa Smeraldo Luce (variabile) + Mia Smeraldo Gas (variabile) |

Illumia rimossa (non live, confermato da Andrea 2026-03-31). Lista partner confermata da Legal (Alice Lesage).

### Prezzi partner (fonte: O&R CSV, 2026-04-01)

| Partner | Offerta | Tipo | Pricing | Prezzo | CCV/mese |
|---------|---------|------|---------|--------|----------|
| Iren | Quick Web Luce Top | luce | fisso | 0,1658 €/kWh | €12 |
| Iren | 10x3 Luce Verde Variabile | luce | variabile | PUN + 0,0332 | €13 |
| Iren | Quick Web Gas Top | gas | fisso | 0,69 €/Smc | €12 |
| Iren | 10x3 Gas Variabile | gas | variabile | PSV + 0,23 | €13 |
| Engie | Ok Punto Fisso Luce | luce | fisso | 0,105 €/kWh | €7 |
| Engie | Vedo Chiaro Smile Luce | luce | variabile | PUN + 0,015 | €11,50 |
| Engie | Ok Punto Fisso Gas | gas | fisso | 0,374 €/Smc | €7 |
| Engie | Vedo Chiaro Smile Gas | gas | variabile | PSV + 0,07 | €11,50 |
| Magis | Scudo Casa Smeraldo Luce | luce | variabile | PUN + 0,0385 | €13,25 |
| Magis | Mia Smeraldo Gas | gas | variabile | PSV + 0,16 | €13,25 |

### Badge compliance (Legal — Alice Lesage, 2026-03-31)

- **Partner**: badge `.tk-partner-badge` SOTTO le card → "[nome] è partner di papernest"
- **Non-partner**: badge `.tk-np-badge` SOTTO le card → "[nome] non è partner di papernest"
- **CTA wording**: MAI "offerta migliore" → usare "offerta adattata al tuo profilo"
- Il badge partner viene ri-generato dal JS in `buildAccordion()` dopo injection delle card da Sheet

### Google Sheet endpoint

`LANDING_DATA_URL` in codice_testo.html punta al Web App che serve il JSON (config + fornitori + offerte_db).
Il JS usa `offerte_db` come fonte primaria per card quiz, accordion partner e bar chart.

URL pattern pagina offerte: `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/{slug}/offerte/`

## Struttura Pagina (codice_testo)

### Sezione 1: Quiz "Il tuo check-up energia"

**Quiz 5 step** (CSS radio gate per navigazione, zero JS per step):
1. **Cosa vuoi analizzare?** — Luce / Gas / Entrambi. Il quiz parte direttamente da qui (nessuna schermata intro). Pulsante "Avanti" nascosto finche l'utente non seleziona (`:checked ~ .ckq-nx`). Le card mostrano feedback visivo alla selezione via CSS sibling `~` (NON `:checked + label`, perche i radio tipo sono siblings delle step divs, non delle label).
2. **Tipo casa** — Monolocale / Appartamento / Casa / Villa
3. **Persone** — 1 / 2-3 / 4+ / 5+
4. **Uso energia** — checkbox: Cottura, Acqua calda, Riscaldamento, Condizionatore, Asciugatrice, Piano induzione
5. **Spesa + Regione + Fornitore** — Spesa mensile (input number), Regione (select 20 regioni), Fornitore attuale (select 9 fornitori + "Altro / Non lo so")

**Risultati con delay 1 secondo**: dopo il click su "Vedi i risultati", appare uno spinner di caricamento. Dopo 1s i risultati si rivelano con fade-in (CSS transition `opacity` + `transform`).

**Profilo energetico**: consumo stimato kWh/Smc + spesa annua + confronto media italiana.

**Offerte consigliate**: top 3 fornitori partner per set (luce/gas/entrambi), rankati per stima mensile più bassa via `calcEstimate()`. Toggleati via CSS radio gate in base alla scelta step 1. Ogni card mostra: logo + nome offerta + prezzo unitario (€/kWh o €/Smc, bold) + prezzo fisso mensile (CCV €/mese, bold) + stima mensile + CTA "Scopri →". Dati da tab Offerte_DB. I fornitori partner attuali: Engie, Iren, Magis.

### Sezione 2 (integrata nel quiz): Grafico barre — Confronto costo annuale

**Posizione**: il grafico è dentro `.ckq-sr` (risultati quiz), dopo le offerte consigliate. NON è una sezione standalone separata.

**Label**: "📈 Confronto con il mercato" (piccolo titolo, non H2).

**Dinamico via JS**:
- **Stato iniziale**: barre a larghezza 0, testo "Inserisci la spesa nel quiz per vedere il confronto"
- **Trigger**: le barre si caricano SOLO al click "Vedi i risultati" (via `runCalc()` → `updateBars()`). Nessun listener live su spesa/fornitore.
- **Animazione**: innerHTML inserito con `width:0`, poi `requestAnimationFrame` doppio imposta `data-w` per triggerare la transizione CSS (`transition:width 1.8s` — lenta per effetto visivo)
- **Fornitori mostrati (v1.0)**: solo fornitori partner (attualmente 3, previsti 5-6) + barra "Tu". Costi calcolati via `calcEstimate()` usando la miglior offerta di ciascun partner dalla tab Offerte_DB.
- **Barra "Tu"**: sempre presente — `ck-spesa × 12` (spesa reale dichiarata dall'utente). Mostrata anche se il fornitore dell'utente non è un partner.
- **Fallback (Sheet non disponibile)**: random ±6-16% sulla spesa utente (comportamento originale)
- Fornitore attuale evidenziato con tag "Tu" (se presente tra i partner)
- Fallback statico: se JS fallisce, barre restano a 0 (nessun dato fuorviante)

### Legal Disclaimer (sotto risultati quiz)

`<details>` espandibile con classe `.ckq-disc`, posizionato sotto i risultati del quiz (offerte + grafico barre).

**Contenuto** (10 punti):
- Formula di stima (solo componente energia + CCV)
- Come stimiamo il consumo (da spesa utente + profili ISTAT)
- Cosa NON include: oneri di rete, imposte, accise, IVA — la stima copre solo una parte % della bolletta reale (% esatta in arrivo da Andrea Caperchi)
- Fonti dati: Portale Offerte ARERA, GME (PUN), Snam (PSV)
- Aggiornamento mensile dal team editoriale
- Recensioni: raccolte da fonti pubbliche (Reddit, X, YouTube), non verificate da papernest
- Team editoriale: chi cura l'analisi
- Modello business: gratuito per utente, commissioni da partner
- Trasparenza: ranking basato su prezzo stimato, indipendente da accordi commerciali
- Link a papernest.it/business-model

**Classe CSS**: `.ckq-disc` — styling compatto, testo 13px, background `#F8F9FF`.

### Sezione 3: Callout — Perche i prezzi variano

Box informativo con border-left purple. Spiega che la differenza tra fornitori puo superare i 200€/anno.

### Sezione 3 (risultati quiz): Offerte consigliate dinamiche

**Trigger**: appaiono con i risultati quiz (`.ckq-sr`).

**Fonte (v1.0)**: `buildQuizOffers()` legge dati strutturati da `offerte_db` (tab Offerte_DB dello Sheet). Non fa più parsing di HTML dalle card Sheet — genera le card da template JS usando i campi strutturati (fornitore, offer_name, tipo, pricing_type, prezzo_unitario, CCV_mensile, cta_url).

**Ranking**: top 3 fornitori partner ordinati per stima mensile più bassa calcolata con `calcEstimate()`. Ogni set tipo (luce/gas/entrambi) ha il proprio ranking indipendente:
- `.ckq-off-luce` (set luce) — top 3 per offerte luce
- `.ckq-off-gas` (set gas) — top 3 per offerte gas
- `.ckq-off-both` (set entrambi) — top 3 per stima combinata luce+gas

**Contenuto card**: logo (initial con brand color) + nome offerta + prezzo unitario (€/kWh o €/Smc) + prezzo fisso mensile (CCV €/mese) + stima mensile via `calcEstimate()` + CTA "Scopri →".

**Disclosure**: "Tutte le offerte mostrate sono di fornitori partner" — testo visibile sotto le card offerta.

**CTA su ogni card**: `cta_url` dalla tab Offerte_DB.

**CSS toggle**: `display:flex` applicato SOLO con radio checked (no regola normalize separata — evita duplicazione 3x dei set).

**Fallback**: se `_landingData` non è caricato, le card hardcoded rimangono visibili.

**Fornitori partner** (Sheet tab Fornitori, colonna `partner`): Engie, Iren, Magis.

### Sezione 4: Accordion fornitori (partner, attualmente 3 — previsti 5-6)

`<details>/<summary>` con **layout 50/50**. Ogni `<details>` ha attributo `data-partner` che controlla la visibilità.

- **Summary** (header accordion): solo nome fornitore (17px bold) + chevron. Nessuna icona `.alo` nella summary. Rating stelle rimosso.
- **Card recensione** `.rv` (50% larghezza): icona `.alo` + piattaforme (**X**, **Reddit**, **YouTube** — NO Trustpilot), pro/con, commenti reali con link alla fonte originale (Reddit thread, tweet, video YouTube). Badge piattaforma: `r/` (Reddit #ff4500), `𝕏` (X #000), `▶` (YouTube #ff0000). Autore + link "fonte ↗" o "guarda ↗", senza date. Rating e conteggio recensioni nascosti (`.rv-rt{display:none}`)
- **Card offerte** `.acc-offers` (50% larghezza): 2 card compatte `.tk-ofc` stacked verticalmente — 1 fisso + 1 variabile per il tipo energia selezionato. Ogni `.tk-ofc` ha: titolo, sottotitolo, dettagli prezzo, stima mensile via `calcEstimate()`, CTA "Scopri →".

**Commenti espandibili**: 1 commento visibile, poi "Altra opinione ▾" che espande il secondo commento tramite `<details class="rv-more">`. Per commenti lunghi (Edison, Enel, Engie), il testo è troncato con `<details class="rv-expand">` "leggi tutto ▾" inline. CSS: `.rv-expand` ha stile identico a `.rv-more` (border:none, color #5A51FF, list-style:none). Link nelle attribuzioni: `.rv-q .au a{color:#5A51FF;text-decoration:none}`.

**Generazione da Offerte_DB (v1.0)**: `buildAccordion(data)` genera le card offerta da template JS usando i dati strutturati di `offerte_db` via `renderOfferCard()`. Non inietta più HTML dal tab "Offerte" — le card `.tk-ofc` sono costruite da template con i campi (offer_name, pricing_type, prezzo_unitario, CCV_mensile, cta_url). Dopo le card, il JS ri-appende il badge `.tk-partner-badge` ("[nome] è partner di papernest") perché `innerHTML` sovrascrive il badge statico.

**Filtro tipo energia via JS**: `applyTipoFilter(tipo)` filtra le card accordion in base al tipo energia scelto nello step 1 del quiz. Questo filtro opera via JS (non CSS) perché l'accordion è fuori dal container `.ckq-wb` e quindi non raggiungibile dal selettore sibling `~` dei radio gate.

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

## Formula Stima Unificata

Funzione `calcEstimate(offer, consumoAnnuo, cfg)` — unica formula per tutte le stime della pagina.

**Fisso**: `prezzo_unitario × consumoAnnuo + CCV_mensile × 12`

**Variabile**: `(PUN_o_PSV + prezzo_unitario) × consumoAnnuo + CCV_mensile × 12`
- `PUN_o_PSV` = `cfg.PUN_corrente` (luce) o `cfg.PSV_corrente` (gas) dalla tab Config
- `prezzo_unitario` per variabile = spread sul PUN/PSV

**Stima mensile**: `annuale / 12`

**Usata in**: offerte quiz (ranking top 3), grafico barre (costo per partner), accordion (stima su ogni card `.tk-ofc`).

## Flusso Dati Quiz → Sezioni

Tutto in un unico DOM — il JS legge direttamente con `getElementById`.

| Dato quiz | ID/name | Usato in | Come |
|-----------|---------|----------|------|
| Tipo (luce/gas/entrambi) | name: `ck-tipo` | Offerte post-quiz | CSS radio gate toggle dei 3 set |
| Tipo (luce/gas/entrambi) | name: `ck-tipo` | Accordion cards | JS: `applyTipoFilter(tipo)` filtra card per tipo energia |
| Spesa mensile | id: `ck-spesa` | Offerte + Grafico barre | JS: `calcEstimate()` per ranking, valore barra utente (×12) |
| Fornitore attuale | id: `ck-forn` | Grafico barre | JS: evidenzia barra con tag "Tu" |
| Regione | id: `ck-reg` | Mappa Italia | JS: mappa regione → macro-area → highlight SVG |

**Timing JS**: quiz completion → calcolo risultati (150ms) → delay 1s → reveal risultati + `buildQuizOffers()` + `updateBars()` + `buildAccordion()` + `applyTipoFilter()` + `highlightRegion()`.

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
work/seo/landing-risparmio/
  SPEC.md                     ← questo file
  CLAUDE.md                   ← guida operativa per Claude Code
  BRAINSTORMING.md            ← contesto iniziale
  codice_intro.html           ← VUOTO (H1 manuale in WP)
  codice_testo.html           ← output unico: quiz + contenuti + JS + CTA
  it.svg                      ← SVG mappa Italia (simplemaps)
  Italy O&R __ Ops offers overview - Energy.csv  ← prezzi offerte partner da Ops (fonte di verità)
  tools/
    xml_extractor.py          ← parser XML Arera → CSV per Google Sheet
    output_luce.csv           ← output generato (gitignore)
    output_gas.csv            ← output generato (gitignore)
  google-sheets-setup/
    apps_script.gs            ← codice Apps Script Web App (deploy su Google)
    sheet_structure.md        ← guida setup Sheet con struttura colonne (include Offerte_DB)
  skills/
    wp-page-builder/SKILL.md  ← skill per generare/modificare il file
    italian-proofreader/SKILL.md ← gate linguistico pre-publish
    landing-validator/SKILL.md ← audit pre-publish su 9 check
    card-offerta/SKILL.md     ← genera card HTML per accordion
```

**Google Sheet tabs**: Fornitori, Offerte (legacy), Offerte_DB (v1.0 — dati strutturati per offerte), Config.
