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
import tempfile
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



def validate_source_changes(source):
    """Compare source against HEAD + only the reviewed patch and lock normalization."""
    patch = HERE / 'upstream.patch'
    statistics = subprocess.check_output(['git', 'apply', '--numstat', str(patch)], text=True, cwd=source)
    names = {line.split('\t', 2)[2] for line in statistics.splitlines()}
    lock_name = 'codex-rs/Cargo.lock'
    allowed = names | {lock_name}
    changed = set(subprocess.check_output(['git', '-C', str(source), 'diff', 'HEAD', '--name-only'], text=True).splitlines())
    if changed - allowed:
        raise ValueError('Unrelated source modifications: ' + ', '.join(sorted(changed - allowed)))
    with tempfile.TemporaryDirectory(prefix='duocodex-provenance-') as temporary:
        expected = Path(temporary)
        for name in allowed:
            path = expected / name
            if not path.resolve().is_relative_to(expected.resolve()):
                raise ValueError('Unsafe patch path')
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(subprocess.check_output(['git', '-C', str(source), 'show', 'HEAD:' + name]))
        run(['git', 'apply', str(patch)], cwd=expected)
        normalize_workspace_lock(expected)
        for name in allowed:
            if (source / name).read_bytes() != (expected / name).read_bytes():
                raise ValueError('Unexpected patched source contents: ' + name)


def source_record(source, target):
    pinned = json.loads((HERE / 'upstream.json').read_text())
    head = subprocess.check_output(['git', '-C', str(source), 'rev-parse', 'HEAD'], text=True).strip()
    if head != pinned['commit']:
        raise ValueError('Source revision differs from pinned commit')
    validate_source_changes(source)
    patch = HERE / 'upstream.patch'
    difference = subprocess.check_output(['git', '-C', str(source), 'diff', 'HEAD', '--binary'])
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
    provenance = {**record, 'applicationSourceSha256': application,
                  'helperArchiveSha256': asset['sha256'], 'development': not with_dependencies}
    release_id = hashlib.sha256(json.dumps(provenance, sort_keys=True).encode()).hexdigest()[:20]
    destination = root / 'releases' / release_id
    if destination.exists():
        if verify(destination)['provenance'] != provenance:
            raise ValueError('Existing release provenance differs from candidate')
        return destination
    destination.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    # No incomplete release is published under its stable ID. Concurrent builders
    # own separate stages and cannot remove or modify each other's candidate.
    stage = Path(tempfile.mkdtemp(prefix='.stage-', dir=destination.parent))
    try:
        copy_sources(stage)
        binaries = stage / 'bin'; binaries.mkdir()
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
            dependencies(stage / 'runtime')
        if application_digest() != application:
            raise ValueError('Application sources changed during staging; retry a fresh candidate')
        write_manifest(stage, provenance)
        verify(stage)
        try:
            os.rename(stage, destination)
        except OSError:
            # A concurrent successful builder may already have published this ID.
            if not destination.is_dir() or verify(destination)['provenance'] != provenance:
                raise
            shutil.rmtree(stage)
    except BaseException:
        # Only remove the unpublished stage owned by this operation.
        if stage.exists():
            shutil.rmtree(stage)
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
        expected_diff = subprocess.check_output(['git', '-C', str(source), 'diff', 'HEAD', '--binary'])
        env = {**os.environ, 'CARGO_HOME': str(build_root / 'cargo'), 'CARGO_TARGET_DIR': str(target), 'CARGO_NET_GIT_FETCH_WITH_CLI': 'true'}
        run(['cargo', '+' + pinned['toolchain'], 'build', '--profile', pinned['profile'], '-p', 'codex-cli', '--jobs', '3', '--locked'], cwd=source / 'codex-rs', env=env)
        if subprocess.check_output(['git', '-C', str(source), 'diff', 'HEAD', '--binary']) != expected_diff:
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
