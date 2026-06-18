"""01 — content-hash-gated distill (deterministic halves around a Sonnet subagent step).

Distill itself = a Sonnet SUBAGENT step (Agent tool), not an API call in python — keeps
the repo pattern. This script does the deterministic work on both sides of it:

  python3 01_distill.py --mode queue
      For each crawled page: compare content_hash to .distill_cache.
      Unchanged -> skip (reuse cached rules, $0). Changed/new -> write the page text to
      .tmp/distill_queue/<urlhash>.json for the subagent to distill.

  --- SUBAGENT STEP (Sonnet) ---
  For each .tmp/distill_queue/*.json: read {url, text}, emit rules per the schema in
  ../CLAUDE.md, write to .tmp/distill_out/<urlhash>.json as {"rules": [ ... ]}.
  applies_to tags MUST come from component-vocab.md.

  python3 01_distill.py --mode ingest
      Validate every .tmp/distill_out/*.json against RULE_FIELDS + vocab. On pass, store
      {content_hash, rules} in .distill_cache. Invalid/unknown-tag rules are flagged, not
      accepted. Prints a report.
"""
import argparse
import json

from config import (CACHE_DIR, DISTILL_CACHE, TMP, RULE_FIELDS, load_vocab_tags)

QUEUE = TMP / "distill_queue"
OUT = TMP / "distill_out"


def _iter_crawl():
    for f in sorted(CACHE_DIR.glob("*.json")):
        yield f.stem, json.loads(f.read_text(encoding="utf-8"))


def mode_queue():
    QUEUE.mkdir(parents=True, exist_ok=True)
    DISTILL_CACHE.mkdir(parents=True, exist_ok=True)
    queued = skipped = 0
    for h, page in _iter_crawl():
        dc = DISTILL_CACHE / (h + ".json")
        if dc.exists() and json.loads(dc.read_text(encoding="utf-8")).get("content_hash") == page.get("content_hash"):
            skipped += 1
            continue
        (QUEUE / (h + ".json")).write_text(json.dumps(
            {"url": page["url"], "content_hash": page["content_hash"], "text": page["text"]},
            ensure_ascii=False), encoding="utf-8")
        queued += 1
    print(f"queue: {queued} page(s) need distill, {skipped} unchanged (skipped). "
          f"-> {QUEUE} (run the Sonnet subagent step next)")


def _validate_rule(rule, vocab):
    errs = []
    for fld in RULE_FIELDS:
        if fld not in rule:
            errs.append(f"missing '{fld}'")
        elif fld != "related" and rule[fld] in (None, "", []):   # related may be empty
            errs.append(f"empty '{fld}'")
    for tag in rule.get("applies_to", []):
        if tag not in vocab:
            errs.append(f"unknown applies_to tag '{tag}'")
    return errs


def mode_ingest():
    if not OUT.exists():
        raise SystemExit(f"no {OUT} — run the subagent distill step first")
    vocab = load_vocab_tags()
    DISTILL_CACHE.mkdir(parents=True, exist_ok=True)
    stored = flagged = 0
    report = []
    for f in sorted(OUT.glob("*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        rules = data.get("rules", [])
        bad = {r.get("id", "?"): e for r in rules if (e := _validate_rule(r, vocab))}
        if bad:
            flagged += 1
            report.append({"file": f.name, "errors": bad})
            continue
        ch = data.get("content_hash") or (rules[0].get("_content_hash") if rules else None)
        (DISTILL_CACHE / f.name).write_text(json.dumps(
            {"content_hash": ch, "rules": [{k: v for k, v in r.items() if not k.startswith("_")} for r in rules]},
            ensure_ascii=False), encoding="utf-8")
        stored += 1
    (TMP / "distill_report.json").write_text(json.dumps(
        {"stored": stored, "flagged": flagged, "details": report}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"ingest: stored={stored} flagged={flagged} (see {TMP/'distill_report.json'})")
    if report:
        print("FLAGGED (not stored):")
        for r in report:
            print(" ", r["file"], r["errors"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["queue", "ingest"], required=True)
    args = ap.parse_args()
    (mode_queue if args.mode == "queue" else mode_ingest)()


if __name__ == "__main__":
    main()
