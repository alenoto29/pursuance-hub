"""Build the target list from dashboard/data.json.

Selects journalists with first_name + last_name + domain (the only ones we can
scrape), sorted by DR desc so the highest-value contacts get done first if the
overnight run is interrupted. Writes .tmp/dse/targets.json.

    python3 tools/deepseek_enrich/01_targets.py
    python3 tools/deepseek_enrich/01_targets.py --market IT
    python3 tools/deepseek_enrich/01_targets.py --limit 50      # test subset
"""
from __future__ import annotations
import argparse
import json

from _lib import DATA_JSON, TARGETS_FILE, atomic_write_json, journalist_id

FIELDS = ["first_name", "last_name", "domain", "publisher", "market", "dr",
          "email", "author_page", "topics", "main_topic", "campaigns",
          "job_title", "region"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--market", default="", help="IT|ES|FR|UK|PT — only this market")
    ap.add_argument("--limit", type=int, default=0, help="cap N per market (0 = all)")
    args = ap.parse_args()

    data = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    rows = [j for j in data["journalists"]
            if j.get("first_name") and j.get("last_name") and j.get("domain")]
    if args.market:
        rows = [j for j in rows if j.get("market") == args.market]
    rows.sort(key=lambda j: -(j.get("dr") or 0))

    if args.limit:
        capped, per = [], {}
        for j in rows:
            m = j.get("market", "?")
            if per.get(m, 0) < args.limit:
                capped.append(j)
                per[m] = per.get(m, 0) + 1
        rows = capped

    targets = []
    seen = set()
    for j in rows:
        jid = journalist_id(j)
        if jid in seen:
            continue
        seen.add(jid)
        t = {k: j.get(k) for k in FIELDS}
        t["id"] = jid
        targets.append(t)

    atomic_write_json(TARGETS_FILE, targets)

    by_market = {}
    for t in targets:
        by_market[t["market"]] = by_market.get(t["market"], 0) + 1
    print(f"targets: {len(targets)} → {TARGETS_FILE}")
    print(f"by market: {by_market}")
    dr = [t.get("dr") or 0 for t in targets]
    print(f"DR>=70: {sum(x>=70 for x in dr)}  40-70: {sum(40<=x<70 for x in dr)}  <40: {sum(x<40 for x in dr)}")


if __name__ == "__main__":
    main()
