from contextlib import contextmanager
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import sys
import subprocess
import tarfile
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build
import release


class ReleaseTests(unittest.TestCase):
    def fake_runtime(self, candidate, interpreter=True):
        files = ['runtime/venv/pyvenv.cfg', 'runtime/venv/lib/python3.11/site-packages/websockets/__init__.py',
                 'runtime/lsp/package-lock.json']
        files += ['runtime/lsp/node_modules/.bin/' + name for name in
                  ('pyright-langserver', 'typescript-language-server', 'vscode-html-language-server')]
        if interpreter:
            files.append('runtime/venv/bin/python')
        for file in files:
            target = candidate / file
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text('synthetic dependency')

    def make_release(self, root, name):
        candidate = root / 'releases' / name
        for file in ('native/launcher.py', 'bin/codex', 'bin/codex-code-mode-host'):
            target = candidate / file
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(name)
        self.fake_runtime(candidate)
        release.write_manifest(candidate, {'version': name})
        return candidate

    def test_upgrade_rollback_relocation_and_uninstall_preserve_state(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / 'install'
            old = self.make_release(root, 'old'); new = self.make_release(root, 'new')
            state = root / 'state'; state.mkdir(); (state / 'journal').write_text('synthetic')
            release.activate(root, old); release.activate(root, new)
            self.assertEqual((root / 'current/bin/codex').read_text(), 'new')
            moved = Path(temporary) / 'moved'; shutil.move(root, moved)
            release.verify(moved / 'current'); release.rollback(moved)
            self.assertEqual((moved / 'current/bin/codex').read_text(), 'old')
            with patch.object(sys, 'argv', ['release.py', '--root', str(moved), 'uninstall']):
                release.main()
            self.assertEqual((moved / 'state/journal').read_text(), 'synthetic')
            self.assertFalse((moved / 'current').exists())

    def test_modified_component_never_activates(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); old = self.make_release(root, 'old'); new = self.make_release(root, 'new')
            release.activate(root, old)
            (new / 'bin/codex').write_text('tampered')
            with self.assertRaises(ValueError): release.activate(root, new)
            self.assertEqual((root / 'current').resolve(), old.resolve())

    def test_incomplete_runtime_cannot_be_manifested_as_complete(self):
        for component in ('runtime/venv/bin/python', 'runtime/lsp/node_modules/.bin/pyright-langserver',
                          'runtime/venv/lib/python3.11/site-packages/websockets/__init__.py'):
            with self.subTest(component=component), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary); old = self.make_release(root, 'old'); new = self.make_release(root, 'new')
                release.activate(root, old)
                (new / component).unlink()
                release.write_manifest(new, {'version':'new'})
                with self.assertRaisesRegex(ValueError, 'Required'): release.activate(root, new)
                self.assertEqual((root / 'current').resolve(), old.resolve())

    def test_active_session_refuses_activation(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); old = self.make_release(root, 'old'); new = self.make_release(root, 'new')
            release.activate(root, old)
            with (root / 'state/session.lock').open('a') as lock:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                with self.assertRaisesRegex(RuntimeError, 'Session active'): release.activate(root, new)
            self.assertEqual((root / 'current').resolve(), old.resolve())

    def test_atomic_pointer_failure_keeps_old_release(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); old = self.make_release(root, 'old'); new = self.make_release(root, 'new')
            release.activate(root, old)
            replace = os.replace
            def fail_current(source, destination):
                if Path(destination).name == 'current': raise OSError('injected pointer failure')
                return replace(source, destination)
            with patch('release.os.replace', side_effect=fail_current):
                with self.assertRaises(OSError): release.activate(root, new)
            self.assertEqual((root / 'current').resolve(), old.resolve())
            release.verify(old)

    def test_symlink_escape_and_extra_files_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); candidate = self.make_release(root, 'old')
            (candidate / 'escape').symlink_to('/private/tmp')
            with self.assertRaises(ValueError): release.verify(candidate)
            (candidate / 'escape').unlink(); (candidate / 'unmanifested').write_text('extra')
            with self.assertRaises(ValueError): release.verify(candidate)

    def test_prerequisites_before_mutation(self):
        with self.assertRaisesRegex(RuntimeError, 'macOS'): release.preflight(system='Linux')
        with self.assertRaisesRegex(RuntimeError, 'Python'): release.preflight(system='Darwin', machine='arm64', python=(3, 10))
        with patch('release.subprocess.check_output', return_value='v22.0.0'):
            with self.assertRaisesRegex(RuntimeError, '22.22.2'): release.preflight(system='Darwin', machine='arm64', python=(3, 11))

    def test_missing_provenance_rejected_before_install(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with self.assertRaisesRegex(ValueError, 'Missing compilation'): build.install_artifacts(root, root, root, root / 'archive')
            self.assertFalse((root / 'releases').exists())

    def test_all_preparation_failure_points_keep_old_unit(self):
        for failure in ('checksum', 'copy', 'dependencies', 'manifest', 'stale'):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary); old = self.make_release(root, 'old'); release.activate(root, old)
                source = root / 'source'; source.mkdir(); (source / 'LICENSE').write_text('L'); (source / 'NOTICE').write_text('N')
                target = root / 'target'; (target / 'dev-small').mkdir(parents=True); (target / 'dev-small/codex').write_text('new')
                record = {'profile':'dev-small'}; (target / 'compilation.json').write_text(json.dumps(record))
                archive = root / 'helper.tar.gz'
                with tarfile.open(archive, 'w:gz') as bundle:
                    data = b'new-helper'; member = tarfile.TarInfo('codex-code-mode-host'); member.size = len(data); bundle.addfile(member, io.BytesIO(data))
                asset = {'sha256': release.digest(archive)}
                if failure == 'checksum': archive.write_bytes(b'changed')
                with patch('build.source_record', return_value={} if failure == 'stale' else record), patch('build.platform.machine', return_value='arm64'), patch('build.json.loads', wraps=json.loads) as loads:
                    real_read = Path.read_text
                    def assets_read(path, *args, **kwargs):
                        if path.name == 'runtime-assets.json': return json.dumps({'aarch64':asset})
                        return real_read(path, *args, **kwargs)
                    with patch.object(Path, 'read_text', assets_read), patch('build.dependencies', side_effect=RuntimeError('injected') if failure == 'dependencies' else None), patch('build.copy_sources', side_effect=OSError('injected') if failure == 'copy' else release.copy_sources), patch('build.write_manifest', side_effect=OSError('injected') if failure == 'manifest' else release.write_manifest):
                        with self.assertRaises((ValueError, OSError, RuntimeError)):
                            build.install_artifacts(source, target, root, archive)
                release.verify(old)
                self.assertEqual((root / 'current').resolve(), old.resolve())
                self.assertEqual([p.name for p in (root / 'releases').iterdir()], ['old'])

    def test_dependency_failure_cleans_only_new_stage(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); destination = root / 'new'
            def fail(path):
                path.mkdir(); (path / 'partial').write_text('partial'); raise RuntimeError('injected npm failure')
            with patch('release.preflight'), patch('release._dependencies', side_effect=fail):
                with self.assertRaises(RuntimeError): release.dependencies(destination)
            self.assertFalse(destination.exists())
            destination.mkdir(); (destination / 'existing').write_text('preserved')
            with patch('release.preflight'):
                with self.assertRaises(ValueError): release.dependencies(destination)
            self.assertEqual((destination / 'existing').read_text(), 'preserved')

    def test_completed_stage_published_and_development_has_distinct_id(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); source = root / 'source'; source.mkdir()
            for name in ('LICENSE', 'NOTICE'): (source / name).write_text('synthetic notice')
            target = root / 'target'; (target / 'dev-small').mkdir(parents=True)
            (target / 'dev-small/codex').write_text('synthetic binary')
            record = {'profile':'dev-small'}; (target / 'compilation.json').write_text(json.dumps(record))
            archive = root / 'helper.tar.gz'
            with tarfile.open(archive, 'w:gz') as bundle:
                data = b'synthetic helper'; member = tarfile.TarInfo('codex-code-mode-host')
                member.size = len(data); bundle.addfile(member, io.BytesIO(data))
            assets = {'aarch64':{'sha256':release.digest(archive)}}
            real_read = Path.read_text
            def assets_read(path, *args, **kwargs):
                return json.dumps(assets) if path.name == 'runtime-assets.json' else real_read(path, *args, **kwargs)
            def staged_dependencies(destination):
                self.assertTrue(destination.parent.name.startswith('.stage-'))
                self.assertFalse((destination.parent / 'manifest.json').exists())
                self.fake_runtime(destination.parent)
            with patch('build.source_record', return_value=record), patch('build.platform.machine', return_value='arm64'), patch.object(Path, 'read_text', assets_read), patch('build.dependencies', side_effect=staged_dependencies):
                development = build.install_artifacts(source, target, root, archive, with_dependencies=False)
                complete = build.install_artifacts(source, target, root, archive)
                self.assertNotEqual(development, complete)
                self.assertFalse(any(p.name.startswith('.stage-') for p in (root / 'releases').iterdir()))
                self.assertEqual(build.install_artifacts(source, target, root, archive), complete)
            release.activate(root, complete)
            self.assertEqual((root / 'current').resolve(), complete.resolve())

    def test_development_candidate_cannot_activate(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); candidate = self.make_release(root, 'incomplete')
            release.write_manifest(candidate, {'development':True})
            with self.assertRaisesRegex(ValueError, 'Development'): release.activate(root, candidate)
            self.assertFalse((root / 'current').exists())

    def test_every_build_provenance_change_rejects_install_only(self):
        fields = ('commit', 'patchSha256', 'lockSha256', 'diffSha256', 'target', 'toolchain', 'profile', 'requirementsSha256', 'npmLockSha256', 'binarySha256')
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); target = root / 'target'; target.mkdir()
            record = {field:'expected' for field in fields}; (target / 'compilation.json').write_text(json.dumps(record))
            for field in fields:
                with self.subTest(field=field), patch('build.source_record', return_value={**record, field:'modified'}):
                    with self.assertRaisesRegex(ValueError, 'Stale'): build.install_artifacts(root, target, root, root / 'helper')
            self.assertFalse((root / 'releases').exists())

    def test_source_validation_rejects_unrelated_and_staged_modifications(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); source = root / 'source'; (source / 'codex-rs').mkdir(parents=True)
            (source / 'codex-rs/Cargo.lock').write_text('[[package]]\nname = "local"\nversion = "0.0.0"\n')
            (source / 'feature.txt').write_text('original\n'); (source / 'unrelated.txt').write_text('original\n')
            def git(*args):
                return subprocess.check_output(['git', '-C', str(source), *args], stderr=subprocess.DEVNULL)
            git('init'); git('add', '.')
            git('-c', 'user.name=Synthetic', '-c', 'user.email=synthetic@example.invalid', 'commit', '-m', 'baseline')
            (source / 'feature.txt').write_text('patched\n'); patch_bytes = git('diff', '--binary')
            resources = root / 'resources'; resources.mkdir()
            (resources / 'upstream.patch').write_bytes(patch_bytes)
            (resources / 'upstream.json').write_text(json.dumps({'tag':'rust-v0.162.1'}))
            with patch.object(build, 'HERE', resources):
                build.normalize_workspace_lock(source)
                build.validate_source_changes(source)
                (source / 'unrelated.txt').write_text('dirty\n')
                with self.assertRaisesRegex(ValueError, 'Unrelated'): build.validate_source_changes(source)
                git('add', 'unrelated.txt')
                with self.assertRaisesRegex(ValueError, 'Unrelated'): build.validate_source_changes(source)
                git('restore', '--staged', 'unrelated.txt'); git('restore', 'unrelated.txt')
                (source / 'feature.txt').write_text('patched\nextra dirty edit\n')
                with self.assertRaisesRegex(ValueError, 'Unexpected patched'): build.validate_source_changes(source)
                (source / 'feature.txt').write_text('patched\n')
                (source / 'codex-rs/Cargo.lock').write_text('fabricated\n')
                with self.assertRaisesRegex(ValueError, 'Unexpected patched'): build.validate_source_changes(source)

    def test_source_validation_ignores_caller_cwd_inside_unrelated_repository(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); source = root / 'source'; (source / 'codex-rs').mkdir(parents=True)
            (source / 'codex-rs/Cargo.lock').write_text('[[package]]\nname = "local"\nversion = "0.0.0"\n')
            (source / 'feature.txt').write_text('original\n')
            def git(directory, *args):
                return subprocess.check_output(['git', '-C', str(directory), *args], stderr=subprocess.DEVNULL)
            git(source, 'init'); git(source, 'add', '.')
            git(source, '-c', 'user.name=Synthetic', '-c', 'user.email=synthetic@example.invalid', 'commit', '-m', 'baseline')
            (source / 'feature.txt').write_text('patched\n'); patch_bytes = git(source, 'diff', '--binary')
            resources = root / 'resources'; resources.mkdir()
            (resources / 'upstream.patch').write_bytes(patch_bytes)
            (resources / 'upstream.json').write_text(json.dumps({'tag':'rust-v0.162.1'}))
            unrelated = root / 'unrelated'; (unrelated / 'nested').mkdir(parents=True); git(unrelated, 'init')
            previous = os.getcwd(); os.chdir(unrelated / 'nested')
            try:
                with patch.object(build, 'HERE', resources):
                    build.normalize_workspace_lock(source)
                    build.validate_source_changes(source)
                    (source / 'feature.txt').write_text('patched\nextra dirty edit\n')
                    with self.assertRaisesRegex(ValueError, 'Unexpected patched'): build.validate_source_changes(source)
            finally:
                os.chdir(previous)

    def test_wrapper_pins_physical_release_before_pointer_changes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); old = self.make_release(root, 'old'); new = self.make_release(root, 'new')
            interpreter = old / 'runtime/venv/bin/python'
            interpreter.write_text('#!/bin/sh\nprintf "%s\\n%s\\n%s\\n" "$DUOCODEX_RELEASE_DIR" "$1" "$DUOCODEX_ROOT"\n')
            interpreter.chmod(0o755)
            release.write_manifest(old, {'version':'old'})
            release.activate(root, old); release.command_wrapper(root, root / 'commands')
            output = subprocess.check_output([str(root / 'commands/duocodex')], text=True).splitlines()
            self.assertEqual(Path(output[0]), old.resolve())
            self.assertEqual(Path(output[1]), old.resolve() / 'native/launcher.py')
            self.assertEqual(Path(output[2]).resolve(), (root / 'state').resolve())
            release.activate(root, new)
            self.assertEqual(Path(output[0]) / 'bin/codex', old.resolve() / 'bin/codex')

    def test_packaged_launcher_executes_after_installation_relocation(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / 'installation'; candidate = root / 'releases/.stage-offline'
            candidate.mkdir(parents=True); release.copy_sources(candidate)
            binaries = candidate / 'bin'; binaries.mkdir()
            for name in ('codex', 'codex-code-mode-host'):
                (binaries / name).write_text('synthetic offline component')
            subprocess.run([sys.executable, '-m', 'venv', '--without-pip', str(candidate / 'runtime/venv')], check=True)
            self.fake_runtime(candidate, interpreter=False)
            release.write_manifest(candidate, {'fixture':True})
            published = root / 'releases/offline'; candidate.rename(published); candidate = published
            release.activate(root, candidate); release.command_wrapper(root, root / 'commands')
            moved = root.with_name('relocated'); shutil.move(root, moved)
            environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE':'1'}
            output = subprocess.check_output([str(moved / 'commands/duocodex'), '--help'], text=True, env=environment, timeout=10)
            self.assertIn('DuoCodex', output)
            release.verify(moved / 'current')
            self.assertFalse((moved / 'state/accounts').exists())

    def test_wrapper_is_self_contained_and_relocatable(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / 'install'; bin_dir = root / 'commands'
            release.command_wrapper(root, bin_dir)
            text = (bin_dir / 'duocodex').read_text()
            self.assertNotIn(str(Path(__file__).resolve().parents[2]), text)
            self.assertIn('DUOCODEX_RELEASE_DIR', text)
            with self.assertRaises(ValueError): release.command_wrapper(root, bin_dir)
