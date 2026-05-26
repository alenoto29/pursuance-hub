"""
Step 2.2 — KG Entity v3
Input:  entity/data/entity_catalog_v3.json
        entity/export/sf/2026-05-26/sf.db
        entity/export/nrj-0-export-*.csv  (CMS body text)
Output: entity/data/knowledge_graph_v3.json
"""
import csv
import json
import re
import sqlite3
from pathlib import Path

csv.field_size_limit(10_000_000)

BASE = Path(__file__).resolve().parents[1]
SF_DB = BASE / "export/sf/2026-05-26/sf.db"
DATA = BASE / "data"
CATALOG_PATH = DATA / "entity_catalog_v3.json"
OUT = DATA / "knowledge_graph_v3.json"
SNAPSHOT = "2026-05-26"

CMS_CSV = next(BASE.glob("export/nrj-0-export-*.csv"))

TAG_RE = re.compile(r"<[^>]+>")
WS_RE  = re.compile(r"\s+")


def strip_html(html) -> str:
    if not html:
        return ""
    text = TAG_RE.sub(" ", str(html))
    return WS_RE.sub(" ", text).strip()


def normalize_url(url) -> str:
    if not url:
        return ""
    url = str(url).strip()
    if url and not url.endswith("/"):
        url += "/"
    return url


def compile_entity_patterns(entities: list) -> list[tuple]:
    """Return list of (entity_id, compiled_re) with aliases sorted longest-first."""
    result = []
    for ent in entities:
        aliases = sorted(ent["aliases"], key=len, reverse=True)
        escaped = [re.escape(a) for a in aliases]
        pattern = re.compile(
            r"(?<!\w)(?:" + "|".join(escaped) + r")(?!\w)",
            re.IGNORECASE,
        )
        result.append((ent["id"], pattern))
    return result


def build_link_edges(cur: sqlite3.Cursor, anchor_set: dict) -> list[dict]:
    """anchor_set: {normalized_url -> entity_id}. Content links only — excludes Footer/Navigation/Header boilerplate."""
    edges = []
    seen: set[tuple] = set()
    cur.execute("SELECT source, target, anchor FROM inlinks WHERE link_position = 'Content'")
    for source, target, anchor in cur.fetchall():
        norm_target = normalize_url(target)
        entity_id = anchor_set.get(norm_target)
        if not entity_id:
            continue
        norm_source = normalize_url(source)
        key = (norm_source, entity_id)
        if key in seen:
            continue
        seen.add(key)
        edges.append({
            "source_url": norm_source,
            "target_entity": entity_id,
            "edge_type": "LINK",
            "evidence_url": target,
            "anchor": anchor or "",
            "source": "sf_crawl",
        })
    return edges


def build_mention_edges(
    cms_csv: Path,
    patterns: list[tuple],
    link_set: set,
) -> list[dict]:
    """link_set: {(normalized_permalink, entity_id)} — skip if already LINK."""
    edges = []
    with open(cms_csv, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            permalink = normalize_url(row.get("Permalink", ""))
            content_html = row.get("Content", "")
            text = strip_html(content_html)
            if not text:
                continue
            for entity_id, pattern in patterns:
                if (permalink, entity_id) in link_set:
                    continue
                m = pattern.search(text)
                if not m:
                    continue
                start = max(0, m.start() - 50)
                end   = min(len(text), m.end() + 50)
                snippet = text[start:end].strip()
                edges.append({
                    "source_url": permalink,
                    "target_entity": entity_id,
                    "edge_type": "MENTION",
                    "evidence_text": snippet,
                    "source": "cms_body_text",
                    "confidence": None,
                })
    return edges


def main():
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    fornitori = catalog["fornitori"]
    concetti  = catalog["concetti"]
    all_entities = fornitori + [
        {"id": c["id"], "aliases": c["aliases"], "anchor_pages": c["anchor_pages"]}
        for c in concetti
    ]

    # Build anchor_page → entity_id lookup
    anchor_lookup: dict[str, str] = {}
    for ent in all_entities:
        for page in ent.get("anchor_pages", []):
            anchor_lookup[normalize_url(page)] = ent["id"]

    conn = sqlite3.connect(SF_DB)
    cur = conn.cursor()
    link_edges = build_link_edges(cur, anchor_lookup)
    conn.close()

    # Build LINK set for deduplication: (normalized_source, entity_id)
    link_set = {(e["source_url"], e["target_entity"]) for e in link_edges}

    # Compile patterns for all entities
    patterns = compile_entity_patterns(all_entities)

    mention_edges = build_mention_edges(CMS_CSV, patterns, link_set)

    # Build nodes
    nodes = []
    for ent in fornitori:
        nodes.append({
            "id": ent["id"],
            "type": "fornitore",
            "anchor_pages": ent["anchor_pages"],
        })
    for ent in concetti:
        nodes.append({
            "id": ent["id"],
            "type": "concetto",
            "anchor_pages": ent["anchor_pages"],
        })

    kg = {
        "snapshot": SNAPSHOT,
        "nodes": nodes,
        "edges": link_edges + mention_edges,
    }
    OUT.write_text(json.dumps(kg, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Written: {OUT}")
    print(f"  nodes:         {len(nodes)}")
    print(f"  LINK edges:    {len(link_edges)}")
    print(f"  MENTION edges: {len(mention_edges)}")

    # Top 5 by LINK count
    link_counts: dict[str, int] = {}
    for e in link_edges:
        link_counts[e["target_entity"]] = link_counts.get(e["target_entity"], 0) + 1
    print("\n  Top 5 by LINK count:")
    for eid, cnt in sorted(link_counts.items(), key=lambda x: -x[1])[:5]:
        print(f"    {eid}: {cnt}")

    # Top 5 by MENTION count
    mention_counts: dict[str, int] = {}
    for e in mention_edges:
        mention_counts[e["target_entity"]] = mention_counts.get(e["target_entity"], 0) + 1
    print("\n  Top 5 by MENTION count:")
    for eid, cnt in sorted(mention_counts.items(), key=lambda x: -x[1])[:5]:
        print(f"    {eid}: {cnt}")


if __name__ == "__main__":
    main()
