#!/usr/bin/env python3
"""Print a small, targeted sample from the Papernest Gold examples workbook."""

from __future__ import annotations

import argparse
from pathlib import Path

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parents[1]
WORKBOOK = ROOT / "references" / "papernest-gold-italian-examples.xlsx"


def clip(value: object, limit: int) -> str:
    text = "" if value is None else str(value)
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    return text[:limit].rstrip() + "..."


def row_dict(headers: list[str], row: tuple[object, ...]) -> dict[str, object]:
    return {headers[index]: row[index] if index < len(row) else "" for index in range(len(headers))}


def print_general(limit: int, chars: int) -> None:
    wb = load_workbook(WORKBOOK, read_only=True, data_only=True)
    ws = wb["gold_examples"]
    rows = ws.iter_rows(values_only=True)
    headers = [str(value) for value in next(rows)]
    for count, row in enumerate(rows, start=1):
        if count > limit:
            break
        item = row_dict(headers, row)
        print(f"## {count}. {item.get('cluster', '')} — {item.get('url', '')}")
        print(f"Intro: {clip(item.get('html_intro', ''), chars)}")
        print(f"Body: {clip(item.get('html_body', ''), chars)}")
        print()


def print_numero_verde(limit: int, chars: int) -> None:
    wb = load_workbook(WORKBOOK, read_only=True, data_only=True)
    ws = wb["numero_verde_examples"]
    rows = ws.iter_rows(values_only=True)
    headers = [str(value) for value in next(rows)]
    for count, row in enumerate(rows, start=1):
        if count > limit:
            break
        item = row_dict(headers, row)
        print(f"## {item.get('order', count)}. {item.get('label', '')}")
        print(f"Title: {item.get('title', '')}")
        print(f"URL: {item.get('target_url', '')}")
        print(f"Intro: {clip(item.get('html_intro_excerpt', ''), chars)}")
        print(f"Body: {clip(item.get('html_body_excerpt', ''), chars)}")
        print()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--type", choices=["general", "numero_verde"], default="general")
    parser.add_argument("--limit", type=int, default=3)
    parser.add_argument("--chars", type=int, default=900)
    args = parser.parse_args()

    if not WORKBOOK.exists():
        raise SystemExit(f"Workbook not found: {WORKBOOK}")

    if args.type == "numero_verde":
        print_numero_verde(args.limit, args.chars)
    else:
        print_general(args.limit, args.chars)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
