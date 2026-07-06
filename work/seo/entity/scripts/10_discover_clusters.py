import sqlite3
import json
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "export/sf/2026-05-26/sf.db"
OUT_PATH = Path(__file__).parent.parent / "data/cluster_taxonomy_v3.json"
SNAPSHOT = "2026-05-26"
BASE = "https://www.papernest.it/"

LUCE_GAS_SUBS = {
    "bolletta", "business", "climatizzazione", "compara", "condominio",
    "contatore", "cucina-induzione", "distributori", "elettrodomestici",
    "fornitori-energia-elettrica", "gestori-luce-gas", "guida",
    "mercato-energetico", "operazioni", "riscaldamento", "trasloco",
}


def get_cluster(url):
    path = url[len(BASE):].rstrip("/")
    if not path:
        return "_root", None
    parts = path.split("/")
    top = parts[0]
    if top == "luce-gas":
        sub = parts[1] if len(parts) >= 2 else None
        if sub and sub in LUCE_GAS_SUBS:
            return "luce-gas", sub
        return "luce-gas", "_root"
    return top, None


conn = sqlite3.connect(DB_PATH)
rows = conn.execute(
    "SELECT url FROM pages WHERE is_papernest=1 AND status_code=200"
).fetchall()
conn.close()

total_pages = len(rows)
counts = {}
for (url,) in rows:
    key = get_cluster(url)
    counts[key] = counts.get(key, 0) + 1

clusters = []
for (top, sub), count in sorted(counts.items()):
    cid = f"{top}/{sub}" if sub else top
    clusters.append({"id": cid, "top": top, "sub": sub, "page_count": count})

computed_total = sum(c["page_count"] for c in clusters)
assert computed_total == total_pages, (
    f"Count mismatch: clusters sum {computed_total} != total_pages {total_pages}"
)

OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(json.dumps(
    {"snapshot": SNAPSHOT, "total_pages": total_pages, "clusters": clusters},
    indent=2, ensure_ascii=False,
))
print(f"OK — {len(clusters)} clusters, {total_pages} total pages -> {OUT_PATH}")
