---
name: reporter
description: "Genera report HTML e dashboard comparativa da dati sentiment Instagram. Attivare dopo la fase sentiment, quando esistono i file *_sentiment.csv in data/processed/. Due sub-fasi: aggregazione metriche (05_aggregate.py) e generazione report (06_report_generator.py)."
---

# Reporter

Aggrega i dati sentiment di tutti i profili e genera report HTML per-influencer, dashboard comparativa e executive summary in Markdown.

## Intent

- **Obiettivo:** produrre report visivamente chiari e azionabili entro 5 minuti dall'esecuzione — chi legge deve capire immediatamente sentiment, topic e pain point senza tornare ai dati grezzi
- **Ottimizza per:** chiarezza visiva e actionability — ogni chart e ogni bullet point deve rispondere a una domanda concreta
- **Sacrifica:** completezza esaustiva — meglio 5 insight forti che 20 osservazioni generiche
- **Successo:** Alessandro legge il report e identifica almeno 3 insight azionabili senza rielaborazione
- **Fallimento:** i report richiedono analisi manuale aggiuntiva per estrarre conclusioni, oppure i chart non renderizzano correttamente

## Runtime Rules

1. I file `*_sentiment.csv` in `data/processed/` sono l'unica fonte dati — mai inventare o interpolare dati mancanti
2. HTML self-contained: tutto inline (CSS, SVG), zero dipendenze JS esterne, zero CDN
3. Dark theme obbligatorio: background `#1a1a2e`, accent primario `#6C75F4`, accent secondario `#49C5AE`, testo `#e0e0e0`
4. Ogni chart deve avere fallback testuale (accessibilita) — se il CSS non renderizza, i numeri devono essere leggibili
5. Se un profilo ha meno di 10 commenti analizzati, segnalare come "campione insufficiente" e NON includere nelle comparazioni cross-influencer
6. I commenti mostrati nei report devono essere anonimizzati (nessun username, solo testo)
7. Le insight generate da Claude devono essere specifiche e basate sui dati — vietate frasi generiche tipo "il sentiment e generalmente positivo"
8. Eseguire prima Sub-fase A (aggregazione), poi Sub-fase B (report) — mai generare report senza dati aggregati validati

## Test Prompt

### Test 1 — Output completo
"Genera i report per tutti i profili disponibili."
**Verifica:** esistono N file HTML individuali + 1 dashboard + 1 executive summary. Ogni HTML si apre correttamente nel browser con dark theme. Ogni chart mostra dati coerenti con i CSV sorgente.

### Test 2 — Profilo con pochi dati (edge case)
"Un profilo ha solo 5 commenti analizzati. Genera comunque i report."
**Verifica:** il profilo viene incluso nel report individuale con warning "campione insufficiente", viene escluso dai ranking cross-influencer, la dashboard lo mostra in grigio.

### Test 3 — Coerenza dati
"Confronta i numeri nel report HTML con i CSV sorgente per un profilo a caso."
**Verifica:** le percentuali sentiment, i topic count e i commenti citati corrispondono esattamente ai dati nel CSV.

## Input

- **File sentiment:** `data/processed/{handle}_sentiment.csv` — uno per profilo
  - Colonne attese: `post_id`, `comment_text`, `sentiment` (positivo/negativo/neutro/misto), `confidence`, `topics` (comma-separated), `emotions` (comma-separated), `date` (opzionale)
  - Se mancano file: errore con lista dei file attesi vs trovati, stop
  - Se mancano colonne obbligatorie: errore specifico per colonna, stop

## Workflow

### Sub-fase A — Aggregazione (`tools/05_aggregate.py`)

**Step 1: Caricamento e validazione**
- Caricare tutti i `*_sentiment.csv` da `data/processed/`
- Validare struttura colonne per ogni file
- Se un file e corrotto o vuoto → log warning, escludere quel profilo, continuare con gli altri
- Se TUTTI i file sono invalidi → errore e stop

**Step 2: Metriche per-influencer**
Per ogni profilo calcolare:
- Distribuzione sentiment: % positivo, negativo, neutro, misto (con conteggi assoluti)
- Confidence score medio e mediano
- Top 5 topic per frequenza (con conteggio)
- Top 5 emozioni per frequenza (con conteggio)
- Post piu coinvolgenti: top 3 per volume commenti + sentiment medio
- Commenti notevoli: il commento positivo e negativo con confidence piu alta
- Trend temporale del sentiment (solo se colonna `date` presente e con dati sufficienti per almeno 3 data point)

**Step 3: Comparazione cross-influencer**
- Ranking per % sentiment positivo
- Topic overlap: matrice di intersezione topic tra profili
- Community health score: metrica composita = `(% positivo * 0.5) + (confidence media * 0.3) + (diversity topic * 0.2)` — normalizzata 0-100
- Mappa topic → sentiment: per ogni topic presente in almeno 2 profili, calcolare il sentiment medio

**Step 4: Topic deep dive**
Per ogni topic (presente in almeno 5 commenti totali):
- Breakdown sentiment: distribuzione % per quel topic
- Commenti rappresentativi: 2-3 commenti che esemplificano il sentiment dominante
- Volume: numero totale commenti che menzionano il topic
- Pain point extraction: topic con >40% sentiment negativo
- Opportunity areas: topic con alto volume E >60% sentiment positivo

**Step 5: Salvataggio**
- Salvare tutti i dati aggregati come `output/aggregated_data.json`
- Struttura JSON chiara e navigabile, con sezioni: `per_influencer`, `comparison`, `topic_deep_dive`, `metadata`
- `metadata` include: data generazione, numero profili, numero commenti totali, versione script

**Validazione Sub-fase A:**
- [ ] Tutti i profili validi hanno metriche complete
- [ ] Le percentuali sentiment sommano a 100% (con tolleranza ±0.1% per arrotondamento)
- [ ] Il JSON e valido e parsabile
- [ ] Nessun campo null/NaN nei risultati

---

### Sub-fase B — Generazione Report (`tools/06_report_generator.py`)

**Step 6: Report HTML per-influencer**
Per ogni profilo, generare `output/reports/{handle}_report.html`:
- **Profile summary card:** nome, numero post analizzati, numero commenti, periodo analisi
- **Sentiment pie chart:** CSS-only (tecnica `conic-gradient`), con label percentuali e legenda colori
  - Positivo: `#49C5AE`, Negativo: `#e74c3c`, Neutro: `#95a5a6`, Misto: `#f39c12`
- **Topic bar chart:** barre orizzontali CSS, ordinate per frequenza, con conteggio
- **Top comments showcase:** 3-5 commenti notevoli in card stilizzate, con badge sentiment e confidence
- **Key insights:** 3-5 bullet point azionabili generati da Claude basandosi sui dati aggregati
  - Formato: "[Osservazione specifica] → [Implicazione pratica]"
- **Trend chart:** linea temporale sentiment (se dati disponibili), CSS-only con punti e linee

**Step 7: Dashboard comparativa HTML**
Generare `output/dashboards/comparative_dashboard.html`:
- **Side-by-side cards:** ogni influencer con mini-summary (sentiment %, health score, top topic)
- **Ranking table:** ordinata per community health score, con barre colorate
- **Topic heatmap:** matrice influencer x topic, colorata per sentiment (verde→rosso)
  - Implementazione: tabella HTML con `background-color` calcolato da sentiment score
- **Market sentiment summary:** paragrafo generato che sintetizza lo stato del sentiment nella community real estate italiana

**Step 8: Executive summary Markdown**
Generare `output/reports/executive_summary.md`:
```
# Instagram Sentiment Analysis — Real Estate Italia

## TL;DR
[3 righe max — il takeaway principale]

## Profili Analizzati
[Tabella: nome | post | commenti | health score]

## Key Findings
[5-7 bullet point con dati a supporto]

## Pain Point Identificati
[Lista con topic, volume, esempio commento rappresentativo]

## Opportunita
[Aree con sentiment positivo + alto engagement]

## Raccomandazioni
[3-5 azioni concrete basate sui dati]

---
Generato il: [data]
Dati: [N commenti su N profili]
```

**Step 9: Validazione finale**
- Aprire ogni HTML generato e verificare:
  - [ ] Dark theme applicato correttamente
  - [ ] Tutti i chart renderizzano (nessun elemento vuoto o rotto)
  - [ ] I numeri corrispondono al JSON aggregato
  - [ ] Nessun username esposto nei commenti
  - [ ] Il file e self-contained (nessuna risorsa esterna)
- Verificare executive summary:
  - [ ] Nessuna frase generica — ogni punto ha un dato a supporto
  - [ ] TL;DR e effettivamente 3 righe

## Output

| File | Descrizione |
|------|-------------|
| `output/aggregated_data.json` | Dati aggregati completi — fonte per tutti i report |
| `output/reports/{handle}_report.html` | Report individuale per profilo (1 per influencer) |
| `output/dashboards/comparative_dashboard.html` | Dashboard comparativa tutti i profili |
| `output/reports/executive_summary.md` | Sintesi esecutiva con finding e raccomandazioni |

## Styling Reference

```css
/* Palette */
--bg-primary: #1a1a2e;
--bg-card: #16213e;
--accent-primary: #6C75F4;
--accent-secondary: #49C5AE;
--text-primary: #e0e0e0;
--text-secondary: #a0a0a0;
--negative: #e74c3c;
--neutral: #95a5a6;
--mixed: #f39c12;

/* Typography */
font-family: 'Segoe UI', system-ui, sans-serif;
```

## Failure Modes

| Scenario | Comportamento |
|----------|--------------|
| Nessun file `*_sentiment.csv` trovato | Errore: "Nessun file sentiment trovato in data/processed/. Eseguire prima la fase sentiment." — stop |
| File CSV con colonne mancanti | Errore specifico: "File {handle}: colonna '{nome}' mancante" — escludere file, continuare se altri validi |
| Tutti i profili con <10 commenti | Warning: "Campioni insufficienti per tutti i profili" — generare report individuali con warning, skip dashboard comparativa |
| Colonna `date` assente | Skip trend temporale, log info, continuare normalmente |
| Errore nella generazione HTML | Salvare report parziale + log errore, continuare con i report successivi |
| JSON aggregato non valido | Stop Sub-fase B — non generare report da dati corrotti |

---

*v0.1 — Questa skill ha bisogno di 3-5 usi reali prima di stabilizzarsi. Dopo ogni uso: cosa ha funzionato, cosa si e rotto, cosa era ambiguo. Aggiornare solo con evidenze.*
