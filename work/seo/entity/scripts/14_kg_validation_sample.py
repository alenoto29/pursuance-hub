"""
Step 14 — KG validation sample (50 rows, seed=42)
Output: entity/data/kg_validation_sample.csv
Columns: mention_id, source_url, target_entity, evidence_text,
         target_anchor_page, is_true_positive, notes
"""

import json
import csv
import random
from pathlib import Path

SEED = 42
SAMPLE_SIZE = 50
KG_PATH = Path("work/seo/entity/data/knowledge_graph_v3.json")
OUT_PATH = Path("work/seo/entity/data/kg_validation_sample.csv")


def build_anchor_map(nodes: list) -> dict:
    """entity_id -> first anchor_page"""
    return {
        n["id"]: n["anchor_pages"][0] if n.get("anchor_pages") else ""
        for n in nodes
    }


def edge_to_row(edge: dict, idx: int, anchor_map: dict) -> dict:
    if edge["edge_type"] == "LINK":
        evidence_text = edge.get("anchor", "")
        target_anchor_page = edge.get("evidence_url", "")
    else:  # MENTION
        raw = edge.get("evidence_text", "")
        # trim whitespace + cap at 200 chars
        evidence_text = raw.strip()[:200]
        entity_id = edge.get("target_entity", "")
        target_anchor_page = anchor_map.get(entity_id, "")

    return {
        "mention_id": f"KG-{idx:04d}",
        "source_url": edge.get("source_url", ""),
        "target_entity": edge.get("target_entity", ""),
        "evidence_text": evidence_text,
        "target_anchor_page": target_anchor_page,
        "is_true_positive": "",
        "notes": "",
    }


def main():
    with open(KG_PATH, encoding="utf-8") as f:
        kg = json.load(f)

    anchor_map = build_anchor_map(kg["nodes"])
    edges = [e for e in kg["edges"] if e.get("edge_type") == "MENTION"]

    rng = random.Random(SEED)
    sample = rng.sample(edges, SAMPLE_SIZE)

    rows = [edge_to_row(e, i + 1, anchor_map) for i, e in enumerate(sample)]

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "mention_id", "source_url", "target_entity", "evidence_text",
        "target_anchor_page", "is_true_positive", "notes",
    ]
    with open(OUT_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Written {len(rows)} rows → {OUT_PATH}")


if __name__ == "__main__":
    main()
