# Tool Interattivi — Brainstorming Papernest

15 tool interattivi per il sito Papernest (mercato luce e gas Italia).
Ogni file HTML è standalone, apribile nel browser, zero dipendenze esterne.

## Come usarli
1. Apri qualsiasi file `.html` nel browser
2. I dati sono demo — in produzione verranno sostituiti dalle costanti WordPress
3. Vedi `costanti-template.md` per la lista completa delle costanti e il formato

## HTML + CSS Puro (10 tool)

| # | File | Tool | Interattività | Keyword target |
|---|------|------|---------------|----------------|
| 01 | `html-css/01-quiz-offerta-ideale.html` | Quiz Offerta Ideale | 5 domande radio → offerta consigliata | "quale offerta luce scegliere" |
| 02 | `html-css/02-confronto-fornitori.html` | Confronto Fornitori | Toggle luce/gas, card hover | "confronto fornitori energia" |
| 03 | `html-css/03-decodifica-bolletta.html` | Decodifica Bolletta | Accordion voci bolletta + barra % | "come leggere bolletta luce" |
| 04 | `html-css/04-checklist-cambio.html` | Checklist Cambio Fornitore | Checkbox step + progress bar | "come cambiare fornitore energia" |
| 05 | `html-css/05-recensioni-aggregate.html` | Recensioni Aggregate | Filtro tab + card stile social | "recensioni fornitori opinioni" |
| 06 | `html-css/06-profilo-energetico.html` | Profilo Energetico Casa | Form visuale icone → fascia consumo | "quanto consuma la mia casa" |
| 07 | `html-css/07-mappa-prezzi-italia.html` | Mappa Italia Prezzi | SVG hover regioni + toggle luce/gas | "prezzo energia per regione" |
| 08 | `html-css/08-glossario-bolletta.html` | Glossario Bolletta | A-Z tabs, 23 termini | "termini bolletta significato" |
| 09 | `html-css/09-timeline-mercato.html` | Timeline Mercato Libero | Timeline scrollabile, eventi espandibili | "mercato libero energia timeline" |
| 10 | `html-css/10-tabella-offerte-filtrabili.html` | Tabella Offerte Filtrabili | Filtri CSS :has(), 10 offerte | "migliori offerte luce gas 2026" |

## HTML + CSS + JavaScript (5 tool)

| # | File | Tool | Interattività | Keyword target |
|---|------|------|---------------|----------------|
| 11 | `javascript/11-simulatore-costo-annuale.html` | Simulatore Costo Annuale | Slider consumo → barre animate real-time | "simulatore costo energia annuale" |
| 12 | `javascript/12-calcolatore-risparmio.html` | Calcolatore Risparmio | Input spesa → card risparmio animate | "quanto risparmio cambiando fornitore" |
| 13 | `javascript/13-configuratore-offerta.html` | Configuratore Offerta | 4 step animati → top 3 offerte | "trova offerta energia personalizzata" |
| 14 | `javascript/14-composizione-prezzo.html` | Analisi Composizione Prezzo | Donut chart SVG animato + toggle | "composizione bolletta prezzo" |
| 15 | `javascript/15-comparatore-prezzo-qualita.html` | Comparatore Prezzo vs Qualità | Scatter plot interattivo + dettagli | "miglior rapporto qualità prezzo energia" |

## Perché non replicabili da AI Overview
Tutti i tool richiedono **interazione utente** (click, input, filtri, selezioni) — Google AI Overview può solo restituire risposte statiche.

## Sistema Costanti
Formato: `$ita_nrj_{fornitore}_{nOfferta}_{campo}$`
Vedi `costanti-template.md` per la documentazione completa.

## Note per la presentazione
- I tool CSS puro sono più leggeri e performanti (Core Web Vitals)
- I tool JS offrono interattività avanzata (calcoli real-time, animazioni)
- Ogni tool ha uno stile visivo diverso per mostrare versatilità
- Tutti responsive (desktop, tablet, mobile)
- SEO: meta tag, JSON-LD schema dove rilevante, HTML semantico
