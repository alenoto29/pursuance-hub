# Design — Mappatura IA fornitori papernest.it (progetto `entity`, step 1)

> Data: 2026-05-14
> Stato: design approvato, pronto per writing-plans
> Progetto: `work/entity/`

---

## 1. Contesto

Il progetto `entity` ottimizza la SEO tecnica e semantica di papernest.it. Visione finale:
una dashboard live auto-aggiornante con dati strutturati, codice e backend testati,
pubblicabile open source su GitHub. Il lavoro procede step-by-step.

**Questo è lo step 1: mappatura dell'architettura informativa dei fornitori.**

Obiettivo: verificare se l'architettura informativa è solida — tutte le pagine fornitore
e le loro sottopagine collegate alle pagine madre, hop depth corretto, così che il crawler
di Google raggiunga tutto. Target hop depth: 3-4 hop (tendente a 4); pagine ad alto traffico
1-4 hop.

Operatori e altri cluster → step successivi. Il knowledge graph dei collegamenti per
link/topic/cluster tra fornitori è fuori scope: si fa dopo, separatamente.

### Definizione di "hop depth"

Hop depth = numero minimo di click dalla homepage per raggiungere una pagina, seguendo
**i link del body editoriale per gli edge interni** + i link della homepage per il seed
hop-1 (BFS shortest path). Esempio: se `enel/offerte/` è linkata da `enel/` (madre), che è
linkata da `fornitori-energia-elettrica/` (madre fornitori), che è linkata dalla homepage
→ `enel/offerte/` è a 3 hop. Se esistesse un link diretto HP → `enel/offerte/`, l'hop depth
sarebbe 1 (BFS prende sempre il percorso più corto reale).

---

## 2. Decisioni prese (brainstorming 2026-05-14)

| # | Tema | Decisione |
|---|------|-----------|
| D1 | Dato di input | Partire sui 622 URL di `inventory_v1.json` / `graph_v1.json`. Re-run quando arriva l'export nuovo (versionare output `_v2`). |
| D2 | Link per gli edge **interni** | Solo link del **body editoriale** (campo Content WYSIWYG dell'export). No nav/menu/footer. Vale per tutti gli edge tra pagine già nell'inventory (= gli edge di `graph_v1.json`). |
| D3 | Semantica hop | BFS shortest path dalla homepage. Hop = click minimi reali. |
| D4 | Nodo radice + seed hop-1 | **Crawl live** della sola homepage `papernest.it/`. Il seed hop-1 usa **tutti i link interni della HP, inclusa la mega-nav** (`<header>`/`<nav>`), e scarta solo `<footer>`. Motivo (verificato nel run reale 2026-05-14): la HP di papernest non ha link editoriali di prosa al cluster fornitori — i link al cluster vivono nella mega-nav. Con la regola stretta "solo body" il BFS partirebbe da 0 e tutto risulterebbe `null`. La nav è comunque il modo reale con cui HP e crawler "escono" dalla homepage. Questa eccezione vale **solo per il nodo radice HP**: D2 (edge interni body-only) resta invariato. La HP non è pulita nell'export v1 (impigliata nell'anomalia 47-root), da qui il crawl live. |
| D5 | Scope fornitori | **Prefisso URL stretto**: tutto e solo ciò sotto `/luce-gas/fornitori-energia-elettrica/`. |
| D6 | Output dello step | JSON grafo + report markdown findings + viz HTML statica. |
| D7 | Struttura del lavoro | Pipeline di tool numerati (no skill: è one-shot per ora; si promuove a skill quando la mappatura diventa ricorrente per export periodici). |

### Note di contesto rilevanti

- `graph_v1.json` ha un campo `depth` = numero di segmenti del path URL. **Non è** l'hop depth:
  l'hop depth va calcolato ex-novo con BFS.
- 262 dei 424 broken link di v1 sono fornitori-related → l'export v1 è incompleto sul cluster
  fornitori. I risultati di questo step sono **provvisori** finché non arriva l'export completo.
- `sitemap.xml` in `export/` è solo un sitemapindex (punta a `wp-sitemap.xml` / `dir-sitemap.xml`),
  non contiene URL utilizzabili.

---

## 3. Architettura

Pipeline di tool Python deterministici, prefisso numerico, checkpoint in `.tmp/`.
Allineata alle convenzioni del repo (spec-driven, pipeline > 5 step → step separati).

### Struttura cartella `work/entity/`

```
work/entity/
├── CLAUDE.md                   ← NUOVO — entry point del progetto
├── RECAP.md                    ← esiste — storia/contesto
├── export/                     ← esiste — xlsx, robots.txt, sitemap.xml
├── data/
│   ├── inventory_v1.json       ← esiste — INPUT (622 URL)
│   ├── graph_v1.json           ← esiste — INPUT (622 nodi + 5113 edge)
│   ├── broken_links_v1.json    ← esiste — INPUT (audit)
│   ├── graph_full.json         ← NUOVO — output step 02 (grafo intero + hop_depth)
│   └── fornitori_map.json      ← NUOVO — output step 03 (subset fornitori)
├── scripts/                    ← NUOVO — pipeline numerata
│   ├── 00_crawl_hp.py
│   ├── 01_build_graph.py
│   ├── 02_hop_bfs.py
│   ├── 03_fornitori_subset.py
│   ├── 04_report.py
│   ├── 05_viz.py
│   └── tests/
│       ├── test_build_graph.py
│       ├── test_hop_bfs.py
│       ├── test_subset.py
│       └── run_tests.py
├── reports/
│   └── fornitori_ia_report.md  ← NUOVO — output step 04
├── viz/
│   └── fornitori_graph.html    ← NUOVO — output step 05
└── .tmp/                       ← checkpoint tra step (non committato)
```

### CLAUDE.md di `work/entity/` — contenuto

- **Scopo**: ottimizzazione SEO tecnica/semantica papernest.it. Visione finale: dashboard
  live auto-aggiornante, dati strutturati, codice+backend testati, open source su GitHub.
- **Stato**: lavoro step-by-step. Step corrente = mappatura IA fornitori + hop depth.
  Step futuri: operatori e altri cluster, knowledge graph link/topic/cluster, schema.org,
  dashboard live.
- **Struttura cartella**: la tabella sopra.
- **Convenzioni**: pipeline di tool numerati, checkpoint `.tmp/`, output versionati
  (`_v1`, `_v2`...) a ogni nuovo export.
- **Model-routing** — tabella azione → consumo limiti → modello:

  | Azione | Consumo | Modello |
  |---|---|---|
  | Design / brainstorming / review / scrittura codice pipeline | Alto, serve giudizio | Claude Opus / Sonnet |
  | Run script + lettura output, edit piccoli | Basso | Claude Sonnet |
  | Batch autonomo notturno (crawl, parsing ripetitivo, URL curation) con moderazione umana | Alto volume, basso giudizio | DeepSeek v4 Flash |
  | Ragionamento pesante / second opinion / task complessi mirati | Variabile | ChatGPT 5.5 |

  Caveat: **DeepSeek NON per classificazione/labeling** (mislabel storico 67-96%) — sì per
  crawl, URL curation, batch deterministico. Moderazione umana sempre sull'output notturno.

- **Limit-guard** (regola): prima di ogni task pesante (stima >~15 tool call, crawl batch,
  parsing di molti file, generazione lunga, pipeline multi-step lunga) → **fermarsi, avvisare
  Alessandro, raccomandare il modello** in base alla task. Alessandro è su Claude Pro (non Max),
  limiti stretti.

---

## 4. Componenti (pipeline)

| # | Script | Input | Output | Funzione |
|---|--------|-------|--------|----------|
| 00 | `00_crawl_hp.py` | `papernest.it/` live (1 fetch via `curl`) | `.tmp/hp_links.json` | Scarica la homepage, estrae i link interni inclusa la mega-nav (scarta solo `<footer>`) → set hop-1. Vedi D4. Il fetch usa `curl` via subprocess: papernest.it è dietro Cloudflare e risponde 403 a `httpx`/`requests`, 200 a `curl`. La funzione pura `extract_editorial_links(html, include_nav=False)` resta usata con `include_nav=False` per le pagine di contenuto (test) e `include_nav=True` per la sola HP. |
| 01 | `01_build_graph.py` | `inventory_v1.json`, `graph_v1.json`, `.tmp/hp_links.json` | `.tmp/graph_full.json` | Unisce 622 nodi + edge del body + nodo radice HP. Grafo completo (non solo fornitori — serve per un BFS corretto). |
| 02 | `02_hop_bfs.py` | `.tmp/graph_full.json` | `data/graph_full.json` | BFS dalla HP. Ogni nodo riceve `hop_depth` = click minimi dalla HP. Nodi non raggiungibili → `hop_depth: null`. |
| 03 | `03_fornitori_subset.py` | `data/graph_full.json` | `data/fornitori_map.json` | Filtra il subset con prefisso `/luce-gas/fornitori-energia-elettrica/`. Identifica pagina madre per fornitore, role, collegamento madre↔HP, flag. |
| 04 | `04_report.py` | `data/fornitori_map.json` | `reports/fornitori_ia_report.md` | Findings: orphan, pagine >4 hop, sottopagine scollegate dalla madre, unreachable, distribuzione hop, tabella per-fornitore. |
| 05 | `05_viz.py` | `data/fornitori_map.json` | `viz/fornitori_graph.html` | Grafo statico HTML interattivo (Cytoscape.js via CDN, single file). |

**Punto chiave**: il BFS gira sul **grafo intero** (622 nodi), non solo sul subset fornitori —
una pagina fornitore può essere raggiunta passando da una pagina non-fornitore. Solo il report
e la viz si restringono al subset fornitori.

Checkpoint `.tmp/` per gli step 00→01→02. Da 02 in poi gli output vivono in `data/` /
`reports/` / `viz/` (versionabili, committabili).

---

## 5. Data flow & schemi output

### `data/fornitori_map.json`

```json
{
  "meta": {
    "run_date": "2026-05-14",
    "export_version": "v1",
    "n_fornitori": 0,
    "n_sottopagine": 0,
    "flag_counts": { "orphan": 0, "deep": 0, "detached_from_madre": 0, "unreachable": 0, "no_madre": 0 }
  },
  "nodes": [
    {
      "url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/",
      "fornitore": "enel",
      "role": "madre | sottopagina",
      "hop_depth": 2,
      "links_in": 14,
      "links_out": 33,
      "parent_madre": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/",
      "linked_from_madre": true,
      "reachable": true,
      "flags": ["deep"]
    }
  ]
}
```

Flag possibili:
- `orphan` — 0 link in entrata dal body
- `deep` — hop_depth > 4 (viola il target 3-4)
- `detached_from_madre` — sottopagina non linkata dalla pagina madre del suo fornitore
- `unreachable` — `hop_depth: null`, il crawler non ci arriva via body editoriale
- `no_madre` — fornitore senza pagina madre identificabile

### `reports/fornitori_ia_report.md` — sezioni

1. Riepilogo: n° fornitori, n° sottopagine, distribuzione hop (quante pagine a 1/2/3/4/5+/null).
2. ⚠️ Orphan — elenco pagine con 0 link in entrata dal body.
3. ⚠️ Deep — elenco pagine con hop_depth > 4.
4. ⚠️ Detached — sottopagine non linkate dalla madre del fornitore.
5. ⚠️ Unreachable — pagine con `hop_depth: null`.
6. Tabella per-fornitore: madre + sottopagine con hop depth.

### `viz/fornitori_graph.html` — single file statico

- Albero HP → fornitori madre → pagine madre fornitore → sottopagine.
- Colore nodo per hop depth: verde 1-3, giallo 4, rosso 5+ / null.
- Click su nodo → pannello con url, role, hop_depth, links in/out, flag.
- Libreria: Cytoscape.js via CDN (no build step). Il subset fornitori è poche centinaia di
  nodi → leggero.

---

## 6. Error handling

- **00 crawl HP** — fetch fallisce / timeout → retry 3×, poi stop con errore chiaro. **Non**
  prosegue con una HP vuota. User-Agent dichiarato, 1 sola richiesta (no abuso). Fetch via
  `curl` (subprocess): `httpx`/`requests` ricevono 403 da Cloudflare, `curl` riceve 200.
- **01 build graph** — gli edge di `graph_v1.json` sono già risolti e privi dei broken; gli
  edge con `to_id` nullo vengono scartati (non entrano nel grafo, quindi esclusi dal BFS).
  I link della HP che non mappano a un URL dell'inventory → loggati in
  `.tmp/build_warnings.json` (`hp_links_unmapped`), non bloccanti.
- **02 BFS** — nodi non raggiunti dalla HP → `hop_depth: null` + flag `unreachable`. È un
  finding, non un errore: lo step completa.
- **03 subset** — fornitore senza pagina madre identificabile → flag `no_madre`, segnalato
  nel report. Lo step completa.
- **Ogni step** — se l'input manca (`.tmp/` cancellata) → messaggio "riesegui step N",
  exit pulito non-zero.

---

## 7. Testing

`scripts/tests/` — fixture = grafi mock inline, nessuna dipendenza dai dati reali.

- `test_hop_bfs.py` — grafo mock piccolo con scorciatoia (HP→A→B→C **e** HP→C): verifica che
  C dia hop_depth 1 (percorso più corto), non 3. Verifica nodi irraggiungibili → `null`.
- `test_build_graph.py` — verifica che gli edge `broken` siano esclusi, che il nodo HP sia
  presente, conteggi nodi corretti.
- `test_subset.py` — verifica il filtro per prefisso, l'assegnazione role madre/sottopagina,
  la logica dei flag.
- `run_tests.py` — esegue tutti i test, output pass/fail.

**QA gate manuale** — dopo un run completo, spot-check di 3 fornitori noti (Enel, Iren, Eni):
hop depth e numero di sottopagine plausibili rispetto alla conoscenza del sito.

---

## 8. Fuori scope (step futuri)

- Operatori e altri cluster (compara, mercato-energetico, distributori, ecc.).
- Knowledge graph dei collegamenti per link/topic/cluster tra fornitori.
- Integrazione layer GSC (performance per URL).
- Audit schema.org / JSON-LD.
- Dashboard live auto-aggiornante.
- Inclusione di nav/menu/footer nel calcolo hop (ora solo body editoriale).

---

## 9. Note di implementazione

- Re-run quando arriva l'export nuovo: cambiare l'input di `01_build_graph.py`, versionare
  gli output `_v2`. La pipeline non cambia.
- Quando la mappatura diventa ricorrente (export periodici), valutare la promozione della
  pipeline a skill (`work/entity/skills/map-fornitori-ia/`).
