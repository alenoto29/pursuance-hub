"""Step 05: genera dashboard.html standalone, embed pivot JSON."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _lib import atomic_write_text

PROJECT_ROOT = Path(__file__).parent.parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pivot", type=Path, default=PROJECT_ROOT / "data" / "04_pivot.json")
    parser.add_argument("--manifest", type=Path, default=PROJECT_ROOT / "data" / "00_split.json")
    parser.add_argument("--cleaned-dir", type=Path, default=PROJECT_ROOT / "data" / "01_cleaned")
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

    pivot_data["row_index"] = {row["row_id"]: row for row in manifest}
    pivot_data["transcripts"] = transcripts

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
