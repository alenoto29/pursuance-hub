# Prompt — Blocchi 03-07 + 09-10 per `codice_testo` luce (pagina verticale offerte)

## Contesto

Stai lavorando su `work/seo/pag-verticali-offerte/offerte-vert/`. Leggere **prima** di operare:
- `offerte-vert/CLAUDE.md` (entry point)
- `offerte-vert/SPEC.md` (contratto blocchi)
- `work/seo/design-system/CLAUDE.md` (gate obbligatorio)

Il blocco 01 (`codice_intro`) e' gia' fatto in `components/01_intro.html`. Ora servono i blocchi per `codice_testo`.

Output finale: file `components/` singoli (uno per blocco) + eventuale assemblaggio in `pages/luce_testo.html`.

---

## Blocco 03 — Tabella "Tutte le altre offerte"

Inizia con un `<h2>` (peso 700, come da design system). Wording placeholder — verra' rivisto in audit.

Crea una tabella con lo stesso pattern visivo della tabella gia' presente in `components/03_tabella-offerte.html`, con 3 colonne: **Offerta**, **Fornitore**, **Stima Mensile**.

### Dati offerte (stima mensile = costo stimato annuale / 12)

| Offerta | Fornitore | Stima Mensile |
|---|---|---|
| Octopus Fissa 12M | Octopus Energy | € 35,70 |
| VIVIplan Real Fix Luce | Vivigas S.p.A. | € 36,29 |
| Enel Digital Luce | Enel Energia S.p.A. | € 36,30 |
| Energia Lunga Luce Special | Illumia SpA | € 37,21 |
| Mitica Energia 36 | Dolomiti Energia | € 37,50 |
| E.ON Luce Insieme | E.ON Energia S.p.A. | € 38,11 |
| MIA LUCE FIX SMART | Magis Energia S.p.a. | € 38,73 |

### Tooltip partner

A fine tabella (sotto, angolo in basso a sinistra), inserire un'icona "i" (info) che al hover mostra un tooltip con il testo:

> "Papernest e' partner diretto di Illumia, Iren, Engie, Magis e indiretto di altri fornitori"

Implementazione: CSS-only tooltip (`:hover` + `::after` o element nascosto), no JS necessario. Classe `.pvo-tabella-info-tooltip`.

---

## Blocco 04 — Card cluster (placeholder)

```html
<h2 class="pvo-h2">TO PASTE</h2>
```

Skip per ora. Verra' aggiunto dopo con le card cluster buyer persona contenenti le migliori offerte per segmento + accordion espandibile per dettagli per cluster.

---

## Blocco 05 — H2 Fisso vs Variabile + Grafico PUN/PSV

### Testo introduttivo

H2 (peso 700) + qualche riga che spiega la differenza tra prezzo fisso e prezzo variabile nell'energia elettrica. Tono informativo, conciso, adatto a chi sta confrontando offerte.

### Grafico interattivo PUN/PSV

Sotto il testo, creare un grafico **interamente in HTML/CSS/JS inline** (no librerie esterne) che replica questo layout:

**Titolo grafico**: "Prezzo fisso vs variabile: com'e' andata"
**Sottotitolo**: "Media mensile delle offerte a prezzo fisso e variabile sul Mercato libero. Selezioniamo uno scenario per vedere come potrebbe andare nei prossimi mesi."

**Struttura**:
1. **Legenda** in alto: due voci con dot colorato
   - "Prezzo fisso (media offerte)" — colore primary `#5a52ff`
   - "Prezzo variabile (mercato libero)" — colore teal `#02c5ae`

2. **Grafico a linee** (SVG inline o canvas):
   - Asse X: mesi (es. da aprile 2024 a dicembre 2026)
   - Asse Y: €/kWh (range indicativo 0.08 - 0.18)
   - Due linee: fisso (relativamente stabile) e variabile (piu' volatile)
   - **Linea tratteggiata** per la parte futura (proiezione/scenario) per entrambe le serie
   - La linea variabile mostra volatilita' evidente (spike e cali)
   - Tooltip on hover su datapoint con valore esatto

3. **Selettore scenario** sotto il grafico — 3 card cliccabili:
   - **"Si calma tutto"**: icona sole, descrizione "i prezzi tornano a scendere"
   - **"Torna l'escalation"**: icona warning/triangolo arancione, descrizione "i prezzi risalgono rapidamente" — evidenziato come scenario in focus (bordo colorato)
   - **"Tu e gin"**: icona trending-up, descrizione "crescita lenta"
   
   Al click su uno scenario, la parte tratteggiata (proiezione) del grafico cambia per mostrare l'andamento corrispondente.

4. **Nota a pie'**: testo piccolo, es. "* dati storici da GME e portale offerte ARERA. Gli scenari futuri sono stime basate su forward e non rappresentano previsioni."

**Dati**: puoi usare dati realistici basati sui prezzi medi storici PUN/PSV (il grafico serve a dare un'idea visiva, non dev'essere pixel-perfect sui dati reali). L'importante e' che:
- Il fisso sia relativamente stabile
- Il variabile mostri oscillazioni evidenti
- Gli scenari futuri siano visivamente distinti

**Vincoli tecnici**: JS wrappato in `setTimeout(function(){try{...}catch(e){}}, 300)`, classi `.pvo-grafico-*`, responsive (su mobile il grafico si ridimensiona, le card scenario stackano verticali).

---

## Blocco 06 — Sentiment Analysis (Fisso vs Variabile)

### Fonte dati

Leggere `work/seo/sentiment-energia/insights/commenti_selezionati.txt` e `work/seo/sentiment-energia/CLAUDE.md` per metodologia.

### Contenuto

H2 (peso 700) che introduce l'analisi sentiment.

**Testo introduttivo** (3-5 righe): spiegare che abbiamo analizzato circa 400 commenti da Reddit, YouTube e X (Twitter) di utenti italiani, usando un'analisi sentiment con classificazione per tema e preferenza espressa (fisso/variabile/indifferente). Citare la metodologia (vedi schema in `work/seo/sentiment-energia/CLAUDE.md § Schema di analisi`): ogni commento classificato per sentiment (positivo/negativo/neutro/misto), preferenza espressa, tema (PREZZO, CERTEZZA, RISPARMIO, VOLATILITA', FORNITORE, etc.) e intensita' emotiva.

### Grafici/visualizzazioni

Creare 2-3 grafici inline (HTML/CSS, eventualmente JS per animazione) che mostrano:

1. **Distribuzione preferenza** — donut o barre orizzontali: % chi preferisce fisso vs variabile vs indifferente. Basarsi sui commenti in `commenti_selezionati.txt` per derivare proporzioni realistiche (la maggioranza sembra preferire il fisso).

2. **Temi principali** — barre orizzontali: i temi piu' ricorrenti (CERTEZZA, VOLATILITA', PREZZO, RISPARMIO) con conteggio/percentuale. Colori dalla palette papernest.

3. **Sentiment per preferenza** (opzionale): mini barre che mostrano il sentiment (positivo/negativo/neutro) di chi sceglie fisso vs chi sceglie variabile.

**Design**: seguire i token del blocco 06 da SPEC.md (H3 weight 800, barre con fill primary/destructive/warning, card sentiment con bg `#f6f5ff` e border-left `#5a52ff`).

---

## Blocco 07 — Carosello recensioni YT/Reddit

### Dati

Prendere i commenti da `work/seo/sentiment-energia/insights/commenti_selezionati.txt`. Ogni commento ha: ID, piattaforma (reddit/youtube), URL thread, testo.

### Comportamento carosello

**Layout**: 3 card visibili contemporaneamente — una al centro (grande, principale) e due ai lati (piccole, preview).

**Auto-scroll**: le card scorrono automaticamente da destra a sinistra se l'utente non interagisce. Frecce ai lati per navigazione manuale.

**Ciclo di vita di ogni card**:
- **Posizione A (sinistra)**: card piccola, testo troncato (max 2-3 righe con ellipsis), visibili: nome autore + piattaforma badge + link thread
- **Posizione B (centro)**: la card si ingrandisce con transizione CSS smooth. Testo completo visibile. Visibili: nome autore + piattaforma badge + link thread + testo integrale del commento
- **Posizione C (destra)**: la card si rimpicciolisce di nuovo. Testo troncato se lungo. Visibili: nome autore + piattaforma badge + link thread

**Transizione**: le card si muovono con `transform: translateX()` + `transition` CSS. La card al centro ha `scale` maggiore.

**Dettagli card**:
- Badge piattaforma: pill con "Reddit" o "YouTube" (Reddit = primary light `#f6f5ff` + testo `#5a52ff`, YouTube = neutral stone)
- Autore: peso 800, size 14
- Link thread: link cliccabile "Vai al thread" con icona external-link Lucide
- Testo: body sm 12/16, color `#383c4c`

**Vincoli**: classi `.pvo-carousel-*`, responsive (su mobile mostrare 1 card alla volta con swipe), JS wrappato in setTimeout, pause on hover/touch. No librerie esterne.

**Mobile (<768px)**: card `width:calc(100vw - 104px)` + `padding:16px 14px` — le frecce nav (40px, `left/right:4px`) non devono coprire il testo.

---

## Blocco 08 — H2 Orari (placeholder)

```html
<h2 class="pvo-h2">TO PASTE</h2>
```

Skip per ora. Verra' aggiunto dopo con spiegazione mono/bi/multioraria.

---

## Blocco 09 — Carousel fornitori

Inserire il componente `@carousel-css.html` (riferimento: `generali/provider-carousel/`). Lo troverai come file condiviso.

---

## Blocco 10 — CTA finale

Chiudere con la doppia CTA papernest (call-opened + call-closed):

```html
<ppn-cta-block-double class="show-call-opened" style="--primary-color: #5A52FF; --cta-txt-color: white; --cta-hover-color: #5A52FF; --cta-bg-color: #00C5AF;" type="default" picture-url="" first-cta-active-mode="call" text-title="Chiama Papernest e attiva la migliore offerta luce del momento per risparmiare in bolletta!" compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="$IT_CTA_Stars$" info-hover-text="$IT_CTA_Info_Hover_Text$" first-cta-text="02 94 75 68 03" first-cta-href="tel:0294756803" first-cta-icon="phone" first-cta-color="custom" first-cta-custom-color="#00C5AF" first-cta-custom-color-hover="#5A52FF" second-cta-text="Fatti Richiamare" second-cta-color="primary" second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" second-cta-app-icon="computer" second-cta-is-wcb="true" second-cta-app-is-wcb="true" info-direction="reverse" active-mode="call">$IT_CTA_Testo$</ppn-cta-block-double>

<ppn-cta-block-double class="show-call-closed" style="--primary-color: #5A52FF; --cta-txt-color: white; --cta-hover-color: #5A52FF; --cta-bg-color: #00C5AF;" type="default" picture-url="" text-title="Chiama Papernest e attiva la migliore offerta luce del momento per risparmiare in bolletta!" compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="$IT_CTA_Stars$" info-hover-text="$IT_CTA_Info_Hover_Text$" first-cta-icon="computer" first-cta-color="custom" first-cta-custom-color="#00C5AF" first-cta-custom-color-hover="#5A52FF" second-cta-text="Fatti Richiamare" second-cta-color="primary" second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" second-cta-app-icon="computer" second-cta-is-wcb="true" second-cta-app-is-wcb="true" info-direction="reverse" active-mode="app">$IT_CTA_Testo$</ppn-cta-block-double>
```

---

## Vincoli globali

- Leggere `work/seo/design-system/CLAUDE.md` prima di scrivere qualsiasi HTML/CSS
- Classi prefissate `.pvo-*`
- Font Avenir, H2 weight 700, spacing scala 8px, radius 8/6/9999
- JS wrappato in `setTimeout(function(){try{...}catch(e){}}, 300)`
- No librerie esterne, no inline handlers, no fetch cross-origin
- Colori solo dalla palette papernest (SPEC.md + design tokens)
- Inline style < 500 char — usare classi
- Responsive: tutto deve funzionare su mobile < 768px
- Ogni blocco = un file in `components/` (CSS/JS inline)
- Mai citare Trustpilot nelle recensioni
