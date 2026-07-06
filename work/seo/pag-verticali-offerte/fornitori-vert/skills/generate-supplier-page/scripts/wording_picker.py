#!/usr/bin/env python3
"""Wording variant picker.

Cross-page deduplication:
- Variant library: references/wording_variants.json (N versions per section).
- Key: (fornitore, axis, section_id) → deterministic hash → variant index.
- State file: state/wording_assignments.json records each assignment for traceability + dedup audit.

Usage from assemble.py:
    picker = WordingPicker(library_path, state_path, fornitore, axis)
    h2_dashboard = picker.pick("h2_dashboard", placeholders={"BRAND": "A2A", ...})
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Optional


class WordingPicker:
    def __init__(self, library_path: Path, state_path: Path, fornitore: str, axis: str):
        self.library = json.loads(Path(library_path).read_text(encoding="utf-8"))
        self.state_path = Path(state_path)
        self.fornitore = fornitore
        self.axis = axis
        self.state = self._load_state()

    def _load_state(self) -> dict:
        if self.state_path.exists():
            return json.loads(self.state_path.read_text(encoding="utf-8"))
        return {"assignments": {}, "last_updated": None}

    def _save_state(self):
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        self.state["last_updated"] = datetime.utcnow().isoformat() + "Z"
        self.state_path.write_text(json.dumps(self.state, indent=2, ensure_ascii=False))

    def _hash_idx(self, section: str, n: int) -> int:
        """Deterministic SHA1-based index for (fornitore, axis, section)."""
        key = f"{self.fornitore}|{self.axis}|{section}"
        h = hashlib.sha1(key.encode("utf-8")).hexdigest()
        return int(h, 16) % n

    def pick(self, section: str, placeholders: Optional[dict] = None) -> str:
        """Pick variant for section, substitute placeholders, record state."""
        variants = self.library.get(section)
        if not variants or not isinstance(variants, list):
            raise KeyError(f"No variants for section '{section}' in library")
        n = len(variants)
        page_key = f"{self.fornitore}|{self.axis}"
        existing = self.state["assignments"].get(page_key, {}).get(section)
        if isinstance(existing, dict) and "variant_idx" in existing:
            idx = existing["variant_idx"]
        else:
            used = set()
            for pk, secs in self.state["assignments"].items():
                if pk == page_key:
                    continue
                pf, pa = pk.split("|", 1)
                if pa != self.axis:
                    continue
                info = secs.get(section)
                if isinstance(info, dict) and "variant_idx" in info:
                    used.add(info["variant_idx"])
            start = self._hash_idx(section, n)
            idx = start
            for step in range(n):
                cand = (start + step) % n
                if cand not in used:
                    idx = cand
                    break
        variant = variants[idx]
        if placeholders:
            for k, v in placeholders.items():
                variant = variant.replace("{" + k + "}", str(v))
        if page_key not in self.state["assignments"]:
            self.state["assignments"][page_key] = {}
        self.state["assignments"][page_key][section] = {
            "variant_idx": idx,
            "n_variants": n,
            "preview": (variant[:80] + "…") if len(variant) > 80 else variant,
        }
        self._save_state()
        return variant

    def report_collisions(self) -> dict:
        """Return {section: [(page, idx), ...]} — flag any cases where same (axis, section, idx) used by multiple fornitori. Helps spot statistical clustering when N variants is small relative to N fornitori."""
        from collections import defaultdict
        by_section_axis = defaultdict(list)
        for page_key, sections in self.state["assignments"].items():
            for sec, info in sections.items():
                axis = page_key.split("|")[1]
                key = f"{sec}|{axis}"
                by_section_axis[key].append((page_key, info["variant_idx"]))
        collisions = {}
        for k, entries in by_section_axis.items():
            seen = {}
            for page, idx in entries:
                if idx in seen:
                    collisions.setdefault(k, []).append((seen[idx], page, idx))
                else:
                    seen[idx] = page
        return collisions


if __name__ == "__main__":
    # Quick smoke test
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--library", required=True)
    ap.add_argument("--state", required=True)
    ap.add_argument("--fornitore", required=True)
    ap.add_argument("--axis", required=True)
    ap.add_argument("--section", required=True)
    args = ap.parse_args()
    p = WordingPicker(Path(args.library), Path(args.state), args.fornitore, args.axis)
    print(p.pick(args.section, placeholders={"BRAND": args.fornitore.upper(), "AXIS": args.axis}))
