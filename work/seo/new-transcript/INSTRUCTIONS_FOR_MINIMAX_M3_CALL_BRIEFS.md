# MiniMax M3 call brief enrichment

Working dir:

```bash
cd /Users/alessandro.noto/pursuance-hub/work/new-transcript
```

Goal: process only the 1871 already-cleaned transcripts in `data/01_cleaned/`.
Do not re-run cleaning. Do not touch `data/02_painpoints/`.

The output is one JSON per transcript in `data/02_call_briefs/`, with:

- `primary_call_reason`
- `primary_call_reason_evidence`
- `conversation_stop_reason`
- `conversation_stop_reason_evidence`
- `quick_summary`
- `confidence`

## Prompt to paste in the next M3 chat

```text
We are in /Users/alessandro.noto/pursuance-hub/work/new-transcript.

Run the existing Python enrichment script with Ollama model minimax-m3:cloud.
Use only the 1871 transcripts already present in data/01_cleaned/.
Do not re-clean transcripts and do not modify data/02_painpoints/.

First run a QA sample:
python3 scripts/02b_extract_call_briefs_minimax.py --sample-only 50 --workers 2

Then show me 5 generated JSON files from data/02_call_briefs/ so I can check:
- primary_call_reason is the initial reason for the call, normally from the first part
- conversation_stop_reason is the main reason the conversation stops or does not become a contract
- quick_summary is faithful and short
- evidence fields are direct transcript excerpts when possible

If the sample is good, run the full job:
python3 scripts/02b_extract_call_briefs_minimax.py --workers 6

After it finishes, run:
python3 scripts/99_check_errors.py
python3 scripts/04_aggregate.py
python3 scripts/05_dashboard.py

Expected target: about 1871 call brief JSON files, resumable if interrupted.
Keep total runtime under about 2 hours. If many failures happen, stop and show the error summary.
```

## Manual commands

Sample:

```bash
python3 scripts/02b_extract_call_briefs_minimax.py --sample-only 50 --workers 2
```

Full run:

```bash
python3 scripts/02b_extract_call_briefs_minimax.py --workers 6
```

Verify and rebuild dashboard:

```bash
python3 scripts/99_check_errors.py
python3 scripts/04_aggregate.py
python3 scripts/05_dashboard.py
```
