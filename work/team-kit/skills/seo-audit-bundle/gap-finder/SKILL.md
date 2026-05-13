---
name: gap-finder
description: "Cross-referenzia output di serp-analyzer, page-analyzer, data-analyzer. Produce audit finale: content gaps, entity gaps, structural gaps, winning patterns, keyword opportunities, azioni prioritizzate, structural brief. Attiva con: trova gap, gap analysis, produci audit finale."
---

# Gap Finder

Incrocia tutti i dati raccolti dalle altre sub-skill e produce IL deliverable finale: audit report con gap, pattern e brief azionabile.

## Intent
- Obiettivo: audit report azionabile — COSA manca, COSA migliorare, in che ORDINE
- Ottimizza per: azionabilita (ogni raccomandazione dice cosa/dove/perche) e prioritizzazione
- Sacrifica: completezza enciclopedica (meglio 10 azioni precise che 50 generiche)
- Successo: Alessandro o un content agent usa il report direttamente senza chiedere chiarimenti
- Fallimento: raccomandazioni vaghe tipo "migliora il contenuto" senza dettaglio

## Gotchas
- **False gap**: un topic presente in 2 competitor ma non nella own page potrebbe non essere rilevante (competitor diversi, intent diverso). Verificare che il gap sia effettivamente una mancanza, non una scelta.
- **Raccomandazioni circolari**: "aggiungi piu contenuto" non e una raccomandazione — e una tautologia. Ogni azione deve specificare COSA aggiungere, DOVE, e PERCHE migliorerebbe il ranking.
- **Dati insufficienti confusi con gap reali**: se manca un page_profile perche il scraping e fallito, non confondere i dati mancanti con gap SEO.

## Runtime Rules
1. Leggere TUTTI i file `.tmp/` disponibili prima di iniziare. Non partire se manca almeno 1 serp_profile O almeno 1 page_profile.
2. Confronto sempre: own_page vs competitors. Se no "own page" esplicita: benchmark = mediana competitor.
3. Content gaps: topic/heading presenti in 2+ competitor ma assenti nella own page.
4. Entity gaps: entita in 2+ competitor ma assenti. Priorita massima se anche in AI Overview.
5. Ogni raccomandazione ha PRIORITY: P0 (critico, subito), P1 (importante, questa settimana), P2 (nice-to-have).
6. Il brief strutturale deve essere specifico abbastanza per un content agent (H-tag esatti, entita, word count).
7. FAQ suggerite: da PAA (serp_profile) + keyword informazionali con trigger "cos/come/quando/perche/qual/quanto".
8. Dati insufficienti per una sezione → scrivere "DATI INSUFFICIENTI: {motivo}" invece di speculare.

## Test Prompt

### Test 1 — Dati completi
Input: serp_profile + 4 page_profiles (1 own + 3 competitor) + data_report
Output atteso: almeno 5 content gaps, almeno 3 entity gaps, brief strutturale con H2 suggeriti, azioni con P0/P1/P2.

### Test 2 — Dati parziali
Input: solo serp_profile + page_profile_papernest (no competitor, no data report)
Output atteso: report utile basato su SERP data, sezioni non analizzabili segnalate, nessun dato inventato.

### Test 3 — Edge case: gap minimi
Input: pagina propria molto simile ai competitor
Output atteso: segnala "gap minimi", sposta focus su CWV, schema, AIO optimization, keyword long-tail.

## Input
Obbligatorio (almeno 1 di ciascuno):
- `.tmp/serp_profile.md` (da serp-analyzer)
- `.tmp/page_profile_*.md` (almeno 1, da page-analyzer)

Opzionale:
- `.tmp/data_report.md` (da data-analyzer)
- `.tmp/page_profile_own.md` (se presente = pagina da migliorare)

Se nessun file: STOP, segnalare input necessari.

## Workflow

### Step 1 — Input Loading
Leggere tutti i `.tmp/` files. Inventariare: N page profiles, SERP: si/no, data report: si/no.
Identificare quale page profile e "own" (se label contiene "own" o "papernest").
Se manca serp_profile E page_profiles: STOP.

### Step 2 — Benchmark Construction
Se own page presente:
- own = page_profile con label own/papernest
- competitors = tutti gli altri page_profiles
Se no own page: benchmark = mediana metriche competitor.
Calcolare metriche aggregate competitor: word count medio, N H2 medio, entita uniche (union), schema types, CWV medie.

### Step 3 — Content Gap Analysis
Confronto own vs competitor su:
- Topic coverage: heading competitor non coperti dalla own
- Word count: se own < competitor medio × 0.7 → gap significativo
- Content elements: tabelle, liste, FAQ, video presenti nei competitor ma non in own
- Content depth: sezioni con H3 nei competitor ma non in own

### Step 4 — Entity Gap Analysis
a) Union entita da tutti i competitor page_profiles
b) Intersezione con entita AI Overview (dal serp_profile)
c) Differenza con entita own page
d) Ordinare per frequenza nei competitor
e) Segnalare separatamente: "entita in AI Overview assenti dalla tua pagina" → priorita massima

### Step 5 — Structural Gap Analysis
a) Schema markup: tipi usati da competitor ma non da own
b) H-tag: anomalie own vs struttura pulita competitor
c) CWV: own vs competitor. POOR dove competitor ha GOOD → gap critico
d) Link profile: rapporto interni/esterni, anchor diversity
e) Meta tags: lunghezza title/description, keyword nel title

### Step 6 — Winning Patterns
Dal serp_profile:
a) Pattern title tag top 3
b) Pattern struttura contenuto top 3
c) Contenuto citato in AI Overview (tabelle, FAQ, definizioni)
d) PAA → FAQ da integrare

### Step 7 — Keyword Opportunities (se data_report)
a) Quick wins top 5 → collegare a content gap specifici
b) Low CTR → suggerire riscrittura meta basata su winning patterns
c) Content gap Ahrefs → keyword dove competitor rankano e noi no
d) Cannibalization → suggerire consolidamento o differenziazione

### Step 8 — Azioni Prioritizzate
Per ogni gap, formulare azione:
- **COSA**: descrizione precisa (es. "Aggiungere H2 'Confronto offerte prezzo fisso' con tabella comparativa")
- **DOVE**: sezione della pagina
- **PERCHE**: dato che supporta (es. "3/5 competitor hanno questa sezione")
- **IMPATTO**: alto/medio/basso con ragionamento
- **PRIORITY**: P0/P1/P2
Ordinare per priority, poi impatto.

### Step 9 — Structural Brief
Sintesi implementabile:
- H-tag architecture suggerita (H1 + H2 + H3 principali)
- Entity list da integrare (con contesto d'uso)
- Word count target (competitor benchmark + 20%)
- Schema markup da aggiungere
- CWV fix prioritarie
- FAQ suggerite (da PAA non coperte)
- Internal linking suggestions (link da/verso la pagina)

### Step 10 — Validazione & Output
Verificare: tutti i .tmp/ usati, almeno 3 content gap, ogni azione ha COSA/DOVE/PERCHE/PRIORITY.
Scrivere `output/audit_YYYYMMDD_{slug}.md` seguendo schema in `data/output-schemas.md` sezione AUDIT-REPORT.

## Output
File: `output/audit_YYYYMMDD_{slug}.md` — formato completo in `data/output-schemas.md`

## QA Gates
| Gate | Criterio | Soglia |
|------|----------|--------|
| Input coverage | Tutti i .tmp/ disponibili letti e usati | 100% |
| Content gaps | Almeno 3 specifici (se dati sufficienti) | >= 3 |
| Actions | Ogni azione ha COSA + DOVE + PERCHE + PRIORITY | 100% |
| Brief | H-tags + entity list + word count target presenti | Obbligatorio |
| Zero speculazione | Ogni affermazione supportata da dato .tmp/ | 100% |
| Data coverage | Sezione 9 documenta cosa analizzato e cosa no | Obbligatorio |

---
v0.1 — Questa skill ha bisogno di 3-5 usi reali prima di stabilizzarsi. Dopo ogni uso: cosa ha funzionato, cosa si e rotto, cosa era ambiguo. Aggiornare solo con evidenze.
