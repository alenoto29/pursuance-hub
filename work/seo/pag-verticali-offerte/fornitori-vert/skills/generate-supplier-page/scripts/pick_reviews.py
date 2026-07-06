#!/usr/bin/env python3
"""P3 — pick_reviews.py.

Filter `processed_data/fornitori_recensioni.xlsx` (or compatible) by fornitore,
balance per platform, output JSON for the supplier page reviews carousel.

Source schema (per-fornitore sheet):
  TEXT | AUTHOR | PLATFORM | SOURCE_URL | SOURCE_CONTEXT | ORIGIN

NO sentiment column → balance per platform instead (max-per-platform quota).
Allowed platforms: reddit, youtube, x, facebook (Trustpilot excluded by rule).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import openpyxl

ALLOWED_PLATFORMS = {"reddit", "youtube", "x", "facebook"}
PLATFORM_QUOTA = {"reddit": 4, "youtube": 3, "x": 2, "facebook": 2}


def _norm(s):
    return (s or "").strip().lower()


def _find_sheet(wb, fornitore):
    target = fornitore.lower().strip()
    for name in wb.sheetnames:
        if name.lower().strip() == target:
            return wb[name]
    return None


def _load_sheet_rows(ws):
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return []
    header = [(_norm(h)) for h in rows[0]]
    idx = {h: i for i, h in enumerate(header)}
    needed = ["text", "author", "platform", "source_url"]
    for n in needed:
        if n not in idx:
            return []
    out = []
    for row in rows[1:]:
        if not row:
            continue
        text = row[idx["text"]]
        if not text or not str(text).strip():
            continue
        platform = _norm(row[idx["platform"]])
        if platform not in ALLOWED_PLATFORMS:
            continue
        out.append({
            "verbatim": str(text).strip(),
            "author": (row[idx["author"]] or "").strip() if row[idx["author"]] else None,
            "platform": platform,
            "url": row[idx["source_url"]] or None,
        })
    return out


def pick(source_path, fornitore, max_n=10):
    wb = openpyxl.load_workbook(source_path, read_only=True, data_only=True)
    ws = _find_sheet(wb, fornitore)
    if ws is None:
        return {"fornitore": fornitore.lower(), "total": 0, "reviews": []}
    rows = _load_sheet_rows(ws)
    for r in rows:
        r["fornitore"] = fornitore.lower()

    by_platform = {p: [] for p in ALLOWED_PLATFORMS}
    for r in rows:
        by_platform[r["platform"]].append(r)

    picked = []
    for p, quota in PLATFORM_QUOTA.items():
        picked.extend(by_platform[p][:quota])

    if len(picked) < max_n:
        already = {(r["verbatim"], r["platform"]) for r in picked}
        for p in ALLOWED_PLATFORMS:
            for r in by_platform[p]:
                key = (r["verbatim"], r["platform"])
                if key not in already and len(picked) < max_n:
                    picked.append(r)
                    already.add(key)
    picked = picked[:max_n]
    return {"fornitore": fornitore.lower(), "total": len(picked), "reviews": picked}


def main():
    ap = argparse.ArgumentParser(description="P3 pick_reviews — filter MAIN by fornitore + balance platform")
    ap.add_argument("--source", required=True, help="Path to fornitori_recensioni.xlsx (multi-sheet)")
    ap.add_argument("--fornitore", required=True, help="Fornitore slug (matches sheet name case-insensitive)")
    ap.add_argument("--max", type=int, default=10, help="Max reviews to output")
    ap.add_argument("--out", required=True, help="Output JSON path")
    args = ap.parse_args()

    src = Path(args.source)
    if not src.is_file():
        print(f"ERROR: source not found: {src}", file=sys.stderr)
        sys.exit(1)

    data = pick(src, args.fornitore, args.max)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    print(f"Picked {data['total']} reviews for {args.fornitore} → {out}")


if __name__ == "__main__":
    main()
