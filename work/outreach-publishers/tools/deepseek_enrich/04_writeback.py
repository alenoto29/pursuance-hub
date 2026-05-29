"""Write DeepSeek profiles back to the PROD backend (run AFTER reviewing a sample).

Matches local profiles to prod journalists by email, then:
  - enrichment_bio   <- profile.summary   (only if grounded + non-empty)
  - expertise_tags   <- JSON profile.expertise_tags
  - enrichment_source<- "deepseek"
  - enrichment_status<- "enriched"
  - enrichment_last_scraped, last_article_date, articles_count_6m
  - notes            <- append idempotent "[DeepSeek <date>] beat/energy/pitch" block
  - POST scraped articles

SAFETY:
  - --dry-run is the DEFAULT. Pass --commit to actually write.
  - --only-empty (default) never overwrites an existing enrichment_bio/expertise_tags
    (protects the April Exa enrichment). --overwrite to replace.
  - All writes audited as X-User-Name=deepseek-enrichment → reversible via audit_log.

    export ACCESS_TOKEN=...                 # token Alessandro pastes
    python3 tools/deepseek_enrich/04_writeback.py                       # dry-run plan
    python3 tools/deepseek_enrich/04_writeback.py --commit              # write empties
    python3 tools/deepseek_enrich/04_writeback.py --commit --overwrite  # replace all
    python3 tools/deepseek_enrich/04_writeback.py --api-base http://localhost:8080 --commit
"""
from __future__ import annotations
import argparse
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone

import requests

from _lib import PROFILES_DIR

USER = "deepseek-enrichment"
NOTE_TAG = "[DeepSeek"


def _hdr(token, ctype=False):
    h = {"Authorization": f"Bearer {token}", "X-User-Name": USER}
    if ctype:
        h["Content-Type"] = "application/json"
    return h


def _article_stats(articles):
    dates = []
    for a in articles:
        d = (a.get("date") or "")[:10]
        if len(d) == 10 and d[4] == "-":
            dates.append(d)
    last = max(dates) if dates else None
    return last, len(articles)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--api-base", default="https://papernest-outreach.fly.dev")
    ap.add_argument("--commit", action="store_true", help="actually write (default: dry-run)")
    ap.add_argument("--overwrite", action="store_true", help="replace existing bio/tags")
    ap.add_argument("--min-grounded", action="store_true", default=True,
                    help="only write bio when grounded=true (default)")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    token = os.environ.get("ACCESS_TOKEN")
    if not token:
        sys.exit("ERROR: export ACCESS_TOKEN=... first (get it from Alessandro / fly secrets)")
    only_empty = not args.overwrite

    snap = requests.get(f"{args.api_base}/api/export/json", headers=_hdr(token), timeout=60).json()
    by_email = {}
    for j in snap.get("journalists", []):
        e = (j.get("email") or "").strip().lower()
        if e:
            by_email[e] = j
    print(f"prod journalists with email: {len(by_email)}  (api={args.api_base})")

    files = sorted(PROFILES_DIR.glob("*.json"))
    if args.limit:
        files = files[:args.limit]

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    stats = defaultdict(int)
    for path in files:
        prof = json.loads(path.read_text(encoding="utf-8"))
        jid_email = (prof.get("id") or "").strip().lower()
        p = prof.get("profile") or {}
        target = by_email.get(jid_email)
        if "@" not in jid_email or not target:
            stats["no_match"] += 1
            continue

        payload = {
            "enrichment_status": "enriched",
            "enrichment_source": "deepseek",
            "enrichment_last_scraped": today,
            "expertise_tags": json.dumps(p.get("expertise_tags") or [], ensure_ascii=False),
        }
        if p.get("grounded") and (p.get("summary") or "").strip():
            if args.overwrite or not (target.get("enrichment_bio") or "").strip():
                payload["enrichment_bio"] = p["summary"].strip()
        if only_empty and (target.get("expertise_tags") or "").strip() not in ("", "[]"):
            payload.pop("expertise_tags", None)

        for soc in ("linkedin", "twitter"):
            val = (p.get(soc) or prof.get(soc) or "").strip()
            if val and (args.overwrite or not (target.get(soc) or "").strip()):
                payload[soc] = val

        last, n6m = _article_stats(prof.get("articles") or [])
        if last:
            payload["last_article_date"] = last
        if n6m:
            payload["articles_count_6m"] = n6m

        # idempotent notes block
        existing_notes = (target.get("notes") or "")
        if NOTE_TAG not in existing_notes:
            block = (f"{NOTE_TAG} {today}] beat: {p.get('beat','?')} | "
                     f"energy {p.get('energy_relevance','?')}/3 | "
                     f"conf {p.get('confidence','?')} | pitch: {p.get('pitch_angle','')}".strip())
            payload["notes"] = (existing_notes + "\n\n" + block).strip() if existing_notes else block

        if not args.commit:
            stats["would_write"] += 1
            if stats["would_write"] <= 5:
                print(f"  [DRY] {jid_email} -> {list(payload.keys())}  bio={'Y' if 'enrichment_bio' in payload else '-'}")
            continue

        tid = target["id"]
        r = requests.patch(f"{args.api_base}/api/journalists/{tid}", json=payload,
                           headers=_hdr(token, ctype=True), timeout=30)
        if r.status_code not in (200, 204):
            print(f"  PATCH fail {r.status_code} {jid_email}: {r.text[:120]}")
            stats["patch_fail"] += 1
            continue
        stats["patched"] += 1

        arts = [{"title": a.get("title"), "url": a.get("url"), "date": (a.get("date") or "")[:10]}
                for a in (prof.get("articles") or []) if a.get("url") and a.get("title")]
        if arts:
            ra = requests.post(f"{args.api_base}/api/journalists/{tid}/articles",
                               json={"articles": arts}, headers=_hdr(token, ctype=True), timeout=30)
            if ra.status_code in (200, 201):
                stats["articles_posted"] += 1

    print(f"\n{'COMMIT' if args.commit else 'DRY-RUN'} done: {dict(stats)}")
    if not args.commit:
        print("Re-run with --commit to write. --overwrite to replace existing bio/tags.")


if __name__ == "__main__":
    main()
