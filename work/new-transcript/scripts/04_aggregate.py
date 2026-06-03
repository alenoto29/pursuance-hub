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


def _as_list(value) -> list[str]:
    if not value:
        return []
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    text = str(value).strip()
    return [text] if text else []


def _content_fields(extraction: dict | None) -> dict:
    extraction = extraction or {}
    return {
        "main_topic": extraction.get("main_topic", ""),
        "questions_asked": _as_list(extraction.get("questions_asked")),
        "blockers": _as_list(extraction.get("blockers")),
        "info_missing": _as_list(extraction.get("info_missing")),
    }


def _call_brief_fields(brief: dict | None) -> dict:
    brief = brief or {}
    return {
        "primary_call_reason": brief.get("primary_call_reason", ""),
        "primary_call_reason_evidence": brief.get("primary_call_reason_evidence", ""),
        "conversation_stop_reason": brief.get("conversation_stop_reason", ""),
        "conversation_stop_reason_evidence": brief.get("conversation_stop_reason_evidence", ""),
        "quick_summary": brief.get("quick_summary", ""),
        "confidence": brief.get("confidence", ""),
    }


def _content_item(row: dict, kind: str, text: str) -> dict:
    return {
        "type": kind,
        "text": text,
        "row_id": row.get("row_id"),
        "esito": row.get("esito"),
        "fornitore": row.get("fornitore"),
        "url": row.get("url"),
        "sale_failure_reason": row.get("sale_failure_reason_llm"),
    }


def _build_content_opportunities(manifest: list[dict], painpoints: dict[str, dict]) -> list[dict]:
    by_url: dict[str, dict] = {}

    for row in manifest:
        url = row.get("url") or "unknown"
        bucket = by_url.setdefault(url, {
            "url": url,
            "fornitore": row.get("fornitore", "unknown"),
            "transcripts": 0,
            "convert": 0,
            "no_convert": 0,
            "lack_information": 0,
            "items": [],
        })
        bucket["transcripts"] += 1
        if row.get("esito") == "convert":
            bucket["convert"] += 1
        else:
            bucket["no_convert"] += 1
        if row.get("sale_failure_reason_llm") == "Lack of Information":
            bucket["lack_information"] += 1

        fields = _content_fields(painpoints.get(row.get("row_id")))
        for text in fields["info_missing"]:
            bucket["items"].append(_content_item(row, "info_missing", text))
        for text in fields["questions_asked"]:
            bucket["items"].append(_content_item(row, "question", text))
        for text in fields["blockers"]:
            bucket["items"].append(_content_item(row, "blocker", text))

    opportunities = []
    for bucket in by_url.values():
        row_ids = {item["row_id"] for item in bucket["items"] if item.get("row_id")}
        no_convert_items = sum(1 for item in bucket["items"] if item.get("esito") == "no_convert")
        info_missing_items = sum(1 for item in bucket["items"] if item.get("type") == "info_missing")
        question_items = sum(1 for item in bucket["items"] if item.get("type") == "question")
        blocker_items = sum(1 for item in bucket["items"] if item.get("type") == "blocker")
        bucket["content_item_count"] = len(bucket["items"])
        bucket["content_transcripts"] = len(row_ids)
        bucket["no_convert_content_items"] = no_convert_items
        bucket["info_missing_items"] = info_missing_items
        bucket["question_items"] = question_items
        bucket["blocker_items"] = blocker_items
        bucket["priority_score"] = (
            bucket["lack_information"] * 5
            + bucket["no_convert"] * 2
            + no_convert_items
            + info_missing_items * 2
            + question_items
        )
        opportunities.append(bucket)

    opportunities.sort(key=lambda item: (
        item["priority_score"],
        item["content_item_count"],
        item["no_convert"],
        item["transcripts"],
    ), reverse=True)
    return opportunities


def build_pivots(
    manifest: list[dict],
    topics: dict,
    painpoints: dict[str, dict],
    call_briefs: dict[str, dict] | None = None,
) -> dict:
    call_briefs = call_briefs or {}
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
    content_opportunities = _build_content_opportunities(manifest, painpoints)
    row_content_index = {rid: _content_fields(extraction) for rid, extraction in painpoints.items()}
    call_brief_index = {rid: _call_brief_fields(brief) for rid, brief in call_briefs.items()}
    meta["total_content_items"] = sum(item["content_item_count"] for item in content_opportunities)
    meta["total_call_briefs"] = len(call_brief_index)

    # Convert defaultdict per JSON
    return {
        "pivot_topic_x_esito": {k: dict(v) for k, v in pivot_topic_x_esito.items()},
        "pivot_topic_x_fornitore": {k: dict(v) for k, v in pivot_topic_x_fornitore.items()},
        "drill_down_painpoints": dict(drill_down_painpoints),
        "pivot_failure_reason_x_fornitore": {k: dict(v) for k, v in pivot_failure_reason_x_fornitore.items()},
        "content_opportunities": content_opportunities,
        "row_content_index": row_content_index,
        "call_brief_index": call_brief_index,
        "meta": meta,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=PROJECT_ROOT / "data" / "00_split.json")
    parser.add_argument("--painpoints-dir", type=Path, default=PROJECT_ROOT / "data" / "02_painpoints")
    parser.add_argument("--call-briefs-dir", type=Path, default=PROJECT_ROOT / "data" / "02_call_briefs")
    parser.add_argument("--topics", type=Path, default=PROJECT_ROOT / "data" / "03_topics.json")
    parser.add_argument("--out", type=Path, default=PROJECT_ROOT / "data" / "04_pivot.json")
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text())
    topics = json.loads(args.topics.read_text())
    painpoints = {}
    for f in args.painpoints_dir.glob("*.json"):
        painpoints[f.stem] = json.loads(f.read_text())
    call_briefs = {}
    if args.call_briefs_dir.exists():
        for f in args.call_briefs_dir.glob("*.json"):
            call_briefs[f.stem] = json.loads(f.read_text())

    print(
        f"Building pivots: {len(manifest)} rows, {len(topics.get('clusters', []))} clusters, "
        f"{len(painpoints)} extractions, {len(call_briefs)} call briefs"
    )
    result = build_pivots(manifest, topics, painpoints, call_briefs)

    print(f"\nMeta: {json.dumps(result['meta'], indent=2)}")
    atomic_write_json(args.out, result)
    print(f"Saved {args.out}")


if __name__ == "__main__":
    main()
