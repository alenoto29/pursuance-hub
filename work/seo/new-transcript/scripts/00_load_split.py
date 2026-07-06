"""Load CSV + split convert/no_convert + dump raw transcripts file-per-row_id."""
from __future__ import annotations
import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _lib import parse_fornitore_from_url, make_row_id, atomic_write_text


CONVERT_THRESHOLD = 0.75


def run(csv_path: Path, manifest_out: Path, raw_dir: Path) -> dict:
    """Esegue load + split. Ritorna stats dict."""
    csv.field_size_limit(1000000000)
    raw_dir.mkdir(parents=True, exist_ok=True)

    manifest = []
    seen_ids: set[str] = set()

    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            transcript = row["transcript"]
            url = row["url"]
            row_id = make_row_id(transcript, url)

            if row_id in seen_ids:
                # collision (improbabile ma possibile) → suffix
                base = row_id
                i = 1
                while f"{base}-{i}" in seen_ids:
                    i += 1
                row_id = f"{base}-{i}"
            seen_ids.add(row_id)

            try:
                client_e = float(row["client_e"])
            except (ValueError, TypeError):
                client_e = 0.0

            esito = "convert" if client_e > CONVERT_THRESHOLD else "no_convert"
            fornitore = parse_fornitore_from_url(url)

            manifest.append({
                "row_id": row_id,
                "esito": esito,
                "url": url,
                "fornitore": fornitore,
                "client_need_llm": row.get("client_need_llm", ""),
                "mover_switcher_llm": row.get("mover_switcher_llm", ""),
                "sale_failure_reason_llm": row.get("sale_failure_reason_llm", ""),
                "client_e": client_e,
                "transcript_len": len(transcript),
            })

            atomic_write_text(raw_dir / f"{row_id}.txt", transcript)

    atomic_write_text(manifest_out, json.dumps(manifest, ensure_ascii=False, indent=2))

    stats = {
        "total": len(manifest),
        "convert": sum(1 for r in manifest if r["esito"] == "convert"),
        "no_convert": sum(1 for r in manifest if r["esito"] == "no_convert"),
        "fornitori_unique": len({r["fornitore"] for r in manifest}),
        "fornitore_unknown_count": sum(1 for r in manifest if r["fornitore"] == "unknown"),
    }
    return stats


def main():
    project_root = Path(__file__).parent.parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", type=Path,
                        default=project_root / "INPUT" / "Copy of results-20260527-150601 - results-20260527-150601.csv")
    parser.add_argument("--manifest", type=Path,
                        default=project_root / "data" / "00_split.json")
    parser.add_argument("--raw-dir", type=Path,
                        default=project_root / "data" / "00_raw_transcripts")
    args = parser.parse_args()

    print(f"Loading {args.csv}")
    stats = run(args.csv, args.manifest, args.raw_dir)

    print(f"\nStats:")
    print(f"  total:               {stats['total']}")
    print(f"  convert:             {stats['convert']}")
    print(f"  no_convert:          {stats['no_convert']}")
    print(f"  fornitori unique:    {stats['fornitori_unique']}")
    print(f"  fornitore unknown:   {stats['fornitore_unknown_count']}")
    print(f"\nManifest: {args.manifest}")
    print(f"Raw transcripts: {args.raw_dir}")


if __name__ == "__main__":
    main()
