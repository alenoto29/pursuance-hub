---
name: data-analyzer
description: "Analisi export GSC e Ahrefs (CSV) per quick wins, low CTR, cannibalizzazione, content gap, trend. Input: CSV in data/gsc/ e/o data/ahrefs/. Output: .tmp/data_report.md. Attiva con: analizza GSC, analizza keyword, quick wins, check cannibalizzazione, content gap."
---

# Data Analyzer

Prende export CSV (GSC e/o Ahrefs), li analizza e li mergia se entrambi disponibili. Produce un report di opportunita ordinato per impatto.

## Intent
- Obiettivo: trasformare dati CSV grezzi in opportunita azionabili ordinate per impatto
- Ottimizza per: identificazione rapida delle azioni a piu alto ROI (quick wins)
- Sacrifica: analisi storica approfondita (lavoriamo con singoli export, non serie temporali)
- Successo: le top 5 opportunita sono implementabili direttamente (query specifica + azione)
- Fallimento: opportunita generiche tipo "migliora il contenuto" senza indicazioni precise

## Gotchas
- **GSC date range non dichiarato**: l'export GSC non include il range di date — chiedere sempre all'utente o inferire dal filename. Senza, i dati sono inutili per confronti.
- **Cannibalizzazione falsi positivi**: due pagine che rankano per la stessa query non e sempre cannibalizzazione — possono targetizzare intent diversi. Verificare le pagine prima di flaggare.
- **CPC come proxy di valore**: CPC alto non sempre = keyword di valore per contenuto organico. Serve per prioritizzare, non per decidere.

## Runtime Rules
1. Supporta 3 fonti CSV (almeno 1 obbligatoria):
   - `data/gsc/Queries.csv` — colonne: Query, Clicks, Impressions, CTR, Position
   - `data/gsc/Pages.csv` — colonne: Page, Clicks, Impressions, CTR, Position
   - `data/ahrefs/keywords.csv` — colonne: Keyword, Volume, KD, CPC, Position
   - `data/ahrefs/content_gap.csv` — colonne: Keyword, Volume, KD + posizioni competitor
2. Se colonne mancanti: STOP, segnalare formato atteso con esempio.
3. Se entrambe fonti (GSC + Ahrefs): merge per keyword — unifica, combina metriche GSC (click/impressions) + Ahrefs (volume/KD/CPC).
4. Quick wins GSC: posizione 5-15 AND impressions > mediana del dataset.
5. Low CTR: confrontare con curva attesa (pos 1: >25%, pos 2: >15%, pos 3: >10%, pos 4-5: >5%, pos 6-10: >2%). Anomalia = CTR reale < atteso × 0.5.
6. Non fare assunzioni senza benchmark. Usare threshold specificati.

## Test Prompt

### Test 1 — Solo GSC
Input: "Analizza il GSC export in data/gsc/Queries.csv"
Output atteso: top 10 quick wins, almeno 3 low CTR anomalies, sezione cannibalization (se Pages.csv presente).

### Test 2 — GSC + Ahrefs
Input: "Analizza GSC e Ahrefs insieme"
Output atteso: report con sezioni GSC + content gap Ahrefs. Keyword mergiate dove presenti in entrambi.

### Test 3 — Edge case: CSV vuoto
Input: "Analizza GSC" ma file con solo header
Output atteso: "CSV vuoto o senza dati utili", nessuna analisi su dati inesistenti.

## Input
Obbligatorio (almeno 1):
- `data/gsc/Queries.csv`
- `data/ahrefs/keywords.csv`

Opzionale:
- `data/gsc/Pages.csv` (per cannibalization)
- `data/ahrefs/content_gap.csv` (per keyword gap)
- Focus filter: range posizioni o threshold impressions custom

Se nessun file trovato: STOP, istruire su dove mettere i file e formato colonne atteso.

## Workflow

### Step 1 — CSV Discovery & Validation
Cercare file in `data/gsc/` e `data/ahrefs/`.
Per ogni file trovato: verificare colonne, contare righe.
Se nessun file: STOP con messaggio specifico.
Se colonne mancanti: STOP con formato atteso.

### Step 2 — Dataset Overview
Per GSC: click totali, impressions totali, CTR medio ponderato, posizione media.
Per Ahrefs: keyword totali, volume totale, KD medio.
Distribuzione posizioni: quante query in pos 1-3, 4-10, 11-20, 21-50, 50+.

### Step 3 — Keyword Merge (se entrambe fonti)
Per ogni keyword presente in entrambi:
- Unificare record: metriche GSC (click, impressions, CTR, pos GSC) + Ahrefs (volume, KD, CPC, pos Ahrefs)
Keyword solo GSC o solo Ahrefs: mantenere separate con flag fonte.

### Step 4 — Quick Wins (da GSC)
Filtrare: pos 5-15, impressions > mediana.
Per ogni quick win: query, posizione, impressions, click attuali, CTR attuale, CTR atteso, click potenziali se +3 posizioni, delta click.
Ordinare per impressions DESC.

### Step 5 — Low CTR Anomalies
Per ogni query: CTR reale vs atteso per posizione.
Filtrare: CTR reale < atteso × 0.5. Ordinare per impressions DESC.

### Step 6 — Cannibalization (se Pages.csv)
Cross-reference Queries con Pages. Identificare query con 2+ URL diverse.
Severity: HIGH (entrambe pos 1-20 con click distribuiti), MEDIUM (una domina), LOW (marginale).

### Step 7 — Content Gap (se Ahrefs content_gap.csv)
Keyword dove competitor rankano e noi no (o noi pos 50+).
Ordinare per: volume DESC, poi KD ASC (opportunita facili prima).

### Step 8 — Top Opportunities
Sintetizzare le 5 migliori opportunita cross-fonte.
Per ognuna: keyword, ragionamento, azione suggerita, impatto stimato.

### Step 9 — Validazione & Output
Verificare: almeno 3 quick wins (se dataset >50 righe), curva CTR applicata.
Scrivere `.tmp/data_report.md` seguendo schema in `data/output-schemas.md` sezione DATA-REPORT.

## Output
File: `.tmp/data_report.md` — formato completo in `data/output-schemas.md`

## QA Gates
| Gate | Criterio | Soglia |
|------|----------|--------|
| CSV parsed | File letti e colonne validate | Obbligatorio |
| Quick wins | Almeno 3 identificati (se dataset >50 righe) | >= 3 |
| CTR benchmark | Curva CTR applicata correttamente | Obbligatorio |
| Zero invenzione | Tutti i dati dal CSV, stime dichiarate | 100% |
| Top opportunity | Top 5 opportunita con ragionamento | Obbligatorio |

---
v0.1 — Questa skill ha bisogno di 3-5 usi reali prima di stabilizzarsi. Dopo ogni uso: cosa ha funzionato, cosa si e rotto, cosa era ambiguo. Aggiornare solo con evidenze.
