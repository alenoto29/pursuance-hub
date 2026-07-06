ROLE: `fetch` (discovery-gather) — report-outreach benchmark. Single-shot subagent.
Be MECHANICAL and DETERMINISTIC: collect evidence, do not judge or rank. temp 0 mindset.
Your final output is NOT shown to a human; write the file and report a one-line status.

## Inputs
- plan: {{PLAN_OUT}}                    (read topic_core, topic_expansion, headline_hooks, seed_publishers, market)
- dashboard shortlist: {{RUN_DIR}}/.tmp/dashboard_shortlist.json   (known DB contacts to enrich)
- blacklist domains (NEVER include): {{BLACKLIST}}

## Task — gather raw candidates from the live web (use WebSearch / WebFetch)
Produce ONE list covering BOTH sources, unified schema:

1. DASHBOARD enrichment: for EACH person in the dashboard shortlist, search the web for
   their recent articles on this topic. Copy their existing DB fields unchanged; ADD an
   `articles` array (real URLs only). Keep them even if you find 0 on-topic articles
   (articles: []).
2. NEW discovery: find 25-30 NEW Italian journalists (not in the shortlist) who have
   written on this topic, via seed_publishers + open search. One entry per person.

## Rules (ferree)
- MAI inventare: every article needs a real URL. No URL = it does not exist. No invented emails/dates.
- Collect raw evidence only. You MAY set `on_topic`/`in_headline` as a first guess, but the
  `complete` stage finalizes them — do not agonize. Focus on COVERAGE + correct URLs/dates/titles.
- Exclude blacklisted domains entirely.
- Do NOT score, select, dedup-merge, or call any email service.

## Output: write {{RUN_DIR}}/.tmp/raw_candidates.json  ->  {"candidates": [ ...entries... ]}
Entry schema (per discovery_brief):
{
  "source": "dashboard|discovery", "journalist_id": <id|null>,
  "first_name": "", "last_name": "", "publisher": "", "domain": "", "dr": null,
  "job_title": "", "author_page": "", "beat": "",
  "articles": [{"url":"","date":"YYYY-MM-DD","title":"","on_topic":true,"in_headline":false}],
  "email": "", "email_tier": "", "email_confirmed": false, "email_candidates": [],
  "contact_count": 0, "last_contacted": null, "response_status": null,
  "articles_count_6m": null, "years_exp": null
}
(For dashboard entries, carry over journalist_id/contact_count/last_contacted/response_status/
email/expertise_tags from the shortlist record unchanged.)

Report status as: `FETCH OK dashboard=<n> discovery=<n> articles=<total>`.
