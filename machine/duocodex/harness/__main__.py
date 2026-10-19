"""Explicit coordinator commands; simulated demo is the default verification path."""
import argparse
import asyncio
import json
from pathlib import Path
import sys

from .adapters import CodexAdapter, GeminiAdapter, SimulatedAdapter
from .coordinator import AdmissionError, Coordinator, Policy, execute


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state-dir', type=Path, required=True, help='Separate local journal directory')
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('status')
    demo = commands.add_parser('demo')
    demo.add_argument('--workspace', type=Path, required=True)
    demo.add_argument('--scenario', choices=('complete', 'quota-exhausted', 'process-loss', 'outcome-unknown'), default='complete')
    live = commands.add_parser('run-codex', help='Explicit quota-consuming native run; never part of tests')
    for name in ('binary', 'home', 'workspace'):
        live.add_argument('--' + name, type=Path, required=True)
    live.add_argument('--owner', required=True)
    live.add_argument('--model', required=True)
    live.add_argument('--prompt-file', type=Path, required=True)
    live.add_argument('--live', action='store_true', help='Explicitly authorize this invocation to consume quota')
    live.add_argument('--allow-unknown', action='store_true')
    probe = commands.add_parser('probe-gemini', help='Explicit isolated ACP initialize only; no login or prompt')
    for name in ('binary', 'home', 'workspace'):
        probe.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    c = Coordinator(args.state_dir)
    if args.command == 'status':
        print(json.dumps(c.status(), indent=2)); return
    if args.command == 'probe-gemini':
        a = GeminiAdapter(args.binary, args.home, args.workspace, 'unverified', 'gemini-2.5-pro')
        print(json.dumps(asyncio.run(a.probe()), indent=2)); return
    if args.command == 'demo':
        c.observe('simulated', 'demo-owner', 'unknown', capabilities=SimulatedAdapter.capabilities,
                   version=int(__import__('time').time_ns()), authoritative=True)
        s = c.session(args.workspace, 'simulated', 'demo-owner', 'simulated-v1', Policy())
        a = SimulatedAdapter(args.state_dir / 'demo-engine', args.workspace, 'demo-owner', scenario=args.scenario)
        print(json.dumps(asyncio.run(execute(c, s, a, 'synthetic verification', allow_unknown=True)), indent=2)); return
    if not args.live:
        raise AdmissionError('run-codex requires --live: this consumes quota and may execute native tools')
    if args.prompt_file.stat().st_size > 64 * 1024:
        raise AdmissionError('Prompt too large; curate requirements explicitly')
    c.observe('codex', args.owner, 'unknown', capabilities=CodexAdapter.capabilities,
               version=int(__import__('time').time_ns()))
    # Read-only, never approve: broader interactive policy needs an approval host.
    policy = Policy('read-only', 'never', False)
    s = c.session(args.workspace, 'codex', args.owner, args.model, policy)
    a = CodexAdapter(args.binary, args.home, args.workspace, args.owner, args.model, policy)
    print(json.dumps(asyncio.run(execute(c, s, a, args.prompt_file.read_text(), allow_unknown=args.allow_unknown)), indent=2))


if __name__ == '__main__':
    try:
        main()
    except (AdmissionError, OSError, ValueError):
        print('DuoCodex coordinator: operation refused or outcome unverified; inspect redacted status. No replay.', file=sys.stderr)
        sys.exit(1)
