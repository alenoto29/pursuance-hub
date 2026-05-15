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
EXPORT_CSV = ENTITY_DIR / "export" / "nrj-0-export-2026-may-14-1521.csv"
ROBOTS_TXT = ENTITY_DIR / "export" / "robots.txt"

csv.field_size_limit(sys.maxsize)  # il campo Content supera il default 131072


def parse_records(csv_text):
    """Ritorna la lista di record {id, title, content, permalink} dal testo CSV.

    Strippa il BOM se presente in testa al testo (papernest export inizia con U+FEFF).
    """
    if csv_text.startswith("﻿"):
        csv_text = csv_text[1:]
    reader = csv.reader(io.StringIO(csv_text))
    rows = list(reader)
    records = []
    for row in rows[1:]:  # salta l'header
        if len(row) < 4:
            continue  # riga malformata: gestita a valle come dropped
        records.append({
            "id": row[0].strip(),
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


# --- Task 3 aggiunge qui: extract_links, build_graph, main ---
