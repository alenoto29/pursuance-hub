#!/usr/bin/env python3
"""Immutable release preparation and explicit, lifecycle-locked activation."""
import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import select
import signal
import time

HERE = Path(__file__).resolve().parent


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def inventory(root):
    files = {}
    for path in sorted(root.rglob('*')):
        relative = path.relative_to(root).as_posix()
        if relative == 'manifest.json' or '__pycache__' in path.parts:
            continue
        if path.is_symlink():
            target = os.readlink(path)
            # Venv interpreter is deliberately an external system prerequisite.
            if relative.startswith('runtime/venv/bin/') and path.resolve() == (root / 'runtime/venv/bin/python').resolve():
                files[relative] = {'symlink': target, 'systemInterpreter': True}
            else:
                if not path.resolve().is_relative_to(root.resolve()):
                    raise ValueError('Release symlink escapes root: ' + relative)
                files[relative] = {'symlink': target}
        elif path.is_file():
            files[relative] = {'sha256': digest(path), 'mode': path.stat().st_mode & 0o777}
    return files


def write_manifest(root, provenance):
    manifest = {'schema': 1, 'provenance': provenance, 'files': inventory(root)}
    (root / 'manifest.json').write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n')
    return manifest


def verify(root):
    manifest = json.loads((root / 'manifest.json').read_text())
    if manifest.get('schema') != 1 or inventory(root) != manifest.get('files'):
        raise ValueError('Incomplete or modified release; manifest verification failed')
    for name in ('native/launcher.py', 'bin/codex', 'bin/codex-code-mode-host'):
        if not (root / name).is_file():
            raise ValueError('Required release component missing: ' + name)
    if not manifest.get('provenance', {}).get('development'):
        for name in ('runtime/venv/bin/python', 'runtime/venv/pyvenv.cfg',
                     'runtime/lsp/package-lock.json',
                     'runtime/lsp/node_modules/.bin/pyright-langserver',
                     'runtime/lsp/node_modules/.bin/typescript-language-server',
                     'runtime/lsp/node_modules/.bin/vscode-html-language-server'):
            if not (root / name).is_file():
                raise ValueError('Required runtime component missing: ' + name)
        if not list((root / 'runtime/venv/lib').glob('python*/site-packages/websockets/__init__.py')):
            raise ValueError('Required Python dependency missing: websockets')
    return manifest


@contextmanager
def lifecycle(root):
    state = root / 'state'
    state.mkdir(parents=True, exist_ok=True, mode=0o700)
    with (state / 'session.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError('Session active; activation deferred') from error
        try:
            yield
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def point(root, name, target):
    temporary = root / ('.' + name + '-' + next(tempfile._get_candidate_names()))
    try:
        temporary.symlink_to(target)
        os.replace(temporary, root / name)
    finally:
        temporary.unlink(missing_ok=True)


def activate(root, release):
    root = root.resolve()
    release = release.resolve()
    if release.parent != root / 'releases':
        raise ValueError('Release must belong to this installation')
    manifest = verify(release)
    if manifest.get('provenance', {}).get('development'):
        raise ValueError('Development candidate lacks complete dependencies; cannot activate')
    with lifecycle(root):
        current = root / 'current'
        if current.is_symlink() and current.resolve() != release:
            verify(current.resolve())
            point(root, 'previous', os.readlink(current))
        point(root, 'current', 'releases/' + release.name)


def rollback(root):
    previous = root / 'previous'
    if not previous.is_symlink():
        raise ValueError('No complete previous release')
    activate(root, previous.resolve())


def preflight(system=None, machine=None, python=None):
    import platform
    system = system or platform.system()
    machine = machine or platform.machine()
    python = python or sys.version_info[:2]
    if system != 'Darwin' or machine not in ('arm64', 'x86_64'):
        raise RuntimeError('Source runtime currently supports macOS arm64/x86_64 only')
    if not (3, 11) <= tuple(python) < (3, 15):
        raise RuntimeError('Use Python 3.11–3.14')
    for command, minimum in (('node', (22, 22, 2)), ('npm', (10, 0, 0))):
        try:
            version = subprocess.check_output([command, '--version'], text=True).strip().lstrip('v')
            numbers = tuple(int(v) for v in version.split('.')[:3])
        except (OSError, ValueError, subprocess.CalledProcessError) as error:
            raise RuntimeError('Install ' + command + ' before preparing a release') from error
        if numbers < minimum:
            raise RuntimeError(command + ' must be >= ' + '.'.join(map(str, minimum)))


def dependencies(destination):
    preflight()
    if destination.exists():
        raise ValueError('Dependency destination already exists')
    try:
        _dependencies(destination)
    except BaseException:
        if destination.exists():
            shutil.rmtree(destination)
        raise


def _dependencies(destination):
    """Only called for a NEW release; never mutates active dependencies."""
    preflight()
    if destination.exists():
        raise ValueError('Dependency destination already exists')
    destination.mkdir(parents=True)
    subprocess.run([sys.executable, '-m', 'venv', str(destination / 'venv')], check=True)
    python = destination / 'venv/bin/python'
    subprocess.run([str(python), '-m', 'pip', 'install', '--require-hashes', '--only-binary=:all:', '-r', str(HERE / 'requirements.txt')], check=True)
    lsp = destination / 'lsp'
    lsp.mkdir()
    for name in ('package.json', 'package-lock.json'):
        shutil.copy2(HERE / name, lsp / name)
    subprocess.run(['npm', 'ci', '--prefix', str(lsp), '--no-audit', '--no-fund', '--ignore-scripts'], check=True)
    subprocess.run([str(python), '-c', 'import websockets'], check=True)
    for server in ('pyright-langserver', 'typescript-language-server', 'vscode-html-language-server'):
        process = subprocess.Popen([str(lsp / 'node_modules/.bin' / server), '--stdio'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, start_new_session=True)
        message = json.dumps({'jsonrpc':'2.0','id':1,'method':'initialize','params':{'processId':None,'rootUri':None,'capabilities':{}}}).encode()
        try:
            process.stdin.write(b'Content-Length: ' + str(len(message)).encode() + b'\r\n\r\n' + message)
            process.stdin.flush()
            output = b''; deadline = time.monotonic() + 15
            while time.monotonic() < deadline and len(output) <= 1024 * 1024:
                ready, _, _ = select.select([process.stdout], [], [], max(0, deadline - time.monotonic()))
                if not ready: break
                chunk = os.read(process.stdout.fileno(), 65536)
                if not chunk: break
                output += chunk
                if b'"id":1' in output.replace(b' ', b'') and b'"result"' in output:
                    break
            if b'"id":1' not in output.replace(b' ', b'') or b'"result"' not in output:
                raise RuntimeError('LSP initialize smoke failed: ' + server)
        finally:
            try: os.killpg(process.pid, signal.SIGTERM)
            except ProcessLookupError: pass
            try: process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL); process.wait(timeout=2)
            process.stdin.close(); process.stdout.close()



def application_digest():
    tool = HERE.parent
    paths = [tool / name for name in ('duocodex.py', 'core.py', 'quota.py') if (tool / name).is_file()]
    paths += [path for path in HERE.iterdir() if path.is_file() and (path.suffix == '.py' or path.name in ('upstream.json', 'methods.json', 'upstream.patch', 'runtime-assets.json', 'package.json', 'package-lock.json', 'requirements.txt', 'LICENSE.codex', 'tool-matrix.md'))]
    paths += [path for path in (tool / 'harness').rglob('*') if path.is_file() and '__pycache__' not in path.parts and path.suffix != '.pyc']
    return hashlib.sha256(json.dumps({path.relative_to(tool).as_posix(): digest(path) for path in sorted(paths)}, sort_keys=True).encode()).hexdigest()


def copy_sources(destination):
    tool = HERE.parent
    for name in ('duocodex.py', 'core.py', 'quota.py'):
        if (tool / name).is_file():
            shutil.copy2(tool / name, destination / name)
    if (tool / 'harness').is_dir():
        shutil.copytree(tool / 'harness', destination / 'harness', ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    native = destination / 'native'
    native.mkdir()
    for source in HERE.iterdir():
        if source.is_file() and (source.suffix == '.py' or source.name in ('upstream.json', 'methods.json', 'upstream.patch', 'runtime-assets.json', 'package.json', 'package-lock.json', 'requirements.txt', 'LICENSE.codex', 'tool-matrix.md')):
            shutil.copy2(source, native / source.name)


def command_wrapper(root, bin_dir):
    bin_dir.mkdir(parents=True, exist_ok=True)
    command = bin_dir / 'duocodex'
    if command.exists() or command.is_symlink():
        raise ValueError('Command exists; choose a separate candidate bin directory')
    # Relative path permits moving the whole installation + bin together.
    relative = os.path.relpath(root, bin_dir)
    import shlex
    command.write_text('#!/bin/sh\nset -eu\nbase=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)\nroot="$base"/' + shlex.quote(relative) + '\nrelease=$(CDPATH= cd -- "$root/current" && pwd -P)\nexport DUOCODEX_RELEASE_DIR="$release" DUOCODEX_STATE_DIR="$root/state" DUOCODEX_ROOT="$root/state"\nexec "$release/runtime/venv/bin/python" "$release/native/launcher.py" "$@"\n')
    command.chmod(0o755)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True, help='Explicit separate installation root')
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('verify').add_argument('release', type=Path)
    commands.add_parser('activate').add_argument('release', type=Path)
    commands.add_parser('rollback')
    commands.add_parser('uninstall', help='Remove command pointers; preserve releases/state')
    commands.add_parser('dependencies').add_argument('destination', type=Path)
    wrapper = commands.add_parser('wrapper'); wrapper.add_argument('--bin-dir', type=Path, required=True)
    args = parser.parse_args()
    if args.command == 'verify':
        verify(args.release)
    elif args.command == 'activate':
        activate(args.root, args.release)
    elif args.command == 'rollback':
        rollback(args.root)
    elif args.command == 'dependencies':
        dependencies(args.destination)
    elif args.command == 'wrapper':
        command_wrapper(args.root, args.bin_dir)
    elif args.command == 'uninstall':
        with lifecycle(args.root):
            for name in ('current', 'previous'):
                (args.root / name).unlink(missing_ok=True)
    print('Completed; state preserved. No provider request performed.')


if __name__ == '__main__':
    main()
