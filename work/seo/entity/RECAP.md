# Progetto `entity` — Recap & Documentazione

> Documento di recap per sessione di brainstorming. Stato al 2026-05-14.
> Niente è stato deciso in via definitiva: questo file raccoglie visione, decisioni provvisorie, lavoro già fatto e domande aperte.

---

## 1. Visione del progetto

Ottimizzare la **SEO tecnica e semantica** di papernest.it lato:

- **Entità SEO** — mappare le entità del sito (fornitori, prodotti, città, concetti) e le loro relazioni
- **Schema.org / dati strutturati** — migliorare i dati strutturati pagina per pagina
- **Crawlability** — buoni dati strutturati = crawler passano meglio = vantaggio SEO tecnica
- **Ottimizzazione per LLM (GEO/AEO)** — testo ottimizzato a livello di token, dato che gli LLM prendono sempre più spazio nelle ricerche

### Primo passo concreto
Mappare **tutto il sito**: pagine, cluster, interlinking. Questa mappatura è la **base** per poi studiare i dati strutturati pagina per pagina.

### Artefatto finale
Una **dashboard** (stile `work/seo/outreach-publishers/`) che:
- È deployata live (come outreach-publishers su Fly.io)
- È facilmente raggiungibile e usabile da tutto il team (anche chi non sa cosa sia un grafo)
- Perdura nel tempo

---

## 2. Decisioni provvisorie prese (sessione grill-me iniziale)

| # | Tema | Decisione | Note |
|---|------|-----------|------|
| Q1 | Cosa costruire prima | **A — Inventory** (tabella URL flat) | Poi B = interlinking graph, poi C = entity graph |
| Q2 | Fonte dato | Snapshot **one-shot** dall'export. Pagine nuove → HTML singolo aggiunto a mano | |
| Q3 | (incluso in Q2) | Write leggero per aggiunte page-by-page future | |
| Q4 | Stack | **A — Statico** (JSON + HTML+JS, no backend). Deploy free (Cloudflare/Netlify) | Scartato Flask+SQLite: overkill se update raro. Statico "perdura meglio" |
| Q5 | Scope mercato | **Solo papernest.it/ — mercato IT** | No multi-mercato FR/ES/UK |
| Q6 | Boilerplate filter | **Risolto da solo**: la colonna `Content` dell'export è campo wysiwyg WP = solo body editoriale, niente nav/header/footer | Grafo già significativo, no rumore |

### Struttura dashboard immaginata (parole di Alessandro)
- Schermata iniziale con dati aggregati accurati
- **Tab Export**: tutto l'export del sito, clusterizzato (URL, id, n° link in entrata...), con codice HTML visualizzabile senza romperlo
- **Tab Mappatura**: grafo visivo tipo Miro. Click su pagina → pannello con: title, H1, link in/out, view HTML, topic trattato, main keyword

### Ordine di lavoro dichiarato
1. Export + mappatura ← **siamo qui**
2. Internal linking (focus principale)
3. Poi si vede (schema.org, entity graph, ottimizzazione LLM)

---

## 3. Cosa è stato già fatto (lavoro tecnico v1)

> Tutto provvisorio, da rivedere nel brainstorming. Serve solo a capire il dato reale.

### Input ricevuti
- `export/export nrj0 17-04.xlsx` — export sito (677 righe: ID WP, wysiwyg-intro, Content HTML, Permalink)
- `data/https___www.papernest.it_-Performance-on-Search-2026-05-14/` — export GSC (Pages.csv, Queries.csv, Chart.csv, Countries.csv, Devices.csv...)
- `export/robots.txt` — robots.txt del sito

### Filtraggio inventory
| Stato | Count |
|-------|-------|
| Raw (export grezzo) | 677 |
| − Anomalia root (URL con path vuoto = HP duplicata) | −47 |
| − robots.txt disallow (pagine test ecc.) | −8 |
| **Inventory finale v1** | **622** |

File prodotti:
- `data/inventory_v1.json` — 622 URL con: id, url, slug, breadcrumb, depth, cluster_l1/l2/l3
- `data/dropped_v1.json` — 55 URL esclusi (audit trail)
- `data/graph_v1.json` — grafo: 622 nodi + 5.113 edge interni
- `data/broken_links_v1.json` — 424 link rotti

### Clusterizzazione capita
Struttura URL: `/luce-gas/<cluster-l2>/<sub>/<sub-sub>/<slug>/` — profondità variabile fino a 5 livelli.

- **93%** delle pagine sotto `/luce-gas/`
- **18 cluster L2** (dopo pulizia robots):

| Cluster L2 | URL |
|------------|-----|
| `fornitori-energia-elettrica/` | 381 (dominante — 61%) |
| `compara/` | 37 |
| `mercato-energetico/` | 30 |
| `distributori/` | 30 |
| `trasloco/` | 26 |
| `bolletta/` | 26 |
| `operazioni/` | 21 |
| `contatore/` | 21 |
| `business/` | 17 |
| `guida/` | 16 |
| `riscaldamento/` | 7 |
| `climatizzazione/` | 3 |
| `condominio/` | 2 |
| singleton (navigation-test, gestori-luce-gas, cucina-induzione, risultati-preventivo, calcolo-preventivo) | 5 → da taggare `noise` |

### Metriche interlinking v1
| Metric | Valore |
|--------|--------|
| Nodi | 622 |
| Edge interni | 5.113 |
| Link esterni (skippati) | 795 |
| Fragment-only `#sezione` (skippati) | 895 |
| **Broken** (target fuori inventory) | **424** ⚠️ |
| **Orphan** (0 link in entrata) | **81 — 13%** |
| **Dead-end** (0 link in uscita) | 24 — 4% |

**Top 5 hub** (autorità interna): `/luce-gas/bolletta/` (117), `/contatore/luce/pod/` (112), `/contatore/gas/pdr/` (107), `/trasloco/voltura-contatore/` (98), `/trasloco/subentro-contatore/` (87).

**Top authority** (più link in uscita): `/fornitori-energia-elettrica/enel/` (37), `/iren/` (33), `/mercato-energetico/` (28).

---

## 4. Problemi / findings emersi

1. **Export incompleto** — i 424 broken link rivelano pagine linkate ma NON nell'export. Top target rotti: `/redazione/daniele-pjetri/`, `/confidenzialita/`, `/luce-gas/cambio-fornitore-luce-gas/`, `/luce-gas/mercato-libero/`, `/fornitori-energia-elettrica/agsm-aim-energia/`. → Serve **export completo** (tutte le pagine, non solo `/luce-gas/*`).

2. **Anomalia 47 URL root** — 47 record con permalink = `https://www.papernest.it/` (path vuoto), ID diversi. Probabile duplicazione export o varianti HP. Da investigare.

3. **Orphan 13%** — 81 pagine senza link in entrata dal body. Interlinking debole / pagine non scoperte dal crawler.

4. **Path inconsistency** — es. link a `/luce-gas/mercato-libero/` mentre la pagina reale è `/luce-gas/mercato-energetico/mercato-libero/`. Candidati redirect o link da fixare.

5. **"Main keyword" e "topic"** — non derivabili in modo certo dal solo HTML. Servono GSC (query top) o classificazione. Vedi domande aperte.

---

## 5. La cosa più importante "dimenticata" (da grill-me)

Il brief iniziale era **structure-only**. Mancava il **dato di performance accoppiato alla struttura**:

- **GSC integration** (CRITICO) — query top + position + impression + click per URL. Senza: niente baseline misurabile, niente identificazione pagine zombie, niente identificazione cannibalizzazione. → L'export GSC è già stato caricato, va integrato.
- **Schema.org attuale** — il JSON-LD esiste già in molte pagine: parsarlo dall'HTML = audit gratis dello stato attuale.
- **Sitemap.xml** come ground truth — l'export crawler perde gli orphan; sitemap.xml è la lista canonica completa.
- **Schema dato output** deciso PRIMA di estrarre — per non ribruciare token.

---

## 6. Domande aperte (per il brainstorming)

### Scope & priorità
- Confine v1 esatto: solo Inventory + Mappatura, oppure si include subito il layer GSC?
- Quando passare alla Fase entity graph / schema.org? Trigger?

### Dato
- Si chiede l'**export completo** (tutte le pagine root incluse) prima di partire, o si parte sui 622 e si itera?
- Anomalia 47 root URL: investigare o skippare definitivamente?
- "Main keyword" e "topic" per pagina: da GSC, da classificazione LLM, o da foglio keyword esistente?
- `work/seo/internal-linking-database.md` (664 pagine, hand-curated) — fondere con export o ignorare?

### Dashboard
- Libreria grafo: 622 nodi = piccolo, qualsiasi lib va (Cytoscape, Sigma.js, vis.js). Decidere in base a feature volute.
- Quante tab in v1? (proposta: Inventory / Graph / Interlinking audit / GSC layer)
- Quali dati aggregati nella schermata iniziale?
- HTML viewer: come mostrare il codice "senza romperlo"? (`<details>`, syntax highlight, iframe sandbox?)
- Deploy: Cloudflare Pages? Netlify? GitHub Pages? Dominio?
- Annotazioni team (status "schema fatto", note, owner): come gestirle in setup statico? (JSON committato su Git?)

### Misurazione
- Come si misura il successo dell'ottimizzazione? (CTR, position, impression pre/post — baseline da GSC)
- Chi consuma lo schema.org ottimizzato? (copia-incolla in WP? skill che genera JSON-LD? plugin?)

### Costi
- Lavoro lungo + context-heavy. Alessandro ora su piano Pro. Valutare: parti su Sonnet, delega comandi a Codex, parti su DeepSeek. Da pianificare nel brainstorming.

---

## 7. Stato file progetto

```
work/seo/entity/
├── RECAP.md                    ← questo file
├── export/
│   ├── export nrj0 17-04.xlsx  ← export sito (677 righe)
│   └── robots.txt
└── data/
    ├── inventory_v1.json       ← 622 URL puliti
    ├── dropped_v1.json         ← 55 URL esclusi (audit)
    ├── graph_v1.json           ← 622 nodi + 5.113 edge
    ├── broken_links_v1.json    ← 424 link rotti
    └── https___www.papernest.it_-Performance-on-Search-2026-05-14/
        ├── Pages.csv           ← GSC: performance per URL
        ├── Queries.csv         ← GSC: query
        ├── Chart.csv / Countries.csv / Devices.csv / Filters.csv / Search appearance.csv
```

---

## 8. Next step

1. **Brainstorming da zero** con la skill `superpowers:brainstorming` — usare questo file come input di contesto.
2. Dopo il brainstorming → spec doc in `docs/superpowers/specs/` → `writing-plans` → implementazione.
3. In parallelo: Alessandro chiede l'**export completo** del sito a chi di dovere.
