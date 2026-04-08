# CLAUDE.md — CTA Analysis

This file provides guidance to Claude Code (claude.ai/code) when working in this project.

## Cosa è questo progetto

Analisi e ottimizzazione del piazzamento CTA sulle pagine papernest.it (mercato italiano luce/gas).
Obiettivo: massimizzare traffico interno verso pagine target + conversioni tramite 4 tipi di CTA.

## Le 4 CTA

1. **Tool landing risparmio** — CTA interattiva che porta al simulatore/calcolatore risparmio
2. **CTA call base** — invito a chiamare il centralino papernest
3. **CTA X-or-Y** — porta alla pagina di confronto fornitori
4. **CTA landing risparmio statica** — porta alla pagina landing risparmio (versione non interattiva)

## Obiettivi principali

1. **Traffico**: portare utenti dalle pagine organiche verso le pagine target (linkate dalle CTA)
2. **Conversione**: massimizzare il tasso di conversione tramite la CTA giusta sulla pagina giusta

## Approccio strategico

Classificare le pagine per intent, dare uno score basato su dati business + traffico, assegnare pattern CTA ottimali per tipo di pagina.

### Classificazione intent (proposta a 4 livelli)

| Intent | Esempi URL | Comportamento utente |
|---|---|---|
| **Navigazionale** | numero-verde, area-clienti, modulistica | Cerca info specifica di un fornitore, non vuole comprare |
| **Informazionale** | guide, differenza-enel, cos'è-il-PUN | Cerca informazioni generali, fase awareness |
| **Comparativa** | offerte, recensioni, compara, x-or-y | Confronta opzioni, fase consideration |
| **Transazionale** | allaccio, voltura, subentro, disdetta | Vuole agire, fase decision |

### Scoring (da definire)

Combinazione pesata di:
- **Traffico** (clicks_ga) → dimensione dell'opportunità
- **Conversion gap** (C2P attuale vs benchmark per intent type) → margine di miglioramento
- **Valore business** (CM3_e) → impatto economico
- **Intent type** → determina quale pattern CTA assegnare

### Pattern CTA (da definire)

Un pattern = **tipo CTA** × **posizione** (above fold, mid, bottom) × **framing** (urgenza, risparmio, confronto).
Pattern diversi per intent type diversi.

## Dati disponibili

### CSV KPIs (`input2/CTA ANALISI -KPIs.csv`)
778 pagine papernest.it con dati business (gen 2026 → oggi):

| Colonna | Significato |
|---|---|
| url | URL della pagina |
| clicks_gsc | Click da Google Search Console (traffico organico) |
| clicks_ga | Click/sessioni da Google Analytics |
| Ps | Prospects (lead generati) |
| PPs | Prospect qualificati |
| APs | Prospect accettati |
| clients_e | Clienti stimati |
| CM1_e | Contribution Margin 1 stimato |
| CM3_e | Contribution Margin 3 stimato |
| C2P | Conversion rate → Prospect (da GA clicks) |
| C2PP | Conversion rate → Prospect qualificato |
| TR | Tasso (clients/APs o simile — da confermare) |

### Dati aggiuntivi (da richiedere ad Alessandro)
- Export GSC con query per validazione intent
- Export Ahrefs (keyword, posizioni)
- Inventario CTA attuale (quale CTA è su quale pagina)
- Click tracking CTA (GA4 events, se esistono)

## Pipeline prevista

```
Step 0 — Inventario CTA attuale (baseline)
Step 1 — Classificazione intent (auto da URL + GSC query)
Step 2 — Scoring pagine (traffico × conversion gap × CM3)
Step 3 — Definizione pattern CTA per intent type
Step 4 — Assegnazione pattern alle top 100 pagine
Step 5 — Deploy CTA (manuale o script)
Step 6 — Misurazione (4 settimane, click tracking + KPI delta)
```

## Domande aperte (da risolvere prima di procedere)

1. Inventario CTA attuale — esiste? O le CTA vanno piazzate da zero?
2. Click tracking sulle CTA — GA4 events disponibili?
3. Come si inseriscono le CTA nelle pagine? (shortcode WP, blocco Gutenberg, HTML)
4. Metrica primaria per il manager? (CM3, prospects, conversion rate)
5. Colonna TR nel CSV — confermare significato esatto
6. Timeline del progetto
7. A/B test possibile o solo before/after?

## Convenzioni

- Script Python in pipeline con prefisso numerico: `00_`, `01_`, etc.
- Output intermedi in `.tmp/` (non committati)
- Dati raw in `input/` e `input2/`, output analisi in `output/`
