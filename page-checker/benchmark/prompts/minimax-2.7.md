# Claude Code Terminal Prompt - MiniMax 2.7

Use this from `/Users/alessandro.noto/pursuance-hub`.

Run two fresh Claude Code sessions with model `minimax-2.7`:

1. Send `normal mode` as its own message, then paste the NORMAL RUN PROMPT.
2. Start a fresh session with `minimax-2.7`. Send `/caveman ultra` as its own message, then paste the CAVEMAN RUN PROMPT.

Do not read old page-checker reports before running. Old scratch reports would contaminate the benchmark.

## NORMAL RUN PROMPT

```text
Benchmark page-checker on MiniMax 2.7, normal mode.

Model label: MiniMax 2.7
Model slug: minimax-2.7
Mode: normal

You are running a benchmark, not improving the skill. Do not edit skill/reference files. Write outputs only under:
/Users/alessandro.noto/pursuance-hub/page-checker/benchmark/runs/minimax-2.7/

Read and follow:
/Users/alessandro.noto/pursuance-hub/page-checker/benchmark/REPORT_CONTRACT.md

Target URL:
https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/numero-verde-contatti-assistenza/

Important controls:
- Do not use caveman compression in this run.
- Do not read existing reports under page-checker/scratch, work/seo/team-kit/skills/page-checker/reports/test, or benchmark/runs from other models.
- Use official/primary sources first for fact-checking. If no qualified source confirms a claim, mark it unconfirmed.
- Use scripts where available:
  - /Users/alessandro.noto/pursuance-hub/page-checker/Script pyton/score_headings.py
  - /Users/alessandro.noto/pursuance-hub/page-checker/Script pyton/compute_gulpease.py
- For large references, use targeted search/extraction. Do not dump the full link_pool.json or italian-exemplars.md into context.
- Exact token metrics required. Use the local parser. If unavailable, write UNAVAILABLE and why. Do not estimate exact token numbers.

At the first tool call, initialize:
cd /Users/alessandro.noto/pursuance-hub
mkdir -p page-checker/benchmark/runs/minimax-2.7
TRANSCRIPT=$(python3 page-checker/benchmark/tools/usage_delta.py latest --cwd /Users/alessandro.noto/pursuance-hub)
RUN_START=$(python3 page-checker/benchmark/tools/usage_delta.py last-user --transcript "$TRANSCRIPT")
METRICS=page-checker/benchmark/runs/minimax-2.7/normal_metrics.jsonl
: > "$METRICS"

For every pipeline step in REPORT_CONTRACT.md:
1. MARK=$(python3 page-checker/benchmark/tools/usage_delta.py mark --transcript "$TRANSCRIPT")
2. T0=$(date +%s)
3. Do only that step.
4. T1=$(date +%s)
5. python3 page-checker/benchmark/tools/usage_delta.py delta --transcript "$TRANSCRIPT" --from-line "$MARK" --label "normal:<step_name>" --wall-time-seconds "$((T1-T0))" --jsonl "$METRICS"

After report_compose, capture total:
END_MARK=$(python3 page-checker/benchmark/tools/usage_delta.py mark --transcript "$TRANSCRIPT")
python3 page-checker/benchmark/tools/usage_delta.py delta --transcript "$TRANSCRIPT" --from-line "$RUN_START" --to-line "$END_MARK" --label "normal:total_run" --jsonl "$METRICS"

Write:
- page-checker/benchmark/runs/minimax-2.7/normal_report.md
- page-checker/benchmark/runs/minimax-2.7/report.md with caveman marked PENDING if caveman_report.md does not exist yet

Final assistant reply: only paths written and whether metrics were exact.
```

## CAVEMAN RUN PROMPT

```text
Benchmark page-checker on MiniMax 2.7, caveman ultra mode.

Model label: MiniMax 2.7
Model slug: minimax-2.7
Mode: caveman

You are running a benchmark, not improving the skill. Do not edit skill/reference files. Write outputs only under:
/Users/alessandro.noto/pursuance-hub/page-checker/benchmark/runs/minimax-2.7/

Read and follow:
/Users/alessandro.noto/pursuance-hub/page-checker/benchmark/REPORT_CONTRACT.md

Target URL:
https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/numero-verde-contatti-assistenza/

Important controls:
- Use caveman ultra compression for assistant prose and report style where compatible with accuracy.
- Keep full technical accuracy. Do not omit required findings/evidence/fixes just to be terse.
- Do not read existing reports under page-checker/scratch, work/seo/team-kit/skills/page-checker/reports/test, or benchmark/runs from other models.
- You may read page-checker/benchmark/runs/minimax-2.7/normal_report.md and normal_metrics.jsonl to build the final combined report.
- Use official/primary sources first for fact-checking. If no qualified source confirms a claim, mark it unconfirmed.
- Use scripts where available:
  - /Users/alessandro.noto/pursuance-hub/page-checker/Script pyton/score_headings.py
  - /Users/alessandro.noto/pursuance-hub/page-checker/Script pyton/compute_gulpease.py
- For large references, use targeted search/extraction. Do not dump the full link_pool.json or italian-exemplars.md into context.
- Exact token metrics required. Use the local parser. If unavailable, write UNAVAILABLE and why. Do not estimate exact token numbers.

At the first tool call, initialize:
cd /Users/alessandro.noto/pursuance-hub
mkdir -p page-checker/benchmark/runs/minimax-2.7
TRANSCRIPT=$(python3 page-checker/benchmark/tools/usage_delta.py latest --cwd /Users/alessandro.noto/pursuance-hub)
RUN_START=$(python3 page-checker/benchmark/tools/usage_delta.py last-user --transcript "$TRANSCRIPT")
METRICS=page-checker/benchmark/runs/minimax-2.7/caveman_metrics.jsonl
: > "$METRICS"

For every pipeline step in REPORT_CONTRACT.md:
1. MARK=$(python3 page-checker/benchmark/tools/usage_delta.py mark --transcript "$TRANSCRIPT")
2. T0=$(date +%s)
3. Do only that step.
4. T1=$(date +%s)
5. python3 page-checker/benchmark/tools/usage_delta.py delta --transcript "$TRANSCRIPT" --from-line "$MARK" --label "caveman:<step_name>" --wall-time-seconds "$((T1-T0))" --jsonl "$METRICS"

After report_compose, capture total:
END_MARK=$(python3 page-checker/benchmark/tools/usage_delta.py mark --transcript "$TRANSCRIPT")
python3 page-checker/benchmark/tools/usage_delta.py delta --transcript "$TRANSCRIPT" --from-line "$RUN_START" --to-line "$END_MARK" --label "caveman:total_run" --jsonl "$METRICS"

Write:
- page-checker/benchmark/runs/minimax-2.7/caveman_report.md
- page-checker/benchmark/runs/minimax-2.7/report.md final combined report, using REPORT_CONTRACT.md structure

Final assistant reply: only paths written and whether metrics were exact.
```
