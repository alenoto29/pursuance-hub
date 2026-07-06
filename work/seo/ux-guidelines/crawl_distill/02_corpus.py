"""02 — merge distilled rules into ux-principles.json (the source of truth).

Reads every .distill_cache/*.json (validated rules from step 01 ingest), flattens,
dedups by rule id (last wins), sorts by id, writes ux-principles.json.

  python3 02_corpus.py
"""
import json

from config import DISTILL_CACHE, CORPUS, RULE_FIELDS, load_vocab_tags


def main():
    if not DISTILL_CACHE.exists():
        raise SystemExit(f"no {DISTILL_CACHE} — run 01_distill.py --mode ingest first")
    vocab = load_vocab_tags()
    by_id, problems = {}, []
    for f in sorted(DISTILL_CACHE.glob("*.json")):
        for r in json.loads(f.read_text(encoding="utf-8")).get("rules", []):
            rid = r.get("id")
            if not rid:
                problems.append(f"{f.name}: rule without id")
                continue
            # defensive re-check (corpus must never carry off-vocab tags)
            for t in r.get("applies_to", []):
                if t not in vocab:
                    problems.append(f"{rid}: off-vocab tag '{t}'")
            by_id[rid] = {k: r.get(k) for k in RULE_FIELDS}
    if problems:
        raise SystemExit("corpus build aborted:\n  " + "\n  ".join(problems))

    rules = [by_id[k] for k in sorted(by_id)]
    CORPUS.write_text(json.dumps({"version": 1, "rules": rules}, ensure_ascii=False, indent=2),
                      encoding="utf-8")
    print(f"corpus: {len(rules)} rule(s) -> {CORPUS}")


if __name__ == "__main__":
    main()
