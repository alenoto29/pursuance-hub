# Tool ownership and policy

Native provider engines own shell, processes, patches, filesystem reads, search,
network, images, agents and approvals. DuoCodex does not grant extra OS authority
through MCP. Availability follows the selected engine's configuration and session
policy; another provider may have different tools.

| Capability | Owner | Current behavior |
| --- | --- | --- |
| Shell, patches, files, searches, network, agents | Native engine | Preserve native sandbox and approvals. |
| Read, Write, Edit, Glob, Grep, WebFetch, NotebookEdit | Disabled MCP duplicates | Not advertised; calls fail before file/network work. Use native tools. |
| LSP | Disabled | Legacy Python entry point rejects before spawning. Native policy mapping is required before restoring language servers. |
| TaskCreate/Get/List/Update | Local MCP | Canonical-workspace board, bounded state, cancellable lock, atomic replacement. |
| AccountStatus | Local MCP | Allowlisted public fields, quota freshness, permission and windows; strips emails, owners and unknown provider payloads. |
| AccountSelect | Local MCP | New-session preference A/B/auto; close the pinned engine and choose the preferred owner in a new session. |

The previous file-prefix checks did not implement read-only mode, protected roots,
extra grants or escalation. A process launched as an LSP can execute project
plugins regardless of rejecting `workspace/applyEdit`. These capabilities have
been removed rather than advertised as sandboxed. Diagnostics completeness and
sandboxed LSP execution remain unavailable. Notebook changes use native patches;
there is currently no MCP notebook transform interface.

## Invocation and migration

```sh
python3 native/mcp_tools.py --workspace /path/to/project \
  --state-dir /path/to/local/runtime-state
```

`--lsp-bin-dir` is accepted for old launchers but never enables language servers.
No tool reads arbitrary workspace files. State-directory ownership must be
restricted to the local user/coordinator; task state is user content, not a secret
store. State reads reject symlinks and nonregular files.

`tasks-v2.json` stores version 2 boards keyed by SHA-256 of the canonical absolute
workspace path. Symlink aliases share a board; different workspace paths do not.
Moving a workspace changes its board key: migration must be explicit. Task IDs
cannot access a foreign workspace board. Cross-project lookup is not exposed.

On first task access, existing `tasks.json` is copied into the explicit
`unassigned` board. The original is preserved unchanged. Every task tool accepts
`board: "unassigned"` for intentional access; the default is `"workspace"`.
All boards share one process-safe lock and atomic state file. The state budget is
1 MiB and 1,000 tasks; strings are capped at 64 KiB. Larger legacy state is
rejected without deleting it, requiring a separately reviewed migration.

`routing.json` preserves coordinator-owned fields during AccountSelect. Status
reads only `account-status.json` and `routing.json`; authentication is never read.
AccountStatus deliberately strips unknown fields rather than trusting that a
producer kept its provider payload private. Unknown quota windows remain empty,
permissions remain null when unknown, and freshness is provided by the router.

## Protocol and resource contract

The stdio transport uses newline-delimited JSON-RPC 2.0. Supported MCP versions
are 2024-11-05, 2025-03-26 and 2025-06-18; unsupported requested versions negotiate
2025-06-18, never an arbitrary echoed value. Clients initialize, then send
`notifications/initialized`; ping works before initialization. Other requests
before readiness fail. See the official [MCP lifecycle](https://modelcontextprotocol.io/specification/2025-06-18/basic/lifecycle).

Malformed JSON returns -32700; invalid envelopes return -32600. Integer zero
is a valid ID. Notifications do not receive replies. Unknown/already-completed
cancellations are ignored, following [MCP cancellation](https://modelcontextprotocol.io/specification/2025-06-18/basic/utilities/cancellation).

Input frames are capped at 256 KiB and state reads at 1 MiB before JSON parsing,
and oversized frames close the input transport after an error without draining
an unbounded tail. Nonstandard JSON constants are rejected as parse errors.
Initialize requires string client name/version fields.
There are at most 16 pending mutation/task requests with two workers. Lock waiting
has a one-second deadline and cancellation checks. Ping and cancellation are
handled independently of blocked state operations. AccountStatus reads bounded
regular state files directly without waiting for task workers. There are no HTTP, regex or
LSP workers/descendants to abandon. A stopped stdout consumer causes termination
after one second of backpressure rather than unbounded queued output.

Cancellation before a mutation prevents it. Cancellation racing a completed
atomic write may suppress its response; it does not undo the write or permit
replay. Inspect/reconcile task state before retrying an uncertain mutation.
Regular-file local filesystem operations are assumed to complete; these budgets
are not a guarantee for a stalled OS/filesystem. No security boundary is claimed
against a malicious process already able to replace the coordinator's state root.

## Verification

```sh
python3 -m unittest discover -s native/tests -p test_mcp_tools.py -v
```

Offline tests use synthetic state and include disabled protected-path operations,
no LSP spawning, pathological regex/network rejection followed by AccountStatus,
workspace isolation, canonical aliases, preserved unassigned migration, concurrent
tasks, failure before atomic replace, state/frame limits, protocol versions and
errors, notification floods, ping during a held lock, and cancellation without
mutation. Previous real-LSP/network tests are intentionally retired with those
capabilities; passing this suite does not claim those features work.
