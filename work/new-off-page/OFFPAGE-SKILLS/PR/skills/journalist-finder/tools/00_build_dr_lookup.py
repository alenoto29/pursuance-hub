#!/usr/bin/env python3
"""00_build_dr_lookup.py — snapshot read-only domain->DR per il PR engine.

One-shot. Legge il DB della dashboard outreach-publishers (Ahrefs DR gia raccolto),
estrae i domini del mercato IT e il loro DR massimo, e scrive uno snapshot statico
in PR/data/dr_lookup.json. L'engine PR resta standalone: a runtime legge SOLO questo
snapshot, mai il data.json live.

Uso:
    python3 00_build_dr_lookup.py            # legge il path di default
    python3 00_build_dr_lookup.py --src X    # override sorgente data.json
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve()
PR_ROOT = HERE.parents[3]                      # .../new-off-page/PR
DEFAULT_SRC = PR_ROOT.parent / "outreach-publishers" / "dashboard" / "data.json"
OUT = PR_ROOT / "data" / "dr_lookup.json"


def build(src: Path) -> dict:
    data = json.loads(src.read_text(encoding="utf-8"))
    journalists = data.get("journalists", [])
    dom_dr: dict[str, int] = defaultdict(int)
    for r in journalists:
        if r.get("market") != "IT":
            continue
        dom = (r.get("domain") or "").strip().lower()
        dr = r.get("dr")
        if not dom or not isinstance(dr, (int, float)):
            continue
        dom_dr[dom] = max(dom_dr[dom], int(dr))
    # drop DR=0 (= dato mancante, non autorita zero — vedi Gotcha outreach-planner)
    return {d: v for d, v in sorted(dom_dr.items()) if v > 0}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(DEFAULT_SRC))
    args = ap.parse_args()
    src = Path(args.src)
    if not src.exists():
        raise SystemExit(f"sorgente non trovata: {src}")
    lookup = build(src)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(lookup, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK  {len(lookup)} domini IT -> {OUT}")
    # sanity: domini della CSV NUCLEARE
    probe = ["corriere.it", "ilsole24ore.com", "repubblica.it", "lastampa.it",
             "canaleenergia.com", "ilfoglio.it", "money.it", "huffingtonpost.it",
             "renewablematter.eu"]
    for p in probe:
        print(f"  {p:24s} DR={lookup.get(p, '—')}")


if __name__ == "__main__":
    main()
