# Page Checker Benchmark Contract

Use this contract for every model run. Goal: comparable reports, comparable token usage, no invented metrics.

## Fixed Inputs

- Skill root: `/Users/alessandro.noto/pursuance-hub/page-checker`
- Primary skill spec: `/Users/alessandro.noto/pursuance-hub/page-checker/Altro/controllo pagine generico.md`
- Strict fact-check spec: `/Users/alessandro.noto/pursuance-hub/page-checker/Altro/SKILL.md`
- Target URL: `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/numero-verde-contatti-assistenza/`
- Working directory: `/Users/alessandro.noto/pursuance-hub`

Keep the same URL across all models unless Alessandro explicitly changes it.

## Output Paths

Each model writes under:

`/Users/alessandro.noto/pursuance-hub/page-checker/benchmark/runs/<model-slug>/`

Required files:

- `normal_report.md`: page-checker output without caveman compression
- `normal_metrics.jsonl`: usage delta rows for normal run
- `caveman_report.md`: page-checker output with caveman ultra compression
- `caveman_metrics.jsonl`: usage delta rows for caveman run
- `report.md`: final combined report for that model

Do not edit skill/reference files during benchmark.

## Pipeline Steps

Measure usage delta for each step:

1. `preflight_context`: transcript detection, read this contract, read only the needed skill specs.
2. `fetch_extract`: fetch target page, extract visible text, headings, links, claim candidates.
3. `fact_check`: verify claims with primary sources where possible. Use official provider/ARERA/MIMIT sources first. Search 2025/2026 updates before validating.
4. `italian_quality`: grammar/syntax/register/Gulpease. Use `compute_gulpease.py` on 3 samples.
5. `ai_spam_headings`: run `score_headings.py`; inspect AI/spam red flags.
6. `internal_linking_mobile`: check in-body internal links against `link_pool.json`; inspect mobile UX risks.
7. `report_compose`: write the run report and metrics summary.

Also record `total_run` from the last user prompt line to the end of the run. If exact usage cannot be read, write `UNAVAILABLE` and explain why. Do not estimate exact token values.

## Usage Metrics

Use `/Users/alessandro.noto/pursuance-hub/page-checker/benchmark/tools/usage_delta.py`.

Required columns/keys:

- `input_tokens`
- `output_tokens`
- `cache_read_input_tokens`
- `cache_creation_input_tokens`
- `web_search_requests`
- `web_fetch_requests`
- `wall_time_seconds`

For step metrics, append one JSON object per step to the relevant `*_metrics.jsonl`.

## Report Reliability Requirements

Every finding needs:

- Severity: `CRITICO`, `MEDIO`, or `BASSO`
- Pillar: `fact_check`, `italian_quality`, `ai_spam_headings`, `internal_linking`, or `mobile_ux`
- Location: H2/section/anchor/claim
- Evidence: source URL, deterministic script output, or page excerpt
- Fix: one concrete action
- Confidence: `high`, `medium`, or `low`

Classify facts:

- `confirmed`: primary source confirms
- `approx`: true in substance, imprecise in detail
- `unconfirmed`: no qualified source found
- `wrong`: source contradicts page
- `obsolete`: likely outdated or stale

Do not count positive confirmations as findings. Positive confirmations can appear only in audit notes or source list.

## Final `report.md` Structure

```markdown
# Page Checker Benchmark Report - <model-label>

**Model:** ...
**Target URL:** ...
**Date:** ...
**Run paths:** ...

## Benchmark Summary

| Mode | Wall time | Input | Output | Cache read | Cache creation | WebSearch | WebFetch | Notes |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| normal | ... | ... | ... | ... | ... | ... | ... | ... |
| caveman | ... | ... | ... | ... | ... | ... | ... | ... |

## Step Usage

| Mode | Step | Wall time | Input | Output | Cache read | Cache creation |
|---|---|---:|---:|---:|---:|---:|

## Findings - Normal

[negative findings only]

## Findings - Caveman

[negative findings only]

## Reliability Self-Audit

- Claims extracted: ...
- Claims verified with primary sources: ...
- Claims left unconfirmed: ...
- Script checks run: ...
- Weak points / possible misses: ...
- Most reliable findings: ...
- Findings with false-positive risk: ...

## Sources

[source links used]
```

## Pricing Notes

If provider pricing is available in the terminal/config, record it with source. Otherwise leave pricing as `UNKNOWN`. Do not invent prices; Alessandro will normalize cost after all reports exist.
