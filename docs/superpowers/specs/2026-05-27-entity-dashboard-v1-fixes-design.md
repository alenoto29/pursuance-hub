# Entity Dashboard V1 — Fixes & Two-View Refactor — Design

**Data**: 2026-05-27
**Autore**: Alessandro + Claude Opus (grilling session via `/grill-with-docs`)
**Esecuzione**: Sonnet (cheap model) — questo doc + il companion plan sono scritti per essere eseguiti senza nuove decisioni di design
**Scope**: Fix bug correnti `entity_graph_v3.html` + split in due viste distinte (Crawl reachability + Cluster cohesion) + layout 360°. NO GSC layer, NO schema.org, NO snapshot-diff (post-v1).

## Riferimento glossario
Tutti i termini canonici sono in [`CONTEXT.md`](../../../CONTEXT.md):
- **Cluster** (v3 scope = full domain)
- **Pagina madre cluster** / `hub_url`
- **Crawl reachability view** (V1)
- **Cluster cohesion view** (V2)

## Problemi rilevati nella dashboard attuale

1. **Hub URL errato**: `hub_url` cluster = `min(crawl_depth) + tiebreak alfabetico` su `pages` SF. Tiebreak alfabetico mette i digit prima delle lettere → cluster `blog` ha hub `5-errori-riscaldamento` invece di `/blog/`.
2. **`crawl_depth` SF inaffidabile**: HP (`papernest.it/`) ha `crawl_depth=3` (dovrebbe essere 0); pagina madre `/enel/` ha `crawl_depth=3` mentre figlie `/enel/allaccio/` hanno `crawl_depth=1`; 5 pagine sono depth=0 (= 5 seeds, non solo HP). Causa: SF crawl con seed multipli/sitemap, non HP-only BFS.
3. **Vista unica confonde due domande SEO distinte**: "Google raggiunge tutto in ≤4 hop?" (crawl reachability) e "le figlie del Cluster sono linkate alla madre?" (cluster cohesion) richiedono metriche e color encoding diversi, oggi sono fuse in una sola vista.
4. **Color encoding inadatto**: soglia assoluta su `crawl_depth` non distingue pagine logicamente profonde (URL lunga, depth coerente) da pagine logicamente superficiali (URL corta, depth alto = problema).
5. **Layout drill-down troppo orizzontale**: `cytoscape-dagre` schiaccia il cluster espanso in colonne. Manca visione a 360° con madre al centro.

## Decisioni catturate (grilling Q1-Q9)

| # | Tema | Decisione |
|---|---|---|
| Q1 | Scope MVP v1 deploy | A — Inventory + Graph + Interlinking audit. NO GSC. NO schema.org. |
| Q2 | Definizione hub_url cluster | A — Path-based: `/{cluster}/` per cluster top-level, `/luce-gas/{cluster}/` per cluster luce-gas. Se URL non esiste come pagina crawled → flag `MISSING_ROOT`. |
| Q3 | Metrica depth | A — `hop_from_hp` = BFS shortest-path da HP su `inlinks` SF (NON SF `crawl_depth`). |
| Q4 | Viste dashboard | A — Due viste separate con toggle in topbar: V1 Crawl reachability + V2 Cluster cohesion. |
| Q5 | Layout drill-down cluster | A — `cytoscape concentric`: madre al centro, figlie in cerchio attorno, nipoti in cerchio esterno. Overview top-level layout invariato (dagre o altro non oggetto di fix). |
| Q6 V2 | Color V2 (cluster cohesion) | A — 0% unlinked verde, 1-15% giallo, 16-40% arancio, >40% rosso. Drill-down pagina: binario verde (linkata da madre) / rosso (non linkata). |
| Q6.1 V1 | Color V1 (crawl reachability) | C — Gap-based default + VIP cap. `gap = hop_from_hp - url_path_depth`. Verde gap ≤ 0, giallo gap = 1, rosso gap ≥ 2. VIP list in `cluster_taxonomy_v3.json` con cap esplicito = 2 hop (pagine top-brand: enel, iren, a2a, eni, ...). Eccede cap → rosso. |
| Q7.1 | Calcolo hop_from_hp | A — BFS Python su `inlinks` table SF. Filter `follow=1`, tutte le `link_position` (Nav/Header/Footer/Content) incluse. URL irraggiungibili → `hop_from_hp=null`. |
| Q8 | Deploy stack | C → A — Start statico (HTML+JS+JSON committato → GitHub Pages). Annotazioni team in `annotations.json` separato. Migrazione Flask deferita se annotazioni multi-utente diventano collo di bottiglia. |
| Q9 | Output format | A — Spec.md (questo) + Plan.md numerato per Sonnet. |

## Acceptance criteria per ciascun fix

### F1 — hub_url path-based
- Cluster `blog` → `hub_url = https://www.papernest.it/blog/`
- Cluster `contatore` → `hub_url = https://www.papernest.it/luce-gas/contatore/`
- Cluster senza root crawled → `hub_url` valorizzato con URL atteso + `missing_root=true`
- Output JSON `{cluster}_map_v3.json` mantiene schema, aggiunge campo `missing_root: bool`

### F2 — hop_from_hp via BFS
- HP `papernest.it/` → `hop_from_hp = 0`
- `/luce-gas/fornitori-energia-elettrica/enel/` → `hop_from_hp = 1` (linkata da HP in Header+Navigation, verificato)
- Pagine non raggiungibili via BFS da HP → `hop_from_hp = null`
- Output JSON: nuovo file `data/hop_from_hp_v3.json` = `{url: int|null}`. Consumato da `12_overview_v3.py` e `12b_viz_v3.py` al posto di `crawl_depth`.

### F3 — V1 Crawl reachability view
- Toggle "Crawl reachability" in topbar
- Color pagina = funzione `(hop_from_hp, url_path_depth, vip_cap)`:
  - Se `url` in VIP list e `hop_from_hp > vip_cap` → rosso
  - Altrimenti: `gap = hop_from_hp - url_path_depth`. `gap ≤ 0` verde, `gap = 1` giallo, `gap ≥ 2` rosso
  - `hop_from_hp = null` → grigio
  - `hop_from_hp = 0` (HP) → gold

### F4 — V2 Cluster cohesion view
- Toggle "Cluster cohesion" in topbar
- `linked_from_madre` per pagina = cascata 3 scenari (fix 2026-05-27 post-grilling):
  1. Madre crawled in SF → `linked_from_madre = (hub_url, page.url) in sf_inlinks`
  2. Madre NON in SF ma esiste come post WP → parsa body HTML del post madre, check `page.url in body_outlinks`
  3. Madre non esiste né SF né WP → `linked_from_madre = null` (distingue "missing data" da "not linked")
- Color cluster (overview): `cohesion_unlinked_pct` = % figlie con `linked_from_madre=false` su pagine NON-null (null escluse dal denominatore)
  - 0% verde, 1-15% giallo, 16-40% arancio, >40% rosso, null grigio (cluster senza madre rilevabile)
- Drill-down pagina: verde se `linked_from_madre=true`, rosso se `false`, grigio se `null`
- Output JSON: arricchimento `{cluster}_map_v3.json` con `cohesion_unlinked_pct: float|null`, `cohesion_null_pct: float`, per pagina `linked_from_madre: bool|null`, `linked_from_madre_source: "sf"|"cms"|"none"`

### F5 — Layout 360° drill-down
- Drill-down cluster espanso usa `cytoscape concentric`:
  - Madre → livello 0 (centro)
  - Figlie dirette (edge `madre → figlia`) → livello 1
  - Nipoti (figlie di figlie nel sotto-grafo cluster) → livello 2+
- Param suggeriti: `levelWidth: () => 1`, `minNodeSpacing: 40`, `spacingFactor: 1.5`
- Overview top-level (cluster nodes) NON oggetto di fix qui

### F6 — VIP list
- File: `data/cluster_taxonomy_v3.json` (esistente) — aggiungere chiave `vip_caps`:
  ```json
  "vip_caps": {
    "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/": 2,
    "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/": 2,
    "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/": 2,
    "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/": 2,
    ...
  }
  ```
- Lista iniziale: top brand fornitori (10-15 URL). Estendibile.

### F7 — Deploy statico
- Output `viz/entity_graph_v3.html` + `viz/data/*.json` (copia dei JSON necessari)
- GitHub Pages: deploy via `git push` su branch `gh-pages` o cartella `/docs` (TBD nel plan)
- `annotations.json` (vuoto in v1) committato — scrittura via PR per ora

## Out of scope (post-v1)
- GSC layer (query/position/impression per URL)
- Schema.org audit + generazione
- Snapshot-diff (al prossimo crawl SF)
- Migrazione Flask backend (se annotazioni team diventano problema)
- Annotazioni team in-app (per ora solo via PR)

## Output Contract
- Plan companion: [`../plans/2026-05-27-entity-dashboard-v1-fixes.md`](../plans/2026-05-27-entity-dashboard-v1-fixes.md)
- File modificati: `10b_cluster_map_v3.py`, `12_overview_v3.py`, `12b_viz_v3.py`, `cluster_taxonomy_v3.json`
- File nuovi: `09_hop_from_hp.py` (BFS), `data/hop_from_hp_v3.json`
- Output finale: `viz/entity_graph_v3.html` aggiornato + JSON consumabili
