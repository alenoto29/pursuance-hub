"""Step 05: genera dashboard.html standalone, embed pivot JSON."""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _lib import atomic_write_text

PROJECT_ROOT = Path(__file__).parent.parent


def _norm_text(text: str) -> str:
    return re.sub(r"[^\w]+", " ", text.lower()).strip()


def _tokens(text: str) -> list[str]:
    return re.findall(r"[\w]{3,}", text.lower())


def _approx_match(transcript: str, evidence: str) -> bool:
    evidence_tokens = set(_tokens(evidence))
    if len(evidence_tokens) < 3:
        return False
    for line in transcript.splitlines():
        line_tokens = set(_tokens(line))
        overlap = len(evidence_tokens & line_tokens)
        if overlap >= 3 and overlap / max(1, len(evidence_tokens)) >= 0.35:
            return True
    return False


def evidence_match_status(transcript: str, evidence: str) -> str:
    evidence = (evidence or "").strip()
    if not evidence:
        return "missing"
    if evidence in transcript:
        return "exact"
    if evidence.lower() in transcript.lower():
        return "case"
    normalized_evidence = _norm_text(evidence)
    if normalized_evidence and normalized_evidence in _norm_text(transcript):
        return "normalized"
    if _approx_match(transcript, evidence):
        return "approx"
    return "not_found"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pivot", type=Path, default=PROJECT_ROOT / "data" / "04_pivot.json")
    parser.add_argument("--manifest", type=Path, default=PROJECT_ROOT / "data" / "00_split.json")
    parser.add_argument("--cleaned-dir", type=Path, default=PROJECT_ROOT / "data" / "01_cleaned")
    parser.add_argument("--painpoints-dir", type=Path, default=PROJECT_ROOT / "data" / "02_painpoints")
    parser.add_argument("--template", type=Path,
                        default=Path(__file__).parent / "templates" / "dashboard.html.tpl")
    parser.add_argument("--out", type=Path, default=PROJECT_ROOT / "output" / "dashboard.html")
    args = parser.parse_args()

    pivot_data = json.loads(args.pivot.read_text(encoding="utf-8"))
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    template = args.template.read_text(encoding="utf-8")

    row_ids_with_painpoints = set()
    for items in pivot_data.get("drill_down_painpoints", {}).values():
        for item in items:
            row_id = item.get("row_id")
            if row_id:
                row_ids_with_painpoints.add(row_id)

    transcripts = {}
    for row_id in row_ids_with_painpoints:
        cleaned_path = args.cleaned_dir / f"{row_id}.txt"
        if cleaned_path.exists():
            transcripts[row_id] = cleaned_path.read_text(encoding="utf-8")

    quality = {
        "cleaned_count": len(list(args.cleaned_dir.glob("*.txt"))),
        "analysis_count": 0,
        "empty_painpoint_files": 0,
        "evidence": {"exact": 0, "case": 0, "normalized": 0, "approx": 0, "not_found": 0, "missing": 0},
        "transcripts_embedded": len(transcripts),
    }
    for painpoint_file in args.painpoints_dir.glob("*.json"):
        quality["analysis_count"] += 1
        extraction = json.loads(painpoint_file.read_text(encoding="utf-8"))
        painpoints = extraction.get("painpoints", [])
        if not painpoints:
            quality["empty_painpoint_files"] += 1
        transcript = transcripts.get(painpoint_file.stem)
        if transcript is None:
            cleaned_path = args.cleaned_dir / f"{painpoint_file.stem}.txt"
            transcript = cleaned_path.read_text(encoding="utf-8") if cleaned_path.exists() else ""
        for painpoint in painpoints:
            status = evidence_match_status(transcript, painpoint.get("evidence_span", ""))
            quality["evidence"][status] += 1

    pivot_data["row_index"] = {row["row_id"]: row for row in manifest}
    pivot_data["transcripts"] = transcripts
    pivot_data["quality"] = quality

    # iniezione JSON inline
    json_str = json.dumps(pivot_data, ensure_ascii=False, separators=(",", ":"))
    html = template.replace("__DATA_JSON__", json_str)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(args.out, html)

    print(f"Dashboard saved: {args.out}")
    print(f"  size: {args.out.stat().st_size / 1024:.1f} KB")
    print(f"Open: open {args.out}")


if __name__ == "__main__":
    main()
