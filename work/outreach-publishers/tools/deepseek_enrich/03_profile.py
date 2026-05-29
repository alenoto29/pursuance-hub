"""Deep-profile each scraped journalist with DeepSeek V4 Flash (Ollama, $0).

Feeds the scraped article titles + bio + metadata to DeepSeek and gets back a
structured profile for energy/utilities outreach. Strict grounding: the bio
summary may ONLY restate facts present in the source text — if there are no
articles/bio, summary stays empty and grounded=false (we never invent a bio
that could end up in a pitch email).

Resumable: one file per target in .tmp/dse/profiles/. Re-running skips done.

    python3 tools/deepseek_enrich/03_profile.py
    python3 tools/deepseek_enrich/03_profile.py --limit 10
    python3 tools/deepseek_enrich/03_profile.py --workers 4
    python3 tools/deepseek_enrich/03_profile.py --force
"""
from __future__ import annotations
import argparse
import json
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

from _lib import (SCRAPED_DIR, PROFILES_DIR, atomic_write_json, safe_name,
                  log_error, call_deepseek_json)

SYSTEM = """You are an analyst building outreach profiles of journalists for an \
energy/utilities PR team (papernest — energy bills, suppliers, tariffs, savings).

You will receive a journalist's metadata, recent article titles, and web search \
results about them. Use ALL of it as evidence. \
Return ONLY a JSON object, no prose, no markdown fences, with EXACTLY these keys:

{
  "summary": "<=400 chars. Factual bio of what this journalist covers, based \
ONLY on the provided articles/bio/web results. If there is no source text, return \"\".>",
  "beat": "<short primary beat, e.g. 'Energia e consumi' / 'Política económica'. \"\" if unknown>",
  "topics": ["<topics actually covered, inferred from article titles; [] if none>"],
  "expertise_tags": ["<3-8 short tags; energy-relevant ones first>"],
  "energy_relevance": <integer 0-3: 0=none, 1=tangential, 2=related (economy/consumer/environment), 3=core energy/utilities/bills>,
  "seniority": "<junior|mid|senior|unknown — only if signals (job_title, byline volume); else 'unknown'>",
  "pitch_angle": "<=300 chars. How papernest should approach this journalist on \
energy topics. Reasoning allowed here, but stay realistic.>",
  "confidence": "<high|medium|low — how much real source data backed this>",
  "grounded": <true if summary/topics came from real article/bio text, false if guessed>
}

Write summary/beat/pitch_angle in the journalist's market language \
(IT=italiano, ES=español, FR=français, UK=English, PT=português)."""


def build_prompt(rec: dict) -> str:
    arts = rec.get("articles") or []
    titles = "\n".join(f"- {a.get('title','')}".strip()
                       for a in arts[:15] if a.get("title"))
    meta = {
        "name": rec.get("name"), "publisher": rec.get("publisher"),
        "market": rec.get("market"), "job_title_csv": rec.get("main_topic"),
        "topics_from_csv": rec.get("topics_csv") or [],
        "domain": rec.get("domain"), "source": rec.get("source"),
    }
    bio = (rec.get("bio") or "").strip()
    web = rec.get("web_results") or []
    web_txt = "\n".join(
        f"- {w.get('title','')} | {w.get('snippet','')} ({w.get('url','')})".strip()
        for w in web[:6] if w.get("title") or w.get("snippet"))
    return (
        f"{SYSTEM}\n\n"
        f"=== JOURNALIST METADATA ===\n{json.dumps(meta, ensure_ascii=False)}\n\n"
        f"=== SCRAPED BIO ===\n{bio or '(none)'}\n\n"
        f"=== RECENT ARTICLE TITLES ({len(arts)}) ===\n{titles or '(none)'}\n\n"
        f"=== WEB SEARCH RESULTS ({len(web)}) ===\n{web_txt or '(none)'}\n\n"
        f"Return the JSON object now."
    )


def profile_one(scraped_path, force: bool) -> str:
    out_path = PROFILES_DIR / scraped_path.name
    if out_path.exists() and not force:
        return "skip"
    try:
        rec = json.loads(scraped_path.read_text(encoding="utf-8"))
    except Exception as e:                                  # noqa: BLE001
        log_error("profile", scraped_path.stem, "read", str(e)[:120])
        return "fail"

    obj, err = call_deepseek_json(build_prompt(rec))
    if obj is None:
        log_error("profile", rec.get("id", scraped_path.stem), err or "unknown")
        return "fail"

    # Enforce grounding: no source text => no bio, force low confidence.
    has_source = bool((rec.get("articles") or []) or (rec.get("bio") or "").strip()
                      or (rec.get("web_results") or []))
    if not has_source:
        obj["summary"] = ""
        obj["grounded"] = False
        obj["confidence"] = "low"

    profile = {
        "id": rec.get("id"),
        "name": rec.get("name"),
        "publisher": rec.get("publisher"),
        "market": rec.get("market"),
        "dr": rec.get("dr"),
        "source": rec.get("source"),
        "author_page": rec.get("author_page"),
        "linkedin": rec.get("linkedin") or "",
        "twitter": rec.get("twitter") or "",
        "n_articles": len(rec.get("articles") or []),
        "n_web": len(rec.get("web_results") or []),
        "articles": rec.get("articles") or [],
        "profiled_at": datetime.now(timezone.utc).isoformat()[:19],
        "profile": obj,
    }
    atomic_write_json(out_path, profile)
    return "ok"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    PROFILES_DIR.mkdir(parents=True, exist_ok=True)
    scraped = sorted(SCRAPED_DIR.glob("*.json"))
    if args.limit:
        scraped = scraped[:args.limit]
    print(f"scraped_files={len(scraped)} workers={args.workers}")

    stats = defaultdict(int)
    done = 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {pool.submit(profile_one, p, args.force): p for p in scraped}
        for fut in as_completed(futs):
            stats[fut.result()] += 1
            done += 1
            if done % 20 == 0:
                ts = datetime.now(timezone.utc).isoformat()[:19]
                print(f"[{ts}] {done}/{len(scraped)} {dict(stats)}", flush=True)

    print(f"\nDONE profile: {dict(stats)}")


if __name__ == "__main__":
    main()
