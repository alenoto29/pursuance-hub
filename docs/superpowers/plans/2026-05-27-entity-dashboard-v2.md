# Entity Dashboard V2 — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:subagent-driven-development` (recommended) or `superpowers:executing-plans`. Steps use checkbox (`- [ ]`).

**Goal**: Riscrivere dashboard entity con (1) madre = parent path immediato, (2) source-of-truth = fetch HTML live + de-escape JSON, (3) layout compound nodes Cytoscape L1+L2 in-place, (4) scope `/luce-gas/*` only.

**Sostituisce plan v1** ([`2026-05-27-entity-dashboard-v1-fixes.md`](2026-05-27-entity-dashboard-v1-fixes.md)) — quello obsoleto post round 2 grilling.

**Design doc**: [`../specs/2026-05-27-entity-dashboard-v2-design.md`](../specs/2026-05-27-entity-dashboard-v2-design.md)

**Tech Stack**: Python 3.9+ stdlib + `aiohttp` + `beautifulsoup4` (entrambi già nel repo). Frontend: Cytoscape.js + plugin `cytoscape-expand-collapse` + `cytoscape-cose-bilkent` via CDN.

---

## Vincoli globali

- Tutte le modifiche script in `work/entity/scripts/`
- Snapshot SF: `work/entity/export/sf/2026-05-26/sf.db`
- Cache HTML in `work/entity/data/cache_html/` (gitignored, aggiungere a `.gitignore` se non c'è)
- Output canonicalizzato (riusa `_sf_lib.py` esistente)
- Pre-commit backup viz attuale: `cp work/entity/viz/entity_graph_v3.html{,.bak.2026-05-27-pre-v2}`
- Niente dipendenze nuove. `aiohttp` già usato dal repo (verificare con `pip list | grep aiohttp` prima di iniziare; se manca → `pip install --break-system-packages aiohttp` o venv)

---

## Task 1: Helper `parent_url` + setup `_v2_lib.py`

**Files**: nuovo `work/entity/scripts/_v2_lib.py`

- [ ] **Step 1.1**: implementare `parent_url(url: str) -> str | None`
  ```python
  def parent_url(url: str) -> str | None:
      """Restituisce parent path immediato. Rimuove ultimo slug non vuoto."""
      from urllib.parse import urlsplit, urlunsplit
      parts = urlsplit(url)
      path = parts.path.rstrip('/')
      if not path:
          return None  # HP, no parent
      segments = path.split('/')
      parent_path = '/'.join(segments[:-1]) + '/'
      return urlunsplit((parts.scheme, parts.netloc, parent_path, '', ''))
  ```
- [ ] **Step 1.2**: test inline
  - `parent_url("https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/offerte/mov-luce/") == "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/offerte/"`
  - `parent_url("https://www.papernest.it/luce-gas/") == "https://www.papernest.it/"`
  - `parent_url("https://www.papernest.it/") is None`
- [ ] **Step 1.3**: verify
  - `python3 -c "from work.entity.scripts._v2_lib import parent_url; assert parent_url('https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/') == 'https://www.papernest.it/luce-gas/fornitori-energia-elettrica/'"`

---

## Task 2: BFS hop_from_hp (come v1, riusare)

**Files**: nuovo `work/entity/scripts/09_hop_from_hp.py`

Identico al v1 plan Task 1. Copia-incolla:
- [ ] **Step 2.1**: scaffold (vedi v1 plan Task 1.1)
- [ ] **Step 2.2**: implementare BFS su `inlinks` SF da HP, `follow=1`, tutte `link_position` (vedi v1 plan Task 1.2)
- [ ] **Step 2.3**: verify (vedi v1 plan Task 1.3 — HP=0, enel=1, blog/=≤2, null<5%)

---

## Task 3: Fetch HTML live + body_outlinks

**Files**: nuovo `work/entity/scripts/09b_fetch_madre_html.py`

**Goal**: estrarre `body_outlinks: dict[madre_url, set[target_url]]` da HTML live fetchato. Cache su disco.

- [ ] **Step 3.1**: derivare lista madri uniche
  - Carica inventory `/luce-gas/*` (da `cluster_taxonomy_v3.json` o iterando `data/luce-gas__*_map_v3.json`)
  - Calcola `madri = {parent_url(p) for p in pages}` (escludi null)
  - Filtra solo URL con prefix `https://www.papernest.it/luce-gas/` (scope v2)
  - Aggiungi HP `https://www.papernest.it/` (madre del cluster luce-gas top-level)

- [ ] **Step 3.2**: fetch HTML con aiohttp
  - Async fetcher: 4 connessioni parallele, semaforo per rate limit 1 req/sec globale
  - User-Agent: `Mozilla/5.0 (compatible; PapernestSEOAudit/1.0)`
  - Retry 3x con backoff esponenziale (1s, 2s, 4s) su status 5xx o timeout
  - Cache: `data/cache_html/{md5(url).hex()}.html`. Skip fetch se file esiste e < 7 giorni, a meno di flag `--force`
  - CLI: `python3 09b_fetch_madre_html.py [--force]`

- [ ] **Step 3.3**: parsing per madre
  - Per ogni HTML cached, applicare cascata:
    1. De-escape JSON unicode: replace `<` → `<`, `>` → `>`, `"` → `"`, `\"` → `"`, `\/` → `/`
    2. BS4 parse `<a href>` sull'HTML de-escaped
    3. Regex fallback: `re.findall(r'href="(https?://www\.papernest\.it/[^"]+)"', html_deescaped)`
    4. Merge set BS4 + regex, deduplica
    5. Canonicalizza ogni URL con `canonicalize()` da `_sf_lib.py`
  - Output: `data/body_outlinks_v2.json` = `{"<madre>": ["<target>", ...]}` (lista sorted per stabilità diff)

- [ ] **Step 3.4**: verify
  - `python3 work/entity/scripts/09b_fetch_madre_html.py`
  - Acceptance:
    ```python
    import json
    bo = json.load(open('work/entity/data/body_outlinks_v2.json'))
    forn = bo['https://www.papernest.it/luce-gas/fornitori-energia-elettrica/']
    assert 'https://www.papernest.it/luce-gas/fornitori-energia-elettrica/facile-energy/' in forn
    assert 'https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/' in forn
    print(f'Madri fetchate: {len(bo)}, mean outlinks: {sum(len(v) for v in bo.values())/len(bo):.0f}')
    ```
  - Stampa count madri 404/retry-failed → se > 5% → STOP, segnalare

---

## Task 4: VIP caps in cluster_taxonomy_v3.json (come v1)

**Files**: modify `work/entity/data/cluster_taxonomy_v3.json`

Identico v1 plan Task 3. Aggiungere chiave `vip_caps` con 10-15 brand top, cap=2.

---

## Task 5: Update `10b_cluster_map_v3.py` (parent_url + linked_from_parent + cohesion)

**Files**: modify `work/entity/scripts/10b_cluster_map_v3.py`

- [ ] **Step 5.1**: importare `parent_url` da `_v2_lib`, caricare `body_outlinks_v2.json` (output Task 3) e `hop_from_hp_v3.json` (output Task 2)
- [ ] **Step 5.2**: per ogni pagina del cluster:
  - `page['parent_url'] = parent_url(page['url'])`
  - `page['hop_from_hp'] = hop_from_hp.get(page['url'])`
  - `parent_outlinks = body_outlinks.get(page['parent_url'])`
  - Se `parent_outlinks is None` → `page['linked_from_parent'] = None`
  - Else → `page['linked_from_parent'] = page['url'] in parent_outlinks`
- [ ] **Step 5.3**: aggregato cluster
  - `linked = sum(1 for p in pages if p['linked_from_parent'] is True)`
  - `unlinked = sum(1 for p in pages if p['linked_from_parent'] is False)`
  - `denom = linked + unlinked`
  - `cohesion_unlinked_pct = round(100 * unlinked / denom, 1) if denom > 0 else None`
  - `cohesion_null_pct = round(100 * (len(pages) - denom) / len(pages), 1) if pages else 0`
  - Aggiungi a JSON cluster
- [ ] **Step 5.4**: rimuovi/deprecare vecchio `hub_url` calc (`min(crawl_depth) + tiebreak alfa`). Sostituiscilo (per compatibilità schema esistente) con `hub_url = parent_url + cluster_slug + '/'` se ti serve un fallback, OPPURE marca `hub_url` come deprecated e non più usato dalla viz v2.
- [ ] **Step 5.5**: verify
  - `python3 work/entity/scripts/10b_cluster_map_v3.py`
  - Acceptance:
    - Ogni `{cluster}_map_v3.json` cluster sotto `/luce-gas/*` ha `pages[i].parent_url`, `linked_from_parent`, `hop_from_hp` + `cohesion_unlinked_pct`, `cohesion_null_pct`
    - Cluster `fornitori-energia-elettrica`: `cohesion_unlinked_pct < 20%` atteso (è il cluster con linking esplicito accordion)
    - Pagina `/luce-gas/fornitori-energia-elettrica/facile-energy/` → `linked_from_parent = true` ✓ (fix bug originale)
    - Stampa top 5 cluster con `cohesion_unlinked_pct > 40%`

---

## Task 6: Update overview `12_overview_v3.py`

**Files**: modify `work/entity/scripts/12_overview_v3.py`

- [ ] **Step 6.1**: sostituire `crawl_depth` con `hop_from_hp` come metrica primaria nel JSON overview (mantieni `crawl_depth` come `raw_sf_depth` per audit)
- [ ] **Step 6.2**: includere `cohesion_unlinked_pct` per cluster + lista top pagine unlinked
- [ ] **Step 6.3**: filtra overview solo a cluster sotto `/luce-gas/*` per scope v2 (altri cluster lasciati invariati nei file ma esclusi da `overview_v3.json`)
- [ ] **Step 6.4**: verify: `python3 work/entity/scripts/12_overview_v3.py` → `overview_v3.json` contiene metriche v2 + top-50 orphan per `hop_from_hp desc`

---

## Task 7: Riscrittura viz `12b_viz_v3.py` con compound nodes

**Files**: modify `work/entity/scripts/12b_viz_v3.py` (genera `viz/entity_graph_v3.html`)

**Goal**: dashboard con L1 cluster nodes + L2 espandibile in-place (compound nodes), toggle V1/V2 in topbar, color encoding dinamico.

- [ ] **Step 7.1**: backup
  - `cp work/entity/viz/entity_graph_v3.html work/entity/viz/entity_graph_v3.html.bak.2026-05-27-pre-v2`

- [ ] **Step 7.2**: aggiungere CDN plugin in `<head>`
  ```html
  <script src="https://unpkg.com/cytoscape-cose-bilkent@4.1.0/cytoscape-cose-bilkent.js"></script>
  <script src="https://unpkg.com/cytoscape-expand-collapse@4.1.0/cytoscape-expand-collapse.js"></script>
  ```
  - Registra estensioni: `cytoscape.use(cytoscapeCoseBilkent); cytoscape.use(cytoscapeExpandCollapse);`

- [ ] **Step 7.3**: nuovo modello dati JSON consumato da JS (server-side gen)
  - `viz_data_v2.json` (embedded inline o caricato via fetch) struttura:
    ```json
    {
      "nodes": [
        {"id": "cluster_fornitori-energia-elettrica", "data": {"label": "fornitori", "type": "cluster", "cohesion_unlinked_pct": 12.5}},
        {"id": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/",
         "data": {"label": "enel", "type": "page", "parent": "cluster_fornitori-energia-elettrica",
                  "hop_from_hp": 1, "url_path_depth": 3, "linked_from_parent": true, "url": "..."}}
      ],
      "edges": [
        {"data": {"source": "<madre>", "target": "<figlia>"}}
      ],
      "vip_caps": {"<url>": 2, ...}
    }
    ```
  - `nodes[].data.parent` = ID compound parent (per child di compound)
  - Edges: solo tra pagine (parent→child da `body_outlinks` ridotti a coppie `parent_url, page.url`)

- [ ] **Step 7.4**: initial layout
  - All compound (cluster_*) start COLLAPSED via `expandCollapse.collapseAll()` post-init
  - Layout: `{name: 'cose-bilkent', nodeRepulsion: 4500, idealEdgeLength: 50, edgeElasticity: 0.45, randomize: false}`

- [ ] **Step 7.5**: click handler espansione
  - `cy.on('tap', 'node[type="cluster"]', ev => api.expand(ev.target))` (`api = cy.expandCollapse('get')`)
  - Re-run layout sui figli dopo expand
  - Tap di nuovo → collapse

- [ ] **Step 7.6**: toggle V1/V2 in topbar
  - 2 button `<button class="vtab">Crawl reachability</button>` + `<button class="vtab">Parent-child cohesion</button>`
  - State JS `currentView`, on toggle chiama `recolor()` + re-render legend

- [ ] **Step 7.7**: color V1 (Crawl reachability)
  ```js
  function colorCrawl(d) {
    if (d.type === 'cluster') return '#262834'; // neutral grey for L1 cluster
    if (d.hop_from_hp === 0) return 'gold';
    if (d.hop_from_hp == null) return '#555';
    const cap = vipCaps[d.url];
    if (cap != null && d.hop_from_hp > cap) return '#ff2056';
    const gap = d.hop_from_hp - d.url_path_depth;
    if (gap <= 0) return '#00b67a';
    if (gap === 1) return '#ffc940';
    return '#ff2056';
  }
  ```

- [ ] **Step 7.8**: color V2 (Parent-child cohesion)
  ```js
  function colorCohesion(d) {
    if (d.type === 'cluster') {
      const p = d.cohesion_unlinked_pct;
      if (p == null) return '#555';
      if (p === 0) return '#00b67a';
      if (p <= 15) return '#ffc940';
      if (p <= 40) return '#ff7a59';
      return '#ff2056';
    }
    // page
    if (d.linked_from_parent === true) return '#00b67a';
    if (d.linked_from_parent === false) return '#ff2056';
    return '#555';
  }
  ```

- [ ] **Step 7.9**: legend dinamica + sidebar
  - Legend sotto canvas, contenuti diversi per `currentView`
  - Sidebar: per pagina selezionata mostra `url`, `hop_from_hp`, `parent_url`, `linked_from_parent`, lista edge in/out

- [ ] **Step 7.10**: KG section in fondo dashboard: LASCIATA INVARIATA (no fix)

- [ ] **Step 7.11**: verify
  - `python3 work/entity/scripts/12b_viz_v3.py`
  - Server locale + browser: `cd work/entity && python3 -m http.server 8765` → `http://localhost:8765/viz/entity_graph_v3.html`
  - Acceptance manuale:
    - Initial state: solo nodi compound cluster luce-gas visibili (collapsed). Tutto altro non visibile.
    - Click `cluster_compara` → espansione in-place, vedi pagine + edge interni
    - Toggle V1/V2 → colori cambiano
    - Pagina `/facile-energy/` → verde (linked_from_parent=true) in V2 ✓
    - Pagina `/enel/` → verde (hop_from_hp=1, gap appropriato) in V1, NON rossa come prima ✓

---

## Task 8: Re-run pipeline + smoke test + commit

- [ ] **Step 8.1**: re-run ordine
  ```bash
  cd /Users/alessandro.noto/pursuance-hub
  python3 work/entity/scripts/09_hop_from_hp.py
  python3 work/entity/scripts/09b_fetch_madre_html.py     # primo run lento (~3 min), poi cached
  python3 work/entity/scripts/10b_cluster_map_v3.py
  python3 work/entity/scripts/12_overview_v3.py
  python3 work/entity/scripts/12b_viz_v3.py
  ```

- [ ] **Step 8.2**: aggiungere `.gitignore` per cache HTML
  ```
  echo "work/entity/data/cache_html/" >> .gitignore
  ```
  (verificare prima che non sia già presente)

- [ ] **Step 8.3**: smoke test manuale (vedi Task 7.11)

- [ ] **Step 8.4**: commit
  - Prefix `update:`
  - Message draft:
    ```
    update: entity dashboard v2 — parent path madre + HTML live fetch + compound nodes Cytoscape

    - Riscrittura modello "madre" da cluster hub_url a parent path immediato (Q10)
    - Source-of-truth = HTML live fetch + de-escape JSON unicode (risolve false-negative accordion)
    - Layout compound nodes Cytoscape (cose-bilkent + expand-collapse), L1+L2 in-place
    - Scope v2 ristretto a /luce-gas/* (787 pagine)
    - Color encoding: V1 gap-based + VIP cap, V2 cohesion strict (0/15/40)
    - Backup viz v1 in entity_graph_v3.html.bak.2026-05-27-pre-v2

    Plan: docs/superpowers/plans/2026-05-27-entity-dashboard-v2.md
    Spec: docs/superpowers/specs/2026-05-27-entity-dashboard-v2-design.md
    ```

---

## Out of scope (post-v2)
- Scope full domain (blog, news, ecc.)
- GitHub Pages deploy
- Annotazioni team in-app
- GSC + schema.org + snapshot-diff
- Migrazione Flask
- Playwright JS render
- L3 layout (sub-cluster nested)
