---
name: page-analyzer
description: "Analisi strutturale e SEO di una singola pagina web. Scraping via Firecrawl, H-tag, contenuto, entita, schema, link, CWV via PageSpeed API. Input: URL. Output: .tmp/page_profile_{label}.md. Chiamata N volte dall'orchestratore. Attiva con: analizza pagina, page analysis, check URL."
---

# Page Analyzer

Prende una URL, la scrapa via MCP, estrae struttura completa (H-tag, entita, schema, link, CWV). Una skill, N pagine.

## Intent
- Obiettivo: profilo completo di una landing page che riveli struttura, forza e debolezza
- Ottimizza per: completezza estrazione dati (nessun elemento rilevante mancante)
- Sacrifica: interpretazione strategica (la fa gap-finder)
- Successo: gap-finder ha tutti i dati per cross-reference senza rileggere la pagina
- Fallimento: gap-finder deve richiedere ri-analisi per dati mancanti

## Gotchas
- **Firecrawl restituisce HTML parziale**: pagine con lazy loading o infinite scroll hanno contenuto tagliato. Verificare che il word count sia realistico (>200 parole per una landing page).
- **CWV API senza risultati**: PageSpeed Insights puo restituire dati vuoti per pagine nuove o con poco traffico. Segnalare "CWV non disponibile" invece di inventare metriche.
- **H1 nel template, non nel contenuto**: alcuni CMS mettono l'H1 nel template (brand name). Distinguere tra H1 semantico della pagina e H1 del layout.

## Runtime Rules
1. Firecrawl MCP per scraping. Se fallisce (403, timeout): WebFetch come fallback. Se anche quello fallisce: scrivere page_profile con status SCRAPE_FAILED, STOP.
2. CWV: WebFetch su PageSpeed Insights API (`https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url={URL}&strategy=mobile`). Estrarre LCP, INP, CLS. Free, no key.
3. H-tag: estrarre TUTTI gli heading H1-H6, testo esatto, gerarchia. Segnalare: H1 multipli, salti livello (H2→H4), H1 mancante, heading >70 char.
4. Schema markup: cercare tutti i `<script type="application/ld+json">`, classificare @type. Anche OG tags e Twitter Card.
5. Word count: parole nel body text, escluso nav/footer/sidebar. Usare Firecrawl markdown output per pulizia.
6. Link: interni (stesso dominio) vs esterni. Count totali + unique. Anchor text top 5.
7. Entita energy vertical: brand fornitori, prezzi (€/kWh, €/Smc, €/anno), date, luoghi. Pattern da `04_content_analyzer.py`.
8. Pagina dietro paywall/login/infinite scroll: segnalare limitazione, procedere con dati disponibili.

## Test Prompt

### Test 1 — Pagina competitor
Input: "Analizza https://selectra.net/energia/confronto/offerte-luce"
Output atteso: H-tag tree, word count, schema markup, CWV scores, link interni/esterni, entita energia.

### Test 2 — Pagina propria
Input: "Analizza https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/fixa-time/"
Output atteso: stessi criteri del Test 1. Nessun trattamento diverso.

### Test 3 — Edge case: URL inesistente
Input: "Analizza https://example.com/pagina-inesistente"
Output atteso: page profile con status SCRAPE_FAILED, errore documentato, nessun contenuto inventato.

## Input
- **url** (obbligatorio): URL completa della pagina
- **label** (opzionale): etichetta per file output (default: dominio estratto dalla URL)
- **skip_cwv** (opzionale): true/false (default false)
- Se URL mancante: STOP, chiedere.
- Se URL malformata: STOP, segnalare formato atteso.

## Workflow

### Step 1 — Page Scraping
Firecrawl(url) → contenuto HTML + markdown.
Se errore: WebFetch(url). Se errore: scrivere profile con status SCRAPE_FAILED, STOP.

### Step 2 — H-tag Architecture
Dal HTML estrarre ogni heading H1-H6: livello, testo esatto, ordine.
Costruire albero gerarchico. Segnalare anomalie:
- H1 multipli, salti livello, H1 mancante, heading >70 char

### Step 3 — Content Analysis
Dal markdown/testo pulito:
- Word count (escluso boilerplate)
- Conteggio: paragrafi, liste puntate, tabelle, immagini, video embed
- Primi 200 char body text (taglio editoriale)

### Step 4 — Entity Extraction
Dal body text identificare:
- Brand energia (fornitori italiani)
- Prodotti/offerte menzionate
- Prezzi con valuta e unita (€/kWh, €/Smc, €/anno)
- Date e periodi temporali
- Localita geografiche

### Step 5 — Schema Markup
Dal HTML cercare:
- `<script type="application/ld+json">` → parsare, estrarre @type
- Open Graph tags (og:title, og:description, og:type)
- Twitter Card tags
Classificare: quali tipi presenti, quali mancanti per il tipo di pagina.

### Step 6 — Link Analysis
- Link interni: count unique + anchor text top 5
- Link esterni: count unique + domini top 5
- CTA: bottoni, link con classi CTA, form actions

### Step 7 — Core Web Vitals
WebFetch su PageSpeed Insights API (se skip_cwv != true).
Dal JSON estrarre:
- LCP: valore ms + rating (GOOD <2500, NEEDS_IMPROVEMENT <4000, POOR)
- INP: valore ms + rating (GOOD <200, NEEDS_IMPROVEMENT <500, POOR)
- CLS: valore + rating (GOOD <0.1, NEEDS_IMPROVEMENT <0.25, POOR)
- Performance score (0-100)
Se API non risponde: "CWV NON DISPONIBILI", procedere.

### Step 8 — Meta Tags
- Title tag (testo + lunghezza char)
- Meta description (testo + lunghezza char)
- Canonical URL, Robots meta, Hreflang

### Step 9 — Validazione & Output
Verificare: scrape OK, H-tags estratti, word count presente, CWV tentato.
Scrivere `.tmp/page_profile_{label}.md` seguendo schema in `data/output-schemas.md` sezione PAGE-PROFILE.

## Output
File: `.tmp/page_profile_{label}.md` — formato completo in `data/output-schemas.md`

## QA Gates
| Gate | Criterio | Soglia |
|------|----------|--------|
| Scrape | Pagina scrapata con contenuto non vuoto | Obbligatorio (o FAILED documentato) |
| H-tags | Almeno H1 + H2 estratti | Obbligatorio |
| Word count | Valore numerico presente | Obbligatorio |
| CWV | PageSpeed API chiamata | Obbligatorio (o errore documentato) |
| Zero invenzione | Nessun heading, prezzo, o dato inventato | 100% |

---
v0.1 — Questa skill ha bisogno di 3-5 usi reali prima di stabilizzarsi. Dopo ogni uso: cosa ha funzionato, cosa si e rotto, cosa era ambiguo. Aggiornare solo con evidenze.
