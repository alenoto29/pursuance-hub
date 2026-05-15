# Design — Pipeline v2 + viz drill-down fornitori (progetto `entity`, step 2)

> Data: 2026-05-15
> Stato: design approvato, pronto per writing-plans
> Progetto: `work/entity/`
> Predecessore: `docs/superpowers/specs/2026-05-14-entity-fornitori-ia-mapping-design.md` (step 1)

---

## 1. Contesto

Lo step 1 ha prodotto una pipeline che mappava l'IA dei fornitori di papernest.it con hop
depth via BFS dalla homepage, su un export incompleto (677 record, `inventory_v1.json` /
`graph_v1.json` costruiti fuori dal repo).

Lo step 2 fa tre cose:

1. **Internalizza il parsing dell'export** — un nuovo step costruisce inventory + graph dal
   CSV grezzo, rendendo la pipeline self-contained e riproducibile a ogni export futuro.
2. **Usa l'export completo** — `nrj-0-export-2026-may-14-1521.csv` (1394 record, contro 677):
   419 pagine fornitori, 76 pagine fuori `/luce-gas/`. È l'export completo che mancava.
3. **Ridefinisce hop e colore, e ridisegna il viz** — hop diventa profondità di path (non
   più BFS); il colore diventa binario (linkata dalla madre o no); il viz diventa una
   visualizzazione a due livelli con drill-down.

### Ridefinizione di "hop depth" (sostituisce D3 dello step 1)

Hop depth = **numero di segmenti di path dopo `/luce-gas/fornitori-energia-elettrica/`**.
Non è più la distanza BFS dalla homepage.

- `/luce-gas/fornitori-energia-elettrica/enel/` → **hop 1** (pagina madre fornitore)
- `/luce-gas/fornitori-energia-elettrica/enel/offerte/` → **hop 2**
- `/luce-gas/fornitori-energia-elettrica/enel/offerte/sub/` → **hop 3**

Il segmento `fornitori-energia-elettrica` non conta — è il centro del grafo. La pagina
`/luce-gas/fornitori-energia-elettrica/` (cluster root) ha hop 0.

### Ridefinizione del colore (sostituisce la scala hop dello step 1)

Colore **binario**, niente giallo:

- **Sottopagina** → **verde** se è linkata dalla pagina madre del suo fornitore
  (`linked_from_madre == true`), **rossa** se non lo è.
- **Pagina madre fornitore** → sempre **verde** (è il suo hub).
- **Nodo centrale `FORNITORI`** (cluster root) → **viola** papernest.

---

## 2. Decisioni prese (brainstorming 2026-05-15)

| # | Tema | Decisione |
|---|------|-----------|
| E1 | Build dati v2 | Nuovo step `00_parse_export.py` nella pipeline: CSV grezzo → `inventory_v2` + `graph_v2` + `broken_links_v2` + `dropped_v2`. Pipeline self-contained e riproducibile. |
| E2 | Scope | Solo fornitori (cluster `/luce-gas/fornitori-energia-elettrica/`, ~419 pagine), ricostruito sull'export completo. Operatori e altri cluster restano step futuri. |
| E3 | Hop depth | Profondità di path: segmenti dopo `/luce-gas/fornitori-energia-elettrica/`. Niente più BFS. Vedi §1. |
| E4 | Colore | Binario: sottopagina verde se `linked_from_madre`, rossa se no; madre sempre verde; centro viola. Niente giallo. Vedi §1. |
| E5 | Layout viz | Concentrico, cluster fornitori al centro. |
| E6 | Drill-down | Due livelli: L1 = centro + 109 fornitori soltanto; click su un fornitore → L2 = zoom nel suo sottoalbero ramificato. |
| E7 | Colore L1 | I fornitori al Livello 1 sono colorati per `subtree_health` (% di sottopagine rosse). |
| E8 | Pannello "non verdi" | Click su una pagina → il pannello laterale mostra anche le sottopagine **rosse** di quel fornitore. |
| E9 | Filtri | `tipo` sottopagina (offerte/numero-verde/...), `stato` (verde/rosso), `fornitore`. + ricerca pagina o fornitore. |
| E10 | Edge | Nascosti a riposo; hover/click su un nodo rivela solo le sue connessioni (combinazione "A+C" del brainstorming visivo). |
| E11 | Tema | Dark mode con palette papernest. Vedi §4. |
| E12 | Libreria | Cytoscape.js (CDN) per il graph; shell (search/filtri/pannello) in HTML/CSS/JS puro. Continuità con lo step 1. |
| E13 | Gestione v1 | Script pipeline v1 rimossi da `scripts/` (git history = audit); `_lib.py` resta; file dati `_v1` restano in `data/` come audit trail. |

### Conseguenza architetturale

La ridefinizione di hop (E3) elimina BFS, nodo-radice HP e crawl live della homepage.
Spariscono gli step `00_crawl_hp`, `01_build_graph`, `02_hop_bfs` dello step 1 (e con loro
il problema Cloudflare/curl). Il grafo (edge) serve ancora — per `linked_from_madre`,
`links_in`/`links_out`, e l'hover-reveal nel viz — ma non c'è più traversal.

---

## 3. Architettura

Pipeline di tool Python deterministici, prefisso numerico, checkpoint in `.tmp/`.

```
00_parse_export.py      → data/inventory_v2.json, data/graph_v2.json,
                          data/broken_links_v2.json, data/dropped_v2.json
01_fornitori_subset.py  → data/fornitori_map_v2.json
02_report.py            → reports/fornitori_ia_report_v2.md
03_viz.py               → viz/fornitori_graph_v2.html
```

### Struttura cartella `work/entity/` (dopo lo step 2)

```
work/entity/
├── CLAUDE.md
├── RECAP.md
├── export/
│   ├── export nrj0 17-04.xlsx                 ← export v1 (storico)
│   ├── nrj-0-export-2026-may-14-1521.csv       ← export v2 — INPUT
│   ├── robots.txt
│   └── sitemap.xml
├── data/
│   ├── inventory_v1.json, graph_v1.json, ...   ← v1 — audit trail (invariati)
│   ├── inventory_v2.json                       ← NUOVO — output step 00
│   ├── graph_v2.json                           ← NUOVO — output step 00
│   ├── broken_links_v2.json                    ← NUOVO — output step 00
│   ├── dropped_v2.json                         ← NUOVO — output step 00
│   └── fornitori_map_v2.json                   ← NUOVO — output step 01
├── scripts/
│   ├── _lib.py                                 ← invariato (riusato)
│   ├── 00_parse_export.py                      ← NUOVO
│   ├── 01_fornitori_subset.py                  ← NUOVO (sostituisce il vecchio step 03)
│   ├── 02_report.py                            ← NUOVO (sostituisce il vecchio step 04)
│   ├── 03_viz.py                               ← NUOVO (sostituisce il vecchio step 05)
│   └── tests/
│       ├── test_lib.py                         ← invariato
│       ├── test_parse_export.py                ← NUOVO
│       ├── test_fornitori_subset.py            ← NUOVO
│       ├── test_report.py                      ← NUOVO
│       ├── test_viz.py                         ← NUOVO
│       └── run_tests.py                        ← aggiornato
├── reports/
│   ├── fornitori_ia_report.md                  ← v1 (storico)
│   └── fornitori_ia_report_v2.md               ← NUOVO — output step 02
└── viz/
    ├── fornitori_graph.html                    ← v1 (storico)
    └── fornitori_graph_v2.html                 ← NUOVO — output step 03
```

Script pipeline v1 rimossi da `scripts/`: `00_crawl_hp.py`, `01_build_graph.py`,
`02_hop_bfs.py`, `03_fornitori_subset.py`, `04_report.py`, `05_viz.py` e i test
`test_crawl_hp.py`, `test_build_graph.py`, `test_hop_bfs.py`, `test_subset.py`. La git
history è il loro audit.

---

## 4. Componenti

### 4.1 `00_parse_export.py` — parser dell'export

Internalizza il "lavoro tecnico v1" che prima era fatto fuori dal repo.

Input: `export/nrj-0-export-2026-may-14-1521.csv` (1394 record, colonne `ID, Title,
Content, Permalink`; il campo `Content` è HTML body WYSIWYG). `export/robots.txt`.

Per ogni record:
- normalizza `Permalink` con `_lib.normalize_url`
- **drop** → `dropped_v2.json` (con motivo): permalink root/vuoto (~46 attesi), pagine che
  matchano una regola `Disallow` di `robots.txt`
- deriva dai segmenti di path: `path`, `slug`, `breadcrumb`, `depth`, `cluster_l1`,
  `cluster_l2`, `cluster_l3`
- parsa `Content` con BeautifulSoup → estrae `<a href>` → tiene solo i link interni
  (`_lib.is_internal`) → normalizza → risolve al node ID del target

Funzioni pure testabili:
- `parse_records(csv_text)` → lista di record grezzi
- `build_inventory(records, robots_rules)` → `(inventory, dropped)`
- `extract_links(html)` → lista di URL interni normalizzati
- `build_graph(inventory, records)` → `(graph, broken_links)` dove `graph = {nodes, edges}`,
  ogni nodo ha `links_in` / `links_out`, ogni edge è `{from_id, to_id, anchor}`

Output:
- `inventory_v2.json` — nodi puliti. Schema nodo = compatibile v1: `id, url, path, slug,
  breadcrumb, depth, cluster_l1, cluster_l2, cluster_l3, has_content`.
- `graph_v2.json` — `{nodes, edges}`. Nodo: `id, url, slug, depth, cluster_l1/l2/l3,
  links_in, links_out, is_orphan, is_deadend`. Edge: `{from_id, to_id, anchor}`.
- `broken_links_v2.json` — link verso URL fuori inventory: `{from_id, from_url,
  target_url, anchor}`.
- `dropped_v2.json` — `{id, url, reason}`.

`main()` guarda l'esistenza del CSV (else stderr + exit 1); `robots.txt` mancante → warning,
prosegue senza filtro robots.

### 4.2 `01_fornitori_subset.py` — subset fornitori + metriche viz

Input: `data/graph_v2.json`. Output: `data/fornitori_map_v2.json`.

Filtra i nodi con prefisso `/luce-gas/fornitori-energia-elettrica/`. Per ogni nodo:
- `role`: `cluster_root` (0 segmenti dopo il prefisso), `madre` (1), `sottopagina` (≥2)
- `fornitore`: primo segmento dopo il prefisso (None per cluster_root)
- `hop`: numero di segmenti dopo il prefisso (cluster_root 0, madre 1, sottopagina ≥2)
- `parent_madre`: URL `PREFIX + fornitore + "/"`
- `linked_from_madre`: per `sottopagina`, esiste un edge `(parent_madre_id, node_id)` negli
  edge di `graph_v2`? `True`/`False`. `None` per `cluster_root` e `madre`.
- `color`: `sottopagina` → `green` se `linked_from_madre` else `red`; `madre` → `green`;
  `cluster_root` → `purple`
- `tipo`: per `sottopagina`, l'archetipo dello slug — il primo segmento dopo il fornitore,
  cioè `segments_after_prefix[1]` (es. per `enel/offerte/` → `offerte`; per
  `enel/offerte/sub/` → `offerte`). Valori reali: `offerte`,
  `numero-verde-contatti-assistenza`, `voltura`, `subentro`, `allaccio`, `recensioni`,
  `disdetta`, ... `None` per madre/cluster_root. La lista dei tipi è derivata dai dati, non
  hardcoded.
- `links_in`, `links_out`: dal nodo `graph_v2`
- `flags`: `orphan` (links_in == 0), `deep` (hop > 3), `no_madre` (fornitore senza pagina
  madre nell'inventory). Niente più `unreachable` (BFS eliminato); `detached_from_madre` è
  ridondante col colore rosso e non viene emesso come flag separato.

Per ogni fornitore: `subtree_health` = frazione di sottopagine rosse
(`red_sottopagine / total_sottopagine`, 0.0 se nessuna sottopagina).

Output `fornitori_map_v2.json`:
```json
{
  "meta": {
    "run_date": "2026-05-15",
    "export_version": "v2",
    "n_fornitori": 0,
    "n_nodes": 0,
    "n_madri": 0,
    "n_sottopagine": 0,
    "color_counts": { "green": 0, "red": 0 },
    "flag_counts": { "orphan": 0, "deep": 0, "no_madre": 0 }
  },
  "fornitori": [
    {
      "fornitore": "enel",
      "madre_id": "123",
      "subtree_health": 0.16,
      "n_sottopagine": 31,
      "n_red": 5
    }
  ],
  "nodes": [
    {
      "id": "123",
      "url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/offerte/",
      "fornitore": "enel",
      "role": "sottopagina",
      "hop": 2,
      "tipo": "offerte",
      "color": "green",
      "links_in": 14,
      "links_out": 33,
      "parent_madre": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/",
      "linked_from_madre": true,
      "flags": []
    }
  ],
  "edges": [
    { "from_id": "100", "to_id": "123" }
  ]
}
```
`edges` = solo gli edge **intra-cluster** (entrambi gli estremi nel subset fornitori) —
servono per l'hover-reveal e la ramificazione del Livello 2.

`main()` guarda `data/graph_v2.json` (else stderr + exit 1), `DATA_DIR.mkdir(...)` prima di
scrivere.

### 4.3 `02_report.py` — report markdown

Input: `data/fornitori_map_v2.json`. Output: `reports/fornitori_ia_report_v2.md`.

`render_report(fornitori_map)` (funzione pura, stringa → stringa). Sezioni:
- Riepilogo: n° fornitori, nodi, madri, sottopagine; `color_counts` (verdi/rosse);
  `flag_counts`
- Distribuzione hop (1/2/3/4+) come tabella
- ⚠️ Sottopagine rosse (non linkate dalla madre) — tabella, raggruppata per fornitore
- ⚠️ Orphan — `links_in == 0`
- ⚠️ Deep — `hop > 3`
- ⚠️ No-madre — fornitori senza pagina madre
- Per fornitore: tabella madre + sottopagine con hop, tipo, colore, flag

### 4.4 `03_viz.py` — viz drill-down a due livelli

Input: `data/fornitori_map_v2.json`. Output: `viz/fornitori_graph_v2.html` — singolo file
HTML self-contained. Cytoscape.js via CDN per il graph; shell in HTML/CSS/JS puro.
L'implementazione usa la skill `frontend-design` per la qualità UI.

`build_viz_html(fornitori_map)` — funzione pura, dict → stringa HTML. Serializza
`fornitori_map` come JSON dentro un `<script>` (con escape `</` → `<\/`).

**Livello 1 — Overview**
- Centro: nodo `FORNITORI` viola.
- Anello concentrico: i 109 fornitori (le madri). Colore per `subtree_health`: scala
  verde→rosso (verde se 0% rosse, rosso se molte rosse).
- Click su un fornitore → transizione al Livello 2.

**Livello 2 — Zoom fornitore**
- Centro: il fornitore selezionato.
- Sottopagine ramificate, disposte per `hop` (hop-2 anello interno, hop-3+ esterni).
- Colore nodo: `green` / `red` dal campo `color`.
- Edge nascosti a riposo; hover/click su un nodo → rivela solo le sue connessioni (dagli
  `edges` intra-cluster).
- Breadcrumb "← torna ai fornitori" per tornare al Livello 1.

**Shell** (HTML/CSS/JS puro, non Cytoscape):
- Top bar: campo ricerca (pagina o fornitore) + chip filtro: `tipo` sottopagina, `stato`
  (verde/rosso), `fornitore`.
- Filtri → dim/nascondono i nodi non-match nel graph corrente.
- Ricerca → focus/highlight del nodo (e drill-down al Livello 2 se è una sottopagina).
- Pannello laterale (su click nodo): dettagli pagina (`url, role, hop, tipo, links_in/out,
  linked_from_madre`) + sezione **"Non verdi di [fornitore]"** = elenco delle sottopagine
  `red` di quel fornitore.

**Tema dark — palette papernest:**
- Sfondo: `#16171f` (canvas), `#1c1e28` (pannelli/barre)
- Viola primario: `#5a52ff` (centro, accenti, chip attivi), hover `#3e38b2`
- Verde: `#00b67a` · Rosso: `#ff2056`
- Testo: `#e7e5e4` · Muted: `#81859a` · Bordi: `#2a2c3a` / `#343748`
- Font: Inter / Avenir (system fallback)

`main()` guarda `data/fornitori_map_v2.json` (else stderr + exit 1), `VIZ_DIR.mkdir(...)`
prima di scrivere.

---

## 5. Error handling

- **00 parse_export** — CSV mancante → stderr + exit 1. Righe CSV malformate (campi mancanti)
  → loggate in `dropped_v2.json` con `reason: "malformed"`, non bloccano. `csv.field_size_limit`
  alzato (il campo `Content` supera il default di 131072). `robots.txt` mancante → warning su
  stderr, prosegue senza il filtro robots.
- **01 fornitori_subset** — `graph_v2.json` mancante → "riesegui step 00", exit 1. Fornitore
  senza pagina madre → flag `no_madre`, lo step completa.
- **02 report / 03 viz** — input mancante → "riesegui step N", exit 1.
- Ogni step: guard sull'input, exit pulito non-zero.

---

## 6. Testing

`scripts/tests/` — fixture = dati mock inline, nessuna dipendenza dai dati reali.

- `test_lib.py` — invariato (8 test esistenti).
- `test_parse_export.py` — CSV mock con: un record normale con link nel body, un record
  root-anomaly (permalink vuoto), un record che matcha una regola robots Disallow, un link
  verso un URL fuori inventory. Verifica: `parse_records`, `build_inventory` (drop rules),
  `extract_links` (solo link interni, normalizzati, deduplicati), `build_graph` (edge
  risolti, broken separati, `links_in/out` corretti).
- `test_fornitori_subset.py` — grafo mock. Verifica: filtro per prefisso, `role`/`hop`
  (conteggio segmenti: madre=1, sottopagina depth-2=2, depth-3=3), `linked_from_madre` e
  `color` (verde se linkata, rossa se no, madre sempre verde), `tipo` (estrazione
  archetipo), `subtree_health` (frazione rosse), `edges` intra-cluster, `flag_counts`.
- `test_report.py` — `render_report` su mock: sezioni presenti (riepilogo, distribuzione
  hop, sottopagine rosse, per-fornitore), conteggi coerenti.
- `test_viz.py` — `build_viz_html` su mock: HTML single-file (`<!DOCTYPE html>`), contiene
  `cytoscape`, dati embedded, marcatori dei due livelli e dei filtri.
- `run_tests.py` — aggiornato alla nuova lista (5 file di test).

**QA gate manuale** — dopo un run completo della pipeline:
- spot-check di enel / iren / eni nel report: `hop` plausibili, conteggio verdi/rosse
  sensato, presenza pagina madre
- aprire `viz/fornitori_graph_v2.html` nel browser: Livello 1 mostra ~109 fornitori, click
  su un fornitore → drill-down al Livello 2, hover rivela edge, filtri e ricerca funzionano,
  pannello mostra le "non verdi"

---

## 7. Fuori scope (step futuri)

- Operatori e altri cluster (compara, mercato-energetico, distributori, ...).
- Knowledge graph dei collegamenti per link/topic/cluster tra fornitori.
- Integrazione layer GSC (performance per URL).
- Audit schema.org / JSON-LD.
- Dashboard live auto-aggiornante deployata.
- Reintroduzione di una metrica di reachability dal crawler (l'hop ora è solo path-based).

---

## 8. Note di implementazione

- Re-run con export futuro: sostituire il CSV in `export/`, aggiornare il path in
  `00_parse_export.py` (o renderlo argomento), versionare gli output `_v3`. La pipeline non
  cambia.
- `_lib.py` resta il modulo condiviso (`normalize_url`, `is_internal`, `load_json`,
  `save_json`). Riusato da tutti gli step.
- La viz è un singolo file HTML statico, deployabile così com'è — coerente con la visione
  "dashboard live che perdura" del progetto.
