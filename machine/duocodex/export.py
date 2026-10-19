#!/usr/bin/env python3
"""Export a standalone source tree, never hub history or local runtime state."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import tarfile
import os
import tempfile

HERE = Path(__file__).resolve().parent
FILES = {'README.md', 'CONTRIBUTING.md', 'SECURITY.md', 'LICENSE-DECISION.md',
         'NOTICE.md', 'export.py', 'bootstrap.sh', 'install.sh', 'duocodex.py', 'core.py', 'quota.py',
         'native/tests/fixtures/upstream-methods.json', 'reviews/2026-10-13-implementation.md'}
NATIVE = {'launcher.py', 'proxy.py', 'mcp_tools.py', 'lsp.py', 'build.py', 'release.py',
          'quota.py', 'supervisor.py', 'core.py', 'coordinator.py', 'adapters.py', 'provider_adapters.py',
          'storage.py', 'config.py', 'cli.py', 'policy.py', 'diagnostics.py', 'live_check.py',
          'upstream.json', 'methods.json', 'upstream.patch', 'runtime-assets.json', 'requirements.txt',
          'package.json', 'package-lock.json', 'setup.sh', 'LICENSE.codex', 'tool-matrix.md', 'source-review.md'}
# Content patterns detect probable secrets, not references to credential names.
SECRET = re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|\bsk-[A-Za-z0-9_-]{24,}|\beyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}')


def allowed_files(source):
    paths = [source / name for name in sorted(FILES) if (source / name).is_file()]
    paths += [source / 'native' / name for name in sorted(NATIVE) if (source / 'native' / name).is_file()]
    for directory, suffixes in (('docs', {'.md'}), ('tests', {'.py'}), ('native/tests', {'.py'}), ('ci', {'.yml', '.py', '.sh'})):
        root = source / directory
        paths += [p for p in root.glob('*') if p.is_file() and p.suffix in suffixes]
    for path in (source / 'harness').rglob('*.py'):
        if '__pycache__' not in path.parts:
            paths.append(path)
    # New executable code cannot be accidentally omitted from runtime/export.
    unknown = {p.name for p in (source / 'native').glob('*.py')} - NATIVE
    if unknown:
        raise ValueError('Review export allowlist for new modules: ' + ', '.join(sorted(unknown)))
    return sorted(paths)


def export(source, destination):
    if destination.exists():
        raise ValueError('Export destination must be new')
    files = allowed_files(source)
    snapshot = []
    for path in files:
        if path.is_symlink() or not path.resolve().is_relative_to(source.resolve()):
            raise ValueError('Export symlink rejected')
        data = path.read_bytes()
        if SECRET.search(data):
            raise ValueError('Probable secret in export: ' + path.relative_to(source).as_posix())
        snapshot.append((path.relative_to(source), data, path.stat().st_mode & 0o777))
    destination.mkdir(parents=True)
    try:
        for relative, data, mode in snapshot:
            target = destination / relative; target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data); target.chmod(mode)
        manifest = {p.relative_to(destination).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(destination.rglob('*')) if p.is_file()}
        (destination / 'EXPORT-MANIFEST.json').write_text(json.dumps({'schema':1, 'licenseDecision':'pending-owner', 'files':manifest}, sort_keys=True, indent=2) + '\n')
    except BaseException:
        shutil.rmtree(destination)
        raise
    return manifest


def archive(source, output):
    """Deterministic source archive; external owner-selected signing follows this step."""
    import io
    if output.resolve().is_relative_to(source.resolve()):
        raise ValueError('Archive output must be outside the exported tree')
    if output.exists() or output.is_symlink():
        raise ValueError('Archive output must be new')
    manifest = json.loads((source / 'EXPORT-MANIFEST.json').read_text())
    snapshot = {}
    for path in sorted(source.rglob('*')):
        if path.is_symlink():
            raise ValueError('Archive symlink rejected')
        if path.is_file():
            snapshot[path.relative_to(source).as_posix()] = (path.read_bytes(), path.stat().st_mode & 0o777)
    actual = {name: hashlib.sha256(data).hexdigest() for name, (data, _) in snapshot.items() if name != 'EXPORT-MANIFEST.json'}
    if manifest.get('schema') != 1 or actual != manifest.get('files'):
        raise ValueError('Export manifest verification failed')
    output.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(prefix='.archive-', dir=output.parent)
    os.close(handle)
    try:
        with tarfile.open(temporary, 'w', format=tarfile.PAX_FORMAT) as bundle:
            for name, (data, mode) in sorted(snapshot.items()):
                info = tarfile.TarInfo(name); info.size = len(data); info.mode = mode
                bundle.addfile(info, io.BytesIO(data))
        checksum = hashlib.sha256(Path(temporary).read_bytes()).hexdigest()
        os.replace(temporary, output)
        output.with_suffix(output.suffix + '.sha256').write_text(checksum + '  ' + output.name + '\n')
    finally:
        Path(temporary).unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination', type=Path, required=True)
    parser.add_argument('--archive', type=Path)
    args = parser.parse_args()
    manifest = export(HERE, args.destination)
    if args.archive: archive(args.destination, args.archive)
    print(str(len(manifest)) + ' allowlisted files exported; owner license/signing/publication decisions remain pending')


if __name__ == '__main__': main()
