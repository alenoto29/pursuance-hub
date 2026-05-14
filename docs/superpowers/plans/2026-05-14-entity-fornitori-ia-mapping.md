# Mappatura IA Fornitori — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Mappare l'architettura informativa delle pagine fornitori di papernest.it, calcolando l'hop depth (click minimi dalla homepage) di ogni pagina, e produrre JSON grafo + report findings + viz HTML statica.

**Architecture:** Pipeline di 6 tool Python deterministici e numerati in `work/entity/scripts/`, con checkpoint in `.tmp/`. Step 00 fa un crawl live della sola homepage per il seed hop-1; step 01 fonde i dati v1 in un grafo completo; step 02 calcola l'hop depth con BFS sul grafo intero; step 03 filtra il subset fornitori; step 04 genera il report; step 05 la viz. Logica condivisa (normalizzazione URL, I/O) in `scripts/_lib.py`. Ogni step espone una funzione pura testabile + un `main()` che fa I/O.

**Tech Stack:** Python 3.14, `httpx` (fetch HP), `beautifulsoup4` (parsing HTML), stdlib (`json`, `collections.deque`, `urllib.parse`). Viz: Cytoscape.js via CDN (nessun build step).

---

## File Structure

| File | Responsabilità |
|---|---|
| `work/entity/CLAUDE.md` | Entry point progetto: scopo, stato, struttura, model-routing, limit-guard |
| `work/entity/scripts/_lib.py` | Helper condivisi: `normalize_url`, `is_internal`, `load_json`, `save_json` |
| `work/entity/scripts/00_crawl_hp.py` | `extract_editorial_links(html)` + fetch live HP → `.tmp/hp_links.json` |
| `work/entity/scripts/01_build_graph.py` | `build_full_graph(...)` → `.tmp/graph_full.json` (nodi v1 + nodo HP + edge) |
| `work/entity/scripts/02_hop_bfs.py` | `compute_hop_depth(nodes, edges)` → `data/graph_full.json` (+ campo `hop_depth`) |
| `work/entity/scripts/03_fornitori_subset.py` | `build_fornitori_map(graph_full)` → `data/fornitori_map.json` |
| `work/entity/scripts/04_report.py` | `render_report(fornitori_map)` → `reports/fornitori_ia_report.md` |
| `work/entity/scripts/05_viz.py` | `build_viz_html(fornitori_map)` → `viz/fornitori_graph.html` |
| `work/entity/scripts/tests/test_*.py` | Test unitari per ogni funzione pura, fixture mock inline |
| `work/entity/scripts/tests/run_tests.py` | Runner: esegue tutti i test, output pass/fail |

**Dati di input esistenti** (non modificare):
- `work/entity/data/inventory_v1.json` — 622 URL. Campi nodo: `id`, `url`, `has_intro`, `path`, `slug`, `breadcrumb`, `depth`, `cluster_l1/l2/l3`, `has_content`.
- `work/entity/data/graph_v1.json` — `{"nodes": [...], "edges": [...]}`. Nodo: `id`, `url`, `slug`, `depth`, `cluster_l1/l2/l3`, `links_in`, `links_out`, `is_orphan`, `is_deadend`. Edge: `from_id`, `to_id`, `anchor`, `target_url`.
- `work/entity/data/broken_links_v1.json` — link rotti (già esclusi dagli edge di `graph_v1.json`).

**Nota sui moduli con prefisso numerico:** i nomi `00_crawl_hp` ecc. non sono identificatori Python validi per la sintassi `import`. I test li caricano con `importlib.import_module("00_crawl_hp")` dopo aver aggiunto `scripts/` a `sys.path` — funziona perché `importlib.import_module` accetta nomi arbitrari di file presenti su `sys.path`.

---

## Task 1: Project scaffold + CLAUDE.md

**Files:**
- Create: `work/entity/CLAUDE.md`
- Create: `work/entity/scripts/.gitkeep`, `work/entity/scripts/tests/.gitkeep`, `work/entity/reports/.gitkeep`, `work/entity/viz/.gitkeep`

Nessun test: è scaffold + documentazione.

- [ ] **Step 1: Creare le directory**

Run:
```bash
mkdir -p work/entity/scripts/tests work/entity/reports work/entity/viz
touch work/entity/scripts/.gitkeep work/entity/scripts/tests/.gitkeep work/entity/reports/.gitkeep work/entity/viz/.gitkeep
```

- [ ] **Step 2: Scrivere `work/entity/CLAUDE.md`**

Create `work/entity/CLAUDE.md`:

```markdown
# CLAUDE.md — progetto `entity`

## Scopo

Ottimizzazione SEO tecnica e semantica di papernest.it. Visione finale: una dashboard
live auto-aggiornante con dati strutturati, codice e backend testati, pubblicabile open
source su GitHub. Il lavoro procede step-by-step.

## Stato

Step corrente: **mappatura IA fornitori + hop depth** (step 1).
Step futuri: operatori e altri cluster, knowledge graph link/topic/cluster, integrazione
layer GSC, audit schema.org, dashboard live.

Contesto storico e decisioni: vedi `RECAP.md`.
Design + plan step 1: `docs/superpowers/specs/2026-05-14-entity-fornitori-ia-mapping-design.md`
e `docs/superpowers/plans/2026-05-14-entity-fornitori-ia-mapping.md`.

## Struttura cartella

\`\`\`
work/entity/
├── CLAUDE.md            ← questo file
├── RECAP.md             ← storia/contesto
├── export/              ← export grezzo sito (xlsx), robots.txt, sitemap.xml
├── data/                ← input v1 + output JSON pipeline
├── scripts/             ← pipeline tool numerati + tests/
├── reports/             ← report markdown findings
├── viz/                 ← visualizzazioni HTML statiche
└── .tmp/                ← checkpoint tra step (non committato)
\`\`\`

## Convenzioni

- Pipeline di tool numerati (`00_*.py` → `05_*.py`), checkpoint in `.tmp/`.
- Output versionati (`_v1`, `_v2`...) a ogni nuovo export del sito. La pipeline non cambia:
  cambia l'input e si ri-esegue.
- Ogni script: una funzione pura testabile + un `main()` che fa I/O.

## Model-routing

Quale modello usare in base alla task e al consumo di limiti:

| Azione | Consumo | Modello |
|---|---|---|
| Design / brainstorming / review / scrittura codice pipeline | Alto, serve giudizio | Claude Opus / Sonnet |
| Run script + lettura output, edit piccoli | Basso | Claude Sonnet |
| Batch autonomo notturno (crawl, parsing ripetitivo, URL curation) con moderazione umana | Alto volume, basso giudizio | DeepSeek v4 Flash |
| Ragionamento pesante / second opinion / task complessi mirati | Variabile | ChatGPT 5.5 |

Caveat: **DeepSeek NON per classificazione/labeling** (mislabel storico 67-96%) — sì per
crawl, URL curation, batch deterministico. Moderazione umana sempre sull'output notturno.

## Limit-guard

Prima di ogni task pesante (stima >~15 tool call, crawl batch, parsing di molti file,
generazione lunga, pipeline multi-step lunga): **fermarsi, avvisare Alessandro, raccomandare
il modello** in base alla task (tabella sopra). Alessandro è su Claude Pro (non Max) —
limiti stretti.
```

- [ ] **Step 3: Commit**

```bash
git add work/entity/CLAUDE.md work/entity/scripts/.gitkeep work/entity/scripts/tests/.gitkeep work/entity/reports/.gitkeep work/entity/viz/.gitkeep
git commit -m "add: entity project scaffold + CLAUDE.md

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Task 2: Shared lib (`_lib.py`)

**Files:**
- Create: `work/entity/scripts/_lib.py`
- Test: `work/entity/scripts/tests/test_lib.py`

- [ ] **Step 1: Write the failing test**

Create `work/entity/scripts/tests/test_lib.py`:

```python
import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
lib = importlib.import_module("_lib")


def test_normalize_url_adds_trailing_slash():
    assert lib.normalize_url("https://www.papernest.it/luce-gas/bolletta") == \
        "https://www.papernest.it/luce-gas/bolletta/"


def test_normalize_url_strips_fragment_and_query():
    assert lib.normalize_url("https://www.papernest.it/luce-gas/?utm=x#sezione") == \
        "https://www.papernest.it/luce-gas/"


def test_normalize_url_forces_https_www_host():
    assert lib.normalize_url("http://papernest.it/luce-gas/") == \
        "https://www.papernest.it/luce-gas/"


def test_is_internal_true_for_papernest():
    assert lib.is_internal("https://www.papernest.it/luce-gas/") is True


def test_is_internal_false_for_external():
    assert lib.is_internal("https://www.google.com/") is False


def test_is_internal_false_for_fragment_only():
    assert lib.is_internal("#sezione") is False


if __name__ == "__main__":
    test_normalize_url_adds_trailing_slash()
    test_normalize_url_strips_fragment_and_query()
    test_normalize_url_forces_https_www_host()
    test_is_internal_true_for_papernest()
    test_is_internal_false_for_external()
    test_is_internal_false_for_fragment_only()
    print("test_lib: PASS")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 work/entity/scripts/tests/test_lib.py`
Expected: FAIL — `ModuleNotFoundError: No module named '_lib'`

- [ ] **Step 3: Write minimal implementation**

Create `work/entity/scripts/_lib.py`:

```python
"""Helper condivisi per la pipeline di mappatura IA fornitori."""
import json
from urllib.parse import urlsplit, urlunsplit

PAPERNEST_HOST = "www.papernest.it"


def is_internal(url):
    """True se l'URL e' una pagina interna di papernest.it (no fragment-only, no esterni)."""
    if not url or url.startswith("#") or url.startswith("mailto:") or url.startswith("tel:"):
        return False
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https"):
        return False
    host = parts.netloc.lower()
    return host in ("papernest.it", "www.papernest.it")


def normalize_url(url):
    """Normalizza un URL papernest: https, host www, trailing slash, no query, no fragment."""
    parts = urlsplit(url.strip())
    path = parts.path
    if not path:
        path = "/"
    if not path.endswith("/"):
        path += "/"
    return urlunsplit(("https", PAPERNEST_HOST, path, "", ""))


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 work/entity/scripts/tests/test_lib.py`
Expected: `test_lib: PASS`

- [ ] **Step 5: Commit**

```bash
git add work/entity/scripts/_lib.py work/entity/scripts/tests/test_lib.py
git commit -m "add: entity pipeline shared lib (_lib.py)

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Task 3: Step 00 — crawl homepage

**Files:**
- Create: `work/entity/scripts/00_crawl_hp.py`
- Test: `work/entity/scripts/tests/test_crawl_hp.py`

L'estrazione dei link "editoriali" usa un'euristica: tutti gli `<a href>` dentro `<body>`
**esclusi** quelli dentro `<header>`, `<nav>`, `<footer>`. Il fetch live e' un solo GET con
User-Agent dichiarato e retry 3×. La funzione pura `extract_editorial_links` e' testabile;
`main()` fa il fetch.

- [ ] **Step 1: Write the failing test**

Create `work/entity/scripts/tests/test_crawl_hp.py`:

```python
import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
crawl = importlib.import_module("00_crawl_hp")

MOCK_HTML = """
<html><body>
  <header><a href="https://www.papernest.it/chi-siamo/">Chi siamo</a></header>
  <nav><a href="https://www.papernest.it/luce-gas/">Luce e gas NAV</a></nav>
  <main>
    <a href="https://www.papernest.it/luce-gas/fornitori-energia-elettrica/">Fornitori</a>
    <a href="/luce-gas/bolletta/">Bolletta relativa</a>
    <a href="https://www.google.com/">Esterno</a>
    <a href="#sezione">Ancora</a>
  </main>
  <footer><a href="https://www.papernest.it/contatti/">Contatti</a></footer>
</body></html>
"""


def test_extract_editorial_links_only_main_content():
    links = crawl.extract_editorial_links(MOCK_HTML)
    assert "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/" in links
    assert "https://www.papernest.it/luce-gas/bolletta/" in links  # relativo risolto


def test_extract_editorial_links_excludes_header_nav_footer():
    links = crawl.extract_editorial_links(MOCK_HTML)
    assert "https://www.papernest.it/chi-siamo/" not in links
    assert "https://www.papernest.it/luce-gas/" not in links  # solo nel nav
    assert "https://www.papernest.it/contatti/" not in links


def test_extract_editorial_links_excludes_external_and_fragments():
    links = crawl.extract_editorial_links(MOCK_HTML)
    assert all("papernest.it" in u for u in links)
    assert not any("#" in u for u in links)


def test_extract_editorial_links_deduplicates():
    html = '<body><main><a href="/x/">a</a><a href="/x/">b</a></main></body>'
    links = crawl.extract_editorial_links(html)
    assert links.count("https://www.papernest.it/x/") == 1


if __name__ == "__main__":
    test_extract_editorial_links_only_main_content()
    test_extract_editorial_links_excludes_header_nav_footer()
    test_extract_editorial_links_excludes_external_and_fragments()
    test_extract_editorial_links_deduplicates()
    print("test_crawl_hp: PASS")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 work/entity/scripts/tests/test_crawl_hp.py`
Expected: FAIL — `ModuleNotFoundError: No module named '00_crawl_hp'`

- [ ] **Step 3: Write minimal implementation**

Create `work/entity/scripts/00_crawl_hp.py`:

```python
"""Step 00 — crawl live della sola homepage papernest.it per il seed hop-1.

Estrae i link del body editoriale (esclude header/nav/footer) e li salva in
.tmp/hp_links.json. Funzione pura: extract_editorial_links(html). main() fa il fetch.
"""
import pathlib
import sys
import time

from bs4 import BeautifulSoup

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import is_internal, normalize_url, save_json

HOMEPAGE = "https://www.papernest.it/"
USER_AGENT = "papernest-entity-mapper/1.0 (internal SEO IA mapping)"
TMP_DIR = pathlib.Path(__file__).resolve().parent.parent / ".tmp"


def extract_editorial_links(html):
    """Ritorna la lista deduplicata di URL interni nel body, esclusi header/nav/footer."""
    soup = BeautifulSoup(html, "html.parser")
    body = soup.body or soup
    for tag in body.find_all(["header", "nav", "footer"]):
        tag.decompose()
    seen = []
    for a in body.find_all("a", href=True):
        href = a["href"].strip()
        if href.startswith("/"):
            href = "https://www.papernest.it" + href
        if not is_internal(href):
            continue
        url = normalize_url(href)
        if url not in seen:
            seen.append(url)
    return seen


def fetch_homepage(retries=3):
    """Scarica la homepage. Retry 3x. Solleva RuntimeError se fallisce del tutto."""
    import httpx

    last_err = None
    for attempt in range(1, retries + 1):
        try:
            resp = httpx.get(
                HOMEPAGE,
                headers={"User-Agent": USER_AGENT},
                timeout=20.0,
                follow_redirects=True,
            )
            resp.raise_for_status()
            return resp.text
        except Exception as err:  # noqa: BLE001
            last_err = err
            print(f"  tentativo {attempt}/{retries} fallito: {err}", file=sys.stderr)
            time.sleep(2)
    raise RuntimeError(f"Fetch homepage fallito dopo {retries} tentativi: {last_err}")


def main():
    print("Step 00 — crawl homepage")
    html = fetch_homepage()
    links = extract_editorial_links(html)
    if not links:
        print("ERRORE: nessun link editoriale estratto dalla homepage.", file=sys.stderr)
        sys.exit(1)
    TMP_DIR.mkdir(exist_ok=True)
    out = TMP_DIR / "hp_links.json"
    save_json(out, {"homepage": HOMEPAGE, "n_links": len(links), "links": links})
    print(f"  {len(links)} link editoriali -> {out}")
    print("  NOTA: verifica manuale — la lista deve contenere link di contenuto, non la nav.")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 work/entity/scripts/tests/test_crawl_hp.py`
Expected: `test_crawl_hp: PASS`

- [ ] **Step 5: Commit**

```bash
git add work/entity/scripts/00_crawl_hp.py work/entity/scripts/tests/test_crawl_hp.py
git commit -m "add: entity step 00 — crawl homepage editorial links

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Task 4: Step 01 — build full graph

**Files:**
- Create: `work/entity/scripts/01_build_graph.py`
- Test: `work/entity/scripts/tests/test_build_graph.py`

Fonde i nodi di `graph_v1.json`, aggiunge il nodo radice HP (id `"HP"`), e crea gli edge
HP→nodo per ogni link della homepage che mappa a un URL dell'inventory. I link HP che non
mappano a nessun nodo vanno in `.tmp/build_warnings.json`. Gli edge di `graph_v1.json`
sono già risolti (hanno `to_id`) e già privi dei broken — vengono copiati con un guard
su `to_id` non nullo.

- [ ] **Step 1: Write the failing test**

Create `work/entity/scripts/tests/test_build_graph.py`:

```python
import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
build = importlib.import_module("01_build_graph")

INVENTORY = [
    {"id": "1", "url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/"},
    {"id": "2", "url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/"},
    {"id": "3", "url": "https://www.papernest.it/luce-gas/bolletta/"},
]
GRAPH_V1 = {
    "nodes": [
        {"id": "1", "url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/",
         "depth": 2, "links_in": 1, "links_out": 1, "cluster_l2": "fornitori-energia-elettrica"},
        {"id": "2", "url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/",
         "depth": 3, "links_in": 1, "links_out": 0, "cluster_l2": "fornitori-energia-elettrica"},
        {"id": "3", "url": "https://www.papernest.it/luce-gas/bolletta/",
         "depth": 2, "links_in": 1, "links_out": 1, "cluster_l2": "bolletta"},
    ],
    "edges": [
        {"from_id": "1", "to_id": "2", "anchor": "Enel", "target_url": ".../enel/"},
        {"from_id": "3", "to_id": "1", "anchor": "Fornitori", "target_url": ".../fornitori.../"},
        {"from_id": "3", "to_id": None, "anchor": "rotto", "target_url": ".../broken/"},
    ],
}
HP_LINKS = {
    "links": [
        "https://www.papernest.it/luce-gas/bolletta/",
        "https://www.papernest.it/pagina-non-in-inventory/",
    ]
}


def test_hp_node_present():
    graph, _ = build.build_full_graph(INVENTORY, GRAPH_V1, HP_LINKS)
    ids = {n["id"] for n in graph["nodes"]}
    assert "HP" in ids
    hp = next(n for n in graph["nodes"] if n["id"] == "HP")
    assert hp["url"] == "https://www.papernest.it/"


def test_hp_edges_link_to_inventory_nodes():
    graph, _ = build.build_full_graph(INVENTORY, GRAPH_V1, HP_LINKS)
    hp_edges = [e for e in graph["edges"] if e["from_id"] == "HP"]
    assert len(hp_edges) == 1
    assert hp_edges[0]["to_id"] == "3"  # /luce-gas/bolletta/


def test_unmapped_hp_links_go_to_warnings():
    _, warnings = build.build_full_graph(INVENTORY, GRAPH_V1, HP_LINKS)
    assert "https://www.papernest.it/pagina-non-in-inventory/" in warnings["hp_links_unmapped"]


def test_broken_edges_excluded():
    graph, _ = build.build_full_graph(INVENTORY, GRAPH_V1, HP_LINKS)
    assert all(e["to_id"] is not None for e in graph["edges"])
    # 2 edge v1 validi + 1 edge HP = 3
    assert len(graph["edges"]) == 3


def test_node_count():
    graph, _ = build.build_full_graph(INVENTORY, GRAPH_V1, HP_LINKS)
    assert len(graph["nodes"]) == 4  # 3 v1 + HP


if __name__ == "__main__":
    test_hp_node_present()
    test_hp_edges_link_to_inventory_nodes()
    test_unmapped_hp_links_go_to_warnings()
    test_broken_edges_excluded()
    test_node_count()
    print("test_build_graph: PASS")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 work/entity/scripts/tests/test_build_graph.py`
Expected: FAIL — `ModuleNotFoundError: No module named '01_build_graph'`

- [ ] **Step 3: Write minimal implementation**

Create `work/entity/scripts/01_build_graph.py`:

```python
"""Step 01 — costruisce il grafo completo: nodi v1 + nodo radice HP + edge.

Input: data/inventory_v1.json, data/graph_v1.json, .tmp/hp_links.json
Output: .tmp/graph_full.json, .tmp/build_warnings.json
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import load_json, normalize_url, save_json

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
TMP_DIR = ENTITY_DIR / ".tmp"
HOMEPAGE = "https://www.papernest.it/"


def build_full_graph(inventory, graph_v1, hp_links):
    """Ritorna (graph_full, warnings).

    graph_full = {"nodes": [...], "edges": [...]} con nodo HP (id 'HP') e edge HP->nodo
    per ogni link homepage che mappa a un URL dell'inventory.
    """
    url_to_id = {normalize_url(item["url"]): item["id"] for item in inventory}

    nodes = list(graph_v1["nodes"])
    nodes.append({
        "id": "HP",
        "url": HOMEPAGE,
        "depth": 0,
        "links_in": 0,
        "links_out": 0,
        "cluster_l2": None,
        "is_homepage": True,
    })

    edges = [
        {"from_id": e["from_id"], "to_id": e["to_id"], "anchor": e.get("anchor", "")}
        for e in graph_v1["edges"]
        if e.get("to_id") is not None
    ]

    unmapped = []
    for link in hp_links.get("links", []):
        norm = normalize_url(link)
        target_id = url_to_id.get(norm)
        if target_id is None:
            unmapped.append(norm)
            continue
        edges.append({"from_id": "HP", "to_id": target_id, "anchor": "homepage"})

    warnings = {
        "hp_links_unmapped": unmapped,
        "n_hp_links_total": len(hp_links.get("links", [])),
        "n_hp_links_mapped": len(hp_links.get("links", [])) - len(unmapped),
    }
    return {"nodes": nodes, "edges": edges}, warnings


def main():
    print("Step 01 — build full graph")
    hp_path = TMP_DIR / "hp_links.json"
    if not hp_path.exists():
        print("ERRORE: .tmp/hp_links.json mancante — riesegui lo step 00.", file=sys.stderr)
        sys.exit(1)
    inventory = load_json(DATA_DIR / "inventory_v1.json")
    graph_v1 = load_json(DATA_DIR / "graph_v1.json")
    hp_links = load_json(hp_path)

    graph, warnings = build_full_graph(inventory, graph_v1, hp_links)
    TMP_DIR.mkdir(exist_ok=True)
    save_json(TMP_DIR / "graph_full.json", graph)
    save_json(TMP_DIR / "build_warnings.json", warnings)
    print(f"  {len(graph['nodes'])} nodi, {len(graph['edges'])} edge -> .tmp/graph_full.json")
    print(f"  HP link mappati: {warnings['n_hp_links_mapped']}/{warnings['n_hp_links_total']} "
          f"(non mappati -> .tmp/build_warnings.json)")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 work/entity/scripts/tests/test_build_graph.py`
Expected: `test_build_graph: PASS`

- [ ] **Step 5: Commit**

```bash
git add work/entity/scripts/01_build_graph.py work/entity/scripts/tests/test_build_graph.py
git commit -m "add: entity step 01 — build full graph with HP root node

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Task 5: Step 02 — hop depth BFS

**Files:**
- Create: `work/entity/scripts/02_hop_bfs.py`
- Test: `work/entity/scripts/tests/test_hop_bfs.py`

BFS dal nodo `"HP"` (hop 0). Ogni nodo riceve `hop_depth` = numero minimo di edge dal nodo
HP. I nodi non raggiunti restano `hop_depth: null`. La funzione pura `compute_hop_depth`
ritorna un dict `{id: hop_depth}`.

- [ ] **Step 1: Write the failing test**

Create `work/entity/scripts/tests/test_hop_bfs.py`:

```python
import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
bfs = importlib.import_module("02_hop_bfs")

# Grafo: HP->A, A->B, B->C, HP->C (scorciatoia). D isolato.
NODES = [
    {"id": "HP"}, {"id": "A"}, {"id": "B"}, {"id": "C"}, {"id": "D"},
]
EDGES = [
    {"from_id": "HP", "to_id": "A"},
    {"from_id": "A", "to_id": "B"},
    {"from_id": "B", "to_id": "C"},
    {"from_id": "HP", "to_id": "C"},
]


def test_hp_is_hop_zero():
    depths = bfs.compute_hop_depth(NODES, EDGES)
    assert depths["HP"] == 0


def test_direct_neighbor_is_hop_one():
    depths = bfs.compute_hop_depth(NODES, EDGES)
    assert depths["A"] == 1


def test_shortcut_wins_over_long_path():
    # C raggiungibile via HP->A->B->C (3) o via HP->C (1). BFS deve dare 1.
    depths = bfs.compute_hop_depth(NODES, EDGES)
    assert depths["C"] == 1


def test_intermediate_node_depth():
    depths = bfs.compute_hop_depth(NODES, EDGES)
    assert depths["B"] == 2


def test_unreachable_node_is_none():
    depths = bfs.compute_hop_depth(NODES, EDGES)
    assert depths["D"] is None


if __name__ == "__main__":
    test_hp_is_hop_zero()
    test_direct_neighbor_is_hop_one()
    test_shortcut_wins_over_long_path()
    test_intermediate_node_depth()
    test_unreachable_node_is_none()
    print("test_hop_bfs: PASS")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 work/entity/scripts/tests/test_hop_bfs.py`
Expected: FAIL — `ModuleNotFoundError: No module named '02_hop_bfs'`

- [ ] **Step 3: Write minimal implementation**

Create `work/entity/scripts/02_hop_bfs.py`:

```python
"""Step 02 — calcola l'hop depth (BFS dalla homepage) per ogni nodo del grafo.

Input: .tmp/graph_full.json
Output: data/graph_full.json (stessi nodi + campo hop_depth)
"""
import pathlib
import sys
from collections import deque

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import load_json, save_json

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
TMP_DIR = ENTITY_DIR / ".tmp"
ROOT_ID = "HP"


def compute_hop_depth(nodes, edges):
    """Ritorna {node_id: hop_depth}. hop_depth=None se non raggiungibile da HP."""
    adjacency = {n["id"]: [] for n in nodes}
    for edge in edges:
        if edge["from_id"] in adjacency:
            adjacency[edge["from_id"]].append(edge["to_id"])

    depths = {n["id"]: None for n in nodes}
    if ROOT_ID not in depths:
        raise RuntimeError(f"Nodo radice '{ROOT_ID}' assente dal grafo.")

    depths[ROOT_ID] = 0
    queue = deque([ROOT_ID])
    while queue:
        current = queue.popleft()
        for neighbor in adjacency.get(current, []):
            if neighbor in depths and depths[neighbor] is None:
                depths[neighbor] = depths[current] + 1
                queue.append(neighbor)
    return depths


def main():
    print("Step 02 — hop depth BFS")
    in_path = TMP_DIR / "graph_full.json"
    if not in_path.exists():
        print("ERRORE: .tmp/graph_full.json mancante — riesegui lo step 01.", file=sys.stderr)
        sys.exit(1)
    graph = load_json(in_path)
    depths = compute_hop_depth(graph["nodes"], graph["edges"])
    for node in graph["nodes"]:
        node["hop_depth"] = depths[node["id"]]

    reachable = sum(1 for d in depths.values() if d is not None)
    unreachable = len(depths) - reachable
    save_json(DATA_DIR / "graph_full.json", graph)
    print(f"  {reachable} nodi raggiungibili, {unreachable} non raggiungibili (hop_depth=null)")
    print(f"  -> data/graph_full.json")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 work/entity/scripts/tests/test_hop_bfs.py`
Expected: `test_hop_bfs: PASS`

- [ ] **Step 5: Commit**

```bash
git add work/entity/scripts/02_hop_bfs.py work/entity/scripts/tests/test_hop_bfs.py
git commit -m "add: entity step 02 — hop depth BFS from homepage

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Task 6: Step 03 — fornitori subset

**Files:**
- Create: `work/entity/scripts/03_fornitori_subset.py`
- Test: `work/entity/scripts/tests/test_subset.py`

Filtra i nodi con prefisso URL `/luce-gas/fornitori-energia-elettrica/`. Per ognuno calcola:
`fornitore` (primo segmento dopo il prefisso), `role` (`cluster_root` se 0 segmenti dopo il
prefisso, `madre` se 1, `sottopagina` se ≥2), `parent_madre` (URL della pagina madre del
fornitore), `linked_from_madre` (esiste un edge madre→nodo), e i `flags`.

- [ ] **Step 1: Write the failing test**

Create `work/entity/scripts/tests/test_subset.py`:

```python
import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
subset = importlib.import_module("03_fornitori_subset")

PFX = "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/"
GRAPH_FULL = {
    "nodes": [
        {"id": "HP", "url": "https://www.papernest.it/", "hop_depth": 0, "links_in": 0},
        {"id": "1", "url": PFX, "hop_depth": 1, "links_in": 5},
        {"id": "2", "url": PFX + "enel/", "hop_depth": 2, "links_in": 4},
        {"id": "3", "url": PFX + "enel/enel-energia/", "hop_depth": 3, "links_in": 2},
        {"id": "4", "url": PFX + "enel/enel-orphan/", "hop_depth": None, "links_in": 0},
        {"id": "5", "url": PFX + "iren/iren-sub/", "hop_depth": 6, "links_in": 1},
        {"id": "9", "url": "https://www.papernest.it/luce-gas/bolletta/", "hop_depth": 1, "links_in": 3},
    ],
    "edges": [
        {"from_id": "1", "to_id": "2"},
        {"from_id": "2", "to_id": "3"},
        # 4 (enel-orphan) NON linkato dalla madre 2 -> detached
        # 5 (iren-sub) ha fornitore 'iren' senza pagina madre nel grafo -> no_madre
    ],
}


def _by_id(result, node_id):
    return next(n for n in result["nodes"] if n["id"] == node_id)


def test_only_fornitori_prefix_kept():
    result = subset.build_fornitori_map(GRAPH_FULL)
    ids = {n["id"] for n in result["nodes"]}
    assert ids == {"1", "2", "3", "4", "5"}  # HP e bolletta esclusi


def test_roles_assigned():
    result = subset.build_fornitori_map(GRAPH_FULL)
    assert _by_id(result, "1")["role"] == "cluster_root"
    assert _by_id(result, "2")["role"] == "madre"
    assert _by_id(result, "3")["role"] == "sottopagina"


def test_fornitore_extracted():
    result = subset.build_fornitori_map(GRAPH_FULL)
    assert _by_id(result, "2")["fornitore"] == "enel"
    assert _by_id(result, "3")["fornitore"] == "enel"
    assert _by_id(result, "1")["fornitore"] is None


def test_linked_from_madre():
    result = subset.build_fornitori_map(GRAPH_FULL)
    assert _by_id(result, "3")["linked_from_madre"] is True
    assert _by_id(result, "4")["linked_from_madre"] is False


def test_flags():
    result = subset.build_fornitori_map(GRAPH_FULL)
    assert "orphan" in _by_id(result, "4")["flags"]
    assert "unreachable" in _by_id(result, "4")["flags"]
    assert "detached_from_madre" in _by_id(result, "4")["flags"]
    assert "deep" in _by_id(result, "5")["flags"]      # hop_depth 6 > 4
    assert "no_madre" in _by_id(result, "5")["flags"]  # fornitore 'iren' senza madre
    assert _by_id(result, "3")["flags"] == []          # tutto ok


def test_meta_counts():
    result = subset.build_fornitori_map(GRAPH_FULL)
    assert result["meta"]["n_fornitori"] == 2  # enel, iren
    assert result["meta"]["flag_counts"]["deep"] == 1


if __name__ == "__main__":
    test_only_fornitori_prefix_kept()
    test_roles_assigned()
    test_fornitore_extracted()
    test_linked_from_madre()
    test_flags()
    test_meta_counts()
    print("test_subset: PASS")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 work/entity/scripts/tests/test_subset.py`
Expected: FAIL — `ModuleNotFoundError: No module named '03_fornitori_subset'`

- [ ] **Step 3: Write minimal implementation**

Create `work/entity/scripts/03_fornitori_subset.py`:

```python
"""Step 03 — filtra il subset fornitori dal grafo completo e calcola role + flags.

Input: data/graph_full.json
Output: data/fornitori_map.json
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
DEEP_THRESHOLD = 4


def _segments_after_prefix(url):
    """Lista dei segmenti di path dopo il prefisso fornitori. [] per il cluster root."""
    rest = url[len(PREFIX):].strip("/")
    return [s for s in rest.split("/") if s]


def build_fornitori_map(graph_full):
    """Ritorna {"meta": {...}, "nodes": [...]} con solo i nodi del cluster fornitori."""
    forn_nodes = [n for n in graph_full["nodes"]
                  if n["url"].startswith(PREFIX) or n["url"] == PREFIX]

    # set degli edge (from_id, to_id) per il check linked_from_madre
    edge_set = {(e["from_id"], e["to_id"]) for e in graph_full["edges"]}
    # mappa url -> id e id -> url per risolvere parent_madre
    url_to_id = {n["url"]: n["id"] for n in forn_nodes}
    # fornitori che hanno una pagina madre (role madre)
    madri = set()
    for n in forn_nodes:
        segs = _segments_after_prefix(n["url"])
        if len(segs) == 1:
            madri.add(segs[0])

    out_nodes = []
    for n in forn_nodes:
        segs = _segments_after_prefix(n["url"])
        if len(segs) == 0:
            role, fornitore = "cluster_root", None
        elif len(segs) == 1:
            role, fornitore = "madre", segs[0]
        else:
            role, fornitore = "sottopagina", segs[0]

        parent_madre = (PREFIX + fornitore + "/") if fornitore else None
        parent_id = url_to_id.get(parent_madre) if parent_madre else None

        if role == "sottopagina" and parent_id is not None:
            linked_from_madre = (parent_id, n["id"]) in edge_set
        elif role == "sottopagina":
            linked_from_madre = False
        else:
            linked_from_madre = None  # non applicabile a cluster_root / madre

        hop = n.get("hop_depth")
        links_in = n.get("links_in", 0)
        flags = []
        if links_in == 0:
            flags.append("orphan")
        if hop is None:
            flags.append("unreachable")
        elif hop > DEEP_THRESHOLD:
            flags.append("deep")
        if role == "sottopagina" and linked_from_madre is False:
            flags.append("detached_from_madre")
        if fornitore is not None and fornitore not in madri:
            flags.append("no_madre")

        out_nodes.append({
            "id": n["id"],
            "url": n["url"],
            "fornitore": fornitore,
            "role": role,
            "hop_depth": hop,
            "links_in": links_in,
            "links_out": n.get("links_out", 0),
            "parent_madre": parent_madre,
            "linked_from_madre": linked_from_madre,
            "reachable": hop is not None,
            "flags": flags,
        })

    flag_counter = Counter()
    for n in out_nodes:
        for f in n["flags"]:
            flag_counter[f] += 1

    fornitori = {n["fornitore"] for n in out_nodes if n["fornitore"]}
    meta = {
        "run_date": datetime.date.today().isoformat(),
        "export_version": "v1",
        "n_fornitori": len(fornitori),
        "n_nodes": len(out_nodes),
        "n_madri": sum(1 for n in out_nodes if n["role"] == "madre"),
        "n_sottopagine": sum(1 for n in out_nodes if n["role"] == "sottopagina"),
        "flag_counts": {
            "orphan": flag_counter["orphan"],
            "deep": flag_counter["deep"],
            "detached_from_madre": flag_counter["detached_from_madre"],
            "unreachable": flag_counter["unreachable"],
            "no_madre": flag_counter["no_madre"],
        },
    }
    return {"meta": meta, "nodes": out_nodes}


def main():
    print("Step 03 — fornitori subset")
    in_path = DATA_DIR / "graph_full.json"
    if not in_path.exists():
        print("ERRORE: data/graph_full.json mancante — riesegui lo step 02.", file=sys.stderr)
        sys.exit(1)
    graph_full = load_json(in_path)
    result = build_fornitori_map(graph_full)
    save_json(DATA_DIR / "fornitori_map.json", result)
    m = result["meta"]
    print(f"  {m['n_nodes']} nodi fornitori ({m['n_fornitori']} fornitori, "
          f"{m['n_madri']} madri, {m['n_sottopagine']} sottopagine)")
    print(f"  flag: {m['flag_counts']}")
    print(f"  -> data/fornitori_map.json")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 work/entity/scripts/tests/test_subset.py`
Expected: `test_subset: PASS`

- [ ] **Step 5: Commit**

```bash
git add work/entity/scripts/03_fornitori_subset.py work/entity/scripts/tests/test_subset.py
git commit -m "add: entity step 03 — fornitori subset with role + flags

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Task 7: Step 04 — report markdown

**Files:**
- Create: `work/entity/scripts/04_report.py`
- Test: `work/entity/scripts/tests/test_report.py`

`render_report(fornitori_map)` ritorna una stringa markdown con: riepilogo + distribuzione
hop, sezioni findings (orphan / deep / detached / unreachable), tabella per-fornitore.

- [ ] **Step 1: Write the failing test**

Create `work/entity/scripts/tests/test_report.py`:

```python
import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
report = importlib.import_module("04_report")

FORNITORI_MAP = {
    "meta": {
        "run_date": "2026-05-14", "export_version": "v1",
        "n_fornitori": 1, "n_nodes": 3, "n_madri": 1, "n_sottopagine": 2,
        "flag_counts": {"orphan": 1, "deep": 1, "detached_from_madre": 1,
                        "unreachable": 1, "no_madre": 0},
    },
    "nodes": [
        {"id": "2", "url": ".../enel/", "fornitore": "enel", "role": "madre",
         "hop_depth": 2, "links_in": 4, "links_out": 5, "parent_madre": ".../enel/",
         "linked_from_madre": None, "reachable": True, "flags": []},
        {"id": "3", "url": ".../enel/enel-energia/", "fornitore": "enel", "role": "sottopagina",
         "hop_depth": 3, "links_in": 2, "links_out": 1, "parent_madre": ".../enel/",
         "linked_from_madre": True, "reachable": True, "flags": []},
        {"id": "4", "url": ".../enel/enel-orphan/", "fornitore": "enel", "role": "sottopagina",
         "hop_depth": None, "links_in": 0, "links_out": 0, "parent_madre": ".../enel/",
         "linked_from_madre": False, "reachable": False,
         "flags": ["orphan", "unreachable", "detached_from_madre"]},
    ],
}


def test_report_has_summary():
    md = report.render_report(FORNITORI_MAP)
    assert "# Report IA Fornitori" in md
    assert "2026-05-14" in md


def test_report_lists_orphans():
    md = report.render_report(FORNITORI_MAP)
    assert "Orphan" in md
    assert ".../enel/enel-orphan/" in md


def test_report_has_per_fornitore_table():
    md = report.render_report(FORNITORI_MAP)
    assert "## Per fornitore" in md
    assert "enel" in md


def test_report_hop_distribution():
    md = report.render_report(FORNITORI_MAP)
    assert "Distribuzione hop" in md


if __name__ == "__main__":
    test_report_has_summary()
    test_report_lists_orphans()
    test_report_has_per_fornitore_table()
    test_report_hop_distribution()
    print("test_report: PASS")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 work/entity/scripts/tests/test_report.py`
Expected: FAIL — `ModuleNotFoundError: No module named '04_report'`

- [ ] **Step 3: Write minimal implementation**

Create `work/entity/scripts/04_report.py`:

```python
"""Step 04 — genera il report markdown dei findings IA fornitori.

Input: data/fornitori_map.json
Output: reports/fornitori_ia_report.md
"""
import pathlib
import sys
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import load_json

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
REPORTS_DIR = ENTITY_DIR / "reports"


def _hop_bucket(hop):
    if hop is None:
        return "null"
    if hop >= 5:
        return "5+"
    return str(hop)


def _flag_section(title, nodes, flag):
    rows = [n for n in nodes if flag in n["flags"]]
    lines = [f"## ⚠️ {title} ({len(rows)})", ""]
    if not rows:
        lines.append("_Nessuno._")
    else:
        lines.append("| URL | Fornitore | Role | Hop | Link in |")
        lines.append("|---|---|---|---|---|")
        for n in sorted(rows, key=lambda x: x["url"]):
            hop = "null" if n["hop_depth"] is None else n["hop_depth"]
            lines.append(f"| {n['url']} | {n['fornitore'] or '—'} | {n['role']} "
                         f"| {hop} | {n['links_in']} |")
    lines.append("")
    return "\n".join(lines)


def render_report(fornitori_map):
    """Ritorna la stringa markdown del report."""
    meta = fornitori_map["meta"]
    nodes = fornitori_map["nodes"]

    lines = [
        "# Report IA Fornitori — papernest.it",
        "",
        f"> Run: {meta['run_date']} · Export: {meta['export_version']} · "
        f"Generato dalla pipeline `work/entity/scripts/`",
        "",
        "## Riepilogo",
        "",
        f"- Fornitori: **{meta['n_fornitori']}**",
        f"- Nodi totali nel cluster: **{meta['n_nodes']}** "
        f"({meta['n_madri']} madri, {meta['n_sottopagine']} sottopagine)",
        f"- Orphan: **{meta['flag_counts']['orphan']}** · "
        f"Deep (>4 hop): **{meta['flag_counts']['deep']}** · "
        f"Detached: **{meta['flag_counts']['detached_from_madre']}** · "
        f"Unreachable: **{meta['flag_counts']['unreachable']}** · "
        f"No-madre: **{meta['flag_counts']['no_madre']}**",
        "",
        "### Distribuzione hop",
        "",
        "| Hop | Pagine |",
        "|---|---|",
    ]
    buckets = Counter(_hop_bucket(n["hop_depth"]) for n in nodes)
    for key in ["0", "1", "2", "3", "4", "5+", "null"]:
        if buckets.get(key):
            lines.append(f"| {key} | {buckets[key]} |")
    lines.append("")

    lines.append(_flag_section("Orphan — 0 link in entrata dal body", nodes, "orphan"))
    lines.append(_flag_section("Deep — hop_depth > 4 (viola target 3-4)", nodes, "deep"))
    lines.append(_flag_section("Detached — sottopagina non linkata dalla madre",
                               nodes, "detached_from_madre"))
    lines.append(_flag_section("Unreachable — il crawler non ci arriva via body",
                               nodes, "unreachable"))
    lines.append(_flag_section("No-madre — fornitore senza pagina madre", nodes, "no_madre"))

    lines.append("## Per fornitore")
    lines.append("")
    by_forn = {}
    for n in nodes:
        by_forn.setdefault(n["fornitore"] or "(cluster root)", []).append(n)
    for forn in sorted(by_forn):
        group = sorted(by_forn[forn], key=lambda x: (x["role"] != "madre", x["url"]))
        lines.append(f"### {forn}")
        lines.append("")
        lines.append("| URL | Role | Hop | Link in/out | Flag |")
        lines.append("|---|---|---|---|---|")
        for n in group:
            hop = "null" if n["hop_depth"] is None else n["hop_depth"]
            flags = ", ".join(n["flags"]) if n["flags"] else "—"
            lines.append(f"| {n['url']} | {n['role']} | {hop} "
                         f"| {n['links_in']}/{n['links_out']} | {flags} |")
        lines.append("")

    return "\n".join(lines)


def main():
    print("Step 04 — report")
    in_path = DATA_DIR / "fornitori_map.json"
    if not in_path.exists():
        print("ERRORE: data/fornitori_map.json mancante — riesegui lo step 03.", file=sys.stderr)
        sys.exit(1)
    fornitori_map = load_json(in_path)
    md = render_report(fornitori_map)
    REPORTS_DIR.mkdir(exist_ok=True)
    out = REPORTS_DIR / "fornitori_ia_report.md"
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
git add work/entity/scripts/04_report.py work/entity/scripts/tests/test_report.py
git commit -m "add: entity step 04 — findings report generator

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Task 8: Step 05 — viz HTML

**Files:**
- Create: `work/entity/scripts/05_viz.py`
- Test: `work/entity/scripts/tests/test_viz.py`

`build_viz_html(fornitori_map)` ritorna un singolo file HTML autocontenuto con Cytoscape.js
da CDN. Nodi colorati per hop depth (verde 1-3, giallo 4, rosso 5+/null). Click su nodo →
pannello laterale con i dettagli.

- [ ] **Step 1: Write the failing test**

Create `work/entity/scripts/tests/test_viz.py`:

```python
import importlib
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
viz = importlib.import_module("05_viz")

FORNITORI_MAP = {
    "meta": {"run_date": "2026-05-14", "n_fornitori": 1, "n_nodes": 2},
    "nodes": [
        {"id": "2", "url": ".../enel/", "fornitore": "enel", "role": "madre",
         "hop_depth": 2, "links_in": 4, "links_out": 5, "parent_madre": ".../enel/",
         "linked_from_madre": None, "reachable": True, "flags": []},
        {"id": "3", "url": ".../enel/sub/", "fornitore": "enel", "role": "sottopagina",
         "hop_depth": 6, "links_in": 1, "links_out": 0, "parent_madre": ".../enel/",
         "linked_from_madre": True, "reachable": True, "flags": ["deep"]},
    ],
}


def test_viz_is_single_html_file():
    html = viz.build_viz_html(FORNITORI_MAP)
    assert html.lstrip().startswith("<!DOCTYPE html>")
    assert "cytoscape" in html.lower()


def test_viz_embeds_node_data():
    html = viz.build_viz_html(FORNITORI_MAP)
    # i dati nodi sono serializzati nell'HTML come JSON
    assert '"id": "2"' in html or '"id":"2"' in html
    assert "enel" in html


def test_viz_color_hop_buckets_present():
    html = viz.build_viz_html(FORNITORI_MAP)
    # la logica di colore per hop deve essere presente nel JS
    assert "hop_depth" in html


if __name__ == "__main__":
    test_viz_is_single_html_file()
    test_viz_embeds_node_data()
    test_viz_color_hop_buckets_present()
    print("test_viz: PASS")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 work/entity/scripts/tests/test_viz.py`
Expected: FAIL — `ModuleNotFoundError: No module named '05_viz'`

- [ ] **Step 3: Write minimal implementation**

Create `work/entity/scripts/05_viz.py`:

```python
"""Step 05 — genera la viz HTML statica del grafo fornitori (Cytoscape.js via CDN).

Input: data/fornitori_map.json
Output: viz/fornitori_graph.html
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import load_json

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
VIZ_DIR = ENTITY_DIR / "viz"

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<title>Grafo IA Fornitori — papernest.it</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/cytoscape/3.30.2/cytoscape.min.js"></script>
<style>
  body {{ margin:0; font-family:system-ui,sans-serif; display:flex; }}
  #cy {{ flex:1; height:100vh; }}
  #panel {{ width:340px; padding:16px; border-left:1px solid #ddd; overflow:auto; height:100vh; box-sizing:border-box; }}
  #panel h2 {{ font-size:15px; margin:0 0 8px; }}
  #panel .row {{ font-size:13px; margin:4px 0; }}
  #panel .k {{ color:#888; }}
  .legend {{ font-size:12px; margin-top:16px; }}
  .legend span {{ display:inline-block; width:12px; height:12px; border-radius:2px; margin-right:4px; vertical-align:middle; }}
</style>
</head>
<body>
<div id="cy"></div>
<div id="panel">
  <h2>Grafo IA Fornitori</h2>
  <div class="row"><span class="k">Run:</span> {run_date}</div>
  <div class="row"><span class="k">Fornitori:</span> {n_fornitori} · <span class="k">Nodi:</span> {n_nodes}</div>
  <div class="legend">
    <div><span style="background:#4caf50"></span>hop 1-3</div>
    <div><span style="background:#ffc107"></span>hop 4</div>
    <div><span style="background:#f44336"></span>hop 5+ / non raggiungibile</div>
  </div>
  <hr>
  <div id="detail"><em>Clicca un nodo per i dettagli.</em></div>
</div>
<script>
const DATA = {data_json};

function hopColor(hop) {{
  if (hop === null || hop === undefined) return '#f44336';
  if (hop >= 5) return '#f44336';
  if (hop === 4) return '#ffc107';
  return '#4caf50';
}}

const elements = [];
const ids = new Set(DATA.nodes.map(n => n.id));
for (const n of DATA.nodes) {{
  elements.push({{ data: {{
    id: n.id, label: n.url.replace(/.*fornitori-energia-elettrica\\//,''),
    color: hopColor(n.hop_depth), node: n
  }} }});
}}
for (const n of DATA.nodes) {{
  if (n.parent_madre) {{
    const parent = DATA.nodes.find(x => x.url === n.parent_madre);
    if (parent && parent.id !== n.id && ids.has(parent.id)) {{
      elements.push({{ data: {{ source: parent.id, target: n.id }} }});
    }}
  }}
}}

const cy = cytoscape({{
  container: document.getElementById('cy'),
  elements: elements,
  style: [
    {{ selector: 'node', style: {{
      'background-color': 'data(color)', 'label': 'data(label)',
      'font-size': '8px', 'width': 14, 'height': 14 }} }},
    {{ selector: 'edge', style: {{
      'width': 1, 'line-color': '#ccc', 'target-arrow-color': '#ccc',
      'target-arrow-shape': 'triangle', 'curve-style': 'bezier' }} }},
  ],
  layout: {{ name: 'breadthfirst', directed: true, spacingFactor: 1.2 }},
}});

cy.on('tap', 'node', evt => {{
  const n = evt.target.data('node');
  document.getElementById('detail').innerHTML =
    '<div class="row"><span class="k">URL:</span><br>' + n.url + '</div>' +
    '<div class="row"><span class="k">Fornitore:</span> ' + (n.fornitore || '—') + '</div>' +
    '<div class="row"><span class="k">Role:</span> ' + n.role + '</div>' +
    '<div class="row"><span class="k">Hop depth:</span> ' + (n.hop_depth === null ? 'null' : n.hop_depth) + '</div>' +
    '<div class="row"><span class="k">Link in/out:</span> ' + n.links_in + '/' + n.links_out + '</div>' +
    '<div class="row"><span class="k">Linked from madre:</span> ' + n.linked_from_madre + '</div>' +
    '<div class="row"><span class="k">Flag:</span> ' + (n.flags.length ? n.flags.join(', ') : '—') + '</div>';
}});
</script>
</body>
</html>
"""


def build_viz_html(fornitori_map):
    """Ritorna l'HTML completo (single file) della viz del grafo fornitori."""
    meta = fornitori_map["meta"]
    return HTML_TEMPLATE.format(
        run_date=meta.get("run_date", "—"),
        n_fornitori=meta.get("n_fornitori", "—"),
        n_nodes=meta.get("n_nodes", len(fornitori_map["nodes"])),
        data_json=json.dumps(fornitori_map, ensure_ascii=False),
    )


def main():
    print("Step 05 — viz HTML")
    in_path = DATA_DIR / "fornitori_map.json"
    if not in_path.exists():
        print("ERRORE: data/fornitori_map.json mancante — riesegui lo step 03.", file=sys.stderr)
        sys.exit(1)
    fornitori_map = load_json(in_path)
    html = build_viz_html(fornitori_map)
    VIZ_DIR.mkdir(exist_ok=True)
    out = VIZ_DIR / "fornitori_graph.html"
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
git add work/entity/scripts/05_viz.py work/entity/scripts/tests/test_viz.py
git commit -m "add: entity step 05 — static HTML graph viz

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Task 9: Test runner + full pipeline run + QA

**Files:**
- Create: `work/entity/scripts/tests/run_tests.py`
- Output (committati a fine task): `work/entity/.tmp/hp_links.json` resta in `.tmp` (non committato); `work/entity/data/graph_full.json`, `work/entity/data/fornitori_map.json`, `work/entity/reports/fornitori_ia_report.md`, `work/entity/viz/fornitori_graph.html`

- [ ] **Step 1: Write the test runner**

Create `work/entity/scripts/tests/run_tests.py`:

```python
"""Esegue tutti i test della pipeline IA fornitori. Output pass/fail."""
import pathlib
import subprocess
import sys

TESTS_DIR = pathlib.Path(__file__).resolve().parent
TEST_FILES = [
    "test_lib.py",
    "test_crawl_hp.py",
    "test_build_graph.py",
    "test_hop_bfs.py",
    "test_subset.py",
    "test_report.py",
    "test_viz.py",
]


def main():
    failed = []
    for name in TEST_FILES:
        path = TESTS_DIR / name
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
        print(f"FAILED: {len(failed)}/{len(TEST_FILES)} — {failed}")
        sys.exit(1)
    print(f"ALL PASS ({len(TEST_FILES)} file di test)")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run the full test suite**

Run: `python3 work/entity/scripts/tests/run_tests.py`
Expected: `ALL PASS (7 file di test)`

- [ ] **Step 3: Run the pipeline — step 00 (crawl HP, live fetch)**

> **Limit-guard / nota esecuzione:** lo step 00 fa una richiesta HTTP live a papernest.it.
> È un solo GET, basso consumo. Eseguibile da qualsiasi modello/contesto.

Run: `python3 work/entity/scripts/00_crawl_hp.py`
Expected: `N link editoriali -> .../.tmp/hp_links.json` con N > 0.

Verifica manuale: aprire `work/entity/.tmp/hp_links.json` e controllare che la lista
contenga link di **contenuto** (es. pagine guida, cluster, fornitori) e non solo voci di
menu di navigazione. Se la lista sembra essere la nav del sito, l'euristica
header/nav/footer non ha funzionato sulla struttura reale della HP: in quel caso ispezionare
l'HTML salvato e aggiustare `extract_editorial_links` (es. restringere a un container di
contenuto specifico), poi rifare lo step.

- [ ] **Step 4: Run the pipeline — step 01→05**

Run:
```bash
python3 work/entity/scripts/01_build_graph.py
python3 work/entity/scripts/02_hop_bfs.py
python3 work/entity/scripts/03_fornitori_subset.py
python3 work/entity/scripts/04_report.py
python3 work/entity/scripts/05_viz.py
```
Expected: ogni step stampa il proprio output senza errori. Risultano creati:
`data/graph_full.json`, `data/fornitori_map.json`, `reports/fornitori_ia_report.md`,
`viz/fornitori_graph.html`.

- [ ] **Step 5: QA gate manuale**

Aprire `reports/fornitori_ia_report.md` e fare spot-check di 3 fornitori noti:
- **enel** — deve avere una pagina madre `/luce-gas/fornitori-energia-elettrica/enel/` con
  hop_depth basso (1-3 atteso, è un fornitore ad alto traffico) e diverse sottopagine.
- **iren** — pagina madre presente, hop_depth plausibile.
- **eni** — pagina madre presente, hop_depth plausibile.

Controllare che la distribuzione hop non sia tutta `null` (sintomo che il seed HP non ha
mappato nulla — in quel caso rivedere lo step 00 / `build_warnings.json`). Aprire
`viz/fornitori_graph.html` in un browser e verificare che il grafo si renderizzi e che il
click su un nodo mostri il pannello dettagli.

Se il QA rivela un problema sistematico (es. tutti unreachable, o 0 nodi fornitori),
NON committare gli output: tornare allo step interessato, correggere, rifare la pipeline.

- [ ] **Step 6: Commit**

```bash
git add work/entity/scripts/tests/run_tests.py work/entity/data/graph_full.json work/entity/data/fornitori_map.json work/entity/reports/fornitori_ia_report.md work/entity/viz/fornitori_graph.html
git commit -m "add: entity step 1 outputs — fornitori IA map, report, viz

Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>"
```

---

## Self-Review

**Spec coverage:**
- D1 (parti su v1) → Task 4 usa `inventory_v1.json`/`graph_v1.json`; meta `export_version: "v1"` (Task 6) ✓
- D2 (solo body editoriale) → Task 3 `extract_editorial_links` esclude header/nav/footer; edge v1 = body ✓
- D3 (BFS shortest path) → Task 5 `compute_hop_depth`, test `test_shortcut_wins_over_long_path` ✓
- D4 (crawl live HP) → Task 3 `fetch_homepage` con retry 3× ✓
- D5 (prefisso URL stretto) → Task 6 `PREFIX` match ✓
- D6 (JSON + report + viz) → Task 6/7/8 ✓
- D7 (pipeline tool numerati) → struttura file ✓
- CLAUDE.md (scopo/struttura/model-routing/limit-guard) → Task 1 ✓
- Error handling spec §6 → guard input mancante in ogni `main()`, `build_warnings.json` Task 4, `unreachable`/`no_madre` come flag ✓
- Testing spec §7 → test per ogni funzione pura + `run_tests.py` + QA gate manuale Task 9 ✓
- Schemi output spec §5 → `fornitori_map.json` (Task 6), report sezioni (Task 7), viz (Task 8) coincidono ✓

**Placeholder scan:** nessun TBD/TODO; ogni step di codice ha il codice completo. ✓

**Type consistency:** `build_full_graph` ritorna `(graph, warnings)` — usato così in Task 4 main e test. `compute_hop_depth(nodes, edges)` → dict, usato così in Task 5. `build_fornitori_map(graph_full)` → `{"meta","nodes"}`, consumato da `render_report` e `build_viz_html`. Campi nodo (`id`, `url`, `fornitore`, `role`, `hop_depth`, `links_in`, `links_out`, `parent_madre`, `linked_from_madre`, `reachable`, `flags`) coerenti tra Task 6/7/8. ✓

---

## Note

- **Re-run con export nuovo:** sostituire `inventory_v1.json`/`graph_v1.json` con le versioni `_v2`, aggiornare i path in `01_build_graph.py` e `export_version` in `03_fornitori_subset.py`, ri-eseguire la pipeline. Versionare gli output.
- **Promozione a skill:** quando la mappatura diventa ricorrente (export periodici), incapsulare la pipeline in `work/entity/skills/map-fornitori-ia/`.
