#!/usr/bin/env python3
"""Launch the actual personal Codex TUI and its local account-routing harness."""
import argparse
import asyncio
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import signal
import tempfile
from cli import classify, management_arguments
from config import update_config
from supervisor import close_process

HERE = Path(__file__).resolve().parent
INSTALL_ROOT = Path(os.environ.get('DUOCODEX_INSTALL_ROOT', Path.home() / '.local' / 'share' / 'duocodex'))
NATIVE = Path(os.environ.get('DUOCODEX_RELEASE_DIR', INSTALL_ROOT / 'current')).resolve()
STATE = Path(os.environ.get('DUOCODEX_STATE_DIR', INSTALL_ROOT / 'state')).resolve()
ROOT = Path(os.environ.get('DUOCODEX_ROOT', STATE)).resolve()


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
        'The duocodex MCP adds workspace tasks and redacted account routing status. '
        'AccountStatus reports both profiles; AccountSelect changes the preference for the next session. '\
        'Never read or expose authentication files or tokens to answer an account question."\n'
        '[features]\nmulti_agent = true\n'
        '[tui]\nstatus_line = ["model-with-reasoning", "current-dir", "five-hour-limit", "weekly-limit", "context-remaining"]\n'
        '[mcp_servers.duocodex]\ncommand = ' + quoted(runtime_python()) + '\n'
        'args = [' + ', '.join(quoted(a) for a in [HERE / 'mcp_tools.py', '--workspace', cwd,
                 '--state-dir', state, '--lsp-bin-dir', NATIVE / 'runtime' / 'lsp' / 'node_modules' / '.bin']) + ']\n'
        'startup_timeout_sec = 20\ntool_timeout_sec = 60\n')
    path = home / 'config.toml'
    managed_section = contents[contents.index('[mcp_servers.duocodex]'):]
    update_config(path, contents, managed_section)
    prompts = home / 'prompts'
    prompts.mkdir(exist_ok=True, mode=0o700)
    (prompts / 'account-status.md').write_text(
        '---\ndescription: Show both DuoCodex account quotas and routing preference\n---\n'
        'Call the duocodex MCP AccountStatus tool with no arguments. '
        'Report the quota summaries and reset times for both profiles, the snapshot timestamp, '
        'and the routing preference. Clearly indicate any missing or stale data. '
        'Do not change accounts. Never read authentication files or tokens.\n')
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
    STATE.mkdir(parents=True, exist_ok=True, mode=0o700)
    lock = (STATE / 'session.lock').open('a')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        lock.close()
        raise RuntimeError('DuoCodex nativo è già aperto; usa quella finestra.') from None
    try:
        home = STATE / 'codex-home'
        state = home / 'custom-state'
        state.mkdir(parents=True, exist_ok=True, mode=0o700)
        config(home, cwd, state)
        router = Router(binary, ROOT, home, state, bucket, workspace=cwd)
        router.install_initial_credentials()
        kind, command = classify(extra)
        if kind == 'local':
            from core import account_env
            env = {**account_env(home), 'DUOCODEX_BRAND': '1'}
            job = await asyncio.create_subprocess_exec(str(binary), '--no-daemon', *extra, env=env, cwd=str(cwd), start_new_session=True)
            try:
                return await job.wait()
            finally:
                await close_process(job)
        socket = STATE / ('router-' + str(os.getpid()) + '.sock')
        socket.unlink(missing_ok=True)
        async with unix_serve(router.serve, str(socket), max_size=4 * 1024 * 1024, compression=None):
            socket.chmod(0o600)
            from core import account_env
            env = {**account_env(home), 'DUOCODEX_BRAND': '1'}
            terminal = await asyncio.create_subprocess_exec(
                str(binary), '--remote', 'unix://' + str(socket), '-C', str(cwd), *extra, env=env, cwd=str(cwd), start_new_session=True)
            try:
                return await terminal.wait()
            finally:
                await close_process(terminal)
    finally:
        recovery_failed = False
        if 'router' in locals():
            await router.backend.close()
            try:
                router.export_refreshed_credentials()
            except RuntimeError:
                router.credential_recovery_failed()
                recovery_failed = True
        if 'socket' in locals():
            socket.unlink(missing_ok=True)
        lock.close()
        if recovery_failed:
            raise RuntimeError('Credential recovery required; existing stores retained. No automatic retry.')


def main():
    os.umask(0o077)
    if '--legacy' in sys.argv[1:]:
        raise RuntimeError('Legacy execution disabled; archived conversations are retained. Use explicit checkpoints with native sessions.')
    kind, command = classify(sys.argv[1:])
    if '--help' in sys.argv[1:] or '-h' in sys.argv[1:]:
        print('DuoCodex: [global options] [prompt|resume|fork]\n'
              'Managed commands: login A/B, status, doctor, tools, build.\n'
              'Live account switching, batch exec/review, cloud, queue, logout, update and daemon commands are unsupported.\n'
              'Use --bucket codex and -C WORKSPACE. Native tools and approvals remain engine-owned.')
        return 0
    if '--version' in sys.argv[1:] or '-V' in sys.argv[1:]:
        print('DuoCodex staged reliability harness')
        return 0
    ensure_environment()
    if command == 'login':
        from core import account_home, account_env
        from storage import managed_credentials, atomic_auth
        arguments = management_arguments(sys.argv[1:], command)
        if len(arguments) != 2 or arguments[1] not in ('A', 'B'):
            raise ValueError('Use duocodex login A or B.')
        STATE.mkdir(parents=True, exist_ok=True, mode=0o700)
        with (STATE / 'session.lock').open('a') as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise RuntimeError('Close active sessions before changing credentials.') from None
            with tempfile.TemporaryDirectory(prefix='login-', dir=STATE) as temporary:
                staged = account_home(Path(temporary), arguments[1])
                result = subprocess.call([str(NATIVE / 'bin' / 'codex'), 'login'], env=account_env(staged))
                if result:
                    return result
                raw, _, _ = managed_credentials(staged / 'auth.json')
                target = account_home(ROOT, arguments[1])
                atomic_auth(target / 'auth.json', raw)
                return 0
    if command == 'status':
        arguments = management_arguments(sys.argv[1:], command)
        if command == 'status' and (STATE / 'codex-home' / 'custom-state' / 'account-status.json').exists():
            data = json.loads((STATE / 'codex-home' / 'custom-state' / 'account-status.json').read_text())
            updated = time.strftime('%d/%m %H:%M:%S', time.localtime(data['updatedAt']))
            freshness = 'stale' if time.time() - data['updatedAt'] > 30 else data.get('freshness', 'unknown')
            print(f'DuoCodex · account attivo {data.get("selectedAccount", "—")} · aggiornato {updated} · {freshness} · owner pinned')
            for name, account in data['accounts'].items():
                print(f'\n{name} · {account.get("email") or "login mancante"}')
                if account.get('error'):
                    print('  quota unavailable; inspect redacted doctor output')
                for w in account['windows']:
                    label = 'settimana' if w['minutes'] == 10080 else f'{w["minutes"] / 60:g}h'
                    reset = time.strftime('%d/%m %H:%M', time.localtime(w['reset']))
                    print(f'  {label}: {w["remaining"]:g}% residuo · ripristino {reset}')
            return 0
        print('DuoCodex: quota unknown; no cached observation. Open an explicitly selected session to observe quota.')
        return 0
    if command == 'tools':
        print((HERE / 'tool-matrix.md').read_text())
        return 0
    if command == 'doctor':
        print(json.dumps({'release': NATIVE.name, 'switchingSupported': False, 'liveInference': 'not_tested', 'quota': 'unknown'}, indent=2))
        return 0
    if command == 'build':
        return subprocess.call([str(runtime_python()), str(HERE / 'build.py'), *management_arguments(sys.argv[1:], command)[1:]])
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('-C', '--cd', type=Path, default=Path.cwd())
    parser.add_argument('--bucket', default='codex')
    args, extra = parser.parse_known_args()
    cwd = args.cd.expanduser().resolve(strict=True)
    async def supervised():
        task = asyncio.current_task()
        loop = asyncio.get_running_loop()
        loop.add_signal_handler(signal.SIGTERM, task.cancel)
        try:
            return await run_native(cwd, extra, args.bucket)
        finally:
            loop.remove_signal_handler(signal.SIGTERM)
    try:
        return asyncio.run(supervised())
    except asyncio.CancelledError:
        return 143


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (RuntimeError, OSError, ValueError) as error:
        print(f'DuoCodex: {error}', file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        sys.exit(130)
