# Pipeline v2 + viz drill-down fornitori — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ricostruire la pipeline `entity` sull'export completo del sito (parser in-repo), con hop depth basato sul path e colore binario "linkata dalla madre", e una viz a due livelli con drill-down.

**Architecture:** Pipeline di 4 tool Python deterministici e numerati in `work/entity/scripts/`. `00_parse_export.py` costruisce inventory/graph dal CSV grezzo; `01_fornitori_subset.py` filtra il cluster fornitori e calcola hop/colore/tipo/health/edge; `02_report.py` genera il report markdown; `03_viz.py` genera una viz HTML a due livelli (Cytoscape.js). Logica condivisa in `_lib.py` (invariato dallo step 1). Ogni step: funzioni pure testabili + `main()` per l'I/O.

**Tech Stack:** Python 3.14 (`csv`, `json`, `re`, stdlib), `beautifulsoup4` (parsing HTML del body). Viz: Cytoscape.js via CDN, shell HTML/CSS/JS puro. Niente `httpx` (lo step 2 non fa fetch live).

---

## File Structure

| File | Responsabilità |
|---|---|
| `work/entity/scripts/_lib.py` | Helper condivisi: `normalize_url`, `is_internal`, `load_json`, `save_json` — **invariato dallo step 1** |
| `work/entity/scripts/00_parse_export.py` | CSV grezzo → `inventory_v2`, `graph_v2`, `broken_links_v2`, `dropped_v2` |
| `work/entity/scripts/01_fornitori_subset.py` | `graph_v2` → `fornitori_map_v2` (subset fornitori + hop/colore/tipo/health/edge) |
| `work/entity/scripts/02_report.py` | `fornitori_map_v2` → `reports/fornitori_ia_report_v2.md` |
| `work/entity/scripts/03_viz.py` | `fornitori_map_v2` → `viz/fornitori_graph_v2.html` (viz a due livelli) |
| `work/entity/scripts/tests/test_lib.py` | **invariato** (8 test esistenti) |
| `work/entity/scripts/tests/test_parse_export.py` | test per `00_parse_export.py` |
| `work/entity/scripts/tests/test_fornitori_subset.py` | test per `01_fornitori_subset.py` |
| `work/entity/scripts/tests/test_report.py` | test per `02_report.py` |
| `work/entity/scripts/tests/test_viz.py` | test per `03_viz.py` |
| `work/entity/scripts/tests/run_tests.py` | runner — lista aggiornata (5 file) |

**Input esistenti** (già committati nel branch, non modificare):
- `work/entity/export/nrj-0-export-2026-may-14-1521.csv` — 1394 record, colonne `ID, Title, Content, Permalink`. `Content` = HTML body WYSIWYG.
- `work/entity/export/robots.txt` — formato malformato: le regole `Disallow:` sono concatenate senza newline (es. `User-agent: *Disallow: /wp-admin/Allow: /wp-admin/admin-ajax.php...`). Il parser deve gestirlo.

**File rimossi in Task 1** (git history = audit): `scripts/00_crawl_hp.py`, `scripts/01_build_graph.py`, `scripts/02_hop_bfs.py`, `scripts/03_fornitori_subset.py`, `scripts/04_report.py`, `scripts/05_viz.py`, `scripts/tests/test_crawl_hp.py`, `scripts/tests/test_build_graph.py`, `scripts/tests/test_hop_bfs.py`, `scripts/tests/test_subset.py`.

**Nota import:** i moduli con prefisso numerico (`00_parse_export.py` ecc.) non sono identificatori Python validi. I test li caricano con `importlib.import_module("00_parse_export")` dopo aver inserito `scripts/` in `sys.path`.

---

## Task 1: Rimozione pipeline v1 + scaffold v2

**Files:**
- Remove: i 6 script v1 + 4 test v1 (vedi sopra)
- Modify: `work/entity/CLAUDE.md`
- Modify: `work/entity/scripts/tests/run_tests.py`

Nessun nuovo test in questa task: rimozione + scaffold. `test_lib.py` resta e deve continuare a passare.

- [ ] **Step 1: Rimuovere gli script e i test della pipeline v1**

Run:
```bash
cd /Users/alessandro.noto/Desktop/pursuance-hub/.claude/worktrees/entity-fornitori-ia
git rm work/entity/scripts/00_crawl_hp.py work/entity/scripts/01_build_graph.py \
       work/entity/scripts/02_hop_bfs.py work/entity/scripts/03_fornitori_subset.py \
       work/entity/scripts/04_report.py work/entity/scripts/05_viz.py \
       work/entity/scripts/tests/test_crawl_hp.py work/entity/scripts/tests/test_build_graph.py \
       work/entity/scripts/tests/test_hop_bfs.py work/entity/scripts/tests/test_subset.py
```

- [ ] **Step 2: Aggiornare `run_tests.py` alla lista v2**

Replace the whole content of `work/entity/scripts/tests/run_tests.py` with:

```python
"""Esegue tutti i test della pipeline IA fornitori v2. Output pass/fail."""
import pathlib
import subprocess
import sys

TESTS_DIR = pathlib.Path(__file__).resolve().parent
TEST_FILES = [
    "test_lib.py",
    "test_parse_export.py",
    "test_fornitori_subset.py",
    "test_report.py",
    "test_viz.py",
]


def main():
    failed = []
    for name in TEST_FILES:
        path = TESTS_DIR / name
        if not path.exists():
            print(f"{name}: SKIP (non ancora creato)")
            continue
        result = subprocess.run([sys.executable, str(path)],
                                capture_output=True, text=True)
        if result.returncode == 0:
            print(result.stdout.strip())
        else:
            print(f"{name}: FAIL")
            print(result.stdout.strip())
            print(result.stderr.strip())
            failed.append(name)
    print("-" * 40)
    if failed:
        print(f"FAILED: {len(failed)} — {failed}")
        sys.exit(1)
    print("ALL PASS")


if __name__ == "__main__":
    main()
```

(La `SKIP` clause permette di eseguire `run_tests.py` mentre la pipeline è in costruzione: i test ancora non creati vengono saltati, non falliscono.)

- [ ] **Step 3: Aggiornare `work/entity/CLAUDE.md`**

In `work/entity/CLAUDE.md`, sostituire la sezione `## Stato` con:

```markdown
## Stato

Step corrente: **step 2 — pipeline v2 + viz drill-down** (export completo, hop path-based,
colore linkata-dalla-madre, viz a due livelli).
Step 1 (BFS hop depth, export incompleto): completato, scripts rimossi, dati `_v1` in `data/`
come audit. Vedi `docs/superpowers/specs/2026-05-14-entity-fornitori-ia-mapping-design.md`.
Step futuri: operatori e altri cluster, knowledge graph link/topic/cluster, layer GSC,
schema.org, dashboard live.

Design + plan step 2: `docs/superpowers/specs/2026-05-15-entity-fornitori-viz-v2-design.md`
e `docs/superpowers/plans/2026-05-15-entity-fornitori-viz-v2.md`.
```

E sostituire il blocco `scripts/` nella sezione `## Struttura cartella` — il commento accanto a `scripts/` diventa:

```
├── scripts/             ← pipeline v2: 00_parse_export → 01_fornitori_subset → 02_report → 03_viz, + _lib.py + tests/
```

- [ ] **Step 4: Verificare che `test_lib.py` passi ancora**

Run: `python3 work/entity/scripts/tests/run_tests.py`
Expected: `test_lib: PASS` seguito da `SKIP` per gli altri 4 e infine `ALL PASS`.

- [ ] **Step 5: Commit**

```bash
git add -A work/entity/scripts work/entity/CLAUDE.md
git commit -m "refactor: entity — remove v1 pipeline scripts, scaffold v2

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Task 2: `00_parse_export.py` — inventory + dropped

**Files:**
- Create: `work/entity/scripts/00_parse_export.py`
- Test: `work/entity/scripts/tests/test_parse_export.py`

Questa task crea il parser fino alla costruzione dell'inventory. La Task 3 estende lo stesso file con l'estrazione link + grafo.

- [ ] **Step 1: Write the failing test**

Create `work/entity/scripts/tests/test_parse_export.py`:

```python
import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
pe = importlib.import_module("00_parse_export")

MOCK_CSV = (
    "﻿ID,Title,Content,Permalink\r\n"
    '1,"Enel","<p>body</p>","https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/"\r\n'
    '2,"Root anomaly","<p>x</p>","https://www.papernest.it/"\r\n'
    '3,"Test page","<p>x</p>","https://www.papernest.it/luce-gas/test/"\r\n'
    '4,"Dup enel","<p>y</p>","https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel"\r\n'
)
MOCK_ROBOTS = "User-agent: *Disallow: /wp-admin/Allow: /wp-admin/admin-ajax.phpDisallow: /luce-gas/test/\nDisallow: /img\n"


def test_parse_records_strips_bom_and_reads_all():
    recs = pe.parse_records(MOCK_CSV)
    assert len(recs) == 4
    assert recs[0]["id"] == "1"
    assert recs[0]["permalink"] == "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/"
    assert recs[0]["content"] == "<p>body</p>"


def test_parse_robots_disallow_handles_concatenated_format():
    rules = pe.parse_robots_disallow(MOCK_ROBOTS)
    assert "/wp-admin/" in rules
    assert "/luce-gas/test/" in rules
    assert "/img" in rules
    assert not any(r.startswith("Allow") for r in rules)


def test_derive_path_meta():
    meta = pe.derive_path_meta(
        "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/offerte/")
    assert meta["path"] == "/luce-gas/fornitori-energia-elettrica/enel/offerte/"
    assert meta["breadcrumb"] == ["luce-gas", "fornitori-energia-elettrica", "enel", "offerte"]
    assert meta["slug"] == "offerte"
    assert meta["depth"] == 4
    assert meta["cluster_l1"] == "luce-gas"
    assert meta["cluster_l2"] == "fornitori-energia-elettrica"
    assert meta["cluster_l3"] == "enel"


def test_derive_path_meta_short_url():
    meta = pe.derive_path_meta("https://www.papernest.it/luce-gas/")
    assert meta["cluster_l2"] is None
    assert meta["cluster_l3"] is None
    assert meta["depth"] == 1


def test_build_inventory_drops_root_robots_dup():
    recs = pe.parse_records(MOCK_CSV)
    rules = pe.parse_robots_disallow(MOCK_ROBOTS)
    inventory, dropped = pe.build_inventory(recs, rules)
    # rec1 kept; rec2 root anomaly; rec3 robots; rec4 duplicate of rec1 (after normalize)
    inv_urls = {n["url"] for n in inventory}
    assert "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/" in inv_urls
    assert len(inventory) == 1
    reasons = {d["reason"] for d in dropped}
    assert reasons == {"root_anomaly", "robots_disallow", "duplicate"}


def test_build_inventory_node_shape():
    recs = pe.parse_records(MOCK_CSV)
    inventory, _ = pe.build_inventory(recs, [])
    enel = next(n for n in inventory if "enel" in n["url"])
    assert set(enel.keys()) == {"id", "url", "path", "slug", "breadcrumb",
                                "depth", "cluster_l1", "cluster_l2", "cluster_l3", "has_content"}
    assert enel["has_content"] is True


if __name__ == "__main__":
    test_parse_records_strips_bom_and_reads_all()
    test_parse_robots_disallow_handles_concatenated_format()
    test_derive_path_meta()
    test_derive_path_meta_short_url()
    test_build_inventory_drops_root_robots_dup()
    test_build_inventory_node_shape()
    print("test_parse_export: PASS")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 work/entity/scripts/tests/test_parse_export.py`
Expected: FAIL — `ModuleNotFoundError: No module named '00_parse_export'`

- [ ] **Step 3: Write minimal implementation**

Create `work/entity/scripts/00_parse_export.py`:

```python
"""Step 00 — parser dell'export grezzo papernest.it.

Costruisce inventory + graph dal CSV grezzo (ID, Title, Content, Permalink).
Internalizza nella pipeline il "lavoro tecnico v1" che prima era fatto fuori dal repo.

Input:  export/nrj-0-export-2026-may-14-1521.csv, export/robots.txt
Output: data/inventory_v2.json, data/graph_v2.json,
        data/broken_links_v2.json, data/dropped_v2.json
"""
import csv
import io
import pathlib
import re
import sys

from bs4 import BeautifulSoup

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import is_internal, normalize_url, save_json

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
EXPORT_CSV = ENTITY_DIR / "export" / "nrj-0-export-2026-may-14-1521.csv"
ROBOTS_TXT = ENTITY_DIR / "export" / "robots.txt"

csv.field_size_limit(sys.maxsize)  # il campo Content supera il default 131072


def parse_records(csv_text):
    """Ritorna la lista di record {id, title, content, permalink} dal testo CSV."""
    reader = csv.reader(io.StringIO(csv_text))
    rows = list(reader)
    records = []
    for row in rows[1:]:  # salta l'header
        if len(row) < 4:
            continue  # riga malformata: gestita a valle come dropped
        records.append({
            "id": row[0].lstrip("﻿").strip(),
            "title": row[1],
            "content": row[2],
            "permalink": row[3].strip(),
        })
    return records


def parse_robots_disallow(robots_text):
    """Estrae i prefissi Disallow da un robots.txt anche se le regole sono concatenate.

    Gestisce il formato malformato di papernest dove Disallow/Allow/User-agent sono
    attaccati senza newline. Un eventuale '*' nel pattern viene troncato a prefisso.
    """
    raw = re.findall(
        r"Disallow:\s*(\S+?)(?=Allow:|Disallow:|User-agent:|Sitemap:|#|\s|$)",
        robots_text,
    )
    rules = []
    for pat in raw:
        prefix = pat.split("*")[0]
        if prefix:
            rules.append(prefix)
    return rules


def derive_path_meta(url):
    """Da un URL normalizzato deriva path, slug, breadcrumb, depth, cluster_l1/l2/l3."""
    path = "/" + url.split("://", 1)[1].split("/", 1)[1] if "://" in url else url
    segs = [s for s in path.split("/") if s]
    return {
        "path": path,
        "slug": segs[-1] if segs else "",
        "breadcrumb": segs,
        "depth": len(segs),
        "cluster_l1": segs[0] if len(segs) > 0 else None,
        "cluster_l2": segs[1] if len(segs) > 1 else None,
        "cluster_l3": segs[2] if len(segs) > 2 else None,
    }


def _matches_disallow(path, rules):
    return any(path.startswith(rule) for rule in rules)


def build_inventory(records, disallow_rules):
    """Ritorna (inventory, dropped).

    Drop: permalink root/vuoto (root_anomaly), match robots Disallow (robots_disallow),
    URL duplicato dopo normalizzazione (duplicate).
    """
    inventory = []
    dropped = []
    seen = set()
    for rec in records:
        url = normalize_url(rec["permalink"])
        meta = derive_path_meta(url)
        if meta["depth"] == 0:
            dropped.append({"id": rec["id"], "url": url, "reason": "root_anomaly"})
            continue
        if _matches_disallow(meta["path"], disallow_rules):
            dropped.append({"id": rec["id"], "url": url, "reason": "robots_disallow"})
            continue
        if url in seen:
            dropped.append({"id": rec["id"], "url": url, "reason": "duplicate"})
            continue
        seen.add(url)
        inventory.append({
            "id": rec["id"],
            "url": url,
            "path": meta["path"],
            "slug": meta["slug"],
            "breadcrumb": meta["breadcrumb"],
            "depth": meta["depth"],
            "cluster_l1": meta["cluster_l1"],
            "cluster_l2": meta["cluster_l2"],
            "cluster_l3": meta["cluster_l3"],
            "has_content": bool(rec["content"].strip()),
        })
    return inventory, dropped


# --- Task 3 aggiunge qui: extract_links, build_graph, main ---
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 work/entity/scripts/tests/test_parse_export.py`
Expected: `test_parse_export: PASS`

- [ ] **Step 5: Commit**

```bash
git add work/entity/scripts/00_parse_export.py work/entity/scripts/tests/test_parse_export.py
git commit -m "add: entity step 00 — export parser (inventory + dropped)

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Task 3: `00_parse_export.py` — link extraction + graph

**Files:**
- Modify: `work/entity/scripts/00_parse_export.py` (aggiunge `extract_links`, `build_graph`, `main`)
- Modify: `work/entity/scripts/tests/test_parse_export.py` (aggiunge i test)

- [ ] **Step 1: Write the failing test**

In `work/entity/scripts/tests/test_parse_export.py`, aggiungere queste funzioni di test PRIMA del blocco `if __name__ == "__main__"`, e aggiungere le relative chiamate dentro quel blocco:

```python
def test_extract_links_internal_only_normalized_deduped():
    html = (
        '<a href="https://www.papernest.it/luce-gas/bolletta">Bolletta</a>'
        '<a href="/luce-gas/bolletta/">Dup relativa</a>'
        '<a href="https://www.google.com/">Esterno</a>'
        '<a href="#sez">Ancora</a>'
        '<a href="//www.papernest.it/luce-gas/trasloco/">Proto</a>'
    )
    links = pe.extract_links(html)
    urls = [u for u, _ in links]
    assert "https://www.papernest.it/luce-gas/bolletta/" in urls
    assert "https://www.papernest.it/luce-gas/trasloco/" in urls
    assert urls.count("https://www.papernest.it/luce-gas/bolletta/") == 1  # deduped
    assert not any("google" in u for u in urls)
    assert not any("#" in u for u in urls)
    # ogni elemento è (url, anchor)
    bolletta = next(a for u, a in links if u.endswith("bolletta/"))
    assert bolletta == "Bolletta"


def test_build_graph_resolves_edges_and_separates_broken():
    inventory = [
        {"id": "1", "url": "https://www.papernest.it/a/"},
        {"id": "2", "url": "https://www.papernest.it/b/"},
    ]
    records = [
        {"id": "1", "content": '<a href="/b/">to b</a><a href="/b/">dup</a>'
                               '<a href="/ghost/">broken</a>'},
        {"id": "2", "content": ""},
    ]
    graph, broken = pe.build_graph(inventory, records)
    # edge 1->2 una volta sola (dedup per (from,to))
    edges = [(e["from_id"], e["to_id"]) for e in graph["edges"]]
    assert edges == [("1", "2")]
    # broken: 1 -> /ghost/
    assert len(broken) == 1
    assert broken[0]["from_id"] == "1"
    assert broken[0]["target_url"] == "https://www.papernest.it/ghost/"
    # links_in / links_out
    n1 = next(n for n in graph["nodes"] if n["id"] == "1")
    n2 = next(n for n in graph["nodes"] if n["id"] == "2")
    assert n1["links_out"] == 1 and n1["links_in"] == 0
    assert n2["links_in"] == 1 and n2["links_out"] == 0
    assert n1["is_deadend"] is False and n2["is_deadend"] is True
    assert n1["is_orphan"] is True and n2["is_orphan"] is False
```

E nel blocco `if __name__ == "__main__"` aggiungere, prima della `print` finale:

```python
    test_extract_links_internal_only_normalized_deduped()
    test_build_graph_resolves_edges_and_separates_broken()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 work/entity/scripts/tests/test_parse_export.py`
Expected: FAIL — `AttributeError: module '00_parse_export' has no attribute 'extract_links'`

- [ ] **Step 3: Write minimal implementation**

In `work/entity/scripts/00_parse_export.py`, sostituire la riga
`# --- Task 3 aggiunge qui: extract_links, build_graph, main ---`
con:

```python
def extract_links(html):
    """Ritorna [(url_normalizzato, anchor_text), ...] dei link interni nel body.

    Risolve link relativi /path e protocol-relative //host. Deduplicato per URL
    (tiene il primo anchor visto).
    """
    soup = BeautifulSoup(html or "", "html.parser")
    seen = set()
    out = []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if href.startswith("//"):
            href = "https:" + href
        elif href.startswith("/"):
            href = "https://www.papernest.it" + href
        if not is_internal(href):
            continue
        url = normalize_url(href)
        if url in seen:
            continue
        seen.add(url)
        out.append((url, a.get_text(strip=True)))
    return out


def build_graph(inventory, records):
    """Ritorna (graph, broken_links).

    graph = {"nodes": [...], "edges": [...]}. Ogni nodo ha links_in/links_out e
    is_orphan/is_deadend. Edge = {from_id, to_id, anchor}, deduplicato per (from,to).
    broken_links = link verso URL fuori inventory.
    """
    url_to_id = {item["url"]: item["id"] for item in inventory}
    content_by_id = {rec["id"]: rec.get("content", "") for rec in records}

    edges = []
    broken = []
    edge_seen = set()
    for item in inventory:
        from_id = item["id"]
        for target_url, anchor in extract_links(content_by_id.get(from_id, "")):
            to_id = url_to_id.get(target_url)
            if to_id is None:
                broken.append({
                    "from_id": from_id, "from_url": item["url"],
                    "target_url": target_url, "anchor": anchor,
                })
                continue
            key = (from_id, to_id)
            if key in edge_seen or from_id == to_id:
                continue
            edge_seen.add(key)
            edges.append({"from_id": from_id, "to_id": to_id, "anchor": anchor})

    links_in = {item["id"]: 0 for item in inventory}
    links_out = {item["id"]: 0 for item in inventory}
    for e in edges:
        links_out[e["from_id"]] += 1
        links_in[e["to_id"]] += 1

    nodes = []
    for item in inventory:
        nid = item["id"]
        nodes.append({
            "id": nid,
            "url": item["url"],
            "slug": item["slug"],
            "depth": item["depth"],
            "cluster_l1": item["cluster_l1"],
            "cluster_l2": item["cluster_l2"],
            "cluster_l3": item["cluster_l3"],
            "links_in": links_in[nid],
            "links_out": links_out[nid],
            "is_orphan": links_in[nid] == 0,
            "is_deadend": links_out[nid] == 0,
        })
    return {"nodes": nodes, "edges": edges}, broken


def main():
    print("Step 00 — parse export")
    if not EXPORT_CSV.exists():
        print(f"ERRORE: {EXPORT_CSV} mancante.", file=sys.stderr)
        sys.exit(1)
    csv_text = EXPORT_CSV.read_text(encoding="utf-8", errors="replace")
    if ROBOTS_TXT.exists():
        disallow = parse_robots_disallow(ROBOTS_TXT.read_text(encoding="utf-8", errors="replace"))
    else:
        print("  WARNING: robots.txt mancante — nessun filtro robots.", file=sys.stderr)
        disallow = []

    records = parse_records(csv_text)
    inventory, dropped = build_inventory(records, disallow)
    graph, broken = build_graph(inventory, records)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    save_json(DATA_DIR / "inventory_v2.json", inventory)
    save_json(DATA_DIR / "graph_v2.json", graph)
    save_json(DATA_DIR / "broken_links_v2.json", broken)
    save_json(DATA_DIR / "dropped_v2.json", dropped)
    print(f"  {len(records)} record -> {len(inventory)} inventory, {len(dropped)} dropped")
    print(f"  grafo: {len(graph['nodes'])} nodi, {len(graph['edges'])} edge, "
          f"{len(broken)} broken")
    print("  -> data/inventory_v2.json, graph_v2.json, broken_links_v2.json, dropped_v2.json")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 work/entity/scripts/tests/test_parse_export.py`
Expected: `test_parse_export: PASS`

- [ ] **Step 5: Commit**

```bash
git add work/entity/scripts/00_parse_export.py work/entity/scripts/tests/test_parse_export.py
git commit -m "add: entity step 00 — link extraction + graph builder

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Task 4: `01_fornitori_subset.py` — subset fornitori + metriche viz

**Files:**
- Create: `work/entity/scripts/01_fornitori_subset.py`
- Test: `work/entity/scripts/tests/test_fornitori_subset.py`

- [ ] **Step 1: Write the failing test**

Create `work/entity/scripts/tests/test_fornitori_subset.py`:

```python
import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
fs = importlib.import_module("01_fornitori_subset")

PFX = "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/"
GRAPH_V2 = {
    "nodes": [
        {"id": "0", "url": PFX, "links_in": 5, "links_out": 9},
        {"id": "1", "url": PFX + "enel/", "links_in": 4, "links_out": 6},
        {"id": "2", "url": PFX + "enel/offerte/", "links_in": 3, "links_out": 1},
        {"id": "3", "url": PFX + "enel/offerte/flex-luce/", "links_in": 1, "links_out": 0},
        {"id": "4", "url": PFX + "enel/voltura/", "links_in": 0, "links_out": 0},
        {"id": "5", "url": PFX + "iren/iren-sub/", "links_in": 2, "links_out": 0},
        {"id": "9", "url": "https://www.papernest.it/luce-gas/bolletta/", "links_in": 1, "links_out": 1},
    ],
    "edges": [
        {"from_id": "1", "to_id": "2"},   # enel -> enel/offerte/  => offerte linked_from_madre
        {"from_id": "2", "to_id": "3"},   # offerte -> flex-luce
        {"from_id": "9", "to_id": "1"},   # bolletta -> enel (edge non intra-cluster)
        # enel/voltura/ NON linkata da enel -> red
    ],
}


def _node(result, nid):
    return next(n for n in result["nodes"] if n["id"] == nid)


def test_only_prefix_kept():
    r = fs.build_fornitori_map(GRAPH_V2)
    assert {n["id"] for n in r["nodes"]} == {"0", "1", "2", "3", "4", "5"}


def test_role_hop():
    r = fs.build_fornitori_map(GRAPH_V2)
    assert (_node(r, "0")["role"], _node(r, "0")["hop"]) == ("cluster_root", 0)
    assert (_node(r, "1")["role"], _node(r, "1")["hop"]) == ("madre", 1)
    assert (_node(r, "2")["role"], _node(r, "2")["hop"]) == ("sottopagina", 2)
    assert (_node(r, "3")["role"], _node(r, "3")["hop"]) == ("sottopagina", 3)


def test_color_linked_from_madre():
    r = fs.build_fornitori_map(GRAPH_V2)
    assert _node(r, "2")["linked_from_madre"] is True
    assert _node(r, "2")["color"] == "green"
    assert _node(r, "4")["linked_from_madre"] is False
    assert _node(r, "4")["color"] == "red"
    assert _node(r, "1")["color"] == "green"      # madre sempre verde
    assert _node(r, "0")["color"] == "purple"     # cluster_root viola


def test_tipo():
    r = fs.build_fornitori_map(GRAPH_V2)
    assert _node(r, "2")["tipo"] == "offerte"
    assert _node(r, "3")["tipo"] == "offerte"     # primo segmento dopo il fornitore
    assert _node(r, "1")["tipo"] is None          # madre


def test_intra_cluster_edges_only():
    r = fs.build_fornitori_map(GRAPH_V2)
    pairs = {(e["from_id"], e["to_id"]) for e in r["edges"]}
    assert pairs == {("1", "2"), ("2", "3")}      # (9,1) escluso: 9 non è nel cluster


def test_subtree_health():
    r = fs.build_fornitori_map(GRAPH_V2)
    enel = next(f for f in r["fornitori"] if f["fornitore"] == "enel")
    # enel: 3 sottopagine (offerte, flex-luce, voltura). flex-luce: linkata da offerte? no -> red.
    # voltura: non linkata -> red. offerte: linkata da madre -> green. => 2 red / 3
    assert enel["n_sottopagine"] == 3
    assert enel["n_red"] == 2
    assert abs(enel["subtree_health"] - 2 / 3) < 1e-9


def test_flags_and_meta():
    r = fs.build_fornitori_map(GRAPH_V2)
    assert "orphan" in _node(r, "4")["flags"]      # links_in 0
    assert "deep" in _node(r, "3")["flags"]        # hop 3 > ... vedi nota: deep = hop > 3? no, 3 non >3
    # correzione: hop 3 NON è deep (soglia hop > 3). nessun nodo deep qui.
    assert _node(r, "3")["flags"] == []
    assert "no_madre" in _node(r, "5")["flags"]    # 'iren' senza pagina madre
    assert r["meta"]["n_fornitori"] == 2
    assert r["meta"]["color_counts"]["red"] >= 2


if __name__ == "__main__":
    test_only_prefix_kept()
    test_role_hop()
    test_color_linked_from_madre()
    test_tipo()
    test_intra_cluster_edges_only()
    test_subtree_health()
    test_flags_and_meta()
    print("test_fornitori_subset: PASS")
```

> Nota: il test `test_flags_and_meta` sopra contiene un commento di correzione — la riga
> `assert "deep" in _node(r, "3")["flags"]` è SBAGLIATA e va sostituita con
> `assert _node(r, "3")["flags"] == []` (hop 3 non supera la soglia `deep` = hop > 3).
> Scrivi il test file con la versione corretta: SOLO `assert _node(r, "3")["flags"] == []`,
> senza la riga errata e senza i due commenti.

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 work/entity/scripts/tests/test_fornitori_subset.py`
Expected: FAIL — `ModuleNotFoundError: No module named '01_fornitori_subset'`

- [ ] **Step 3: Write minimal implementation**

Create `work/entity/scripts/01_fornitori_subset.py`:

```python
"""Step 01 — subset fornitori + metriche per il viz.

Filtra il cluster /luce-gas/fornitori-energia-elettrica/ dal grafo completo e calcola
role, hop (path-based), tipo, colore (linkata-dalla-madre), subtree_health, edge
intra-cluster, flag.

Input:  data/graph_v2.json
Output: data/fornitori_map_v2.json
"""
import datetime
import pathlib
import sys
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import load_json, save_json

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
PREFIX = "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/"
DEEP_THRESHOLD = 3  # sottopagina deep se hop > 3


def _segments_after_prefix(url):
    """Segmenti di path dopo PREFIX. [] per il cluster root.

    Precondition: url.startswith(PREFIX). Chiamata solo su nodi gia' filtrati.
    """
    return [s for s in url[len(PREFIX):].split("/") if s]


def build_fornitori_map(graph_v2, run_date=None):
    """Ritorna {"meta", "fornitori", "nodes", "edges"} per il cluster fornitori."""
    forn_nodes = [n for n in graph_v2["nodes"] if n["url"].startswith(PREFIX)]
    forn_ids = {n["id"] for n in forn_nodes}
    url_to_id = {n["url"]: n["id"] for n in forn_nodes}

    # edge intra-cluster (entrambi gli estremi nel subset)
    intra_edges = [
        {"from_id": e["from_id"], "to_id": e["to_id"]}
        for e in graph_v2["edges"]
        if e["from_id"] in forn_ids and e["to_id"] in forn_ids
    ]
    edge_set = {(e["from_id"], e["to_id"]) for e in intra_edges}

    # fornitori che hanno una pagina madre (1 segmento dopo il prefisso)
    madri = set()
    for n in forn_nodes:
        segs = _segments_after_prefix(n["url"])
        if len(segs) == 1:
            madri.add(segs[0])

    out_nodes = []
    for n in forn_nodes:
        segs = _segments_after_prefix(n["url"])
        hop = len(segs)
        if hop == 0:
            role, fornitore, tipo = "cluster_root", None, None
        elif hop == 1:
            role, fornitore, tipo = "madre", segs[0], None
        else:
            role, fornitore, tipo = "sottopagina", segs[0], segs[1]

        parent_madre = (PREFIX + fornitore + "/") if fornitore else None
        parent_id = url_to_id.get(parent_madre) if parent_madre else None

        if role == "sottopagina":
            linked_from_madre = parent_id is not None and (parent_id, n["id"]) in edge_set
        else:
            linked_from_madre = None

        if role == "cluster_root":
            color = "purple"
        elif role == "madre":
            color = "green"
        else:
            color = "green" if linked_from_madre else "red"

        links_in = n.get("links_in", 0)
        flags = []
        if links_in == 0:
            flags.append("orphan")
        if hop > DEEP_THRESHOLD:
            flags.append("deep")
        if fornitore is not None and fornitore not in madri:
            flags.append("no_madre")

        out_nodes.append({
            "id": n["id"],
            "url": n["url"],
            "fornitore": fornitore,
            "role": role,
            "hop": hop,
            "tipo": tipo,
            "color": color,
            "links_in": links_in,
            "links_out": n.get("links_out", 0),
            "parent_madre": parent_madre,
            "linked_from_madre": linked_from_madre,
            "flags": flags,
        })

    # aggregati per fornitore
    fornitori = []
    by_forn = {}
    for n in out_nodes:
        if n["fornitore"]:
            by_forn.setdefault(n["fornitore"], []).append(n)
    for forn, group in sorted(by_forn.items()):
        sotto = [g for g in group if g["role"] == "sottopagina"]
        n_red = sum(1 for g in sotto if g["color"] == "red")
        madre = next((g for g in group if g["role"] == "madre"), None)
        fornitori.append({
            "fornitore": forn,
            "madre_id": madre["id"] if madre else None,
            "n_sottopagine": len(sotto),
            "n_red": n_red,
            "subtree_health": (n_red / len(sotto)) if sotto else 0.0,
        })

    color_counts = Counter(n["color"] for n in out_nodes)
    flag_counts = Counter()
    for n in out_nodes:
        for f in n["flags"]:
            flag_counts[f] += 1

    meta = {
        "run_date": (run_date or datetime.date.today()).isoformat(),
        "export_version": "v2",
        "n_fornitori": len(fornitori),
        "n_nodes": len(out_nodes),
        "n_madri": sum(1 for n in out_nodes if n["role"] == "madre"),
        "n_sottopagine": sum(1 for n in out_nodes if n["role"] == "sottopagina"),
        "color_counts": {"green": color_counts["green"], "red": color_counts["red"],
                         "purple": color_counts["purple"]},
        "flag_counts": {"orphan": flag_counts["orphan"], "deep": flag_counts["deep"],
                        "no_madre": flag_counts["no_madre"]},
    }
    return {"meta": meta, "fornitori": fornitori, "nodes": out_nodes, "edges": intra_edges}


def main():
    print("Step 01 — fornitori subset")
    in_path = DATA_DIR / "graph_v2.json"
    if not in_path.exists():
        print("ERRORE: data/graph_v2.json mancante — riesegui lo step 00.", file=sys.stderr)
        sys.exit(1)
    graph_v2 = load_json(in_path)
    result = build_fornitori_map(graph_v2)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    save_json(DATA_DIR / "fornitori_map_v2.json", result)
    m = result["meta"]
    print(f"  {m['n_nodes']} nodi ({m['n_fornitori']} fornitori, {m['n_madri']} madri, "
          f"{m['n_sottopagine']} sottopagine)")
    print(f"  colori: {m['color_counts']} · flag: {m['flag_counts']}")
    print("  -> data/fornitori_map_v2.json")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 work/entity/scripts/tests/test_fornitori_subset.py`
Expected: `test_fornitori_subset: PASS`

- [ ] **Step 5: Commit**

```bash
git add work/entity/scripts/01_fornitori_subset.py work/entity/scripts/tests/test_fornitori_subset.py
git commit -m "add: entity step 01 — fornitori subset (hop, color, tipo, health, edges)

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Task 5: `02_report.py` — report markdown

**Files:**
- Create: `work/entity/scripts/02_report.py`
- Test: `work/entity/scripts/tests/test_report.py`

- [ ] **Step 1: Write the failing test**

Create `work/entity/scripts/tests/test_report.py`:

```python
import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
report = importlib.import_module("02_report")

FORNITORI_MAP = {
    "meta": {
        "run_date": "2026-05-15", "export_version": "v2",
        "n_fornitori": 1, "n_nodes": 3, "n_madri": 1, "n_sottopagine": 2,
        "color_counts": {"green": 2, "red": 1, "purple": 0},
        "flag_counts": {"orphan": 1, "deep": 0, "no_madre": 0},
    },
    "fornitori": [
        {"fornitore": "enel", "madre_id": "1", "n_sottopagine": 2, "n_red": 1,
         "subtree_health": 0.5},
    ],
    "nodes": [
        {"id": "1", "url": ".../enel/", "fornitore": "enel", "role": "madre", "hop": 1,
         "tipo": None, "color": "green", "links_in": 4, "links_out": 6,
         "parent_madre": ".../enel/", "linked_from_madre": None, "flags": []},
        {"id": "2", "url": ".../enel/offerte/", "fornitore": "enel", "role": "sottopagina",
         "hop": 2, "tipo": "offerte", "color": "green", "links_in": 3, "links_out": 1,
         "parent_madre": ".../enel/", "linked_from_madre": True, "flags": []},
        {"id": "3", "url": ".../enel/voltura/", "fornitore": "enel", "role": "sottopagina",
         "hop": 2, "tipo": "voltura", "color": "red", "links_in": 0, "links_out": 0,
         "parent_madre": ".../enel/", "linked_from_madre": False, "flags": ["orphan"]},
    ],
}


def test_report_summary():
    md = report.render_report(FORNITORI_MAP)
    assert "# Report IA Fornitori" in md
    assert "2026-05-15" in md
    assert "v2" in md


def test_report_lists_red_pages():
    md = report.render_report(FORNITORI_MAP)
    assert "rosse" in md.lower()
    assert ".../enel/voltura/" in md


def test_report_hop_distribution():
    md = report.render_report(FORNITORI_MAP)
    assert "Distribuzione hop" in md
    assert "| 1 | 1 |" in md
    assert "| 2 | 2 |" in md


def test_report_per_fornitore():
    md = report.render_report(FORNITORI_MAP)
    assert "## Per fornitore" in md
    assert "enel" in md
    assert "offerte" in md


if __name__ == "__main__":
    test_report_summary()
    test_report_lists_red_pages()
    test_report_hop_distribution()
    test_report_per_fornitore()
    print("test_report: PASS")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 work/entity/scripts/tests/test_report.py`
Expected: FAIL — `ModuleNotFoundError: No module named '02_report'`

- [ ] **Step 3: Write minimal implementation**

Create `work/entity/scripts/02_report.py`:

```python
"""Step 02 — report markdown dei findings IA fornitori (v2).

Input:  data/fornitori_map_v2.json
Output: reports/fornitori_ia_report_v2.md
"""
import pathlib
import sys
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import load_json

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
REPORTS_DIR = ENTITY_DIR / "reports"


def _flag_section(title, nodes, flag):
    rows = [n for n in nodes if flag in n["flags"]]
    lines = [f"## ⚠️ {title} ({len(rows)})", ""]
    if not rows:
        lines.append("_Nessuno._")
    else:
        lines.append("| URL | Fornitore | Hop | Tipo |")
        lines.append("|---|---|---|---|")
        for n in sorted(rows, key=lambda x: x["url"]):
            lines.append(f"| {n['url']} | {n['fornitore'] or '—'} | {n['hop']} "
                         f"| {n['tipo'] or '—'} |")
    lines.append("")
    return "\n".join(lines)


def render_report(fornitori_map):
    """Ritorna la stringa markdown del report."""
    meta = fornitori_map["meta"]
    nodes = fornitori_map["nodes"]
    fornitori = fornitori_map["fornitori"]

    lines = [
        "# Report IA Fornitori — papernest.it (v2)",
        "",
        f"> Run: {meta['run_date']} · Export: {meta['export_version']} · "
        f"Pipeline `work/entity/scripts/`",
        "",
        "## Riepilogo",
        "",
        f"- Fornitori: **{meta['n_fornitori']}**",
        f"- Nodi nel cluster: **{meta['n_nodes']}** "
        f"({meta['n_madri']} madri, {meta['n_sottopagine']} sottopagine)",
        f"- Colori: verde **{meta['color_counts']['green']}** · "
        f"rosso **{meta['color_counts']['red']}**",
        f"- Flag: orphan **{meta['flag_counts']['orphan']}** · "
        f"deep **{meta['flag_counts']['deep']}** · "
        f"no-madre **{meta['flag_counts']['no_madre']}**",
        "",
        "### Distribuzione hop",
        "",
        "| Hop | Pagine |",
        "|---|---|",
    ]
    buckets = Counter(n["hop"] for n in nodes)
    for hop in sorted(buckets):
        lines.append(f"| {hop} | {buckets[hop]} |")
    lines.append("")

    # sezione sottopagine rosse, raggruppate per fornitore
    red = [n for n in nodes if n["color"] == "red"]
    lines.append(f"## ⚠️ Sottopagine rosse — non linkate dalla madre ({len(red)})")
    lines.append("")
    if not red:
        lines.append("_Nessuna._")
    else:
        lines.append("| URL | Fornitore | Hop | Tipo |")
        lines.append("|---|---|---|---|")
        for n in sorted(red, key=lambda x: (x["fornitore"] or "", x["url"])):
            lines.append(f"| {n['url']} | {n['fornitore'] or '—'} | {n['hop']} "
                         f"| {n['tipo'] or '—'} |")
    lines.append("")

    lines.append(_flag_section("Orphan — 0 link in entrata", nodes, "orphan"))
    lines.append(_flag_section("Deep — hop > 3", nodes, "deep"))
    lines.append(_flag_section("No-madre — fornitore senza pagina madre", nodes, "no_madre"))

    lines.append("## Per fornitore")
    lines.append("")
    nodes_by_forn = {}
    for n in nodes:
        nodes_by_forn.setdefault(n["fornitore"] or "(cluster root)", []).append(n)
    health_by_forn = {f["fornitore"]: f for f in fornitori}
    for forn in sorted(nodes_by_forn):
        group = sorted(nodes_by_forn[forn], key=lambda x: (x["role"] != "madre", x["url"]))
        h = health_by_forn.get(forn)
        suffix = f" — salute sottoalbero: {h['n_red']}/{h['n_sottopagine']} rosse" if h else ""
        lines.append(f"### {forn}{suffix}")
        lines.append("")
        lines.append("| URL | Role | Hop | Tipo | Colore | Flag |")
        lines.append("|---|---|---|---|---|---|")
        for n in group:
            flags = ", ".join(n["flags"]) if n["flags"] else "—"
            lines.append(f"| {n['url']} | {n['role']} | {n['hop']} | {n['tipo'] or '—'} "
                         f"| {n['color']} | {flags} |")
        lines.append("")

    return "\n".join(lines)


def main():
    print("Step 02 — report")
    in_path = DATA_DIR / "fornitori_map_v2.json"
    if not in_path.exists():
        print("ERRORE: data/fornitori_map_v2.json mancante — riesegui lo step 01.",
              file=sys.stderr)
        sys.exit(1)
    fornitori_map = load_json(in_path)
    md = render_report(fornitori_map)
    REPORTS_DIR.mkdir(exist_ok=True)
    out = REPORTS_DIR / "fornitori_ia_report_v2.md"
    out.write_text(md, encoding="utf-8")
    print(f"  -> {out}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 work/entity/scripts/tests/test_report.py`
Expected: `test_report: PASS`

- [ ] **Step 5: Commit**

```bash
git add work/entity/scripts/02_report.py work/entity/scripts/tests/test_report.py
git commit -m "add: entity step 02 — v2 findings report

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Task 6: `03_viz.py` — viz drill-down a due livelli

**Files:**
- Create: `work/entity/scripts/03_viz.py`
- Test: `work/entity/scripts/tests/test_viz.py`

`build_viz_html` è una funzione pura: prende `fornitori_map`, ritorna una stringa HTML
self-contained. Il template usa il sentinella `__DATA_JSON__` con `.replace()` (NON
`str.format()`) per evitare il problema delle graffe doppie nel JS/CSS.

- [ ] **Step 1: Write the failing test**

Create `work/entity/scripts/tests/test_viz.py`:

```python
import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
viz = importlib.import_module("03_viz")

FORNITORI_MAP = {
    "meta": {"run_date": "2026-05-15", "export_version": "v2", "n_fornitori": 1,
             "n_nodes": 3, "n_madri": 1, "n_sottopagine": 2,
             "color_counts": {"green": 2, "red": 1, "purple": 0},
             "flag_counts": {"orphan": 1, "deep": 0, "no_madre": 0}},
    "fornitori": [
        {"fornitore": "enel", "madre_id": "1", "n_sottopagine": 2, "n_red": 1,
         "subtree_health": 0.5},
    ],
    "nodes": [
        {"id": "1", "url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/",
         "fornitore": "enel", "role": "madre", "hop": 1, "tipo": None, "color": "green",
         "links_in": 4, "links_out": 6, "parent_madre": None, "linked_from_madre": None,
         "flags": []},
        {"id": "2", "url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/offerte/",
         "fornitore": "enel", "role": "sottopagina", "hop": 2, "tipo": "offerte",
         "color": "green", "links_in": 3, "links_out": 1, "parent_madre": ".../enel/",
         "linked_from_madre": True, "flags": []},
        {"id": "3", "url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/voltura/",
         "fornitore": "enel", "role": "sottopagina", "hop": 2, "tipo": "voltura",
         "color": "red", "links_in": 0, "links_out": 0, "parent_madre": ".../enel/",
         "linked_from_madre": False, "flags": ["orphan"]},
    ],
    "edges": [{"from_id": "1", "to_id": "2"}],
}


def test_viz_single_html_file():
    html = viz.build_viz_html(FORNITORI_MAP)
    assert html.lstrip().startswith("<!DOCTYPE html>")
    assert "cytoscape" in html.lower()


def test_viz_embeds_data_no_placeholder_left():
    html = viz.build_viz_html(FORNITORI_MAP)
    assert "__DATA_JSON__" not in html       # sentinella sostituita
    assert '"fornitore": "enel"' in html or '"fornitore":"enel"' in html


def test_viz_has_two_levels_and_shell():
    html = viz.build_viz_html(FORNITORI_MAP)
    assert "renderLevel1" in html and "renderLevel2" in html
    assert "f-tipo" in html and "f-stato" in html and "f-forn" in html  # filtri
    assert 'id="search"' in html
    assert "subtree_health" in html          # colore livello 1


def test_viz_escapes_script_close():
    # un URL con </script> non deve rompere il blocco script
    m = {"meta": {"run_date": "x", "export_version": "v2", "n_fornitori": 0, "n_nodes": 0,
                  "n_madri": 0, "n_sottopagine": 0, "color_counts": {"green": 0, "red": 0,
                  "purple": 0}, "flag_counts": {"orphan": 0, "deep": 0, "no_madre": 0}},
         "fornitori": [], "edges": [],
         "nodes": [{"id": "1", "url": "https://www.papernest.it/x/</script>/",
                    "fornitore": "x", "role": "madre", "hop": 1, "tipo": None,
                    "color": "green", "links_in": 0, "links_out": 0, "parent_madre": None,
                    "linked_from_madre": None, "flags": []}]}
    html = viz.build_viz_html(m)
    body = html.split("const DATA =")[1].split("</script>")[0]
    assert "</script>" not in body


if __name__ == "__main__":
    test_viz_single_html_file()
    test_viz_embeds_data_no_placeholder_left()
    test_viz_has_two_levels_and_shell()
    test_viz_escapes_script_close()
    print("test_viz: PASS")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 work/entity/scripts/tests/test_viz.py`
Expected: FAIL — `ModuleNotFoundError: No module named '03_viz'`

- [ ] **Step 3: Write minimal implementation**

Create `work/entity/scripts/03_viz.py`:

```python
"""Step 03 — viz drill-down a due livelli del grafo fornitori.

Livello 1: centro FORNITORI + i fornitori (colore = subtree_health).
Livello 2: zoom su un fornitore, sottoalbero ramificato per hop, colore verde/rosso.
Edge tree faint sempre visibili; link edge rivelati su hover. Dark mode papernest.

Input:  data/fornitori_map_v2.json
Output: viz/fornitori_graph_v2.html  (single file, Cytoscape.js via CDN)
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import load_json

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
VIZ_DIR = ENTITY_DIR / "viz"

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<title>Mappa IA Fornitori — papernest.it</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/cytoscape/3.30.2/cytoscape.min.js"></script>
<style>
  :root {
    --bg:#16171f; --panel:#1c1e28; --purple:#5a52ff; --purple-h:#3e38b2;
    --green:#00b67a; --red:#ff2056; --text:#e7e5e4; --muted:#81859a;
    --border:#2a2c3a; --chip:#262834;
  }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--text); height:100vh;
         display:flex; flex-direction:column;
         font-family:Inter,Avenir,system-ui,sans-serif; }
  #topbar { display:flex; gap:10px; align-items:center; padding:10px 14px;
            background:var(--panel); border-bottom:1px solid var(--border); }
  #search { flex:1; background:var(--chip); border:1px solid var(--border);
            border-radius:8px; padding:8px 12px; color:var(--text); font-size:13px; }
  #search::placeholder { color:var(--muted); }
  .chip { font-size:12px; background:var(--chip); border:1px solid var(--border);
          border-radius:999px; padding:6px 12px; color:var(--text); cursor:pointer; }
  #breadcrumb { padding:7px 14px; font-size:12px; color:var(--purple);
                background:var(--panel); border-bottom:1px solid var(--border);
                cursor:pointer; display:none; }
  #main { flex:1; display:flex; min-height:0; }
  #cy { flex:1; position:relative; }
  #panel { width:280px; background:var(--panel); border-left:1px solid var(--border);
           padding:14px; overflow:auto; font-size:12px; }
  .k { color:var(--muted); }
  .row { display:flex; justify-content:space-between; padding:3px 0; }
  .sec-label { color:var(--purple); font-size:10px; letter-spacing:.6px; margin:14px 0 6px; }
  .red-label { color:#ff6b8a; }
  .nv-item { display:flex; gap:6px; padding:3px 0; }
  .legend { position:absolute; left:16px; bottom:14px; font-size:11px; color:var(--muted);
            background:rgba(22,23,31,.85); padding:5px 9px; border-radius:6px; }
  h2 { margin:0 0 8px; font-size:15px; }
</style>
</head>
<body>
<div id="topbar">
  <input id="search" placeholder="Cerca pagina o fornitore…">
  <span class="k" style="font-size:12px">Filtri:</span>
  <select id="f-tipo" class="chip"><option value="">Tipo</option></select>
  <select id="f-stato" class="chip"><option value="">Stato</option>
    <option value="green">Verde</option><option value="red">Rosso</option></select>
  <select id="f-forn" class="chip"><option value="">Fornitore</option></select>
</div>
<div id="breadcrumb">← torna ai fornitori</div>
<div id="main">
  <div id="cy"><div class="legend" id="legend"></div></div>
  <div id="panel"><em class="k">Clicca un nodo per i dettagli.</em></div>
</div>
<script>
const DATA = __DATA_JSON__;

const nodesById = {};
DATA.nodes.forEach(n => { nodesById[n.id] = n; });
const fornById = {};
DATA.fornitori.forEach(f => { fornById[f.fornitore] = f; });
const nodesByForn = {};
DATA.nodes.forEach(n => {
  if (n.fornitore) { (nodesByForn[n.fornitore] = nodesByForn[n.fornitore] || []).push(n); }
});
// adiacenza per hover-reveal (link edge intra-cluster)
const linkAdj = {};
DATA.edges.forEach(e => {
  (linkAdj[e.from_id] = linkAdj[e.from_id] || []).push(e.to_id);
  (linkAdj[e.to_id] = linkAdj[e.to_id] || []).push(e.from_id);
});

function healthColor(h) {
  const g = [0,182,122], r = [255,32,86];
  const c = g.map((v,i) => Math.round(v + (r[i]-v)*h));
  return 'rgb(' + c[0] + ',' + c[1] + ',' + c[2] + ')';
}
function statColor(c) {
  return c === 'red' ? '#ff2056' : (c === 'purple' ? '#5a52ff' : '#00b67a');
}
function shortLabel(url) {
  const m = url.replace(/\/$/, '').split('/');
  return m[m.length - 1] || 'home';
}

const cy = cytoscape({
  container: document.getElementById('cy'),
  style: [
    { selector: 'node', style: {
        'background-color': 'data(color)', 'label': 'data(label)',
        'font-size': '7px', 'color': '#cfceda', 'text-margin-y': '-5px',
        'width': 'data(size)', 'height': 'data(size)' } },
    { selector: 'node.center', style: {
        'background-color': '#5a52ff', 'color': '#fff', 'font-weight': 'bold',
        'font-size': '9px' } },
    { selector: 'node.dimmed', style: { 'opacity': 0.12 } },
    { selector: 'node.hl', style: { 'border-width': 3, 'border-color': '#fff' } },
    { selector: 'edge.tree', style: {
        'width': 1, 'line-color': '#3a3d55', 'curve-style': 'bezier', 'opacity': 0.6 } },
    { selector: 'edge.link', style: {
        'width': 1.4, 'line-color': '#5a52ff', 'curve-style': 'bezier', 'opacity': 0 } },
    { selector: 'edge.revealed', style: { 'opacity': 0.9 } },
  ],
});

let level = 1;
let currentForn = null;

function setLegend(items) {
  document.getElementById('legend').innerHTML = items.join(' &nbsp; ');
}

function renderLevel1() {
  level = 1; currentForn = null;
  document.getElementById('breadcrumb').style.display = 'none';
  const els = [{ data: { id: 'CENTER', label: 'FORNITORI', color: '#5a52ff', size: 34 },
                 classes: 'center' }];
  DATA.fornitori.forEach(f => {
    els.push({ data: { id: 'f_' + f.fornitore, label: f.fornitore, fornitore: f.fornitore,
                       kind: 'forn', color: healthColor(f.subtree_health), size: 11 } });
    els.push({ data: { id: 'fe_' + f.fornitore, source: 'CENTER', target: 'f_' + f.fornitore },
               classes: 'tree' });
  });
  cy.elements().remove();
  cy.add(els);
  cy.layout({ name: 'concentric', concentric: n => n.id() === 'CENTER' ? 2 : 1,
              levelWidth: () => 1, minNodeSpacing: 16, animate: true,
              animationDuration: 400 }).run();
  setLegend(['<span style="color:#00b67a">●</span> sottoalbero sano',
             '<span style="color:#ff2056">●</span> molte sottopagine rosse']);
  refreshFilterOptions();
  applyFilters();
}

function renderLevel2(forn) {
  level = 2; currentForn = forn;
  document.getElementById('breadcrumb').style.display = 'block';
  const group = nodesByForn[forn] || [];
  const madre = group.find(n => n.role === 'madre');
  const centerId = madre ? madre.id : 'C_' + forn;
  const els = [{ data: { id: centerId, label: forn, color: '#5a52ff', size: 30,
                         kind: 'node', nodeId: madre ? madre.id : null },
                 classes: 'center' }];
  const inGroup = new Set(group.map(n => n.id));
  group.forEach(n => {
    if (n.role === 'madre') { return; }
    els.push({ data: { id: n.id, label: n.tipo || shortLabel(n.url),
                       color: statColor(n.color), size: n.hop === 2 ? 10 : 6,
                       kind: 'node', nodeId: n.id, tipo: n.tipo, stato: n.color,
                       fornitore: forn } });
  });
  // tree edge: hop2 -> centro; hop3+ -> genitore (prefisso URL)
  group.forEach(n => {
    if (n.role === 'madre') { return; }
    let src = centerId;
    if (n.hop > 2) {
      const parentUrl = n.url.replace(/[^/]+\/$/, '');
      const p = group.find(g => g.url === parentUrl);
      if (p) { src = p.id; }
    }
    els.push({ data: { id: 'te_' + n.id, source: src, target: n.id }, classes: 'tree' });
  });
  // link edge intra-cluster, nascosti (rivelati su hover)
  DATA.edges.forEach(e => {
    if (inGroup.has(e.from_id) && inGroup.has(e.to_id)) {
      els.push({ data: { id: 'le_' + e.from_id + '_' + e.to_id,
                         source: e.from_id, target: e.to_id }, classes: 'link' });
    }
  });
  cy.elements().remove();
  cy.add(els);
  cy.layout({ name: 'concentric',
              concentric: n => n.id() === centerId ? 5 : (4 - (nodesById[n.data('nodeId')] ?
                          nodesById[n.data('nodeId')].hop : 2)),
              levelWidth: () => 1, minNodeSpacing: 12, animate: true,
              animationDuration: 400 }).run();
  setLegend(['<span style="color:#00b67a">●</span> linkata dalla madre',
             '<span style="color:#ff2056">●</span> non linkata',
             '<span class="k">hover = mostra collegamenti</span>']);
  refreshFilterOptions();
  applyFilters();
}

// hover reveal: link edge del nodo
cy.on('mouseover', 'node', evt => {
  const id = evt.target.id();
  cy.edges('.link').forEach(e => {
    if (e.source().id() === id || e.target().id() === id) { e.addClass('revealed'); }
  });
});
cy.on('mouseout', 'node', () => { cy.edges('.link').removeClass('revealed'); });

// click: drill-down o pannello
cy.on('tap', 'node', evt => {
  const d = evt.target.data();
  if (level === 1 && d.kind === 'forn') { renderLevel2(d.fornitore); return; }
  const n = d.nodeId ? nodesById[d.nodeId] : null;
  if (n) { showPanel(n); }
});

document.getElementById('breadcrumb').onclick = renderLevel1;

function showPanel(n) {
  const forn = n.fornitore;
  const reds = (nodesByForn[forn] || []).filter(
      x => x.color === 'red' && x.role === 'sottopagina');
  let html = '<div class="sec-label">PAGINA SELEZIONATA</div>';
  html += '<h2>' + (n.tipo || n.fornitore || shortLabel(n.url)) + '</h2>';
  html += '<div class="k" style="margin-bottom:8px">' + n.url + '</div>';
  html += '<div class="row"><span class="k">Role</span><span>' + n.role + '</span></div>';
  html += '<div class="row"><span class="k">Hop</span><span>' + n.hop + '</span></div>';
  html += '<div class="row"><span class="k">Tipo</span><span>' + (n.tipo || '—') + '</span></div>';
  html += '<div class="row"><span class="k">Link in / out</span><span>'
        + n.links_in + ' / ' + n.links_out + '</span></div>';
  html += '<div class="row"><span class="k">Linkata da madre</span><span>'
        + (n.linked_from_madre === null ? 'N/A' : n.linked_from_madre) + '</span></div>';
  html += '<div class="row"><span class="k">Flag</span><span>'
        + (n.flags.length ? n.flags.join(', ') : '—') + '</span></div>';
  html += '<div class="sec-label red-label">NON VERDI DI ' + (forn || '').toUpperCase()
        + ' (' + reds.length + ')</div>';
  if (!reds.length) {
    html += '<div class="k">Nessuna sottopagina rossa.</div>';
  } else {
    reds.forEach(r => {
      html += '<div class="nv-item"><span style="color:#ff2056">●</span><span>'
            + (r.tipo || shortLabel(r.url)) + ' <span class="k">— hop ' + r.hop
            + (r.flags.length ? ', ' + r.flags.join(', ') : '') + '</span></span></div>';
    });
  }
  document.getElementById('panel').innerHTML = html;
}

// --- filtri ---
function refreshFilterOptions() {
  const tipoSel = document.getElementById('f-tipo');
  const fornSel = document.getElementById('f-forn');
  if (tipoSel.options.length <= 1) {
    const tipi = [...new Set(DATA.nodes.map(n => n.tipo).filter(Boolean))].sort();
    tipi.forEach(t => { tipoSel.add(new Option(t, t)); });
  }
  if (fornSel.options.length <= 1) {
    DATA.fornitori.map(f => f.fornitore).sort().forEach(
        f => { fornSel.add(new Option(f, f)); });
  }
}
function applyFilters() {
  const tipo = document.getElementById('f-tipo').value;
  const stato = document.getElementById('f-stato').value;
  const forn = document.getElementById('f-forn').value;
  cy.nodes().forEach(node => {
    const d = node.data();
    let show = true;
    if (node.hasClass('center')) { show = true; }
    else {
      const n = d.nodeId ? nodesById[d.nodeId] : null;
      if (tipo && (!n || n.tipo !== tipo)) { show = false; }
      if (stato && (!n || n.color !== stato)) { show = false; }
      if (forn && d.fornitore !== forn && d.kind === 'forn') { show = false; }
      if (forn && n && n.fornitore !== forn) { show = false; }
    }
    node.toggleClass('dimmed', !show);
  });
}
['f-tipo', 'f-stato', 'f-forn'].forEach(id => {
  document.getElementById(id).addEventListener('change', applyFilters);
});

// --- ricerca ---
document.getElementById('search').addEventListener('keydown', evt => {
  if (evt.key !== 'Enter') { return; }
  const q = evt.target.value.trim().toLowerCase();
  if (!q) { return; }
  const hit = DATA.nodes.find(n =>
    (n.url && n.url.toLowerCase().includes(q)) ||
    (n.fornitore && n.fornitore.toLowerCase().includes(q)));
  if (!hit) { return; }
  if (hit.fornitore && (level === 1 || currentForn !== hit.fornitore)) {
    renderLevel2(hit.fornitore);
  }
  const target = cy.getElementById(hit.id);
  if (target.nonempty()) {
    cy.nodes().removeClass('hl');
    target.addClass('hl');
    cy.animate({ center: { eles: target }, zoom: 1.5 }, { duration: 400 });
    showPanel(hit);
  }
});

renderLevel1();
</script>
</body>
</html>
"""


def build_viz_html(fornitori_map):
    """Ritorna l'HTML completo (single file) della viz a due livelli."""
    data_json = json.dumps(fornitori_map, ensure_ascii=False).replace("</", "<\\/")
    return HTML_TEMPLATE.replace("__DATA_JSON__", data_json)


def main():
    print("Step 03 — viz")
    in_path = DATA_DIR / "fornitori_map_v2.json"
    if not in_path.exists():
        print("ERRORE: data/fornitori_map_v2.json mancante — riesegui lo step 01.",
              file=sys.stderr)
        sys.exit(1)
    fornitori_map = load_json(in_path)
    html = build_viz_html(fornitori_map)
    VIZ_DIR.mkdir(exist_ok=True)
    out = VIZ_DIR / "fornitori_graph_v2.html"
    out.write_text(html, encoding="utf-8")
    print(f"  -> {out}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 work/entity/scripts/tests/test_viz.py`
Expected: `test_viz: PASS`

- [ ] **Step 5: Commit**

```bash
git add work/entity/scripts/03_viz.py work/entity/scripts/tests/test_viz.py
git commit -m "add: entity step 03 — two-level drill-down viz

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Task 7: Full pipeline run + QA + commit outputs

**Files:**
- Output committati: `work/entity/data/inventory_v2.json`, `graph_v2.json`, `broken_links_v2.json`, `dropped_v2.json`, `fornitori_map_v2.json`, `work/entity/reports/fornitori_ia_report_v2.md`, `work/entity/viz/fornitori_graph_v2.html`

- [ ] **Step 1: Run the full test suite**

Run: `python3 work/entity/scripts/tests/run_tests.py`
Expected: `ALL PASS` (test_lib, test_parse_export, test_fornitori_subset, test_report, test_viz tutti PASS, nessuno SKIP).

- [ ] **Step 2: Run the pipeline end-to-end**

Run:
```bash
python3 work/entity/scripts/00_parse_export.py
python3 work/entity/scripts/01_fornitori_subset.py
python3 work/entity/scripts/02_report.py
python3 work/entity/scripts/03_viz.py
```
Expected: ogni step stampa il proprio output senza errori. `00` riporta ~1394 record →
inventory (~1340 atteso, dopo i drop) + grafo con migliaia di edge. `01` riporta ~419 nodi
fornitori, ~109 fornitori. `02` e `03` scrivono report e viz.

- [ ] **Step 3: QA gate manuale**

Aprire `reports/fornitori_ia_report_v2.md` e verificare:
- ~109 fornitori, ~419 nodi nel cluster (madri + sottopagine)
- spot-check enel / iren / eni-plenitude: pagina madre presente; le sottopagine hanno `hop`
  2 o 3 plausibili; `tipo` valorizzato (offerte, voltura, numero-verde-..., ecc.)
- la sezione "Sottopagine rosse" non è vuota né contiene tutte le sottopagine (un mix
  verde/rosso è il segnale che `linked_from_madre` funziona)

Aprire `viz/fornitori_graph_v2.html` nel browser e verificare:
- Livello 1 mostra il centro FORNITORI + ~109 fornitori in anello, colorati verde→rosso
- click su un fornitore → transizione al Livello 2 con le sue sottopagine ramificate
- hover su un nodo → compaiono i link edge viola; "← torna ai fornitori" riporta al Livello 1
- filtri Tipo/Stato/Fornitore attenuano i nodi non-match; ricerca (Invio) centra un nodo
- click su un nodo → pannello con dettagli + lista "Non verdi di <fornitore>"

Se il QA rivela un problema sistematico (0 fornitori, tutte le sottopagine rosse o tutte
verdi, viz vuota), NON committare: tornare allo step interessato e correggere.

- [ ] **Step 4: Commit outputs**

```bash
git add work/entity/data/inventory_v2.json work/entity/data/graph_v2.json \
        work/entity/data/broken_links_v2.json work/entity/data/dropped_v2.json \
        work/entity/data/fornitori_map_v2.json \
        work/entity/reports/fornitori_ia_report_v2.md \
        work/entity/viz/fornitori_graph_v2.html
git commit -m "add: entity step 2 outputs — v2 pipeline data, report, drill-down viz

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Self-Review

**Spec coverage:**
- E1 (parser in pipeline) → Task 2 + Task 3 (`00_parse_export.py`) ✓
- E2 (scope fornitori, export completo) → Task 4 filtra `PREFIX`; Task 2/3 parsano l'export completo ✓
- E3 (hop = path depth) → Task 4 `hop = len(_segments_after_prefix(url))` ✓
- E4 (colore binario linkata-dalla-madre) → Task 4 logica `color` ✓
- E5/E6 (concentrico, drill-down due livelli) → Task 6 `renderLevel1` / `renderLevel2` ✓
- E7 (colore L1 = subtree_health) → Task 4 calcola `subtree_health`; Task 6 `healthColor` ✓
- E8 (pannello "non verdi") → Task 6 `showPanel` sezione "NON VERDI DI" ✓
- E9 (filtri tipo/stato/fornitore + search) → Task 6 `applyFilters` + `search` listener ✓
- E10 (edge nascosti, hover-reveal) → Task 6 `edge.link` opacity 0 + `mouseover` reveal ✓
- E11 (tema dark papernest) → Task 6 `:root` CSS vars ✓
- E12 (Cytoscape + shell puro) → Task 6 ✓
- E13 (rimozione v1) → Task 1 ✓
- Error handling §5 → guard input in ogni `main()`, `dropped_v2` per malformati, robots mancante = warning ✓
- Testing §6 → un test file per step + `run_tests.py` aggiornato + QA gate Task 7 ✓

**Placeholder scan:** nessun TBD/TODO. Ogni step di codice ha codice completo. La nota nel
test di Task 4 istruisce esplicitamente a scrivere la versione corretta dell'assert (nessun
placeholder lasciato nel file finale).

**Type consistency:**
- `parse_records` → list di `{id,title,content,permalink}`; usato da `build_inventory` e
  `build_graph` (legge `content`) ✓
- `build_inventory` → `(inventory, dropped)`; nodo inventory ha le 10 chiavi verificate dal
  test; `build_graph` legge `id, url, slug, depth, cluster_l1/l2/l3` ✓
- `build_graph` → `({nodes, edges}, broken)`; `01_fornitori_subset` legge `nodes` (con
  `links_in/out`) ed `edges` (`from_id/to_id`) ✓
- `build_fornitori_map` → `{meta, fornitori, nodes, edges}`; consumato identico da
  `render_report` e `build_viz_html` (campi `nodes[].color/role/hop/tipo/fornitore/flags`,
  `fornitori[].subtree_health/n_red/n_sottopagine`, `edges[].from_id/to_id`) ✓
- `build_viz_html` usa `__DATA_JSON__` + `.replace()` — coerente, niente `.format()` ✓

---

## Note

- Re-run con export futuro: sostituire il CSV in `export/`, aggiornare `EXPORT_CSV` in
  `00_parse_export.py`, versionare gli output `_v3`. Pipeline invariata.
- `_lib.py` invariato dallo step 1 — riusato da tutti gli step.
- La viz è un singolo HTML statico, deployabile così com'è.
