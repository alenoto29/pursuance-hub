# Brainstorming: Landing Page Verticale ad Alta Conversione

**Data**: 24 marzo 2026
**Progetto**: Pagina di punta Papernest IT — tool interattivi + contenuto editoriale
**Target**: Italiani 35-75 anni, mercato energia
**Conversione**: Chiamate al team sales (click-to-call + form callback per farsi richiamare)

---

## Il Problema da Risolvere

L'utente tipo arriva con una sensazione vaga: "sto pagando troppo" o "ho un problema con la bolletta". Non sa quantificare, non sa confrontare, non si fida. Ha bisogno di **passare da incertezza a certezza** — e la certezza gliela da un esperto al telefono.

I tool sono il ponte tra il dubbio e la chiamata.

### Appunti originali dal quaderno

> "Come creo una pagina con tool che converte e porta business? Cosa devo fare per convertire? Le pagine numero verde convertono piu di tutte. Da X (problema) a Y (conversione). Le persone capiscono poco e vogliono sapere: quanto consumano, quanto spendono, se hanno un problema, se possono risparmiare. Asimmetria informativa tra fornitori. Chi gli fa pagare di meno al 100%? Chi risponde subito se c'e un problema? Un esperto gratis."

---

## L'Idea Centrale

La pagina funziona come una **visita medica gratuita per le bollette**:

1. **Diagnosi** — chi sei, quanto consumi (Tool 1)
2. **Radiografia** — com'e composta la tua bolletta, cosa puoi controllare (Tool 2)
3. **Prescrizione** — quanto puoi risparmiare, con chi (Tool 3)
4. **Seconda opinione** — confronto fornitori su prezzo + servizio clienti (Tool 4)
5. **Cura** — parla con un esperto gratis che ti attiva l'offerta giusta (CTA)

Ogni step da all'utente un dato concreto su di se. Il reward finale e il riepilogo personalizzato ("in base a quello che ci hai detto, puoi risparmiare X con Y"). La CTA diventa naturale: dopo aver visto che perdi 200 euro/anno, chiamare un esperto gratuito e la cosa ovvia.

---

## Struttura Pagina Proposta

### Sezione 0 — Sticky CTA Bar (sempre visibile)
- Mobile: barra fissa in basso con "Chiama ora" + "Ti richiamiamo"
- Desktop: sidebar fissa a destra
- Progress pills: 4 pallini che si riempiono man mano che i tool vengono completati
- Collassabile per non essere invasiva

### Sezione 1 — Hero
- H1: "Scopri se stai pagando troppo per luce e gas"
- Value prop: "4 strumenti interattivi, gratuiti, 2 minuti"
- Doppia CTA immediata + trust signals

### Sezione 2 — Tool 1: Profilo Energetico
- **Cosa fa**: quiz 3 step (tipo casa, persone, uso energia)
- **Output**: consumo stimato + fascia spesa
- **Perche funziona**: l'utente ottiene il primo dato concreto su di se
- **Source**: `06-profilo-energetico.html` + `landing-demo.html`

### Sezione 3 — Editoriale: "Perche la tua bolletta e piu alta di quello che dovrebbe essere"
- Asimmetria informativa, contratti vecchi, margine fornitori
- Costruisce urgenza e credibilita

### Sezione 4 — Tool 2: Composizione Bolletta (Donut)
- **Cosa fa**: mostra le 5 componenti della bolletta con donut chart
- **Output**: "Puoi controllare solo il 44% — la materia energia"
- **Perche funziona**: l'utente capisce DOVE vanno i suoi soldi e su quale voce puo agire
- **Chiave educativa**: "Cambiando fornitore risparmi solo su quella fetta, ma quella fetta vale"
- **Source**: `14-composizione-prezzo.html` (versione compatta)

### Sezione 5 — Editoriale: "Quanto puoi risparmiare cambiando fornitore"
- Numeri concreti: famiglia media risparmia 150-300 euro/anno
- Cambio gratuito dal 2007, zero interruzioni

### Sezione 6 — Tool 3: Calcolatore Risparmio
- **Cosa fa**: input bolletta mensile -> top 3 offerte con risparmio animato
- **Output**: "Con Sorgenia risparmi 218 euro/anno"
- **Perche funziona**: l'utente vede i soldi che sta perdendo, con nome e cognome
- **Source**: `12-calcolatore-risparmio.html`

### Sezione 7 — Editoriale: "Cambiare fornitore e gratis e sicuro"
- Demolisce obiezioni: niente costi, niente interruzione, 2-4 settimane
- Formato: 4 blocchi Q&A brevi

### Sezione 8 — Tool 4: Confronto Fornitori
- **Cosa fa**: card ranked per prezzo + qualita servizio clienti + recensioni
- **Output**: "Chi ti da il miglior prezzo E risponde quando hai un problema?"
- **Perche funziona**: colpisce il bisogno di sicurezza ("se ho un problema chi risponde?")
- **Source**: `02-confronto-fornitori.html` (NO scatter plot, troppo complesso per target)

### Sezione 9 — Reward: Riepilogo Personalizzato
- Se l'utente ha usato almeno 2 tool: riepilogo con i suoi dati
- "Vivi in appartamento, 3 persone, consumi 2.700 kWh/anno, puoi risparmiare 218 euro con Sorgenia"
- CTA forte: "Vuoi attivare? Parla gratis con un esperto"

### Sezione 10 — FAQ con Schema SEO
- 8 domande, markup Schema.org FAQPage
- `<details>/<summary>` nativo

---

## Meccanica Cross-Tool (localStorage)

I tool salvano dati in localStorage sotto una chiave unica (`ppn_lp_state`). Se usati in ordine, ogni tool successivo si pre-compila con i dati del precedente. Se usati standalone (utente che scrolla diretto a un tool), funzionano con input manuale.

```
Tool 1 (profilo) --> pre-fill Tool 2 (importo bolletta)
                 --> pre-fill Tool 3 (bolletta mensile)
                 --> inform Tool 4 (fornitore attuale)
Tool 3 (risparmio) --> inform Tool 4 (evidenzia fornitore)
                   --> inform Reward (risparmio + offerta)
Tutti --> progress pills + Reward condizionale
```

---

## Tool Esistenti da Riusare

| Tool nella pagina | File source | Cosa riusare |
|-------------------|------------|--------------|
| Tool 1 (Profilo) | `06-profilo-energetico.html` | Card design, meter, result box |
| Tool 1 (Wizard) | `landing-demo.html` | Step navigation JS, option cards, progress bar |
| Tool 2 (Donut) | `14-composizione-prezzo.html` | SVG donut (polarToXY, describeArc), dati 5 categorie, tips |
| Tool 3 (Risparmio) | `12-calcolatore-risparmio.html` | Card layout, animateCounter, offer data |
| Tool 4 (Confronto) | `02-confronto-fornitori.html` | Provider cards, accent bars, toggle |

---

## Decisioni di Design

| Decisione | Scelta | Perche |
|-----------|--------|--------|
| Scatter plot vs card per confronto | Card | Target 35-75 non legge scatter plot, card sono mobile-friendly |
| CSS-only vs JS per quiz | JS wizard | Piu facile salvare stato in localStorage, meno fragile in pagina lunga |
| Donut con toggle luce/gas | No toggle, auto-detect | Meno complessita, meno scelte per l'utente |
| Dark theme vs light | Light (con hero scuro) | Piu leggibile per target anziano, piu trust |
| Form callback inline vs modale | Modale slide-up | Non interrompe il flusso della pagina |
| Namespace CSS | `ppn-lp-` | Evita conflitti con ppn-deal, ppn-cta, ppn-callout in WordPress |

---

## Psicologia del Flusso

**Perche funziona per il target 35-75:**
- **Progressivo**: non chiede tutto subito, accompagna step by step
- **Concreto**: ogni step da un numero reale, non teoria
- **Il reward e il consiglio**: l'utente si sente "diagnosticato", come dal dottore
- **La CTA e naturale**: dopo aver visto che perde 200 euro/anno, chiamare un esperto gratuito e la cosa ovvia
- **Sicurezza**: il confronto fornitori mostra chi risponde quando c'e un problema (bisogno primario del target)
- **Niente gergo**: tutto in italiano semplice, font grande, touch target generosi

---

## Specifiche Tecniche

- **File output**: `work/landing-risparmio/landing-risparmio.html` (singolo file, CSS + JS embedded)
- **Palette**: navy #1f2340, purple #5a51ff, lime #d9f247, teal #00c5af, offwhite #fffdf7
- **Tipografia**: body 17px, heading con clamp(), touch target 48px min
- **Responsive**: mobile-first (<600px singola colonna, 600+ due colonne, 900+ layout completo)
- **JS**: IIFE senza globali, localStorage per persistenza
- **WordPress**: namespace ppn-lp-, reset scoped, pronto per estrazione in shortcode
- **Zero dipendenze esterne**: no React, no Chart.js, no librerie

---

## Idee Aperte / Da Esplorare

- [ ] Numero verde reale da inserire nelle CTA
- [ ] Dati offerte reali vs demo (attualmente hardcoded)
- [ ] Collegamento Google Sheets per aggiornamento dati offerte (sistema costanti gia pronto in `google-sheets-setup/`)
- [ ] A/B test: ordine dei tool (profilo prima vs risparmio prima)
- [ ] Integrazione analytics/tracking per misurare conversione per tool
- [ ] Form callback: backend WordPress (REST endpoint) vs servizio esterno
- [ ] Social proof: "X famiglie hanno risparmiato con noi" — servono dati reali
- [ ] Tool aggiuntivo potenziale: "Quanto consumi vs la media della tua zona" (dati ARERA regionali, tool mappa gia pronto come #07)

---

## Prossimi Passi

Quando si riparte, il piano di implementazione completo e in:
`~/.claude/plans/encapsulated-napping-babbage.md`

Ordine di build consigliato: CSS base → state management → Hero → Tool 1 → editoriali → Tool 3 → Tool 2 (donut) → Tool 4 → Sticky CTA → Reward → FAQ
