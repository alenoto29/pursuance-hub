#!/usr/bin/env python3
"""Launch the actual personal Codex TUI and its local account-routing harness."""
import argparse
import asyncio
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = Path.home() / '.local' / 'share' / 'duocodex'
NATIVE = ROOT / 'native'


def runtime_python():
    return NATIVE / 'runtime' / 'venv' / 'bin' / 'python'


def ensure_environment():
    python = runtime_python()
    if not python.is_file():
        raise RuntimeError('Runtime non installato: esegui native/setup.sh.')
    if Path(sys.prefix).resolve() != python.parent.parent.resolve():
        os.execv(str(python), [str(python), str(HERE / 'launcher.py'), *sys.argv[1:]])


def config(home, cwd, state):
    def quoted(value):
        return json.dumps(str(value), ensure_ascii=False)
    home.mkdir(parents=True, exist_ok=True, mode=0o700)
    home.chmod(0o700)
    contents = (
        'cli_auth_credentials_store = "file"\nforced_login_method = "chatgpt"\n'
        'approval_policy = "on-request"\nsandbox_mode = "workspace-write"\nweb_search = "live"\n'
        'developer_instructions = "Use the native Codex tools for shell, agents, images, plans and search. '
        'The duocodex MCP adds structured files, tasks, notebooks, WebFetch and LSP. '
        'AccountStatus reports both profiles; AccountSelect changes only the preference for a future turn. '\
        'Never read or expose authentication files or tokens to answer an account question."\n'
        '[features]\nmulti_agent = true\n'
        '[tui]\nstatus_line = ["model-with-reasoning", "current-dir", "five-hour-limit", "weekly-limit", "context-remaining"]\n'
        '[mcp_servers.duocodex]\ncommand = ' + quoted(runtime_python()) + '\n'
        'args = [' + ', '.join(quoted(a) for a in [HERE / 'mcp_tools.py', '--workspace', cwd,
                 '--state-dir', state, '--lsp-bin-dir', NATIVE / 'runtime' / 'lsp' / 'node_modules' / '.bin']) + ']\n'
        'startup_timeout_sec = 20\ntool_timeout_sec = 60\n')
    path = home / 'config.toml'
    if path.exists():
        # Keep model, permissions and user-added integrations; only our workspace binding changes.
        current = path.read_text()
        managed_section = contents[contents.index('[mcp_servers.duocodex]'):]
        pattern = r'(?ms)^\[mcp_servers\.duocodex\]\n.*?(?=^\[|\Z)'
        if re.search(pattern, current):
            contents = re.sub(pattern, lambda _: managed_section, current)
        else:
            contents = current.rstrip() + '\n' + managed_section
    path.write_text(contents)
    path.chmod(0o600)
    skills = home / 'skills'
    skills.mkdir(exist_ok=True, mode=0o700)
    for origin in (Path.home() / '.codex' / 'skills', Path.home() / '.claude' / 'skills'):
        if origin.is_dir():
            for entry in origin.iterdir():
                target = skills / entry.name
                if not target.exists() and not target.is_symlink():
                    target.symlink_to(entry, target_is_directory=entry.is_dir())


async def run_native(cwd, extra, bucket):
    from websockets.asyncio.server import unix_serve
    from proxy import Router
    binary = NATIVE / 'bin' / 'codex'
    if not binary.exists():
        raise RuntimeError('Fork nativo non compilato: esegui native/build.py.')
    lock = (NATIVE / 'harness.lock').open('a')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        lock.close()
        raise RuntimeError('DuoCodex nativo è già aperto; usa quella finestra.') from None
    try:
        home = NATIVE / 'home'
        state = home / 'custom-state'
        state.mkdir(parents=True, exist_ok=True, mode=0o700)
        config(home, cwd, state)
        router = Router(binary, ROOT, home, state, bucket, workspace=cwd)
        router.install_initial_credentials()
        native_commands = {'exec', 'review', 'cloud', 'mcp', 'plugin', 'features', 'doctor',
                           'sandbox', 'agents', 'completion', 'apply', 'queue', 'archive', 'unarchive', 'delete'}
        if extra and extra[0] in native_commands:
            # A non-interactive CLI invocation is one job: select its account once, before launch.
            if extra[0] in {'exec', 'review', 'cloud'}:
                await router.backend.start()
                await router.backend.call('initialize', {'clientInfo': {'name': 'duocodex_job', 'version': '1.0'}})
                await router.backend.send({'method': 'initialized', 'params': {}})
                await router.preflight()
                await router.backend.close()
            env = {**os.environ, 'CODEX_HOME': str(home), 'DUOCODEX_MANAGED_AUTH_RELOAD': '1'}
            for key in ('OPENAI_API_KEY', 'CODEX_API_KEY', 'CODEX_ACCESS_TOKEN'):
                env.pop(key, None)
            job = await asyncio.create_subprocess_exec(str(binary), '--no-daemon', *extra, env=env, cwd=str(cwd))
            return await job.wait()
        socket = NATIVE / 'router.sock'
        socket.unlink(missing_ok=True)
        async with unix_serve(router.serve, str(socket), max_size=128 * 1024 * 1024, compression=None):
            socket.chmod(0o600)
            env = {**os.environ, 'CODEX_HOME': str(home), 'DUOCODEX_MANAGED_AUTH_RELOAD': '1'}
            for key in ('OPENAI_API_KEY', 'CODEX_API_KEY', 'CODEX_ACCESS_TOKEN'):
                env.pop(key, None)
            terminal = await asyncio.create_subprocess_exec(
                str(binary), '--remote', 'unix://' + str(socket), '-C', str(cwd), *extra, env=env, cwd=str(cwd))
            try:
                return await terminal.wait()
            finally:
                if terminal.returncode is None:
                    terminal.terminate()
                    await terminal.wait()
    finally:
        if 'router' in locals():
            await router.backend.close()
            try:
                router.export_refreshed_credentials()
            except RuntimeError:
                pass
        (NATIVE / 'router.sock').unlink(missing_ok=True)
        lock.close()


def main():
    os.umask(0o077)
    ensure_environment()
    if sys.argv[1:2] in (['--help'], ['-h'], ['--version'], ['-V']):
        return subprocess.call([str(NATIVE / 'bin' / 'codex'), *sys.argv[1:]],
                               env={**os.environ, 'DUOCODEX_MANAGED_AUTH_RELOAD': '1'})
    if sys.argv[1:2] in (['login'], ['status']) or '--legacy' in sys.argv[1:]:
        arguments = [a for a in sys.argv[1:] if a != '--legacy']
        if sys.argv[1:2] == ['status'] and (NATIVE / 'home' / 'custom-state' / 'account-status.json').exists():
            data = json.loads((NATIVE / 'home' / 'custom-state' / 'account-status.json').read_text())
            updated = time.strftime('%d/%m %H:%M:%S', time.localtime(data['updatedAt']))
            print(f'DuoCodex · account attivo {data.get("selectedAccount", "—")} · aggiornato {updated}')
            for name, account in data['accounts'].items():
                print(f'\n{name} · {account.get("email") or "login mancante"}')
                if account.get('error'):
                    print(f'  {account["error"]}')
                for w in account['windows']:
                    label = 'settimana' if w['minutes'] == 10080 else f'{w["minutes"] / 60:g}h'
                    reset = time.strftime('%d/%m %H:%M', time.localtime(w['reset']))
                    print(f'  {label}: {w["remaining"]:g}% residuo · ripristino {reset}')
            return 0
        return subprocess.call([str(runtime_python()), str(HERE.parent / 'duocodex.py'),
                                '--codex-bin', str(NATIVE / 'bin' / 'codex'), *arguments])
    if sys.argv[1:2] == ['tools']:
        print((HERE / 'tool-matrix.md').read_text())
        return 0
    if sys.argv[1:2] == ['build']:
        return subprocess.call([str(runtime_python()), str(HERE / 'build.py'), *sys.argv[2:]])
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('-C', '--cd', type=Path, default=Path.cwd())
    parser.add_argument('--bucket', default='codex')
    args, extra = parser.parse_known_args()
    cwd = args.cd.expanduser().resolve(strict=True)
    return asyncio.run(run_native(cwd, extra, args.bucket))


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (RuntimeError, OSError, ValueError) as error:
        print(f'DuoCodex: {error}', file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        sys.exit(130)
