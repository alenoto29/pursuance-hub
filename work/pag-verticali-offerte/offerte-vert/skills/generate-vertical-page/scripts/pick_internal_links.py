#!/usr/bin/env python3
"""Step 3 helper — pick internal links from work/internal-linking-database.md.

Goals:
- Select >=N internal links relevant to (commodity, tariffa).
- Enforce no-overlap across the 5 pages (max 30% overlap).
- Deterministic: same (commodity, tariffa) + state -> same picks.
- Output JSON: [{anchor, href}] for step 3 assemble to inject into blocks.

State file (state/links_used.json):
{
  "luce_fisso":     ["https://www.papernest.it/...", ...],
  "luce_variabile": [...],
  "gas_fisso":      [...],
  ...
}
Overlap cross-combo computed against union of other combos' lists.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

COMMODITY_KEYWORDS = {
    "luce": {"luce", "kwh", "elettric", "energia elettrica", "pun", "bolletta luce"},
    "gas": {"gas", "smc", "metano", "psv", "bolletta gas"},
    "luce-gas": {"luce", "gas", "kwh", "smc", "pun", "psv", "bolletta luce", "bolletta gas", "dual"},
}

TARIFFA_KEYWORDS = {
    "fisso": {"fisso", "bloccato", "stabilit", "certezza"},
    "variabile": {"variabile", "indicizzat", "mercato libero", "pun", "psv"},
}


def parse_db(path: Path) -> list[dict]:
    """Parse internal-linking-database.md into list of {url, title, anchors}."""
    text = path.read_text(encoding="utf-8")
    entries = []
    blocks = re.split(r"^### ", text, flags=re.MULTILINE)
    for block in blocks[1:]:
        lines = block.splitlines()
        title = lines[0].strip() if lines else ""
        url_match = re.search(r"\*\*URL:\*\*\s*`([^`]+)`", block)
        url = url_match.group(1).strip() if url_match else None
        anchors = []
        for line in lines:
            m = re.match(r"\s*-\s*`([^`]+)`", line)
            if m:
                anchors.append(m.group(1).strip())
        if url and title:
            entries.append({"url": url, "title": title, "anchors": anchors})
    return entries


def score_entry(entry: dict, commodity: str, tariffa: str) -> float:
    """Score entry relevance vs commodity+tariffa. Higher = more relevant."""
    text = (entry["title"] + " " + " ".join(entry["anchors"])).lower()
    score = 0.0
    for kw in COMMODITY_KEYWORDS.get(commodity, set()):
        if kw in text:
            score += 1.0
    for kw in TARIFFA_KEYWORDS.get(tariffa, set()):
        if kw in text:
            score += 0.6
    path_segments = entry["url"].count("/")
    score += max(0.0, 0.3 - 0.05 * path_segments)
    return score


def pick(
    entries: list[dict],
    commodity: str,
    tariffa: str,
    used_by_others: set[str],
    min_count: int,
    max_overlap_ratio: float,
) -> list[dict]:
    """Pick >=min_count entries, sorted by score, with overlap <=max_overlap_ratio."""
    scored = sorted(
        ((score_entry(e, commodity, tariffa), e) for e in entries),
        key=lambda x: x[0],
        reverse=True,
    )
    picks: list[dict] = []
    overlapping: list[dict] = []
    for s, e in scored:
        if s <= 0:
            break
        if e["url"] in used_by_others:
            overlapping.append(e)
            continue
        picks.append(e)
        if len(picks) >= min_count * 2:
            break
    max_overlap = int(min_count * max_overlap_ratio)
    for e in overlapping:
        if len(picks) >= min_count and sum(
            1 for p in picks if p["url"] in used_by_others
        ) >= max_overlap:
            break
        picks.append(e)
    picks = picks[:min_count * 2]
    seed = hashlib.sha256(f"{commodity}_{tariffa}".encode()).hexdigest()
    rnd = int(seed[:8], 16)
    return picks[rnd % max(1, len(picks) - min_count) : rnd % max(1, len(picks) - min_count) + min_count]


def load_state(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def save_state(path: Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--commodity", required=True, choices=["luce", "gas", "luce-gas"])
    ap.add_argument("--tariffa", required=True, choices=["fisso", "variabile"])
    ap.add_argument("--db", required=True, type=Path)
    ap.add_argument("--state", type=Path, default=Path("state/links_used.json"))
    ap.add_argument("--min", type=int, default=12)
    ap.add_argument("--max-overlap", type=float, default=0.30)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    if not args.db.exists():
        print(f"[pick_internal_links] ERROR: db not found: {args.db}", file=sys.stderr)
        return 1

    entries = parse_db(args.db)
    if not entries:
        print(f"[pick_internal_links] ERROR: 0 entries parsed from {args.db}", file=sys.stderr)
        return 1

    state = load_state(args.state)
    combo_key = f"{args.commodity}_{args.tariffa}"
    used_by_others = set()
    for k, v in state.items():
        if k != combo_key:
            used_by_others.update(v)

    picks = pick(
        entries=entries,
        commodity=args.commodity,
        tariffa=args.tariffa,
        used_by_others=used_by_others,
        min_count=args.min,
        max_overlap_ratio=args.max_overlap,
    )

    output = []
    for e in picks:
        anchor = e["anchors"][0] if e["anchors"] else e["title"]
        output.append({"anchor": anchor, "href": e["url"], "title": e["title"]})

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")

    state[combo_key] = [p["href"] for p in output]
    save_state(args.state, state)

    print(f"[pick_internal_links] OK -> {args.out} ({len(output)} links)")
    overlap_count = sum(1 for p in output if p["href"] in used_by_others)
    overlap_pct = (overlap_count / len(output)) * 100 if output else 0
    print(f"[pick_internal_links] overlap vs other combos: {overlap_count}/{len(output)} ({overlap_pct:.1f}%)")
    if overlap_pct > args.max_overlap * 100:
        print(f"[pick_internal_links] WARN: overlap > {args.max_overlap * 100:.0f}%", file=sys.stderr)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        import traceback
        traceback.print_exc()
        sys.exit(2)
