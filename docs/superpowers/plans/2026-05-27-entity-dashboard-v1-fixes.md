# Entity Dashboard V1 — Fixes & Two-View Refactor — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:subagent-driven-development` (recommended) or `superpowers:executing-plans` to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal**: Fix bug `hub_url` + `crawl_depth`, split dashboard in 2 viste (Crawl reachability + Cluster cohesion), layout 360° drill-down, color encoding gap-based + VIP cap.

**Architecture**: pipeline `entity` v3 esistente (`10b → 14b`). Aggiunto step `09_hop_from_hp.py` (BFS pre-pipeline). Output unico HTML statico `viz/entity_graph_v3.html` consumabile via GitHub Pages.

**Tech Stack**: Python 3.9+ stdlib (`sqlite3`, `json`, `collections.deque`), Cytoscape.js + cytoscape-dagre via CDN (esistenti). Nessuna nuova dipendenza.

**Design doc**: [`../specs/2026-05-27-entity-dashboard-v1-fixes-design.md`](../specs/2026-05-27-entity-dashboard-v1-fixes-design.md)

---

## Vincoli globali

- Snapshot SF corrente: `work/entity/export/sf/2026-05-26/sf.db`
- Output BFS in `work/entity/data/hop_from_hp_v3.json`
- URL canonicalization già gestita da pipeline esistente (`_sf_lib.py`). Riusare.
- Tutte le modifiche script in `work/entity/scripts/`.
- Backup `viz/entity_graph_v3.html` esistente prima di rewrite: `viz/entity_graph_v3.html.bak.2026-05-27-pre-twoview`.

---

## Task 1: BFS hop_from_hp da HP

**Files**: nuovo `work/entity/scripts/09_hop_from_hp.py`

**Goal**: calcolare per ogni URL `papernest.it` il numero minimo di hop da HP usando `inlinks` SF table.

- [ ] **Step 1.1**: scaffold script
  - Input: `work/entity/export/sf/2026-05-26/sf.db`
  - Output: `work/entity/data/hop_from_hp_v3.json` = `{"<url>": int|null, ...}`
  - HP seed: `https://www.papernest.it/`

- [ ] **Step 1.2**: implementare BFS
  - Carica `inlinks` filtrando `follow=1`. Tutte `link_position` incluse (Nav, Header, Footer, Content).
  - Carica `pages` per ottenere set di URL canonici target.
  - BFS da HP. `hop_from_hp[hp] = 0`. Per ogni nodo a hop `h`, follow outlinks (= `inlinks` con `source = node`) → assegna hop `h+1` ai target non visitati.
  - URL non visitati a fine BFS → `hop_from_hp = null`.

- [ ] **Step 1.3**: verify
  - `python3 work/entity/scripts/09_hop_from_hp.py`
  - Acceptance:
    - `hop_from_hp["https://www.papernest.it/"] == 0`
    - `hop_from_hp["https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/"] == 1` (Header + Navigation linkano da HP, verificato in `inlinks`)
    - `hop_from_hp["https://www.papernest.it/blog/"] <= 2`
    - Count URL con `hop_from_hp == null` < 5% del totale (sanity)

---

## Task 2: Fix hub_url path-based + flag MISSING_ROOT

**Files**: modify `work/entity/scripts/10b_cluster_map_v3.py`

**Goal**: hub_url cluster derivata via pattern path, non più via `min(crawl_depth) + tiebreak alfa`.

- [ ] **Step 2.1**: aggiungere helper `expected_hub_url(cluster: str) -> str`
  - Per cluster top-level (es. `blog`, `news`, `business-model`): `https://www.papernest.it/{cluster}/`
  - Per cluster luce-gas (es. `contatore`, `bolletta`, `fornitori-energia-elettrica`): `https://www.papernest.it/luce-gas/{cluster}/`
  - Per `_root` e `luce-gas/_root`: HP rispettivamente `https://www.papernest.it/` e `https://www.papernest.it/luce-gas/`
  - Logica derivazione: leggere `cluster` field, applicare pattern path basato su prefix taxonomy.

- [ ] **Step 2.2**: sostituire calcolo `hub_url`
  - Rimuovere `hub_url = min(pages_data, key=lambda p: (p["crawl_depth"] or 999, p["url"]))["url"]`
  - Sostituire con `hub_url = expected_hub_url(cluster)`
  - Aggiungere `missing_root = hub_url not in {p["url"] for p in pages_data}` al JSON cluster

- [ ] **Step 2.3**: verify
  - `python3 work/entity/scripts/10b_cluster_map_v3.py`
  - Acceptance:
    - `blog_map_v3.json` → `hub_url = "https://www.papernest.it/blog/"`, `missing_root` = controllo (true se /blog/ root non è nelle pagine crawled)
    - `luce-gas__contatore_map_v3.json` → `hub_url = "https://www.papernest.it/luce-gas/contatore/"`
    - Contare cluster con `missing_root=true` → report nel commit message

---

## Task 3: VIP caps in cluster_taxonomy_v3.json

**Files**: modify `work/entity/data/cluster_taxonomy_v3.json`

- [ ] **Step 3.1**: aggiungere chiave `vip_caps` con cap=2 per top brand
  - Lista iniziale (10-15 brand): enel, iren, a2a, eni-plenitude, sorgenia, edison, eon, illumia, octopus-energy, hera, engie, acea-energia, axpo, dolomiti-energia
  - Schema: `"vip_caps": {"<url-canonical>": <cap-int>, ...}`
  - URL format: `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/{brand}/`

- [ ] **Step 3.2**: verify
  - `python3 -c "import json; t = json.load(open('work/entity/data/cluster_taxonomy_v3.json')); print(len(t['vip_caps']), 'VIP entries')"`
  - Acceptance: ≥ 10 entry, tutte con cap=2, tutti URL canonici

---

## Task 4: Cluster cohesion metric (linked_from_madre + cohesion_unlinked_pct)

**Files**: modify `work/entity/scripts/10b_cluster_map_v3.py`

**Goal**: per ogni cluster, calcolare quante figlie hanno edge diretto `madre → figlia` in `graph_full.json` (o `inlinks` SF).

- [ ] **Step 4.1**: caricare edges SF
  - Load `inlinks` SF: set di tuple `(source_canonical, target_canonical)` con `follow=1`
  - Alternativa: usare `data/graph_full.json` se già canonicalizzato. Preferire `inlinks` per consistenza con Task 1.

- [ ] **Step 4.2**: caricare body CMS (fallback per MISSING_ROOT)
  - Source: `work/entity/export/export nrj0 17-04.xlsx` (export WP). Colonne `Permalink` + `Content` (HTML body).
  - Riusare parser esistente in pipeline v2/v3 se già presente (cercare in `_lib.py` / `00_parse_export.py` / `_sf_lib.py`). Se assente → leggere xlsx con `openpyxl` o `xlsxwriter` reader.
  - Costruire `cms_outlinks: dict[url_canonical, set[url_canonical]]` = per ogni post WP, set di URL `papernest.it` interni linkati nel body HTML (parsa con `BeautifulSoup`, normalizza con `canonicalize` esistente).

- [ ] **Step 4.3**: per ogni page del cluster, calcolare `linked_from_madre` con cascata fallback
  - **Tre scenari**:
    1. Madre `hub_url` esiste come pagina SF crawled → `linked_from_madre = (hub_url, page.url) in sf_edges`
    2. Madre NON in SF ma esiste come post WP (`hub_url in cms_outlinks`) → `linked_from_madre = page.url in cms_outlinks[hub_url]`
    3. Madre non esiste né in SF né come post WP → `linked_from_madre = null` (NON `false` — distingue "missing data" da "not linked")
  - Aggiungere field `linked_from_madre_source: "sf"|"cms"|"none"` per audit
  - Salvare nel JSON pagina

- [ ] **Step 4.4**: per ogni cluster, calcolare `cohesion_unlinked_pct`
  - `linked_pages = [p for p in pages if p.linked_from_madre is True]`
  - `unlinked_pages = [p for p in pages if p.linked_from_madre is False]`
  - `null_pages = [p for p in pages if p.linked_from_madre is None]`
  - `denom = len(linked_pages) + len(unlinked_pages)` (escludere `null` dal denominatore — non penalizzare cluster senza madre rilevabile)
  - `cohesion_unlinked_pct = round(100 * len(unlinked_pages) / denom, 1) if denom > 0 else null`
  - Salvare nel JSON cluster anche `cohesion_null_pct` (% pagine senza dato per trasparenza UI)

- [ ] **Step 4.5**: verify
  - `python3 work/entity/scripts/10b_cluster_map_v3.py`
  - Acceptance:
    - Ogni `{cluster}_map_v3.json` ha `cohesion_unlinked_pct` (float 0-100 o null) e `pages[i].linked_from_madre` (true/false/null) + `linked_from_madre_source` ("sf"/"cms"/"none")
    - Cluster `blog` (`missing_root=true` in SF): se `/blog/` esiste come post WP → cohesion calcolato via CMS; se no → `cohesion_unlinked_pct = null` + tutte `linked_from_madre = null`
    - Stampare top 5 cluster con `cohesion_unlinked_pct > 40%` in output script
    - Stampare count pagine con source=sf vs cms vs none

---

## Task 5: Overview consuma hop_from_hp + cohesion

**Files**: modify `work/entity/scripts/12_overview_v3.py`

- [ ] **Step 5.1**: caricare `hop_from_hp_v3.json` (output Task 1)
- [ ] **Step 5.2**: per ogni pagina, sostituire `crawl_depth` con `hop_from_hp` come metrica primaria nel JSON overview. Mantenere `crawl_depth` come field secondario "raw_sf_depth" per audit.
- [ ] **Step 5.3**: per ogni cluster nel overview, includere `cohesion_unlinked_pct` (da Task 4).
- [ ] **Step 5.4**: verify
  - `python3 work/entity/scripts/12_overview_v3.py`
  - Acceptance:
    - `overview_v3.json` contiene `hop_from_hp` per ogni pagina + `cohesion_unlinked_pct` per ogni cluster
    - Top-50 orphan list re-ordinata per `hop_from_hp desc` (null treated as ∞)

---

## Task 6: Viz dual-view + concentric layout

**Files**: modify `work/entity/scripts/12b_viz_v3.py` (genera `viz/entity_graph_v3.html`)

**Goal**: toggle V1/V2 in topbar, color encoding diverso per ciascuna, layout `concentric` per drill-down cluster.

- [ ] **Step 6.1**: backup file esistente
  - `cp work/entity/viz/entity_graph_v3.html work/entity/viz/entity_graph_v3.html.bak.2026-05-27-pre-twoview`

- [ ] **Step 6.2**: aggiungere toggle topbar
  - Due `<button>` "Crawl reachability" / "Cluster cohesion" in `#view-tabs` accanto a `Overview` (o nuova riga sotto).
  - State variable JS `currentView = 'crawl' | 'cohesion'`
  - Switch chiama `recolorNodes()` + re-render legend

- [ ] **Step 6.3**: implementare color V1 (Crawl reachability)
  - Funzione JS `colorCrawl(page, vipCaps)`:
    ```js
    if (page.hop_from_hp === 0) return 'gold';
    if (page.hop_from_hp == null) return 'grey';
    const cap = vipCaps[page.url];
    if (cap != null && page.hop_from_hp > cap) return 'red';
    const pathDepth = page.url.replace('https://www.papernest.it/', '').replace(/\/$/, '').split('/').filter(Boolean).length;
    const gap = page.hop_from_hp - pathDepth;
    if (gap <= 0) return 'green';
    if (gap === 1) return 'yellow';
    return 'red';
    ```

- [ ] **Step 6.4**: implementare color V2 (Cluster cohesion)
  - Color cluster node (overview): funzione `colorCohesion(cluster)`:
    - pct=0 → verde; 1-15 → giallo; 16-40 → arancio; >40 → rosso
  - Drill-down pagina: binario `page.linked_from_madre ? 'green' : 'red'`

- [ ] **Step 6.5**: layout drill-down concentric
  - In handler drill-down cluster, sostituire `cytoscape-dagre` con:
    ```js
    cy.layout({
      name: 'concentric',
      concentric: n => -(n.data('depth_in_cluster') || 0),
      levelWidth: () => 1,
      minNodeSpacing: 40,
      spacingFactor: 1.5,
      animate: false
    }).run();
    ```
  - Calcolare `depth_in_cluster` server-side (in `12b_viz_v3.py`): madre=0, figlie dirette=1, nipoti=2, ecc. BFS dentro sotto-grafo cluster usando edges in cluster.

- [ ] **Step 6.6**: badge MISSING_ROOT in UI cluster sidebar
  - Quando `cluster.missing_root === true`, mostrare badge rosso "MISSING ROOT" nel pannello drill-down.

- [ ] **Step 6.7**: legend dinamica
  - Sotto canvas, legend cambia a seconda di `currentView`:
    - V1 crawl: gold=HP, green=ok, yellow=gap=1, red=gap≥2 o VIP overflow, grey=irraggiungibile
    - V2 cohesion: verde/giallo/arancio/rosso per cluster; verde/rosso binario per pagine

- [ ] **Step 6.8**: verify
  - `python3 work/entity/scripts/12b_viz_v3.py`
  - Aprire `viz/entity_graph_v3.html` via `python3 -m http.server 8765` + browser
  - Acceptance manuale:
    - Toggle V1/V2 funziona, colori cambiano
    - Drill-down cluster mostra layout concentric (madre al centro)
    - Cluster `blog` ha madre = `/blog/` (non `5-errori-riscaldamento`)
    - Pagina `/enel/` non più rossa per `crawl_depth=3` ma colorata via gap/VIP

---

## Task 7: Re-run pipeline + smoke test

- [ ] **Step 7.1**: re-run script in ordine
  ```bash
  cd /Users/alessandro.noto/pursuance-hub
  python3 work/entity/scripts/09_hop_from_hp.py
  python3 work/entity/scripts/10b_cluster_map_v3.py
  python3 work/entity/scripts/12_overview_v3.py
  python3 work/entity/scripts/12b_viz_v3.py
  ```

- [ ] **Step 7.2**: smoke test manuale dashboard
  - Open `http://localhost:8765/work/entity/viz/entity_graph_v3.html`
  - Check casi noti:
    - Cluster `blog` → madre `/blog/`
    - Pagina `/enel/` → `hop_from_hp=1` (verde, OK)
    - Switch a V2 → cluster con `cohesion_unlinked_pct > 40%` rossi
    - Drill-down cluster `fornitori-energia-elettrica` → layout concentric

- [ ] **Step 7.3**: commit
  - Prefix `fix:` o `update:`
  - Message draft: `fix: entity dashboard v1 — hub_url path-based, hop_from_hp BFS, two-view (crawl reachability + cluster cohesion), concentric drill-down layout`

---

## Out of scope (post-v1)
- GitHub Pages deploy setup (separato — quando Alessandro decide branch/cartella)
- GSC layer (query/position per URL)
- Schema.org audit
- Snapshot-diff
- Annotazioni team in-app
