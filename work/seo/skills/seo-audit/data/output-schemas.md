# Output Schemas — SEO Audit System

Template output per ogni sub-skill. Le skill referenziano questo file invece di duplicare i formati.

## SERP-PROFILE

File: `.tmp/serp_profile.md`

```
# SERP PROFILE — {query}
Data: {YYYY-MM-DD}

## 1. Search Intent
Classificazione: {Informational | Commercial | Transactional | Navigational}
Se misto: {Primario}-{Secondario}
Ragionamento: {1-2 frasi}

## 2. Top 10 Risultati
| Pos | URL | Title | Tipo risultato |
|-----|-----|-------|----------------|

## 3. SERP Features
- Featured snippet: {tipo + URL fonte} / NON PRESENTE
- PAA: {lista numerata domande}
- Video carousel: {si/no, quanti}
- Local pack: {si/no}
- Sitelinks: {dominio}
- Knowledge panel: {entita}

## 4. AI Overview
Stato: {PRESENTE | NON PRESENTE | SCRAPING FALLITO}
Testo: {contenuto completo}
Fonti citate: {URL + anchor per ogni citazione}
Entita menzionate: {lista}

## 5. Entity Patterns
- Brand ricorrenti: {nome (frequenza)}
- Prezzi menzionati: {range}
- Date/anni: {lista}
- Keyword ricorrenti: {bigrammi top 5}
- Pattern title tag: {pattern comuni}

## 6. Competitor Presence
| Dominio | Posizioni | Tipo pagina | In default list? |
|---------|-----------|-------------|------------------|
```

---

## PAGE-PROFILE

File: `.tmp/page_profile_{label}.md`

```
# PAGE PROFILE — {URL}
Data: {YYYY-MM-DD}
Scrape status: {OK | PARTIAL | FAILED}
Label: {own | competitor_domain}

## 1. Meta Tags
- Title: {testo} ({N char})
- Description: {testo} ({N char})
- Canonical: {URL}
- Robots: {content}
- Hreflang: {si/no}

## 2. H-Tag Tree
{albero gerarchico indentato, es:}
H1: {testo}
  H2: {testo}
    H3: {testo}
  H2: {testo}
Anomalie: {H1 multipli | salti livello | nessuna}

## 3. Content
- Word count: {N}
- Paragrafi: {N}
- Liste puntate: {N}
- Tabelle: {N}
- Immagini: {N}
- Video embed: {N}
- Primo paragrafo: {primi 200 char}

## 4. Entita
- Brand: {lista}
- Prodotti/offerte: {lista}
- Prezzi: {valore + unita}
- Date: {lista}
- Luoghi: {lista}

## 5. Schema Markup
- JSON-LD types: {lista @type}
- Microdata: {si/no}
- Open Graph: {og:type, og:title}
- Twitter Card: {card type}
- Schema mancanti consigliati: {lista}

## 6. Link
- Interni: {N unique} | Anchor sample: {top 5}
- Esterni: {N unique} | Domini: {top 5}
- CTA: {N elementi} | Tipo: {bottone/link/form}

## 7. Core Web Vitals (mobile)
- LCP: {valore ms} — {GOOD | NEEDS_IMPROVEMENT | POOR}
- INP: {valore ms} — {GOOD | NEEDS_IMPROVEMENT | POOR}
- CLS: {valore} — {GOOD | NEEDS_IMPROVEMENT | POOR}
- Performance Score: {0-100}
- Se non disponibile: CWV NON DISPONIBILI — {motivo}
```

---

## DATA-REPORT

File: `.tmp/data_report.md`

```
# DATA REPORT
Data: {YYYY-MM-DD}
Fonti: {GSC | Ahrefs | Entrambe}
Dataset: {N query, N click, N impressions}

## 1. Overview
{metriche aggregate: click totali, impressions, CTR medio, posizione media}
Distribuzione posizioni: pos 1-3: N | 4-10: N | 11-20: N | 21-50: N | 50+: N

## 2. Quick Wins (top 10)
| Query | Pos | Impressions | Click attuali | Click potenziali | Delta |
|-------|-----|-------------|---------------|------------------|-------|
Criteri: pos 5-15, impressions > mediana

## 3. Low CTR Anomalies (top 10)
| Query | Pos | CTR reale | CTR atteso | Impressions | Azione |
|-------|-----|-----------|------------|-------------|--------|

## 4. Cannibalization
| Query | URL 1 (pos/click) | URL 2 (pos/click) | Severity |
|-------|--------------------|--------------------|----------|
{o: NON ANALIZZABILE — Pages.csv assente}

## 5. Content Gap (se Ahrefs)
| Keyword | Volume | KD | Competitor rankano | Noi | Gap |
|---------|--------|----|--------------------|-----|-----|

## 6. Top Opportunities (top 5)
Per ogni opportunita: keyword, ragionamento, azione suggerita, impatto stimato
```

---

## AUDIT-REPORT

File: `output/audit_YYYYMMDD_{slug}.md`

```
# SEO AUDIT REPORT — {query/URL}
Data: {YYYY-MM-DD}
Fonti dati: {lista file .tmp/ usati}
Pagina propria: {URL} / NON SPECIFICATA

## 1. Executive Summary
{3-5 bullet: stato attuale, gap principali, azione prioritaria}

## 2. Content Gaps
| Topic mancante | Presente in N competitor | In AI Overview? | Impatto | Azione |
|----------------|-------------------------|-----------------|---------|--------|

## 3. Entity Gaps
| Entita | In N competitor | In AIO? | Nella nostra pagina? | Azione |
|--------|-----------------|---------|----------------------|--------|

## 4. Structural Gaps
- Schema markup: {gap}
- Core Web Vitals: {own vs competitor}
- H-tag: {anomalie}
- Link profile: {gap}

## 5. Winning Patterns
{pattern dai top 3 SERP: title, struttura, contenuto citato in AIO}

## 6. Keyword Opportunities
{da data_report se disponibile, altrimenti: DATI INSUFFICIENTI}

## 7. Azioni Prioritizzate
| # | Azione | Dove | Perche | Impatto | Priority |
|---|--------|------|--------|---------|----------|
Priority: P0 (critico) | P1 (importante) | P2 (nice-to-have)

## 8. Structural Brief
- H-tag suggeriti: {H1 + H2 + H3 principali}
- Entity list target: {entita da integrare}
- Word count target: {N parole}
- Schema da aggiungere: {tipi}
- CWV fix: {azioni}
- FAQ suggerite: {da PAA + keyword informazionali}
- Internal linking: {suggerimenti link da/verso}

## 9. Data Coverage
{cosa e stato analizzato, cosa no e perche}
```
