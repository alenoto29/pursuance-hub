#!/usr/bin/env python3
"""Reproduce the personal source fork without vendoring binaries or credentials in Git."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import tarfile
import urllib.request

HERE = Path(__file__).resolve().parent
RUNTIME = Path.home() / '.local' / 'share' / 'duocodex' / 'native'


def run(args, **kwargs):
    subprocess.run([str(a) for a in args], check=True, **kwargs)


def normalize_workspace_lock(source):
    lock = source / 'codex-rs' / 'Cargo.lock'
    text = lock.read_text()
    version = json.loads((HERE / 'upstream.json').read_text())['tag'].removeprefix('rust-v')
    blocks = text.split('[[package]]')
    for index, block in enumerate(blocks):
        if 'source = ' not in block and re.search(r'^version = "0\.0\.0"$', block, re.M):
            blocks[index] = re.sub(r'^version = "0\.0\.0"$', f'version = "{version}"', block, flags=re.M)
    lock.write_text('[[package]]'.join(blocks))


def install_artifacts(source, target):
    pinned = json.loads((HERE / 'upstream.json').read_text())
    destination = RUNTIME / 'bin'
    destination.mkdir(parents=True, exist_ok=True, mode=0o700)
    compiled = target / pinned['profile'] / 'codex'
    if not compiled.is_file():
        raise RuntimeError('Build incompleta: binario codex assente.')
    shutil.copy2(compiled, destination / 'codex')
    official_path = shutil.which('codex')
    official = Path(official_path).resolve() if official_path else None
    helper = official.parent / 'codex-code-mode-host' if official else None
    version = subprocess.check_output([str(official), '--version'], text=True).strip() if official else None
    if not helper or not helper.is_file() or version != 'codex-cli ' + pinned['tag'].removeprefix('rust-v'):
        if platform.system() != 'Darwin':
            raise RuntimeError('Questo setup portabile supporta i due laptop macOS.')
        architecture = {'arm64': 'aarch64', 'x86_64': 'x86_64'}[platform.machine()]
        asset = json.loads((HERE / 'runtime-assets.json').read_text())[architecture]
        archive = RUNTIME / 'build' / 'code-mode-host.tar.gz'
        archive.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(asset['url'], archive)
        if hashlib.sha256(archive.read_bytes()).hexdigest() != asset['sha256']:
            raise RuntimeError('Checksum del runtime ufficiale non valido.')
        helper = destination / 'codex-code-mode-host'
        with tarfile.open(archive) as bundle:
            member = next(m for m in bundle.getmembers()
                          if m.isfile() and Path(m.name).name.startswith('codex-code-mode-host'))
            helper.write_bytes(bundle.extractfile(member).read())
            helper.chmod(0o755)
    if helper != destination / 'codex-code-mode-host':
        shutil.copy2(helper, destination / 'codex-code-mode-host')
    for name in ('LICENSE', 'NOTICE'):
        if (source / name).exists():
            shutil.copy2(source / name, destination / name)
    manifest = {**pinned, 'sourceDirectory': str(source), 'buildProfile': pinned['profile'],
                'binaries': {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                             for p in (destination / 'codex', destination / 'codex-code-mode-host')}}
    (RUNTIME / 'installation.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(f'Harness nativo installato: {destination / "codex"}')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, default=RUNTIME / 'source')
    parser.add_argument('--install-only', action='store_true')
    args = parser.parse_args()
    pinned = json.loads((HERE / 'upstream.json').read_text())
    source = args.source.expanduser().resolve()
    target = RUNTIME / 'build' / 'target'
    if not args.install_only:
        if not source.exists():
            run(['git', 'clone', '--depth', '1', '--branch', pinned['tag'], pinned['repository'], source])
        head = subprocess.check_output(['git', '-C', str(source), 'rev-parse', 'HEAD'], text=True).strip()
        if head != pinned['commit']:
            raise RuntimeError('Sorgente diverso dalla release pinata; nessun reset automatico.')
        patch = HERE / 'upstream.patch'
        applied = subprocess.run(['git', '-C', str(source), 'apply', '--reverse', '--check', str(patch)],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
        if not applied:
            run(['git', '-C', source, 'apply', '--check', patch])
            run(['git', '-C', source, 'apply', patch])
        normalize_workspace_lock(source)
        build_root = RUNTIME / 'build'
        env = {**os.environ, 'RUSTUP_HOME': str(build_root / 'rustup'),
               'CARGO_HOME': str(build_root / 'cargo'), 'CARGO_TARGET_DIR': str(target),
               'CARGO_NET_GIT_FETCH_WITH_CLI': 'true'}
        cargo = build_root / 'cargo' / 'bin' / 'cargo'
        if not cargo.exists():
            build_root.mkdir(parents=True, exist_ok=True)
            installer = build_root / 'rustup-init.sh'
            installer.write_bytes(urllib.request.urlopen('https://sh.rustup.rs', timeout=30).read())
            run(['sh', installer, '-y', '--no-modify-path', '--profile', 'minimal',
                 '--default-toolchain', pinned['toolchain']], env=env)
        env['PATH'] = str(cargo.parent) + os.pathsep + env.get('PATH', '')
        run([cargo, 'build', '--profile', pinned['profile'], '-p', 'codex-cli', '--jobs', '3', '--locked'],
            cwd=source / 'codex-rs', env=env)
    install_artifacts(source, target)


if __name__ == '__main__':
    main()
