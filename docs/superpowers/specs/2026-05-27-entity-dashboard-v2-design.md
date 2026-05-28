# Entity Dashboard V2 — Design (riscrittura post-grilling round 2)

**Data**: 2026-05-27
**Autore**: Alessandro + Claude Opus (2 round grilling via `/grill-with-docs`)
**Esecuzione**: Sonnet (cheap model) — questo doc + il companion plan v2 sono auto-contenuti
**Sostituisce**: [`2026-05-27-entity-dashboard-v1-fixes-design.md`](2026-05-27-entity-dashboard-v1-fixes-design.md) (v1 obsoleto, mantenuto per audit storico)

## Cosa cambia rispetto a v1

V1 aveva 2 assunzioni rivelate sbagliate post-test:

1. **"Madre" = cluster hub** (path-based, es. `/luce-gas/contatore/` per cluster `contatore`). **Sbagliato**: il modello mentale corretto è **parent path immediato** (togli ultimo slug). Esempio: madre di `/enel/offerte/mov-luce/` = `/enel/offerte/`, non `/luce-gas/fornitori-energia-elettrica/`.
2. **Source-of-truth body** = WP export + SF inlinks. **Sbagliato per archive pages**: WP body è VUOTO per `/luce-gas/fornitori-energia-elettrica/` (page archive WP, no `post.content`). SF inlinks perde link in `<script>` JSON-encoded (es. accordion lazy-loaded React/Next). **Verifica empirica**: link a `/facile-energy/` esiste in HTML live come `<a href="..."` dentro script tag → BS4 e SF entrambi lo skip.

V2 risolve:
1. **Madre = parent path immediato** (sostituisce `hub_url` cluster-based)
2. **Source-of-truth body** = fetch HTML live + de-escape unicode + regex `href`
3. **Layout** = compound nodes Cytoscape (L1 cluster + L2 espandibile in-place), NO drill-down separato
4. **Scope** = solo `/luce-gas/*` per v2, resto disabilitato

## Riferimento glossario
Termini canonici in [`CONTEXT.md`](../../../CONTEXT.md) (aggiornati post-grilling round 2):
- **Pagina madre** (parent path immediato) / `parent_url`
- **Parent-child cohesion view** (V2 dashboard entity, ridefinita)
- **Cluster** (scope v3 = full domain, ma v2 dashboard usa solo `/luce-gas/*`)
- **Crawl reachability view** (V1 dashboard entity)

## Decisioni catturate (Q1-Q13)

| # | Tema | Decisione |
|---|---|---|
| Q1 | Scope MVP v1 deploy | A — Inventory + Graph + Interlinking audit. NO GSC. NO schema.org. |
| Q3 | Metrica depth | A — `hop_from_hp` via BFS su SF inlinks da HP (NON SF `crawl_depth`) |
| Q4 | Viste dashboard | A — Due viste separate toggle topbar |
| Q6 V2 | Color V2 (parent-child cohesion) | A — 0% verde, 1-15% giallo, 16-40% arancio, >40% rosso. Drill-down pagina binario verde/rosso/grigio (null) |
| Q6.1 V1 | Color V1 (crawl reachability) | C — Gap-based + VIP cap (lista in `cluster_taxonomy_v3.json`, cap=2 per top brand) |
| Q7.1 | Calcolo hop_from_hp | A — BFS Python su SF inlinks, follow=1, tutte link_position |
| Q8 | Deploy stack | C → A — Statico GitHub Pages, annotazioni team in `annotations.json` separato |
| Q9 | Output format | A — Spec + Plan numerato |
| **Q10** | **Definizione "madre"** | **A — Parent path immediato (togli ultimo slug). Sostituisce hub_url cluster-based.** |
| **Q11** | **Layout dashboard** | **A — Compound nodes Cytoscape (plugin `cytoscape-expand-collapse` + layout `cose-bilkent`). L1 = nodi cluster luce-gas, click → L2 in-place espande pagine + edge interni. NO drill-down separato.** |
| **Q12** | **Fetch + parsing strategy** | **A — Script `09b_fetch_madre_html.py`: fetch HTML live di ogni madre, de-escape unicode JSON, regex `href="..."` + BS4 fallback. Cache su disco. aiohttp 4 conn parallele. NO Playwright per ora. ~99% accuracy target.** |
| **Q13** | **Scope iniziale** | **A — Solo `/luce-gas/*` (~787 pagine). Toggle resto sito disabilitato in UI v2, abilitabile post.** |

## Acceptance criteria

### F1 — Fetch HTML live + body_outlinks per madre

- Script `09b_fetch_madre_html.py`:
  - Input: lista URL madre derivate da inventory `/luce-gas/*` (set di tutti `parent_url` univoci)
  - Fetch HTML live con aiohttp, 4 conn parallele, 1 req/sec rate limit globale
  - User-Agent: `Mozilla/5.0 (compatible; PapernestSEOAudit/1.0)`
  - Cache HTML in `work/entity/data/cache_html/{url_slug}.html`. Re-fetch solo con flag `--force` o se cache > 7 giorni
  - Parse:
    1. De-escape unicode (`<` → `<`, `>` → `>`, `\"` → `"`, `\/` → `/`)
    2. Regex `href="(https?://www\.papernest\.it/[^"]+)"` su raw HTML
    3. BS4 fallback su `<a href>` per cattura non-script
    4. Merge entrambi i set, deduplica, canonicalizza URL (riusa funzione `_sf_lib.py`)
  - Output: `data/body_outlinks_v2.json` = `{"<madre_url>": ["<target_url>", ...]}`
- Acceptance:
  - `body_outlinks["https://www.papernest.it/luce-gas/fornitori-energia-elettrica/"]` contiene `"https://www.papernest.it/luce-gas/fornitori-energia-elettrica/facile-energy/"` ✓
  - `body_outlinks["https://www.papernest.it/luce-gas/fornitori-energia-elettrica/"]` contiene `"https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/"` ✓
  - Tutte le madri sotto `/luce-gas/*` fetchate (no 404, retry 3x)

### F2 — parent_url per ogni pagina

- Funzione `parent_url(url: str) -> str` in `_sf_lib.py` (o nuovo `_v2_lib.py`):
  - Split path su `/`, rimuovi ultimo slug non vuoto
  - Es: `/luce-gas/fornitori-energia-elettrica/enel/offerte/mov-luce/` → `/luce-gas/fornitori-energia-elettrica/enel/offerte/`
  - HP (`/`) → parent = `null`
  - Mantiene trailing slash
- Aggiungere `parent_url` field a ogni pagina nei `{cluster}_map_v3.json` del subset `/luce-gas/*`

### F3 — linked_from_parent

- Per ogni pagina `/luce-gas/*`:
  - `linked_from_parent = page.url in body_outlinks.get(page.parent_url, [])`
  - Se `parent_url` non in `body_outlinks` (madre non fetchata o 404) → `linked_from_parent = null`
- Aggregato per cluster: `cohesion_unlinked_pct` = % `linked_from_parent=false` su denominatore `linked_from_parent != null`
- Acceptance:
  - `/luce-gas/fornitori-energia-elettrica/facile-energy/` → `linked_from_parent = true` (NON più false negative)
  - `/luce-gas/fornitori-energia-elettrica/enel/` → `linked_from_parent = true`
  - Pagine con parent non fetchato → null (escluse da %)

### F4 — hop_from_hp via BFS (invariato da v1)

- Script `09_hop_from_hp.py` come da v1 plan (Task 1 v1)
- Filter `follow=1`, tutte `link_position`
- Output `data/hop_from_hp_v3.json` = `{"<url>": int|null}`
- Acceptance: HP=0, `/enel/`=1, blog/=≤2, null<5%

### F5 — Compound nodes Cytoscape + layout L1+L2

- Dashboard `viz/entity_graph_v3.html` riscritta (backup `viz/entity_graph_v3.html.bak.2026-05-27-pre-v2`):
  - Caricare plugin via CDN: `cytoscape-expand-collapse`, `cytoscape-cose-bilkent`
  - Modello dati:
    - L1 nodes: compound `cluster_{name}` per ogni cluster luce-gas (es. `cluster_fornitori-energia-elettrica`, `cluster_compara`, ...)
    - L2 nodes: pagine, parent compound = relativo cluster
    - Edges: solo tra pagine (parent-child + sibling se rilevanti)
  - Initial state: tutti compound nodes COLLAPSED → vedi solo L1
  - Click su compound cluster → expand in-place (plugin `cytoscape-expand-collapse`), mostra pagine figlie + edge interni
  - Layout: `cose-bilkent` con `nodeRepulsion: 4500, idealEdgeLength: 50, edgeElasticity: 0.45`
- Acceptance manuale:
  - Open `viz/entity_graph_v3.html`, vedi solo nodi cluster L1 (luce-gas only)
  - Click su `cluster_compara` → si espande in-place, vedi pagine compara + edge interni
  - NO drill-down che sostituisce vista
  - Click di nuovo → collapse

### F6 — Toggle V1/V2 + color encoding

- Toggle topbar "Crawl reachability" / "Parent-child cohesion"
- V1 color logic (gap + VIP cap) come spec v1 F3 (invariata)
- V2 color logic:
  - Cluster (compound L1 collapsed): % unlinked figlie. Threshold 0/15/40 → verde/giallo/arancio/rosso. Null/no madre fetchata → grigio
  - Pagina (L2 expanded): binario verde (`linked_from_parent=true`) / rosso (`false`) / grigio (`null`)
- Legend dinamica sotto canvas, cambia per vista corrente

### F7 — Scope luce-gas + KG/altre sezioni inalterate

- Pipeline v2 dashboard processa SOLO pagine con URL `papernest.it/luce-gas/*`
- Altri cluster (blog, news, business-model, ...) esclusi da dato v2 ma file `{cluster}_map_v3.json` esistenti NON cancellati
- Sezione KG in fondo dashboard (knowledge graph entità) → lasciata invariata, no fix in v2

### F8 — VIP caps (invariato da v1)

- `cluster_taxonomy_v3.json` field `vip_caps` come spec v1 F6

## Out of scope (post-v2)
- Estensione scope a resto sito (blog, news, ecc.)
- GitHub Pages deploy setup
- Annotazioni team in-app
- GSC layer, schema.org, snapshot-diff
- Migrazione Flask
- Playwright JS render (se 99% accuracy non basta)

## Output Contract
- Plan companion: [`../plans/2026-05-27-entity-dashboard-v2.md`](../plans/2026-05-27-entity-dashboard-v2.md)
- Vecchio plan v1 (`../plans/2026-05-27-entity-dashboard-v1-fixes.md`): obsoleto, mantenere per audit
- File nuovi: `09_hop_from_hp.py`, `09b_fetch_madre_html.py`, `_v2_lib.py` (helper `parent_url`), `data/hop_from_hp_v3.json`, `data/body_outlinks_v2.json`, `data/cache_html/`
- File modificati: `10b_cluster_map_v3.py` (aggiunta `parent_url` + `linked_from_parent` + `cohesion_unlinked_pct`), `12_overview_v3.py`, `12b_viz_v3.py`, `cluster_taxonomy_v3.json`
- Output finale: `viz/entity_graph_v3.html` (riscritto con compound nodes + toggle V1/V2)
