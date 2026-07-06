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
**Spec completa**: `SPEC_CTA_PATTERNS.md` (8 pattern, condizioni, esempi, distribuzione)

### Classificazione intent (4 livelli, automatica da URL)

| Intent | N. pagine | Comportamento utente |
|---|---|---|
| **Informazionale** | 423 (54%) | Cerca info generali, fase awareness |
| **Navigazionale** | 146 (19%) | Cerca info specifica fornitore |
| **Comparativa** | 107 (14%) | Confronta opzioni, fase consideration |
| **Transazionale** | 101 (13%) | Vuole agire, fase decision |

### Scoring

```
score = 0.35 × PPs_norm + 0.25 × TR_norm + 0.25 × GA_norm + 0.15 × CM3_norm
```

- PPs 35% (metrica primaria — i clients vengono dai PPs)
- TR 25% (qualità del funnel)
- GA 25% (dimensione opportunità)
- CM3 15% (valore economico, peso leggero)
- Normalizzazione 0-1 **entro ciascun intent group** (non globale — evita che nav con PPs alti dominino info)
- Esempio completo con calcolo step-by-step in `SPEC_CTA_PATTERNS.md § Scoring`

### 8 Pattern CTA (2 CTA per pagina)

| Pattern | CTA 1 (pos) | CTA 2 (pos) | Target |
|---|---|---|---|
| P1 | Call (mid) | X-or-Y (fine) | Nav standard |
| P2 | Call (mid) | Tool (3/4) | Nav leaky funnel |
| P3 | L.Statica (mid) | X-or-Y (fine) | Info basso traffico |
| P4 | L.Statica (mid) | Tool (3/4) | Info alto traffico |
| P5 | Call (mid) | L.Statica (3/4) | Trans standard |
| P6 | Tool (3/4) | X-or-Y (fine) | Comparativa |
| P7 | L.Statica (mid) | L.Statica (3/4) | Info zero-PPs |
| P8 | Tool (mid) | Call (3/4) | Trans high-intent |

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

### WP Content Export (`input2/export_nrj0_4-2.csv`)
Export WordPress con ID, Content (HTML), Permalink — 150k righe.
Contiene i blocchi CTA attuali: `ppn-cta-block-double` (call), `ppn-cta-fullwidth`, `ppn-callout` (info, non CTA), `ppn-deal`, `ppn-deals-list`.
Le 3 nuove CTA (Tool, X-or-Y, Landing statica) non sono nell'export — da caricare.

### Dati non disponibili
- Click tracking CTA (GA4 events) — non esistono
- Export GSC separato — solo clicks_gsc nel CSV KPIs

## Pipeline

```
Step 0 — Classificazione + scoring + pattern assignment ✅ (00_classify_and_score.py)
Step 1 — Deploy CTA sulle 150 pagine (costanti WP → blocco Gutenberg)
Step 2 — Misurazione post-deploy (4+ settimane, before/after su PPs e TR)
```

## Domande risolte

1. **Inventario CTA attuale** — solo CTA call (`ppn-cta-block-double`) su quasi tutte le pagine. Le 3 nuove (Tool, X-or-Y, Landing statica) implementate di recente, da caricare.
2. **Click tracking** — non disponibile in GA4
3. **Inserimento CTA** — costante WP → caricata nel blocco Gutenberg col testo
4. **Metrica primaria** — PPs (prospect qualificati), poi TR (conversion rate)
5. **TR** — clients / APs (o viceversa)
6. **Timeline** — un paio di giorni per analisi, poi deploy + misurazione
7. **A/B test** — no, approccio before/after. Prima pattern, poi deploy, poi misurazione

## File principali

| File | Ruolo |
|---|---|
| `SPEC_CTA_PATTERNS.md` | Spec completa: 8 pattern, scoring con esempio, condizioni, distribuzione |
| `00_classify_and_score.py` | Script: classify → score → assign pattern → output CSV |
| `.tmp/top150_patterns.csv` | 150 pagine selezionate con pattern assegnato |
| `.tmp/top150_patterns.xlsx` | Stesso dato in Excel, un tab per pattern + tab ragionamento |
| `.tmp/all_classified.csv` | Tutte le 777 pagine classificate (P6, P7 qui) |
| `input2/CTA ANALISI -KPIs.csv` | Dati business (778 righe) |
| `input2/export_nrj0_4-2.csv` | Export WP contenuti (150k righe) |

## Convenzioni

- Script Python in pipeline con prefisso numerico: `00_`, `01_`, etc.
- Output intermedi in `.tmp/` (non committati)
- Dati raw in `input/` e `input2/`, output analisi in `output/`
