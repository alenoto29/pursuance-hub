# Upgrade DuoCodex to a personal native harness

## Why
The Python chat prototype omits native Codex TUI features and transfers history as text. Alessandro asks for his own copy of Codex CLI, keeping two ChatGPT subscriptions and adding capabilities similar to Claude Code, without using a Claude model/account.

## What Changes
- Pin and copy the open-source Codex release matching installed 0.162.1, preserve its license, build a small opt-in fork and expose the real native TUI.
- Add a local Unix WebSocket routing proxy in front of a single persistent native app-server. Reload managed ChatGPT auth between turns without restarting the engine or creating a new thread.
- Keep the two existing account profiles and credentials outside Git; preserve native sessions, approvals, live processes, images, skills, MCP and subagent orchestration.
- Add a local MCP toolbox for structured file access, persistent tasks, notebook cells, HTTP fetch and real language-server operations. Use native shell/search/agents rather than duplicating them outside their sandbox.
- Supply a capability matrix and portable build/install scripts. No proprietary Claude code, prompts or services are copied.

## Impact
Only DuoCodex and its new OpenSpec change. Existing standalone Codex, desktop login, Claude installation and unrelated project changes remain independent. Local source/toolchain/build artifacts live outside committed source; the branch stores pinned provenance and the patch, not a large upstream vendor tree or binaries.
