# Roast Room on Codex

Local integration of https://github.com/nateherkai/roast-room at
`f5e7b631a172ecc8ef5488760654ad37f24204b0`. Requires Node >=20, Git and Python 3
for quote verification. No npm dependencies or API key for viewer mode.

From the hub root:

```bash
bash personal/tools/roast-room/setup.sh
bash personal/tools/roast-room/start.sh
```

Open http://localhost:4731 and leave the viewer running. In Codex, type:

```text
$roast-room --quick <your decision and business context>
$roast-room --seats hormozi,buffett <your decision>
$roast-room ask hormozi <your question>
```

The skill becomes available on the next turn; restart Codex if it does not appear.
The original UI says Claude Code: enter the decision in Codex instead. The page
plays files written by Codex; its optional Anthropic API runner is not used.
Port 4731 keeps this viewer separate from the existing installation on 4730.
Full mode uses all seven simulated advisors over three rounds. The adapter uses
independent subagents when available, with the original sequential fallback.

Upstream is a separate, ignored Git checkout. Sessions and examples live in
`upstream/sessions/`; use Past sessions to replay the three shipped examples and
Download PDF to export a verdict. Generated sessions stay on this laptop. On
another laptop rerun setup after syncing these integration files; sessions are
not synchronized. Stop the viewer with Ctrl+C in its terminal.
