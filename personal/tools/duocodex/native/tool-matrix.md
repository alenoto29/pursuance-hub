# Personal harness tool capabilities

The harness uses the Codex CLI and its own agent loop. It only authenticates to
ChatGPT accounts A and B. The local MCP server implements portable capabilities;
it does not execute Claude Code or import Anthropic prompts, credentials or code.

## Native versus added tools

| Capability | Owner | Behavior |
| --- | --- | --- |
| Shell, interactive processes, patches, images | Native Codex | Keep native execution and sandbox/approval policy. |
| Subagents and agent messaging | Native Codex | Keep native contexts, lifecycle and result delivery. |
| Web search, plans, skills, MCP resources | Native Codex | Availability follows CLI configuration and enabled integrations. |
| `Read`, `Write`, `Edit`, `Glob`, `Grep` | Local MCP | Optional structured file interface within workspace; unique exact edits; bounded searches. |
| `NotebookEdit` | Local MCP | Insert/replace/delete nbformat 4 cells; preserve metadata, clear edited code outputs. |
| `TaskCreate`, `TaskGet`, `TaskList`, `TaskUpdate` | Local MCP | Persistent task board with process-safe locking and atomic JSON writes. |
| `WebFetch` | Local MCP | Public HTTP/HTTPS text and HTML extraction; no cookie jar or imported authentication. |
| `LSP` | Local MCP | Actual stdio language-server calls for symbols, definitions, references and diagnostics. |
| `AccountStatus`, `AccountSelect` | Local MCP | Public quota summaries; change routing preference for the next turn only. |

Claude Code documents the analogous file, notebook, task, web, LSP and account-
independent agent operations in its [tools reference](https://code.claude.com/docs/en/tools-reference).
Its cloud publishing, Routines and hosted delivery tools require Anthropic services;
those are not included here.

MCP provides the extension boundary for local custom tools, rather than copying
another harness's execution machinery. See [Anthropic MCP documentation](https://code.claude.com/docs/en/mcp).
Subagents have distinct context and tool lifecycles, which is why they remain
native: [subagent documentation](https://code.claude.com/docs/en/sub-agents).
Hooks require an event and payload adapter; they are not replicated by a tool
with the same name: [hook documentation](https://code.claude.com/docs/en/hooks).

## Invocation and state contract

```sh
python3 native/mcp_tools.py --workspace /path/to/project \
  --state-dir /path/to/local/runtime-state \
  --lsp-bin-dir /path/to/language-server/node_modules/.bin
```

The transport is newline-delimited JSON-RPC on stdin/stdout, with MCP
`initialize`, `ping`, `tools/list` and `tools/call`. Diagnostics/logging must not
be printed to stdout outside protocol responses.

The runtime state directory contains only these tool-owned files:

- `tasks.json`, `tasks.lock`: shared persistent task board.
- `routing.json`, `routing.lock`: selection preference under the `account` key
  (`A`, `B`, `auto`); existing additional routing fields are preserved.
- `account-status.json`: read-only public quota snapshot produced by the account
  router. This file must never contain credentials.

Filesystem paths resolve under the workspace, rejecting traversal and symlink
escapes. Tool state writes are explicitly confined to the state files above.
These path checks are a scope guard, not an OS sandbox; Codex still owns shell
sandboxing. Do not run this tool with a workspace an untrusted process can mutate
concurrently if race-proof isolation is required.

## Practical limits

- `Read`/`Write` cap text at 2 MB. `Read` displays at most 2,000 lines per call.
  `Grep` skips files over 1 MB and returns at most 200 matches. `Glob` returns at
  most 1,000 paths. Binary/media files use native tools.
- `NotebookEdit` indexes cells from zero. Insert/replace require `source`; code
  output and execution count are cleared only on the edited cell.
- `WebFetch` allows 1–30 seconds and at most 2 MB. Redirect destinations undergo
  the same URL checks. HTML scripts/styles are omitted. Results are marked
  untrusted and may be truncated. It does not provide browser rendering or login.
- `LSP` supports Python, JS/TS/JSX/TSX, HTML, CSS and JSON when the corresponding
  installed executable is available. TypeScript requires a runtime containing
  `typescript/lib/tsserver.js` (the TypeScript 7 package does not contain it).
  Automatic typing acquisition is disabled. Servers are started per call, so large
  projects can incur startup costs. Requests time out after 15 seconds; positions
  are zero-indexed UTF-16 coordinates. Servers use project files/dependencies,
  not a replacement Codex shell or agent. Server-requested edits are rejected.
- Tasks support `pending`, `in_progress`, `completed`, `deleted`, plus subject and
  description. They do not implement a team scheduler or dependency graph.
- Account selection does not interrupt an active turn. It does not grant more
  quota or merge subscriptions. The router owns quota refresh and switching.

## Verification

```sh
python3 -m unittest discover -s native/tests -v
DUOCODEX_LSP_BIN_DIR=/path/to/node_modules/.bin \
  python3 -m unittest discover -s native/tests -v
```

Tests cover path/symlink escape, ambiguous editing, notebook preservation, task
concurrency/persistence, next-turn routing, MCP transport, HTTP redirects/content
limits, and real LSP framing against a fake server. The optional smoke test calls
installed pyright symbols/diagnostics and a TypeScript definition lookup without
any model inference.
