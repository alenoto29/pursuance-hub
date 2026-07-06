# MiniMax M3 — numero-verde papernest deep-dive (step 02c)

Working dir:

```bash
cd /Users/alessandro.noto/pursuance-hub/work/new-transcript
```

Goal: run `scripts/02c_extract_nv_minimax.py` on the papernest.it numero-verde transcripts
(881 no_convert primary + 200 convert control group, target selection is inside the script).
M3 only EXECUTES the commands below. It does not write code, does not modify scripts,
does not re-clean transcripts, does not touch `data/02_painpoints/` or `data/02_call_briefs/`.

Output: one JSON per transcript in `data/02c_nv_analysis/` (8 fields, enum-locked schema).
The script is resumable: re-running it skips files already done and retries only failures.

## Prompt to paste in the next M3 chat

```text
We are in /Users/alessandro.noto/pursuance-hub/work/new-transcript.

You only execute the exact commands below, in order. Do not write or modify any code.
Do not re-clean transcripts. Do not touch data/02_painpoints/ or data/02_call_briefs/.
If a command fails, show me the full error and STOP. Never improvise alternative commands.

Step 1 — QA sample:
python3 scripts/02c_extract_nv_minimax.py --sample-only 50 --workers 2

Step 2 — show me 5 JSON files from data/02c_nv_analysis/ so I can check:
- caller_expectation matches what the caller actually wanted
- thought_calling_supplier=true only when the caller believed they were talking to the supplier, not papernest
- breakdown_stage and conversion_blocker are plausible
- evidence fields are verbatim transcript excerpts

STOP here and wait for my explicit OK before continuing.

Step 3 — full run (after my OK):
python3 scripts/02c_extract_nv_minimax.py --workers 6

Step 4 — if the final summary shows fail > 0, re-run the SAME command once
(the script is resumable and retries only failed transcripts):
python3 scripts/02c_extract_nv_minimax.py --workers 6

Step 5 — aggregate + dashboard:
python3 scripts/06_nv_aggregate.py
python3 scripts/07_nv_dashboard.py

Step 6 — report back: the final ok/skip/fail counts, the coverage line printed by
06_nv_aggregate.py (gate >=95% on no_convert must be PASS), and the path output/nv_dashboard.html.

Expected: ~1081 JSON files total. Runtime roughly 1.5-2 hours with 6 workers.
If more than 50 failures accumulate, stop and show me the last 20 lines of data/errors.jsonl.
```

## Manual commands (reference)

```bash
python3 scripts/02c_extract_nv_minimax.py --sample-only 50 --workers 2   # QA sample
python3 scripts/02c_extract_nv_minimax.py --workers 6                    # full run (resumable)
python3 scripts/06_nv_aggregate.py                                       # pivot + coverage gate
python3 scripts/07_nv_dashboard.py                                       # output/nv_dashboard.html
```

## After the run (Claude/Fable, not M3)

Read `data/06_nv_pivot.json` and write `output/nv_report.md`: evidence-based answer to
"perche i transcript da numero-verde papernest non convertono", using counts + evidence_samples
from the pivot. Never invent numbers.
