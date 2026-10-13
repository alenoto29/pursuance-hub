#!/usr/bin/env python3
"""Export a standalone source tree, never hub history or local runtime state."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import tarfile

HERE = Path(__file__).resolve().parent
FILES = {'README.md', 'CONTRIBUTING.md', 'SECURITY.md', 'LICENSE-DECISION.md',
         'NOTICE.md', 'export.py', 'bootstrap.sh', 'install.sh', 'duocodex.py', 'core.py', 'quota.py'}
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
    for path in files:
        if path.is_symlink() or not path.resolve().is_relative_to(source.resolve()):
            raise ValueError('Export symlink rejected')
        if SECRET.search(path.read_bytes()):
            raise ValueError('Probable secret in export: ' + path.relative_to(source).as_posix())
    destination.mkdir(parents=True)
    try:
        for path in files:
            target = destination / path.relative_to(source); target.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(path, target)
        manifest = {p.relative_to(destination).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(destination.rglob('*')) if p.is_file()}
        (destination / 'EXPORT-MANIFEST.json').write_text(json.dumps({'schema':1, 'licenseDecision':'pending-owner', 'files':manifest}, sort_keys=True, indent=2) + '\n')
    except BaseException:
        shutil.rmtree(destination)
        raise
    return manifest


def archive(source, output):
    """Deterministic source archive; external owner-selected signing follows this step."""
    with tarfile.open(output, 'w', format=tarfile.PAX_FORMAT) as bundle:
        for path in sorted(source.rglob('*')):
            if not path.is_file() or path.is_symlink(): continue
            info = bundle.gettarinfo(str(path), arcname=path.relative_to(source).as_posix())
            info.uid = info.gid = 0; info.uname = info.gname = ''; info.mtime = 0
            with path.open('rb') as stream: bundle.addfile(info, stream)
    checksum = hashlib.sha256(output.read_bytes()).hexdigest()
    output.with_suffix(output.suffix + '.sha256').write_text(checksum + '  ' + output.name + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination', type=Path, required=True)
    parser.add_argument('--archive', type=Path)
    args = parser.parse_args()
    manifest = export(HERE, args.destination)
    if args.archive: archive(args.destination, args.archive)
    print(str(len(manifest)) + ' allowlisted files exported; owner license/signing/publication decisions remain pending')


if __name__ == '__main__': main()
