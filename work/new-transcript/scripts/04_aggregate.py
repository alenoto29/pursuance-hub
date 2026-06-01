"""Step 04: build pivots for dashboard consumption."""
from __future__ import annotations
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _lib import atomic_write_json

PROJECT_ROOT = Path(__file__).parent.parent


def build_pivots(manifest: list[dict], topics: dict, painpoints: dict[str, dict]) -> dict:
    # Index manifest by row_id
    by_id: dict[str, dict] = {r["row_id"]: r for r in manifest}

    pivot_topic_x_esito: dict[str, dict] = defaultdict(lambda: {"convert": 0, "no_convert": 0})
    pivot_topic_x_fornitore: dict[str, dict] = defaultdict(lambda: defaultdict(int))
    drill_down_painpoints: dict[str, list[dict]] = defaultdict(list)
    pivot_failure_reason_x_fornitore: dict[str, dict] = defaultdict(lambda: defaultdict(int))

    # Pivots di livello transcript: failure reason x fornitore
    for row in manifest:
        reason = row.get("sale_failure_reason_llm", "Unknown") or "Unknown"
        fornitore = row.get("fornitore", "unknown")
        pivot_failure_reason_x_fornitore[reason][fornitore] += 1

    # Pivots di livello cluster: topic x esito + topic x fornitore + drill-down
    for cluster in topics.get("clusters", []):
        label = cluster["label"]
        members = cluster.get("members") or []

        if members:
            painpoint_members = [m for m in members if m.get("kind") == "painpoint"]
            unique_rows = {m.get("row_id") for m in painpoint_members if m.get("row_id")}

            for rid in unique_rows:
                row = by_id.get(rid)
                if not row:
                    continue
                esito = row["esito"]
                fornitore = row["fornitore"]
                pivot_topic_x_esito[label][esito] += 1
                pivot_topic_x_fornitore[label][fornitore] += 1

            for member in painpoint_members:
                rid = member.get("row_id")
                row = by_id.get(rid, {})
                drill_down_painpoints[label].append({
                    "row_id": rid,
                    "text": member.get("text", ""),
                    "category": member.get("category"),
                    "evidence_span": member.get("evidence_span", ""),
                    "esito": row.get("esito"),
                    "fornitore": row.get("fornitore"),
                    "url": row.get("url"),
                })
            continue

        member_row_ids = cluster.get("members_row_ids", [])

        # row_ids unique che appartengono al cluster
        unique_rows = set(member_row_ids)

        for rid in unique_rows:
            row = by_id.get(rid)
            if not row:
                continue
            esito = row["esito"]
            fornitore = row["fornitore"]
            pivot_topic_x_esito[label][esito] += 1
            pivot_topic_x_fornitore[label][fornitore] += 1

        # drill-down: lista painpoint testuali con evidence
        for rid in unique_rows:
            ext = painpoints.get(rid)
            if not ext:
                continue
            row = by_id.get(rid, {})
            for pp in ext.get("painpoints", []):
                drill_down_painpoints[label].append({
                    "row_id": rid,
                    "text": pp.get("text", ""),
                    "category": pp.get("category"),
                    "evidence_span": pp.get("evidence_span", ""),
                    "esito": row.get("esito"),
                    "fornitore": row.get("fornitore"),
                    "url": row.get("url"),
                })

    meta = {
        "total_transcripts": len(manifest),
        "total_convert": sum(1 for r in manifest if r["esito"] == "convert"),
        "total_no_convert": sum(1 for r in manifest if r["esito"] == "no_convert"),
        "total_painpoints": sum(len(p.get("painpoints", [])) for p in painpoints.values()),
        "total_topics": len(topics.get("clusters", [])),
        "fornitori": sorted({r["fornitore"] for r in manifest}),
    }

    # Convert defaultdict per JSON
    return {
        "pivot_topic_x_esito": {k: dict(v) for k, v in pivot_topic_x_esito.items()},
        "pivot_topic_x_fornitore": {k: dict(v) for k, v in pivot_topic_x_fornitore.items()},
        "drill_down_painpoints": dict(drill_down_painpoints),
        "pivot_failure_reason_x_fornitore": {k: dict(v) for k, v in pivot_failure_reason_x_fornitore.items()},
        "meta": meta,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=PROJECT_ROOT / "data" / "00_split.json")
    parser.add_argument("--painpoints-dir", type=Path, default=PROJECT_ROOT / "data" / "02_painpoints")
    parser.add_argument("--topics", type=Path, default=PROJECT_ROOT / "data" / "03_topics.json")
    parser.add_argument("--out", type=Path, default=PROJECT_ROOT / "data" / "04_pivot.json")
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text())
    topics = json.loads(args.topics.read_text())
    painpoints = {}
    for f in args.painpoints_dir.glob("*.json"):
        painpoints[f.stem] = json.loads(f.read_text())

    print(f"Building pivots: {len(manifest)} rows, {len(topics.get('clusters', []))} clusters, {len(painpoints)} extractions")
    result = build_pivots(manifest, topics, painpoints)

    print(f"\nMeta: {json.dumps(result['meta'], indent=2)}")
    atomic_write_json(args.out, result)
    print(f"Saved {args.out}")


if __name__ == "__main__":
    main()
