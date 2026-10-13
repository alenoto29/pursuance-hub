#!/usr/bin/env python3
"""Build a verified immutable candidate; never activates an installation."""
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
from release import application_digest, copy_sources, dependencies, digest, preflight, verify, write_manifest

HERE = Path(__file__).resolve().parent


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



def source_record(source, target):
    pinned = json.loads((HERE / 'upstream.json').read_text())
    head = subprocess.check_output(['git', '-C', str(source), 'rev-parse', 'HEAD'], text=True).strip()
    if head != pinned['commit']:
        raise ValueError('Source revision differs from pinned commit')
    # Prove every modification is exactly the patch plus documented lock normalization.
    patch = HERE / 'upstream.patch'
    run(['git', '-C', source, 'apply', '--reverse', '--check', patch])
    difference = subprocess.check_output(['git', '-C', str(source), 'diff', '--binary'])
    if subprocess.check_output(['git', '-C', str(source), 'ls-files', '--others', '--exclude-standard']).strip():
        raise ValueError('Untracked source files; clean keyed checkout required')
    return {'commit': head, 'patchSha256': digest(patch), 'lockSha256': digest(source / 'codex-rs/Cargo.lock'),
            'diffSha256': hashlib.sha256(difference).hexdigest(), 'target': platform.machine() + '-apple-darwin',
            'toolchain': pinned['toolchain'], 'profile': pinned['profile'],
            'requirementsSha256': digest(HERE / 'requirements.txt'), 'npmLockSha256': digest(HERE / 'package-lock.json'),
            'binarySha256': digest(target / pinned['profile'] / 'codex')}


def install_artifacts(source, target, root, helper_archive, with_dependencies=True):
    record_path = target / 'compilation.json'
    if not record_path.is_file():
        raise ValueError('Missing compilation record; install-only cannot infer provenance')
    record = json.loads(record_path.read_text())
    if source_record(source, target) != record:
        raise ValueError('Stale or modified source/build inputs')
    architecture = {'arm64': 'aarch64', 'x86_64': 'x86_64'}[platform.machine()]
    asset = json.loads((HERE / 'runtime-assets.json').read_text())[architecture]
    if digest(helper_archive) != asset['sha256']:
        raise ValueError('Official helper checksum failed')
    application = application_digest()
    release_id = hashlib.sha256(json.dumps({**record, 'applicationSourceSha256': application}, sort_keys=True).encode()).hexdigest()[:20]
    destination = root / 'releases' / release_id
    if destination.exists():
        verify(destination)
        return destination
    destination.mkdir(parents=True, mode=0o700)
    try:
        copy_sources(destination)
        binaries = destination / 'bin'; binaries.mkdir()
        shutil.copy2(target / record['profile'] / 'codex', binaries / 'codex')
        with tarfile.open(helper_archive) as bundle:
            matches = [member for member in bundle.getmembers() if member.isfile() and Path(member.name).name.startswith('codex-code-mode-host')]
            if len(matches) != 1 or matches[0].size > 256 * 1024 * 1024:
                raise ValueError('Unexpected helper archive')
            with bundle.extractfile(matches[0]) as stream, (binaries / 'codex-code-mode-host').open('wb') as output:
                shutil.copyfileobj(stream, output, 1024 * 1024)
        (binaries / 'codex-code-mode-host').chmod(0o755)
        for name in ('LICENSE', 'NOTICE'):
            if not (source / name).is_file():
                raise ValueError('Missing upstream attribution: ' + name)
            shutil.copy2(source / name, binaries / name)
        if with_dependencies:
            dependencies(destination / 'runtime')
        if application_digest() != application:
            raise ValueError('Application sources changed during staging; retry a fresh candidate')
        write_manifest(destination, {**record, 'applicationSourceSha256': application, 'helperArchiveSha256': asset['sha256'], 'development': not with_dependencies})
        verify(destination)
    except BaseException:
        # This directory was created by this operation and has never been activated.
        shutil.rmtree(destination)
        raise
    print('Verified candidate: ' + str(destination) + '; activation is explicit')
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--source', type=Path)
    parser.add_argument('--install-only', action='store_true')
    parser.add_argument('--helper-archive', type=Path)
    args = parser.parse_args()
    preflight()
    pinned = json.loads((HERE / 'upstream.json').read_text())
    key = pinned['commit'][:16] + '-' + digest(HERE / 'upstream.patch')[:16]
    build_root = args.root.resolve() / 'cache' / key
    source = args.source.resolve() if args.source else build_root / 'source'
    target = build_root / 'target'
    if not args.install_only:
        if not shutil.which('cargo'):
            raise RuntimeError('Install trusted Rust toolchain first; automatic rustup download is disabled')
        # A caller-provided source is never mutated. Only our fresh keyed checkout is built.
        if args.source:
            raise ValueError('--source is only supported with --install-only; owned builds use keyed clean checkouts')
        if source.exists():
            raise ValueError('Build cache exists; use install-only after verification or choose a new root')
        build_root.mkdir(parents=True, exist_ok=True)
        run(['git', 'clone', '--depth', '1', '--branch', pinned['tag'], pinned['repository'], source])
        head = subprocess.check_output(['git', '-C', str(source), 'rev-parse', 'HEAD'], text=True).strip()
        if head != pinned['commit']:
            raise ValueError('Downloaded source revision mismatch')
        run(['git', '-C', source, 'apply', '--check', HERE / 'upstream.patch'])
        run(['git', '-C', source, 'apply', HERE / 'upstream.patch'])
        normalize_workspace_lock(source)
        expected_diff = subprocess.check_output(['git', '-C', str(source), 'diff', '--binary'])
        env = {**os.environ, 'CARGO_TARGET_DIR': str(target), 'CARGO_NET_GIT_FETCH_WITH_CLI': 'true'}
        run(['cargo', '+' + pinned['toolchain'], 'build', '--profile', pinned['profile'], '-p', 'codex-cli', '--jobs', '3', '--locked'], cwd=source / 'codex-rs', env=env)
        if subprocess.check_output(['git', '-C', str(source), 'diff', '--binary']) != expected_diff:
            raise ValueError('Build changed source unexpectedly; no provenance record emitted')
        record = source_record(source, target)
        (target / 'compilation.json').write_text(json.dumps(record, sort_keys=True, indent=2) + '\n')
    archive = args.helper_archive
    if archive is None:
        architecture = {'arm64': 'aarch64', 'x86_64': 'x86_64'}[platform.machine()]
        asset = json.loads((HERE / 'runtime-assets.json').read_text())[architecture]
        build_root.mkdir(parents=True, exist_ok=True)
        archive = build_root / 'helper.tar.gz'
        with urllib.request.urlopen(asset['url'], timeout=30) as response, archive.open('wb') as output:
            shutil.copyfileobj(response, output, 1024 * 1024)
    install_artifacts(source, target, args.root.resolve(), archive)


if __name__ == '__main__':
    main()
