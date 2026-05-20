"""Step 01b — knowledge graph cross-cluster (Phase 1 statico).

Estrae entità (Fornitori + Concetti energia) e le collega alle pagine via due segnali:
- LINK    : edge body URL→URL (riusa graph_v2.json, hard signal).
- MENTION : occorrenza alias dell'entità nel body HTML della pagina (soft signal, count).

Phase 1 = catalogo chiuso (deterministico, zero costo LLM).
Phase 2 (notturna, separata) estenderà con open-set NER via DeepSeek batch.

Input:
  data/graph_v2.json
  data/fornitori_map_v2.json
  data/fornitori_aliases_overrides.yaml
  data/concetti_aliases.yaml
  export/export 14_5 - Sheet1.csv

Output:
  data/knowledge_graph_v2.json
"""
import csv
import datetime
import io
import pathlib
import re
import sys
from collections import Counter

import yaml
from bs4 import BeautifulSoup

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import load_json, normalize_url, save_json

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
EXPORT_CSV = ENTITY_DIR / "export" / "export 14_5 - Sheet1.csv"
FORN_OVERRIDES = DATA_DIR / "fornitori_aliases_overrides.yaml"
CONCETTI_YAML = DATA_DIR / "concetti_aliases.yaml"

csv.field_size_limit(sys.maxsize)

MIN_MENTION_COUNT = 2  # filtra passaggi singoli (vedi grilling Q6)


def parse_records(csv_text):
    """Stessa logica di 00_parse_export.parse_records (inline per evitare import digit)."""
    if csv_text.startswith("﻿"):
        csv_text = csv_text[1:]
    reader = csv.reader(io.StringIO(csv_text))
    rows = list(reader)
    if not rows:
        return []
    header = [h.strip().lower() for h in rows[0]]
    col_idx = {name: i for i, name in enumerate(header) if name}
    required = ("id", "content", "permalink")
    missing = [c for c in required if c not in col_idx]
    if missing:
        raise ValueError(f"CSV header senza colonne richieste: {missing}")
    i_id = col_idx["id"]
    i_content = col_idx["content"]
    i_permalink = col_idx["permalink"]
    records = []
    max_idx = max(i_id, i_content, i_permalink)
    for row in rows[1:]:
        if len(row) <= max_idx:
            continue
        records.append({
            "id": row[i_id].strip(),
            "content": row[i_content],
            "permalink": row[i_permalink].strip(),
        })
    return records


def html_to_text(html):
    """Strip HTML/CSS/JS, return plain text with single-space separators."""
    if not html:
        return ""
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    return soup.get_text(" ", strip=True)


def _title_case_slug(slug):
    """Auto-derive display label dallo slug: split `-`, title case con eccezioni acronimi."""
    parts = slug.split("-")
    out = []
    for p in parts:
        if re.fullmatch(r"[a-z]\d[a-z\d]*", p):  # es. "a2a", "s4"
            out.append(p.upper())
        else:
            out.append(p[:1].upper() + p[1:])
    return " ".join(out)


def build_fornitore_entities(fornitori_map, overrides):
    """Per ogni madre del cluster fornitori → entity con aliases.

    Default alias = title-case dello slug. Override yaml sostituisce/estende.
    """
    entities = []
    for f in fornitori_map["fornitori"]:
        slug = f["fornitore"]
        if slug in overrides:
            aliases = list(overrides[slug])
        else:
            aliases = [_title_case_slug(slug)]
        label = aliases[0]
        # Trova URL madre dal nodes array
        madre_url = next(
            (n["url"] for n in fornitori_map["nodes"]
             if n["role"] == "madre" and n["fornitore"] == slug),
            None,
        )
        entities.append({
            "id": f"ent_fornitore_{slug}",
            "type": "fornitore",
            "slug": slug,
            "label": label,
            "aliases": aliases,
            "url": madre_url,
            "page_id": f["madre_id"],
        })
    return entities


def build_concetto_entities(concetti_yaml):
    entities = []
    for slug, aliases in concetti_yaml.items():
        entities.append({
            "id": f"ent_concetto_{slug}",
            "type": "concetto",
            "slug": slug,
            "label": slug.replace("-", " "),
            "aliases": list(aliases),
            "url": None,
            "page_id": None,
        })
    return entities


def build_alias_index(entities):
    """Ritorna (master_regex, alias_lower_to_eid).

    First-wins su collision (warning a stderr). Alternation longest-first per
    far vincere alias più lunghi su quelli più corti in match overlap.
    """
    alias_to_eid = {}
    collisions = []
    for e in entities:
        for alias in sorted(e["aliases"], key=lambda a: -len(a)):
            key = alias.lower()
            if key in alias_to_eid and alias_to_eid[key] != e["id"]:
                collisions.append((alias, alias_to_eid[key], e["id"]))
                continue
            alias_to_eid[key] = e["id"]
    if collisions:
        print(f"  WARNING: {len(collisions)} alias-collision (first-wins):", file=sys.stderr)
        for a, won, lost in collisions[:5]:
            print(f"    '{a}' -> {won} (ignorato {lost})", file=sys.stderr)
    # Master regex con alternation longest-first
    aliases_sorted = sorted(alias_to_eid.keys(), key=lambda a: -len(a))
    if not aliases_sorted:
        return None, alias_to_eid
    pattern = r"\b(" + "|".join(re.escape(a) for a in aliases_sorted) + r")\b"
    master_re = re.compile(pattern, re.IGNORECASE)
    return master_re, alias_to_eid


def count_mentions(text, master_re, alias_to_eid):
    """Ritorna Counter {entity_id: count} con conteggio non-overlapping (re default)."""
    counts = Counter()
    if master_re is None or not text:
        return counts
    for m in master_re.finditer(text):
        eid = alias_to_eid.get(m.group(1).lower())
        if eid:
            counts[eid] += 1
    return counts


def build_link_edges(graph_v2, fornitore_entities, page_ids_in_inventory):
    """LINK edges: per ogni edge body verso una madre-fornitore, emit (from_id, entity_id)."""
    page_to_eid = {e["page_id"]: e["id"] for e in fornitore_entities if e["page_id"] is not None}
    edges = []
    seen = set()
    for e in graph_v2["edges"]:
        eid = page_to_eid.get(e["to_id"])
        if eid is None:
            continue
        key = (e["from_id"], eid)
        if key in seen:
            continue
        seen.add(key)
        if e["from_id"] not in page_ids_in_inventory:
            continue
        edges.append({
            "page_id": e["from_id"],
            "entity_id": eid,
            "signal": "link",
            "count": 1,
        })
    return edges


def build_mention_edges(records, entities, min_count=MIN_MENTION_COUNT):
    """MENTION edges: per ogni pagina × entity, count alias matches nel body text."""
    master_re, alias_to_eid = build_alias_index(entities)
    edges = []
    for rec in records:
        page_id = rec["id"]
        text = html_to_text(rec["content"])
        counts = count_mentions(text, master_re, alias_to_eid)
        for eid, c in counts.items():
            if c < min_count:
                continue
            edges.append({
                "page_id": page_id,
                "entity_id": eid,
                "signal": "mention",
                "count": c,
            })
    return edges


def main():
    print("Step 01b — knowledge graph (Phase 1)")
    for required in (
        DATA_DIR / "graph_v2.json",
        DATA_DIR / "fornitori_map_v2.json",
        FORN_OVERRIDES,
        CONCETTI_YAML,
        EXPORT_CSV,
    ):
        if not required.exists():
            print(f"ERRORE: {required} mancante.", file=sys.stderr)
            sys.exit(1)

    graph_v2 = load_json(DATA_DIR / "graph_v2.json")
    fornitori_map = load_json(DATA_DIR / "fornitori_map_v2.json")
    overrides = yaml.safe_load(FORN_OVERRIDES.read_text(encoding="utf-8")) or {}
    concetti_yaml = yaml.safe_load(CONCETTI_YAML.read_text(encoding="utf-8")) or {}
    csv_text = EXPORT_CSV.read_text(encoding="utf-8", errors="strict")
    records = parse_records(csv_text)

    page_ids_in_inventory = {n["id"] for n in graph_v2["nodes"]}
    # Filtra records a pagine che sono nell'inventory (drop root anomaly + robots).
    records_filtered = [r for r in records if r["id"] in page_ids_in_inventory]

    fornitore_entities = build_fornitore_entities(fornitori_map, overrides)
    concetto_entities = build_concetto_entities(concetti_yaml)
    entities = fornitore_entities + concetto_entities

    link_edges = build_link_edges(graph_v2, fornitore_entities, page_ids_in_inventory)
    mention_edges = build_mention_edges(records_filtered, entities)

    meta = {
        "run_date": datetime.date.today().isoformat(),
        "phase": 1,
        "phase_description": "static catalogs (fornitori + concetti)",
        "n_entities": len(entities),
        "n_entities_fornitori": len(fornitore_entities),
        "n_entities_concetti": len(concetto_entities),
        "n_pages": len(records_filtered),
        "n_link_edges": len(link_edges),
        "n_mention_edges": len(mention_edges),
        "min_mention_count": MIN_MENTION_COUNT,
    }
    out = {"meta": meta, "entities": entities, "edges": link_edges + mention_edges}
    save_json(DATA_DIR / "knowledge_graph_v2.json", out)
    print(f"  entità: {len(entities)} ({len(fornitore_entities)} fornitori + "
          f"{len(concetto_entities)} concetti)")
    print(f"  edge: {len(link_edges)} LINK + {len(mention_edges)} MENTION "
          f"(min_count={MIN_MENTION_COUNT})")
    print("  -> data/knowledge_graph_v2.json")


if __name__ == "__main__":
    main()
