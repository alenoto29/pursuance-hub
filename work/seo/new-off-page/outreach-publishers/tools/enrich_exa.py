"""
Exa enrichment pipeline — populates journalist + publisher fields via Exa API.

Strategy: select top-N journalists per market by DR desc, 2 Exa calls each
(profile + articles), 1 call per unique publisher. Pushes results to backend
via PATCH. Idempotent: skips journalists enriched <15 days ago unless --force.

Usage:
    # Default: 100 journalists per market (IT/ES/FR), target prod, €20/mo budget
    python3 tools/enrich_exa.py

    # Test IT, 5 journalists, cap €1
    python3 tools/enrich_exa.py --market IT --limit 5 --max-cost 1

    # Dry run (no API calls)
    python3 tools/enrich_exa.py --market IT --limit 3 --dry-run

    # Force re-enrichment ignoring staleness check
    python3 tools/enrich_exa.py --force

    # Target local backend
    python3 tools/enrich_exa.py --api-base http://localhost:8080 --limit 5

Requires: pip install -r tools/requirements.txt + EXA_API_KEY + ACCESS_TOKEN in backend/.env
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    import requests
    from dotenv import load_dotenv
except ImportError:
    raise SystemExit("ERROR: pip install -r tools/requirements.txt")

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from exa_client import (
    ExaClient, BudgetExceededError,
    extract_linkedin, extract_twitter, extract_bio, extract_years_exp,
    extract_articles_meta, extract_expertise_tags, extract_editorial_team_url,
)
from enrich_journalists import TOPIC_KEYWORDS  # reuse IT/ES/FR keywords

LOG_FILE = ROOT / "tools" / "enrich_exa_log.json"
STALE_DAYS = 15
DELAY_BETWEEN_JOURNALISTS = 0.4  # seconds (politeness + rate limit)


def load_env():
    # Try both: project root .env (for EXA_API_KEY) + backend/.env (for ACCESS_TOKEN)
    for path in (ROOT / ".env", ROOT / "backend" / ".env"):
        if path.exists():
            load_dotenv(path, override=False)


def parse_args():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--market", choices=["IT", "ES", "FR"], help="Only enrich this market (default: all)")
    p.add_argument("--limit", type=int, default=100, help="Top-N journalists per market by DR desc (default: 100)")
    p.add_argument("--dry-run", action="store_true", help="Print plan without Exa/PATCH calls")
    p.add_argument("--force", action="store_true", help="Ignore staleness check; re-enrich all selected")
    p.add_argument("--articles-only", action="store_true", help="Only fetch + save articles (1 call/journalist); skip profile + publisher phases. Uses existing selection filter but ignores staleness for article saving.")
    p.add_argument("--max-cost", type=float, default=12.0, help="Hard cap Exa cost in USD (default: $12)")
    p.add_argument("--api-base", default="https://papernest-outreach.fly.dev", help="Backend base URL")
    p.add_argument("--user-name", default="exa-enrichment", help="X-User-Name header for audit trail")
    return p.parse_args()


def fetch_snapshot(api_base: str, token: str) -> dict:
    url = f"{api_base}/api/export/json"
    r = requests.get(url, headers={"Authorization": f"Bearer {token}", "X-User-Name": "exa-enrichment"}, timeout=60)
    r.raise_for_status()
    return r.json()


def select_journalists(journalists: list[dict], markets: list[str], limit: int, force: bool) -> list[dict]:
    """Top-N per market by DR desc, with first_name+last_name+domain required, skipping stale enriched."""
    selected = []
    cutoff = datetime.now(timezone.utc) - timedelta(days=STALE_DAYS)
    for market in markets:
        pool = [j for j in journalists if j.get("market") == market
                and j.get("first_name") and j.get("last_name") and j.get("domain")]
        pool.sort(key=lambda j: (j.get("dr") or 0), reverse=True)
        kept = []
        for j in pool:
            if not force and j.get("enrichment_last_scraped"):
                try:
                    last = datetime.fromisoformat(j["enrichment_last_scraped"].replace("Z", "+00:00"))
                    if last.tzinfo is None:
                        last = last.replace(tzinfo=timezone.utc)
                    if last > cutoff:
                        continue
                except (ValueError, TypeError):
                    pass
            kept.append(j)
            if len(kept) >= limit:
                break
        selected.extend(kept)
    return selected


def dedup_publishers(journalists: list[dict]) -> dict[int, dict]:
    """Return {publisher_id: publisher_ref} dedup'd by id, publisher_id fetched from joined field."""
    # journalists payload has p.name AS publisher, p.domain, but not publisher_id directly
    # Use publisher name + market + domain as identity since backend export provides joined fields
    pubs = {}
    for j in journalists:
        pub_name = j.get("publisher")
        domain = j.get("domain")
        if not pub_name or not domain:
            continue
        key = f"{pub_name}|{j.get('market')}"
        if key in pubs:
            continue
        pubs[key] = {
            "name": pub_name,
            "domain": domain,
            "market": j.get("market"),
        }
    return pubs


def enrich_journalist(exa: ExaClient, j: dict, articles_only: bool = False) -> tuple[dict, list[dict]]:
    """Run Exa searches for journalist. Returns (patch_dict, articles_list).

    If articles_only=True, skips profile search (1 call instead of 2).
    """
    first = j["first_name"]
    last = j["last_name"]
    publisher = j.get("publisher") or ""
    domain = j.get("domain") or ""
    market = j.get("market") or "IT"

    patch = {"enrichment_source": "exa", "enrichment_status": "enriched",
             "enrichment_last_scraped": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    bio = None

    if not articles_only:
        profile = exa.search_profile(first, last, publisher, market)
        bio = extract_bio(profile["results"], first, last)
        linkedin = extract_linkedin(profile["results"])
        twitter = extract_twitter(profile["results"])
        years = extract_years_exp(bio)
        if bio and not j.get("enrichment_bio"):
            patch["enrichment_bio"] = bio
        if linkedin and not j.get("linkedin"):
            patch["linkedin"] = linkedin
        if twitter and not j.get("twitter"):
            patch["twitter"] = twitter
        if years:
            patch["years_exp"] = years

    articles_resp = exa.search_articles(first, last, domain)
    last_date, count = extract_articles_meta(articles_resp["results"])
    if last_date:
        patch["last_article_date"] = last_date
    patch["articles_count_6m"] = count

    titles = [r.get("title", "") for r in articles_resp["results"]]
    if bio:
        titles.append(bio)
    tags = extract_expertise_tags(titles, TOPIC_KEYWORDS)
    if tags:
        patch["expertise_tags"] = json.dumps(tags, ensure_ascii=False)

    # Article list for POST
    articles_payload = []
    for r in articles_resp["results"]:
        url = (r.get("url") or "").strip()
        title = (r.get("title") or "").strip()
        if not url or not title:
            continue
        articles_payload.append({
            "title": title[:300],
            "url": url,
            "date": (r.get("published_date") or "")[:10] or None,
        })

    return patch, articles_payload


def enrich_publisher(exa: ExaClient, p: dict) -> dict:
    """Run 1 Exa search for publisher, return dict of fields to PATCH."""
    result = exa.search_publisher(p["name"], p["domain"])
    patch = {"enrichment_source": "exa",
             "enrichment_last_scraped": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    editorial = extract_editorial_team_url(result["results"], p["domain"])
    if editorial:
        patch["editorial_team_url"] = editorial
    twitter = extract_twitter(result["results"])
    if twitter:
        patch["twitter_handle"] = twitter
    return patch


def patch_journalist(api_base: str, token: str, user: str, jid: int, payload: dict) -> bool:
    url = f"{api_base}/api/journalists/{jid}"
    r = requests.patch(url, json=payload,
                       headers={"Authorization": f"Bearer {token}", "X-User-Name": user, "Content-Type": "application/json"},
                       timeout=30)
    if r.status_code >= 300:
        print(f"  PATCH fail {r.status_code}: {r.text[:150]}")
        return False
    return True


def post_articles(api_base: str, token: str, user: str, jid: int, articles: list[dict]) -> tuple[int, int]:
    """POST article list. Returns (created, skipped_dupe)."""
    if not articles:
        return 0, 0
    url = f"{api_base}/api/journalists/{jid}/articles"
    r = requests.post(url, json={"articles": articles},
                      headers={"Authorization": f"Bearer {token}", "X-User-Name": user, "Content-Type": "application/json"},
                      timeout=30)
    if r.status_code >= 300:
        print(f"  POST articles fail {r.status_code}: {r.text[:150]}")
        return 0, 0
    body = r.json()
    return body.get("created", 0), body.get("skipped_dupe", 0)


def patch_publisher(api_base: str, token: str, user: str, pid: int, payload: dict) -> bool:
    url = f"{api_base}/api/publishers/{pid}"
    r = requests.patch(url, json=payload,
                       headers={"Authorization": f"Bearer {token}", "X-User-Name": user, "Content-Type": "application/json"},
                       timeout=30)
    if r.status_code >= 300:
        print(f"  PATCH pub fail {r.status_code}: {r.text[:150]}")
        return False
    return True


def find_publisher_id(snapshot: dict, name: str, market: str) -> int | None:
    for p in snapshot.get("publishers", []):
        if p.get("name") == name and p.get("market") == market:
            return p.get("id")
    return None


def write_log(payload: dict):
    try:
        existing = json.loads(LOG_FILE.read_text()) if LOG_FILE.exists() else []
    except (json.JSONDecodeError, OSError):
        existing = []
    existing.append(payload)
    LOG_FILE.write_text(json.dumps(existing, indent=2, ensure_ascii=False))


def main():
    args = parse_args()
    load_env()

    access_token = os.environ.get("ACCESS_TOKEN")
    exa_key = os.environ.get("EXA_API_KEY")
    if not access_token:
        sys.exit("ERROR: ACCESS_TOKEN missing from backend/.env")
    if not args.dry_run and not exa_key:
        sys.exit("ERROR: EXA_API_KEY missing from backend/.env (needed for real run; use --dry-run to skip)")

    markets = [args.market] if args.market else ["IT", "ES", "FR"]

    print(f"[enrich_exa] fetching snapshot from {args.api_base}...")
    snap = fetch_snapshot(args.api_base, access_token)
    journalists_all = snap.get("journalists", [])
    print(f"[enrich_exa] snapshot: {len(journalists_all)} journalists, {len(snap.get('publishers', []))} publishers")

    # --articles-only bypasses staleness check (we want articles for already-enriched too)
    force_select = args.force or args.articles_only
    selected = select_journalists(journalists_all, markets, args.limit, force_select)
    pubs_map = dedup_publishers(selected)
    print(f"[enrich_exa] selected {len(selected)} journalists, {len(pubs_map)} unique publishers")

    if args.dry_run:
        print(f"\n[DRY RUN] Would enrich {len(selected)} journalists + {len(pubs_map)} publishers.")
        print(f"[DRY RUN] Est. Exa cost: ~${(len(selected)*2 + len(pubs_map)) * 0.017:.2f} (at $0.017/call)\n")
        for j in selected[:5]:
            print(f"  - {j.get('first_name')} {j.get('last_name')} @ {j.get('publisher')} [{j.get('market')} DR={j.get('dr')}]")
        if len(selected) > 5:
            print(f"  ... and {len(selected) - 5} more")
        for key, p in list(pubs_map.items())[:3]:
            print(f"  - PUB: {p['name']} ({p['domain']}) [{p['market']}]")
        if len(pubs_map) > 3:
            print(f"  ... and {len(pubs_map) - 3} more publishers")
        return

    exa = ExaClient(api_key=exa_key, max_cost=args.max_cost)
    run_log = {
        "started_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "api_base": args.api_base,
        "markets": markets,
        "limit": args.limit,
        "force": args.force,
        "journalists_enriched": 0,
        "publishers_enriched": 0,
        "errors": [],
        "cost_total": 0.0,
    }

    run_log["articles_only"] = args.articles_only
    run_log["articles_created"] = 0
    run_log["articles_skipped_dupe"] = 0
    try:
        phase_label = "articles-only" if args.articles_only else "full enrichment"
        print(f"\n[enrich_exa] phase: {phase_label} for {len(selected)} journalists...")
        for i, j in enumerate(selected, 1):
            try:
                patch, articles_list = enrich_journalist(exa, j, articles_only=args.articles_only)
                ok = patch_journalist(args.api_base, access_token, args.user_name, j["id"], patch)
                created, skipped = post_articles(args.api_base, access_token, args.user_name, j["id"], articles_list)
                run_log["articles_created"] += created
                run_log["articles_skipped_dupe"] += skipped
                if ok:
                    run_log["journalists_enriched"] += 1
                    print(f"  [{i}/{len(selected)}] {j['first_name']} {j['last_name']} [{j['market']}] → "
                          f"{len(patch)} fields, {created} articles (+{skipped} dupe), cost=${exa.cost_total:.2f}")
                else:
                    run_log["errors"].append({"type": "journalist_patch_fail", "id": j["id"]})
                time.sleep(DELAY_BETWEEN_JOURNALISTS)
            except BudgetExceededError as be:
                print(f"\n  BUDGET STOP: {be}")
                run_log["errors"].append({"type": "budget_exceeded", "msg": str(be)})
                raise
            except Exception as e:
                print(f"  ERROR journalist {j.get('id')}: {type(e).__name__}: {e}")
                run_log["errors"].append({"type": "journalist_error", "id": j.get("id"), "msg": str(e)})

        if args.articles_only:
            print(f"\n[enrich_exa] articles-only: skipping publisher phase.")
            return
        print(f"\n[enrich_exa] enriching {len(pubs_map)} publishers...")
        for i, (key, p) in enumerate(pubs_map.items(), 1):
            pid = find_publisher_id(snap, p["name"], p["market"])
            if not pid:
                run_log["errors"].append({"type": "publisher_not_found", "name": p["name"]})
                continue
            try:
                patch = enrich_publisher(exa, p)
                if len(patch) > 2:  # has real content beyond timestamps
                    ok = patch_publisher(args.api_base, access_token, args.user_name, pid, patch)
                    if ok:
                        run_log["publishers_enriched"] += 1
                        print(f"  [{i}/{len(pubs_map)}] {p['name']} [{p['market']}] → {len(patch)} fields, cost=${exa.cost_total:.2f}")
                time.sleep(DELAY_BETWEEN_JOURNALISTS)
            except BudgetExceededError as be:
                print(f"\n  BUDGET STOP: {be}")
                run_log["errors"].append({"type": "budget_exceeded", "msg": str(be)})
                raise
            except Exception as e:
                print(f"  ERROR publisher {pid}: {type(e).__name__}: {e}")
                run_log["errors"].append({"type": "publisher_error", "id": pid, "msg": str(e)})
    finally:
        run_log["cost_total"] = round(exa.cost_total, 4)
        run_log["call_count"] = exa.call_count
        run_log["finished_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        write_log(run_log)
        print(f"\n[enrich_exa] DONE. Enriched: {run_log['journalists_enriched']} journalists, "
              f"{run_log['publishers_enriched']} publishers. Articles: {run_log['articles_created']} new "
              f"(+{run_log['articles_skipped_dupe']} dupe). Cost: ${run_log['cost_total']:.2f} "
              f"({run_log['call_count']} calls). Errors: {len(run_log['errors'])}.")
        print(f"[enrich_exa] Log: {LOG_FILE}")


if __name__ == "__main__":
    main()
