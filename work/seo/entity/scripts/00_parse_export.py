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
from urllib.parse import urlsplit

from bs4 import BeautifulSoup

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import is_internal, normalize_url, save_json

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
EXPORT_CSV = ENTITY_DIR / "export" / "export 14_5 - Sheet1.csv"
ROBOTS_TXT = ENTITY_DIR / "export" / "robots.txt"

csv.field_size_limit(sys.maxsize)  # il campo Content supera il default 131072


def parse_records(csv_text):
    """Ritorna la lista di record {id, title, content, permalink} dal testo CSV.

    Strippa il BOM se presente in testa al testo (papernest export inizia con U+FEFF).
    Supporta due formati:
    - vecchio: ID, Title, Content, Permalink
    - nuovo:   ID, Content, Permalink           (Title assente)
    Il mapping colonne viene dedotto dall'header.
    """
    if csv_text.startswith("﻿"):
        csv_text = csv_text[1:]
    reader = csv.reader(io.StringIO(csv_text))
    rows = list(reader)
    if not rows:
        return []
    header = [h.strip().lower() for h in rows[0]]
    # Mappa nome colonna -> indice. Ignora colonne vuote (extra trailing in alcuni export).
    col_idx = {name: i for i, name in enumerate(header) if name}
    required = ("id", "content", "permalink")
    missing = [c for c in required if c not in col_idx]
    if missing:
        raise ValueError(f"CSV header senza colonne richieste: {missing}. Header={header[:6]}")
    i_id = col_idx["id"]
    i_content = col_idx["content"]
    i_permalink = col_idx["permalink"]
    i_title = col_idx.get("title")  # opzionale

    records = []
    max_idx = max(i_id, i_content, i_permalink, i_title if i_title is not None else 0)
    for row in rows[1:]:
        if len(row) <= max_idx:
            continue  # riga malformata
        records.append({
            "id": row[i_id].strip(),
            "title": row[i_title] if i_title is not None else "",
            "content": row[i_content],
            "permalink": row[i_permalink].strip(),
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
        if prefix and prefix != "/":
            rules.append(prefix)
    return rules


def derive_path_meta(url):
    """Da un URL normalizzato deriva path, slug, breadcrumb, depth, cluster_l1/l2/l3."""
    path = urlsplit(url).path or "/"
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


_HREF_RE = re.compile(r"""href\s*=\s*["']([^"']+)["']""", re.IGNORECASE)


def _resolve_href(href):
    """Normalizza href risolvendo /path e //host. Ritorna URL papernest o None."""
    href = href.strip()
    # Strippa entity HTML comuni (es. &amp; in query strings, &#xNN;).
    href = href.replace("&amp;", "&")
    if href.startswith("//"):
        href = "https:" + href
    elif href.startswith("/"):
        href = "https://www.papernest.it" + href
    if not is_internal(href):
        return None
    return normalize_url(href)


def extract_links(html):
    """Ritorna [(url_normalizzato, anchor_text), ...] dei link interni nel body.

    Doppia pass per catturare anche link annidati in attributi di custom element
    (es. `<ppn-help info-text='... <a href="...">'>`), che BeautifulSoup non legge
    perché vivono dentro stringhe-attributo, non nel DOM.

    1. DOM parse: estrae <a href=...> standalone con anchor text.
    2. Regex pass: ogni `href="..."` ovunque nel body — cattura quelli dentro
       attributi di custom element. Anchor text vuoto per questi (non recuperabile
       in modo affidabile dal raw).

    Deduplicato per URL (tiene il primo anchor visto).
    """
    html = html or ""
    soup = BeautifulSoup(html, "lxml")
    seen = set()
    out = []
    for a in soup.find_all("a", href=True):
        url = _resolve_href(a["href"])
        if url is None or url in seen:
            continue
        seen.add(url)
        out.append((url, " ".join(a.get_text().split())))
    # Pass 2: regex su raw HTML per href dentro attributi di custom element.
    for m in _HREF_RE.finditer(html):
        url = _resolve_href(m.group(1))
        if url is None or url in seen:
            continue
        seen.add(url)
        out.append((url, ""))  # anchor non disponibile per href in attributo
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
    csv_text = EXPORT_CSV.read_text(encoding="utf-8", errors="strict")
    if ROBOTS_TXT.exists():
        disallow = parse_robots_disallow(ROBOTS_TXT.read_text(encoding="utf-8", errors="strict"))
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
    n_orphan = sum(1 for n in graph["nodes"] if n["is_orphan"])
    n_deadend = sum(1 for n in graph["nodes"] if n["is_deadend"])
    print(f"  {len(records)} record -> {len(inventory)} inventory, {len(dropped)} dropped")
    print(f"  grafo: {len(graph['nodes'])} nodi, {len(graph['edges'])} edge, "
          f"{len(broken)} broken · orphan {n_orphan} · deadend {n_deadend}")
    print("  -> data/inventory_v2.json, graph_v2.json, broken_links_v2.json, dropped_v2.json")


if __name__ == "__main__":
    main()
