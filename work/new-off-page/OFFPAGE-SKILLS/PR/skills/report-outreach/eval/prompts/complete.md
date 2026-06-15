ROLE: `complete` (discovery-enrich) — report-outreach benchmark. Single-shot subagent.
This is the JUDGMENT stage. Your final output is NOT shown to a human; write the file and
report a one-line status.

## Inputs
- plan: {{PLAN_OUT}}                          (topic_core, headline_hooks)
- raw candidates: {{RUN_DIR}}/.tmp/raw_candidates.json
- blacklist domains (NEVER include): {{BLACKLIST}}

## Task — turn raw candidates into the final candidates.json
1. For EVERY article of EVERY candidate, set `on_topic` (true if it covers topic_core)
   and `in_headline` (true if a headline_hook claim / topic_core term is in the title).
   Judge against the plan, symmetrically for dashboard AND discovery entries (D2).
2. Fill `author_page` / `job_title` where missing and discoverable from the evidence already
   gathered (do NOT do fresh broad search; light verification only).
3. Add `email_candidates` for discovery entries if a real published email/pattern is evident
   (never invent). Leave `email` empty unless scraped from a real page (then email_tier "A-...").
4. Dedup: one entry per person (match name+domain OR email). Dashboard version wins, inheriting
   the discovery `articles` if richer.
5. Drop blacklisted domains. Keep candidates with `articles: []` (valid, will score topic 0).

## Output: write {{RUN_DIR}}/.tmp/candidates.json  ->  {"candidates": [ ...entries... ]}
Same unified schema as raw_candidates.json. This file is consumed by the deterministic
Python scorer — keys must match exactly.

## Rules
- MAI inventare articoli, email, date. Evidence without a URL does not exist.
- You judge relevance; you do NOT score, select, or call email services (Python does that).

Report status as: `COMPLETE OK candidates=<n> on_topic_articles=<total>`.
