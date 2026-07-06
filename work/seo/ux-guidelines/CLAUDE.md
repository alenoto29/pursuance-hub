# ux-guidelines

Pillar 3 of the component guideline system: **external behavioral UX theory**, crawled + distilled into a curated corpus, surfaced advisory-only by the `ppn-design-system` gate during component work.

Pillars 1+2 (visual tokens + WP/code rules) already live in `work/seo/design-system/` and the `ppn-design-system` skill. This project adds ONLY the behavioral pillar. OpenSpec change: `add-ux-guidelines-rag`.

## Architecture

```
3 text sites ──crawl(1-hop, cached)──> raw HTML ──distill(Sonnet, hash-gated)──> rules
                                                                                   │
                                              ux-principles.json  <── merge ───────┘
                                              (source of truth)
                                                    │
                          ┌─────────────────────────┼──────────────────────┐
                     graphify (derived)        export → team-kit       ppn-design-system gate
                     graph/graph.json          skill/data/             reads corpus, advisory-surfaces
```

- **Corpus = source of truth.** NOT a vector DB / RAG. Tag recall + LLM goal-match (see ADR decisions in OpenSpec `design.md` D1).
- **Graph = derived view.** Regenerated from corpus via graphify, never hand-edited.
- **Consume = advisory auto-surface** bolted onto `ppn-design-system` (Stage-0 goal → Stage-1 tag recall → Stage-2 Opus goal-match). Never blocks.

## Sources (v1)

Text-clean, auto-crawled:
- https://lawsofux.com/ (index → ~21 law pages, clean)
- https://www.uidesign.tips/ui-tips
- https://uxgoodpatterns.com/

**Deferred — growth.design/case-studies**: content lives in image carousels (PNG slides), not text. crawl4ai yields only thin metadata. v1 excludes it; treat as MANUAL side-input later (you/designer pick case studies, distill by hand into the corpus with the same schema).

## Pipeline (run in order)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && playwright install chromium   # crawl4ai needs a browser
```

| Step | Script | Does | Cost |
|---|---|---|---|
| 00 | `crawl_distill/00_crawl.py` | seed 3 sites, 1-hop same-domain, per-site cap, `.crawl_cache/` SHA1-by-URL dedup, `harvest_log.json` | $0 model |
| 01 | `crawl_distill/01_distill.py` | content-hash gate; prepare per-page batches for Sonnet distill (subagent step) → rule objects; validate schema + vocab tags | Sonnet (changed pages only) |
| 02 | `crawl_distill/02_corpus.py` | merge distilled rules → `ux-principles.json` | $0 |
| 03 | `crawl_distill/03_graph.py` | renders `graph/corpus.md` → then build via `/graphify` SKILL (no CLI build-from-doc) → outputs into `graph/` | LLM (graphify) |
| 04 | `crawl_distill/04_export.py` | copy corpus + graph → `../team-kit/skills/ppn-design-system/data/` | $0 |

Re-run = incremental: `.crawl_cache/` skips unchanged fetches; distill skips unchanged content-hashes.

## Corpus schema (`ux-principles.json`)

Each rule:
```json
{
  "id": "hicks-law",
  "principle": "Hick's Law",
  "summary": "decision time grows with number/complexity of choices",
  "applies_to": ["pricing-table","nav","form","filter"],
  "when": "user faces multiple options at once",
  "action": "limit visible choices; group; progressive disclosure",
  "source_url": "https://lawsofux.com/hicks-law/",
  "related": ["choice-overload","progressive-disclosure"]
}
```
`applies_to` values MUST exist in `component-vocab.md` (controlled). Summary/action rephrased — no verbatim third-party copy.

## Gotchas

- crawl4ai needs playwright browser (`playwright install chromium`) — import alone is not enough.
- graphify package = `graphifyy` (double y).
- growth.design = deferred, do NOT add to crawl seeds.
- `.crawl_cache/`, `.tmp/`, `.venv/` = gitignored. Built `ux-principles.json` + `graph/` ARE committed.
- distill is a SUBAGENT step (Sonnet via Agent tool), not an API-key-in-python call — keeps repo pattern.
- graphify has NO non-LLM "build graph from arbitrary doc" CLI (`update` is AST-only for code). Build = `/graphify` skill on `graph/corpus.md`. If the skill subagent dies, the chunk can be built deterministically from `ux-principles.json` (nodes=rules, EXTRACTED edges from `related`, INFERRED edges from shared `applies_to` tag-chains) — that's how the v1 graph was built 2026-06-18.
- v1 run (2026-06-18): 142 pages → 232 raw rules → 172 after id-dedup. Semantic near-duplicates survive (e.g. 3× "Highlight Recommended Pricing Plan" with different ids from different pages) — id-dedup only. Acceptable v1; a semantic-dedup pass is a future improvement.
