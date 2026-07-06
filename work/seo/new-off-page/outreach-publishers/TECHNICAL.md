# Technical Reference — outreach-publishers

Documento tecnico completo per riprodurre, estendere o debuggare il sistema in una nuova chat/sessione.

---

## Stack

```
Python 3.14+
├── requests + beautifulsoup4 + lxml   → scraping
├── networkx 3.6.1                     → graph model + algorithms
├── pyvis                              → standalone HTML graph (fallback)
├── recordlinkage                      → fuzzy dedup (installato, non integrato)
└── csv, json, re, pathlib             → stdlib

Frontend (zero build, zero server)
├── vis-network 9.1.9 (CDN)           → graph rendering nel browser
└── vanilla JS + CSS                   → dashboard SPA
```

## File system

```
work/seo/outreach-publishers/
├── CLAUDE.md                          # istruzioni per Claude Code
├── ARCHITECTURE.md                    # spiegazione non-tecnica
├── TECHNICAL.md                       # questo file
│
├── input/                             # 18 CSV sorgente
│   ├── DB Journalists - 🇮🇹 General DB.csv
│   ├── DB Journalists - 🇮🇹 ARERA-Aprile.csv
│   ├── DB Journalists - 🇮🇹 GuerrePUN.csv
│   ├── DB Journalists - 🇪🇸 General DB.csv
│   ├── DB Journalists - 🇪🇸 April2026.csv
│   ├── DB Journalists - 🇪🇸 Bono Social Vulnerables.csv
│   ├── DB Journalists - 🇪🇸 Guerra.csv
│   ├── DB Journalists - 🇪🇸 Regional DB.csv
│   ├── DB Journalists - 🇪🇸 Regional DB bono social.csv
│   ├── DB Journalists - 🇪🇸 TUR.csv
│   ├── DB Journalists - 🇪🇸 TV _ Radio.csv
│   ├── DB Journalists - 🇫🇷 General DB (1).csv
│   ├── DB Journalists - 🇫🇷 Chauffage.csv
│   ├── DB Journalists - 🇫🇷 Chauffage (Waterfall).csv   # 0 entries — no contacts
│   ├── DB Journalists - 🇫🇷 Data.csv
│   ├── DB Journalists - 🇫🇷 Gaz Mai.csv
│   ├── DB Journalists - 🇫🇷 Guerre Iran.csv
│   └── DB Journalists - 🇫🇷 Municipales.csv
│
├── tools/
│   ├── normalize_csv.py               # Step 1: CSV → JSON unificato
│   ├── enrich_journalists.py          # Step 2: scraping articoli + discovery author page
│   ├── build_knowledge_graph.py       # Step 3: NetworkX graph → graph.js/json
│   ├── scrape_entities.py             # Legacy: enrichment da author pages note
│   └── enrichment_log.json            # ultimo log di enrichment
│
├── entities/                          # dati enriched per publisher
│   ├── IT/                            # 94 file JSON
│   ├── ES/                            # 150 file JSON
│   └── FR/                            # 83 file JSON
│
├── dashboard/
│   ├── index.html                     # SPA dashboard (6 tab, ~2400 righe)
│   ├── data.js                        # window.DASHBOARD_DATA = {...}
│   ├── data.json                      # stessi dati, per consumo Python/agent
│   ├── graph.js                       # var GRAPH_DATA = {...}
│   ├── graph.json                     # stessi dati grafo, per consumo Python
│   ├── planner_results.js             # window.PLANNER_RESULTS = [...]
│   ├── outreach_history.js            # window.OUTREACH_HISTORY = [...]
│   └── knowledge_graph.html           # standalone graph viewer (fallback)
│
├── references/
│   └── Brief.xlsx, workflow_library.xlsx
│
└── skills/
    └── outreach-planner/SKILL.md      # unica skill operativa
```

---

## Step 1: normalize_csv.py

### Input

18 CSV con 5 strutture diverse di colonne.

### Parsing

**General DB** (3 file) — parser posizionali hardcoded per IT, ES, FR:
- IT: forward-fill publisher info da riga precedente, colonne 1-22
- ES: forward-fill publisher, colonne 0-24
- FR: 2 righe header (group + column), media_group in col 0, publisher in col 1, colonne 0-22

**Campaign CSV** (15 file) — parser header-based generico:
- `_detect_header_row()`: prova le prime 3 righe, sceglie quella con più colonne mappabili
- `HEADER_MAP`: dizionario di ~35 mapping `header_normalizzato → campo_schema`
- `_norm_header()`: prima riga dell'header (split su \n), lowercase, strip
- `_detect_market()`: emoji flag nel filename → IT/ES/FR
- `_extract_campaign()`: parte dopo il flag emoji → nome campagna
- Forward-fill publisher/domain/DR anche nei campaign CSV

### Deduplicazione

```python
deduplicate(general: list, campaigns: list) -> list
```

- Index general entries per email (lowercase)
- Per ogni campaign entry: se email match → arricchisci general entry con campaign tag + fill campi vuoti
- Se no match → aggiungi come nuovo
- Ogni entry ha `campaigns: list[str]`

### Output schema (per singolo giornalista)

```json
{
  "market": "IT",
  "publisher": "La Repubblica",
  "domain": "repubblica.it",
  "dr": 90,
  "media_group": "",
  "media_type": "",
  "region": "",
  "first_name": "Federico",
  "last_name": "Formica",
  "job_title": "",
  "email": "f.formica@repubblica.it",
  "email_type": "Journalist",
  "email_status": "Able to Send",
  "response_status": "",
  "linkedin": "https://linkedin.com/in/...",
  "author_page": "https://www.repubblica.it/autori/federico_formica/",
  "twitter": "",
  "phone": "",
  "topics": ["Energia", "Bollette", "Consumi"],
  "main_topic": "",
  "reports_sent": ["ARERA Q1 2026"],
  "reports_count": 1,
  "last_contacted": "2026-03-15",
  "priority": "",
  "notes": "",
  "linkedin_status": "",
  "contacted_by": "",
  "campaigns": ["ARERA-Aprile"],
  "enrichment": {
    "status": "complete",
    "last_scraped": "2026-04-08",
    "author_page": "https://www.repubblica.it/autori/federico_formica/",
    "bio": "Giornalista esperto di consumi...",
    "recent_articles": [
      {"title": "Telemarketing, stop a chiamate per luce e gas", "url": "https://...", "date": "2026-04-01"}
    ],
    "inferred_topics": ["Bollette", "Energia", "Consumi"],
    "article_count": 15
  }
}
```

### Numeri attuali

| Mercato | Giornalisti | Publisher | Enriched | Articoli |
|---------|-------------|-----------|----------|----------|
| IT      | 301         | 108       | ~55      | ~450     |
| ES      | 1567        | 565       | ~140     | ~1400    |
| FR      | 927         | 647       | ~20      | ~60      |
| **TOT** | **2795**    | **1320**  | **~200** | **~1845**|

**Profili editoriali testata**: 20 publisher top (6 IT, 8 ES, 6 FR) con: tono_editoriale, topic_focus, apertura_pr, media_type, note.

### Campi extra (aggiunti 2026-04-09)

- `weeks_since_contact` — settimane dall'ultimo contatto (IT col 16, ES col 11, FR col 23)
- `linkedin_conversation` — storico conversazioni LinkedIn (IT col 23, ES col 17)
- `contact_count` — volte contattato via email (ES col 13, era erroneamente mappato a reports_count)
- `authority` — tipo autorità/regione (ES col 2, FR col 3)
- `merge_enrichment()` — rieseguendo normalize_csv.py, i dati enrichment da entities/ vengono ri-applicati a data.json

---

## Step 2: enrich_journalists.py

### Selezione

```python
select_journalists(data, market, limit=50, force=False)
```

- Filtra: `first_name AND last_name AND domain`
- Se non `force`: escludi quelli con `enrichment.status in ("complete", "partial")`
- Ordina: author_page esistente prima, poi DR desc
- Prendi i primi N

### Discovery author page

```python
try_discover_author_page(domain, first_name, last_name) -> str | None
```

Pattern URL provati (max 12 per giornalista):
```
https://{domain}/author/{first-last}/
https://{domain}/autore/{first-last}/
https://{domain}/auteur/{first-last}/
https://{domain}/autor/{first-last}/
https://www.{domain}/author/{first-last}/
... + varianti {last-first}, {first.last}, solo {last}
```

- HTTP HEAD con timeout 8s
- Se 200 → verifica che non sia redirect a homepage (controlla path depth)
- 0.3s delay tra tentativi

### Scraping articoli

```python
extract_articles(soup, base_url) -> list[dict]  # max 15
```

3 strategie in fallback:
1. **Tag `<article>`** — cerca h2/h3/h4 + link dentro article tag, estrae time/datetime
2. **Heading + link** — h2/h3/h4 con link figlio o parent, cerca time nel sibling
3. **JSON-LD** — `<script type="application/ld+json">` con @type Article/NewsArticle/BlogPosting

### Inferimento topic

```python
infer_topics(articles) -> list[str]
```

Dizionario `TOPIC_KEYWORDS`: ~60 keyword multilingua → topic normalizzato.
Esempio: `"bollett" → "Bollette"`, `"chauffage" → "Chauffage"`, `"bono social" → "Bono Social"`.
Ordina per frequenza nei titoli.

### Rate limiting

- 1.5s tra richieste allo stesso dominio
- 0.3s tra HEAD request durante discovery
- User-Agent Chrome realistico
- Timeout 12s per GET, 8s per HEAD

### Entity file schema

```
entities/{market}/{publisher_slug}.json
```

```json
{
  "_meta": {
    "publisher": "La Repubblica",
    "domain": "repubblica.it",
    "dr": 90,
    "market": "IT",
    "last_updated": "2026-04-08 22:04"
  },
  "journalists": {
    "f.formica@repubblica.it": {
      "first_name": "Federico",
      "last_name": "Formica",
      "email": "f.formica@repubblica.it",
      "author_page": "https://www.repubblica.it/autori/federico_formica/",
      "enrichment": {
        "status": "complete",
        "last_scraped": "2026-04-08",
        "bio": "...",
        "recent_articles": [...],
        "inferred_topics": [...],
        "article_count": 15
      }
    }
  }
}
```

---

## Step 3: build_knowledge_graph.py

### Costruzione grafo

```python
build_graph(data, market_filter="", min_dr=0, enriched_only=False) -> nx.Graph
```

**Nodi** — 5 tipi, ID con prefisso:

| Tipo | ID pattern | Attributi chiave |
|------|-----------|-----------------|
| journalist | `j:{email}` o `j:{slug_nome}` | label, market, email, publisher, domain, dr, campaigns, topics, bio, article_count, articles_preview, enriched, author_page |
| publisher | `p:{slug_publisher}_{market}` | label, domain, dr, market |
| topic | `t:{slug_topic}` | label |
| campaign | `c:{slug_campaign}` | label |
| region | `r:{slug_region}` | label |

**Archi** — 9 tipi:

| Relazione | Da → A | Peso | Logica |
|-----------|--------|------|--------|
| WRITES_FOR | journalist → publisher | 3 | sempre |
| COVERS | journalist → topic | 1 | da CSV topics |
| COVERS_INFERRED | journalist → topic | 1 | da enrichment.inferred_topics |
| IN_CAMPAIGN | journalist → campaign | 2 | da campaigns[] |
| BASED_IN | journalist → region | 1 | da region field |
| COLLEAGUE | journalist ↔ journalist | 2 | stesso publisher |
| CO_CAMPAIGN | journalist ↔ journalist | 1 | stessa campagna (cap: 20 per evitare O(n²)) |
| SHARED_TOPICS | publisher ↔ publisher | 1-5 | ≥2 topic in comune tra i giornalisti dei due publisher |
| SHARED_CAMPAIGN | publisher ↔ publisher | N+1 | campagna in comune tra i giornalisti |

### Query API

```python
# Shortest path tra due entità (per label)
find_path(G, "Federico Formica", "La Repubblica")

# Connessioni entro N hop
find_connections(G, "La Repubblica", depth=2)

# Top N nodi più connessi per tipo
top_nodes(G, node_type="journalist", n=20)
```

### Export

```python
export_json(G)
# → graph.json (node-link format, indent 2)
# → graph.js   (var GRAPH_DATA = {...}; per dashboard)
```

Node-link format NetworkX:
```json
{
  "directed": false,
  "multigraph": false,
  "nodes": [{"id": "j:email@...", "type": "journalist", "label": "...", ...}],
  "edges": [{"source": "j:email@...", "target": "p:publisher_IT", "relation": "WRITES_FOR", "weight": 3}]
}
```

**Nota**: NetworkX usa `edges` (non `links`). Il JS nella dashboard gestisce entrambi: `(gd.links || gd.edges || [])`.

### Numeri grafo (enriched-only, 2026-04-09)

| | Nodi | Archi | Giornalisti | Publisher | Topic |
|---|------|-------|-------------|-----------|-------|
| Demo | ~400 | ~2400 | ~200 | ~65 | ~115 |

### Visualizzazione dashboard (aggiornata 2026-04-09)

- **3 cluster per mercato**: nodi hub ITALIA/ESPAÑA/FRANCE con x fisso, separazione spaziale
- **Gerarchia**: Mercato 45px > Topic 18-32px > Publisher 12-22px > Giornalista 6-11px
- **Edge PUB_COVERS**: publisher → topic aggregati dai giornalisti (tratteggiati gialli)
- **Campagne/regioni**: nascosti dal grafo, info solo in sidebar
- **Physics**: barnesHut, gravitationalConstant -18000, springLength 280, 400 iter poi statico
- **Filtri cumulativi** (sidebar destra): Mercato + Topic + Testata + Tipo — più ne aggiungi più screma
- **Undo/Reset**: bottoni toolbar, undo stack 20 stati
- **Palette**: IT=#4E79A7, ES=#E15759, FR=#59A14F, Topic=#EDC948

---

## Dashboard — index.html

### Architettura

Single-page app, ~2400 righe, zero dipendenze build.

```
<head>
  <script src="data.js">              → window.DASHBOARD_DATA
  <script src="planner_results.js">   → window.PLANNER_RESULTS
  <script src="outreach_history.js">  → window.OUTREACH_HISTORY
  <script src="graph.js">             → var GRAPH_DATA (globale, non window)
  <script src="vis-network CDN">      → vis.Network, vis.DataSet
  <style> ~680 righe CSS inline
</head>
<body>
  <header class="topbar"> → nav con 6 tab
  <div class="page" id="page-home">
  <div class="page" id="page-database">
  <div class="page" id="page-publishers">
  <div class="page" id="page-graph">        → Knowledge Graph
  <div class="page" id="page-history">
  <div class="page" id="page-entities">
  <div id="email-modal">                    → modal per email outreach
  <script> ~1700 righe JS inline
</body>
```

### Navigazione

```javascript
function navigateTo(page) {
    currentPage = page;
    $$(".page").forEach(p => p.classList.remove("active"));
    $(`#page-${page}`).classList.add("active");
    // trigger render specifico per tab
    if (page === "database") renderTable();
    if (page === "publishers") renderPublishers();
    if (page === "graph") { /* requestAnimationFrame → initKnowledgeGraph */ }
    if (page === "history") renderHistory();
}
```

### Knowledge Graph integration

**Problema risolto**: vis.js non renderizza se il container è `display:none` al momento dell'init. Soluzione:

```javascript
if (page === "graph") {
    requestAnimationFrame(() => {
        initKnowledgeGraph();         // crea network solo la prima volta
        if (kgNetwork) {
            kgNetwork.setSize(...);   // forza dimensioni
            kgNetwork.redraw();
            kgNetwork.fit();
        }
    });
}
```

Canvas ha `height:calc(100vh - 56px)` (56px = topbar). Page-graph ha override CSS:
```css
#page-graph.active { display:block; height:calc(100vh - 56px); overflow:hidden; }
```

### Filtro campagna (integrato)

- HTML: `<select id="filter-campaign">` nella filter-bar del Database
- JS: `initCampaignFilter()` popola dal campo `meta.all_campaigns`
- Logica: `if (campaignFilter && !(j.campaigns || []).includes(campaignFilter)) return false`
- Search haystack include `(j.campaigns || []).join(" ")`
- Badge CSS: `.badge-campaign { background:rgba(253,154,0,0.1); color:#b36b00 }`
- Detail row: badge arancioni nella sezione "CAMPAGNE"
- Publisher cards: conteggio campagne per publisher

### KG Layout (aggiornato 2026-04-09)

**3 zone**:
- Centro: grafo (flex:1)
- Destra: pannello filtri (260px, `.kg-sidebar`, tutta l'altezza, overflow-y auto)
- Sinistra basso: dettaglio nodo (`.kg-detail`, floating 300px, max-height 50vh, appare al click)

**Filtri cumulativi** (`applyKgFilters()`):
- `kgFilters = { markets, topics, publishers, types }` — 4 Set
- Logica: market filtra per `d.market`, topic filtra per connessione a topic node, publisher filtra giornalisti per connessione a publisher node, type filtra per `d.type`
- Se nessun topic selezionato, mostra topic connessi ai nodi visibili per contesto
- Tag attivi con X per rimuovere, contatore nodi

**Undo/Reset**:
- `kgUndoStack[]` — salva snapshot dei 4 filtri Set prima di ogni `applyKgFilters`
- Undo: pop stack, ripristina filtri + sync chip UI
- Reset: clear tutto, resetHighlight, fit animato

**Dettaglio nodo** (`.kg-detail`):
- Connessioni raggruppate per tipo, prime 8 visibili
- "▾ Mostra altri N" cliccabile → `.kg-conn-hidden` toggle
- Ogni connessione cliccabile → `kgHighlight + kgShowSidebar + focus`

**Edge PUB_COVERS**:
- Calcolati a runtime in JS da WRITES_FOR + COVERS
- Set `pubTopicPairs` per dedup
- Stile: tratteggiato giallo `#EDC94830`

### KG Highlight

```javascript
// kgHighlight(nodeId): nodo selezionato bianco, connessi bright, resto dimmed (opacity 0.08)
// kgResetHighlight(): ripristina colori/size/label originali
```

---

## Gotchas e problemi risolti

1. **`links` vs `edges`**: NetworkX `json_graph.node_link_data()` produce `edges`, non `links`. Il JS deve gestire entrambi.

2. **vis.js in container hidden**: non renderizza se `display:none`. Serve `requestAnimationFrame` + `setSize` + `redraw` + `fit` dopo che la page diventa visibile.

3. **Forward-fill nei CSV**: publisher info spesso sulla prima riga del gruppo, righe successive vuote. Parser deve mantenere stato `last_pub`.

4. **CSV campagna senza nome/cognome**: Chauffage Waterfall ha solo domini, niente contatti → 0 entries è corretto.

5. **`.tmp` è un file, non una directory**: nel progetto `.tmp` è un file binario esistente, non creare subdirectory.

6. **FR zero author page**: nessun CSV francese ha il campo author_page. `enrich_journalists.py` li scopre via URL pattern.

7. **Dedup campagna**: `_extract_campaign()` faceva `rsplit(" ", 1)` → troncava "Regional DB bono social" a "social". Fix: split dopo il flag emoji.

8. **CO_CAMPAIGN O(n²)**: campagne regionali ES hanno 500+ giornalisti. Cap a 20 per evitare esplosione quadratica.

9. **KPI grid 5 colonne**: aggiunto `grid-template-columns:repeat(5,1fr)` per il 5° KPI (campagne).

10. **ES col 13 era reports_count, è contact_count**: "Veces contactado (Email)" = volte contattato, non report inviati. Fix: reports_count = len(reports_sent), contact_count = parse_int(col 13).

11. **merge_enrichment perde dati senza**: rieseguendo normalize_csv.py si sovrascriveva data.json perdendo enrichment. Fix: merge_enrichment() rilegge entities/ e ri-applica.

12. **KG nodi ammassati con forceAtlas2**: gravitationalConstant -60 troppo debole per ~400 nodi. Fix: barnesHut con -18000, springLength 280, avoidOverlap 0.9.

13. **PUB_COVERS edge aggregati**: publisher→topic calcolati a runtime in JS aggregando journalist WRITES_FOR + COVERS.

---

## Comandi rapidi

```bash
# Pipeline completa
python3 tools/normalize_csv.py && \
python3 tools/enrich_journalists.py --limit 50 && \
python3 tools/build_knowledge_graph.py --enriched-only && \
open dashboard/index.html

# Solo grafo completo (pesante)
python3 tools/build_knowledge_graph.py

# Query CLI
python3 tools/build_knowledge_graph.py --top publisher --no-viz
python3 tools/build_knowledge_graph.py --path "Federico Formica" "El País" --no-viz
python3 tools/build_knowledge_graph.py --connections "La Repubblica" --no-viz

# Enrichment incrementale
python3 tools/enrich_journalists.py --market FR --limit 100  # coprire FR
python3 tools/enrich_journalists.py --force --limit 20       # re-scrape

# Verifica dipendenze
python3 -c "import requests, bs4, lxml, networkx, pyvis; print('OK')"
```
