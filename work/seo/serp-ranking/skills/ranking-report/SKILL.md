---
name: ranking-report
description: Capture the weekly google.it organic SERP rank for papernest.it across the keywords in work/seo/serp-ranking/keywords.txt, write an immutable dated snapshot, refresh the history dashboard, and report the result. Trigger: /ranking-report, "ranking report", "track our rank", "where do we rank".
---

# ranking-report

## Intent
Run the deterministic SERP tracker (`work/seo/serp-ranking/run.py`) and report back:
where papernest.it ranks on google.it for each tracked keyword, plus a refreshed
HTML history dashboard. Thin orchestration wrapper — all logic lives in Python.

## Gotchas
- **No key, no run.** `run.py` needs `work/seo/serp-ranking/serper.env` (gitignored,
  `*.env`). If missing it exits non-zero with a message — relay it, don't retry.
- **Costs real money** (~$0.30/1k queries, 2500 free first). The script prints an
  estimate before firing; surface it, don't hide it.
- **Immutable snapshots.** Same-day re-run overwrites today's file (last run wins).
  Never hand-edit `data/runs/*.json` after commit.
- **Serper, not WebSearch.** Do NOT substitute Claude WebSearch / scraping —
  rejected in design (not faithful to google.it). Only `run.py`.
- **Errors are per-keyword, non-fatal.** A keyword with an `error` field is
  expected on 402/429/5xx; the snapshot is still valid. Report the count.

## Runtime Rules
1. Verify `serper.env` exists before running; if not, tell the user how to set it.
2. Run exactly `python3 run.py` from `work/seo/serp-ranking/` — no extra flags.
3. Never modify `keywords.txt` unless the user asked to add/remove keywords.
4. Report the printed pre-run cost estimate and the post-run summary verbatim.
5. Point the user at `dashboard.html` after the run.

## Test Prompt
"/ranking-report" → runs the tracker on the current `keywords.txt` and reports
on-page-1 count, avg position, not-found count, and the snapshot path.

## Input
- `work/seo/serp-ranking/keywords.txt` — one keyword per line (user-maintained).
- `work/seo/serp-ranking/serper.env` — `SERPER_API_KEY=...`.

## Workflow
1. `cd work/seo/serp-ranking`
2. Confirm `serper.env` is present (else stop and instruct).
3. `python3 run.py`
4. Read the printed summary; confirm `data/runs/<today>.json` was written and
   `data/dashboard_data.js` refreshed.
5. Report: # on page 1, avg position, # not found, # errors, snapshot path,
   and remind the user to open `dashboard.html`.

## Output
- `work/seo/serp-ranking/data/runs/<today>.json` (immutable snapshot).
- `work/seo/serp-ranking/data/dashboard_data.js` (regenerated aggregate).
- A short chat summary of the run.

## QA Gates
- [ ] `serper.env` present and not staged by git.
- [ ] Snapshot file for today exists with the full schema.
- [ ] Summary reported (page-1 / avg / not-found / errors).
- [ ] User pointed at the dashboard.
