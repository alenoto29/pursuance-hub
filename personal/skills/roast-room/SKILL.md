---
name: roast-room
description: "Run Nate Herk's Roast Room council in Codex: seven simulated business advisors debate a decision and produce a scored verdict in the local live room. Use for roast-room, founder council, or a named advisor consult."
---

# Roast Room for Codex

## Intent
Run the original sourced council protocol and live viewer from this workspace,
using Codex for reasoning without Anthropic API calls.

## Gotchas
- The viewer is not an AI runner. Its Claude Code labels refer to the original
  runtime; decisions go in this chat using `$roast-room`.
- Upstream paths are relative to its own root, not the hub root.
- The original `npm run smoke` calls Anthropic; do not use it for this integration.

## Runtime Rules
1. Resolve the hub root from this file (`personal/skills/roast-room/SKILL.md`).
   The council root is `<hub>/personal/tools/roast-room/upstream`.
2. Read the original `.claude/skills/roast-room/SKILL.md` under that root in full,
   then the references it requires. Use its modes, prompts, scoring and schemas.
3. Substitute `$roast-room` for Claude's slash command. Use available Codex user
   input tools or chat for the brief questions; never invent business facts.
4. For seat agents use Codex subagents when available, giving each its original
   `.claude/agents/council-<seat>.md`, absolute root and round prompt. Batch within
   the runtime's concurrency limit; collect the full round before starting the next.
   If delegation is unavailable, use upstream's explicit sequential fallback and
   disclose reduced independence. Do not claim separate agents in that mode.
5. Preserve parser keys, seat IDs, headings and verdict labels in English. Write
   explanatory prose in the user's language; sourced quotes stay verbatim.
6. Start only viewer mode via `bash personal/tools/roast-room/start.sh` from the
   hub, if needed. This integration uses port 4731: override upstream's 4730 URLs
   in all user-facing messages. Do not configure keys, use the API runner or invoke another CLI.
7. Treat advisors as simulations. Use their sourced brains, never fabricated quotes.

## Test Prompt
- `$roast-room --quick`: ask for the missing decision and context; create no fake council.
- `$roast-room ask hormozi <offer question>`: one sourced consult, no scored council.
- `$roast-room --seats hormozi,buffett <complete brief>`: exactly two seats;
  viewer reads the saved rounds and verdict with option scores.

## Input
A business decision and context; optional `--quick`, `--seats a,b`, or `ask <seat>`.

## Workflow
1. Check upstream exists. If absent, run `bash personal/tools/roast-room/setup.sh`;
   network or protected skill-directory writes may require tool approval.
2. Follow the original protocol with the runtime adaptations above. Run all file
   commands with the absolute council root or an explicit working directory.
3. Store councils in upstream `sessions/YYYY-MM-DD-<slug>/`; if a name exists,
   choose a unique suffix rather than overwriting a prior council.
4. Verify attributed quotes with upstream `scripts/check_quotes.py`, recompute
   scores using `references/scoring.md`, and write `verdict.json` last.
5. Return a short verdict, mode, report path and http://localhost:4731 for the PDF.

## Output Contract
Use upstream `references/live-room.md` exactly: `brief.md`, `council.json`, round
Markdown cards, `cruxes.json`, optional draft/ratification, `verdict.md` and
`verdict.json`. Consult mode returns a sourced chat answer without session files.

## QA Gates
- Every selected seat scores every option; weights and overrides follow upstream.
- No missing cards; no unverified attributed quotes in the final verdict.
- Viewer can load the session; no Anthropic requests made by this workflow.
