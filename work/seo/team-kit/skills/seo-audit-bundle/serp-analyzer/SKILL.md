---
name: serp-analyzer
description: "Analisi SERP completa per una query: top 10 risultati, search intent, SERP features (snippet, PAA, AI Overview), entity pattern. Input: query. Output: .tmp/serp_profile.md. Attiva con: analizza SERP, SERP analysis, check SERP, cosa rankano per X."
---

# SERP Analyzer

Prende una query, scrapa la SERP via MCP, produce un profilo strutturato con intent, features, AI Overview, pattern entita.

## Intent
- Obiettivo: profilo SERP completo che riveli intent di Google e opportunita di posizionamento
- Ottimizza per: accuratezza dati raccolti (URL, title, posizione) e interpretazione intent
- Sacrifica: analisi semantica profonda dei contenuti (lo fa page-analyzer)
- Successo: gap-finder identifica pattern vincenti senza rileggere la SERP
- Fallimento: dati mancanti o intent mal classificato → raccomandazioni fuorvianti

## Gotchas
- **SERP localizzata**: i risultati cambiano per localita e lingua. Dichiarare sempre da dove arriva lo snapshot (country/language del tool usato).
- **AI Overview non scrapabile**: il contenuto AIO e spesso bloccato o renderizzato via JS. Se il fetch fallisce, documentare e non inventare.
- **PAA dinamiche**: le PAA cambiano ad ogni refresh. Catturare le prime visibili e dichiarare che non sono esaustive.

## Runtime Rules
1. Usare Firecrawl MCP per scrapare la SERP. Fallback: WebSearch.
2. Classificare intent in ESATTAMENTE 1 delle 4 categorie: Informational, Commercial, Transactional, Navigational. Se misto: primario + secondario.
3. Per ogni risultato top 10: URL, title tag, meta description, posizione, tipo risultato.
4. PAA: estrarre TUTTE le domande visibili, non solo le prime 4.
5. AI Overview: se presente, testo completo + fonti citate (URL + anchor). Se scraping AIO fallisce: documentare, procedere.
6. Entity patterns: entita ricorrenti nei title/description (brand, prodotti, prezzi, date).
7. Non ripetere query piu di 2 volte se WebSearch fallisce. Segnalare e procedere con dati parziali.

## Test Prompt

### Test 1 — Query commercial
Input: "Analizza la SERP per 'offerte luce prezzo fisso 2026'"
Output atteso: 10 risultati con URL/title, intent Commercial (o Commercial-Informational), almeno 4 PAA, check AI Overview, entity list con brand energia.

### Test 2 — Query branded/navigational
Input: "SERP analysis per 'selectra offerte luce'"
Output atteso: intent Navigational/Branded, segnalazione che risultati dominati da singolo brand.

### Test 3 — Edge case: query senza senso
Input: "Analizza SERP per 'asdkjhasd'"
Output atteso: segnala SERP vuota/anomala, non inventa dati.

## Input
- **query** (obbligatorio): stringa di testo (keyword o frase di ricerca)
- **market**: default "it" (Italia)
- **device**: default "mobile"
- Se query mancante: STOP, chiedere.

## Workflow

### Step 1 — SERP Scraping
Firecrawl MCP sulla query → risultati grezzi.
Per ogni risultato (top 10) estrarre:
- Posizione, URL, Title tag, Meta description
- Tipo risultato: organic, featured snippet, video, local pack, PAA, sitelinks

### Step 2 — SERP Features Detection
Dalla SERP identificare:
- Featured snippet: tipo (paragraph, list, table) + contenuto + URL fonte
- People Also Ask: tutte le domande (minimo 8 se presenti)
- AI Overview: presente? Se si → Step 2b
- Video carousel, Local pack, Sitelinks, Knowledge panel

### Step 2b — AI Overview Analysis (se presente)
Firecrawl/WebFetch per estrarre:
- Testo completo AI Overview
- Fonti citate: URL + anchor per ogni citazione
- Entita menzionate nell'AIO
Se scraping AIO fallisce: documentare "AIO SCRAPING FALLITO", procedere.

### Step 3 — Intent Classification
Basandosi su:
- Tipo risultati dominanti (guide/blog → info, comparatori → commercial, pagine prodotto → transactional)
- SERP features (PAA → info signal, shopping → transactional)
- Keyword modifier (migliore/confronto = commercial, come/cosa = info, acquista/attiva = transactional)

### Step 4 — Entity & Pattern Extraction
Dai title/description top 10:
- Brand piu citati (frequenza)
- Prezzi menzionati (range)
- Date/anni, keyword ricorrenti (bigrammi top 5)
- Pattern title tag (es. "X: le migliori offerte [anno]")

### Step 5 — Competitor Domain Analysis
Per ogni dominio nei top 10:
- Quante posizioni occupa
- Tipo pagine (hub, category, product, blog)
- Presente nella lista competitor default (`data/competitors.md`)?

### Step 6 — Validazione & Output
Verificare: almeno 7 risultati estratti, intent classificato, AIO check eseguito.
Scrivere `.tmp/serp_profile.md` seguendo schema in `data/output-schemas.md` sezione SERP-PROFILE.

## Output
File: `.tmp/serp_profile.md` — formato completo in `data/output-schemas.md`

## QA Gates
| Gate | Criterio | Soglia |
|------|----------|--------|
| Results | Almeno 7 risultati top 10 con URL + title | >= 7 |
| Intent | Intent primario assegnato | Obbligatorio |
| PAA | Almeno 4 PAA se presenti nella SERP | >= 4 o "nessuna" |
| AIO check | AI Overview verificato (anche se non presente) | Obbligatorio |
| Zero invenzione | Nessun URL, title o dato inventato | 100% |

---
v0.1 — Questa skill ha bisogno di 3-5 usi reali prima di stabilizzarsi. Dopo ogni uso: cosa ha funzionato, cosa si e rotto, cosa era ambiguo. Aggiornare solo con evidenze.
