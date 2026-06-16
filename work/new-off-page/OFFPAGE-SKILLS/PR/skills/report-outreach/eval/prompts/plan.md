ROLE: `first` (plan) — report-outreach benchmark. You are a single-shot subagent.
Your final output is NOT shown to a human; just write the file and report a one-line status.

## Task
Read the report and produce the editorial PLAN as JSON. Freeze every editorial decision.
NO web search, NO journalists, NO emails in the plan — only strategy.

## Inputs (fixed, do NOT invent)
- report.docx: {{DOCX_ABS}}
- topic: {{TOPIC}}
- angle: {{ANGLE}}
- report_type: {{REPORT_TYPE}}   (TOP | MID — copy verbatim)
- market: IT
- run_date: {{RUN_DATE}}         (use exactly this; never read system date)

## Steps
1. Extract the report text from the .docx (it is a zip: read `word/document.xml`, strip tags).
2. Build the plan per the schema below. `headline_hooks` MUST be real numbers/claims that
   appear in the report — quote them faithfully, never invent.
3. `topic_expansion` MUST include the COARSE dashboard tag vocabulary relevant to this topic
   (at least the pertinent ones of: Energia, Ambiente, Clima, Sostenibilità, Economia, Politica,
   Consumi, Casa) — otherwise the DB shortlist pre-filter under-matches.
4. `seed_publishers`: 5-10 Italian outlets plausibly covering this topic (domains).
   NEVER include a blacklisted domain ({{BLACKLIST}}) — they are excluded downstream, so a
   seed slot spent on one is wasted.
5. Write to: {{PLAN_OUT}}   (i.e. <run-dir>/PLAN/{{SLUG}}_plan.json)

## Schema (exact keys)
{
  "report_name": "...", "report_type": "{{REPORT_TYPE}}",
  "topic": "{{TOPIC}}", "angle": "{{ANGLE}}", "market": "IT", "run_date": "{{RUN_DATE}}",
  "topic_core": ["...", "..."],
  "topic_expansion": ["... incl coarse tags ..."],
  "headline_hooks": ["real claim from report", "..."],
  "seed_publishers": ["corriere.it", "..."],
  "scoring_weights": {},
  "email_pattern_hints": {},
  "publisher_email_domain": {}
}

Report status as: `PLAN OK <slug> hooks=<n> core=<n> expansion=<n>`.
