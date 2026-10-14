from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from launcher import config
from build import normalize_workspace_lock


class SetupTests(unittest.TestCase):
    def test_config_preserves_user_preferences_and_rebinds_workspace(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            home = base / 'home'
            config(home, base / 'first', base / 'state')
            path = home / 'config.toml'
            text = path.read_text().replace('web_search = "live"', 'web_search = "live"\nmodel = "user-choice"')
            text += '\n[mcp_servers.personal]\ncommand = "my-server"\n'
            path.write_text(text)
            config(home, base / 'second', base / 'state')
            result = path.read_text()
            self.assertIn('model = "user-choice"', result)
            self.assertIn('[mcp_servers.personal]', result)
            self.assertIn(str(base / 'second'), result)
            self.assertNotIn(str(base / 'first'), result)
            prompt = (home / 'prompts' / 'account-status.md').read_text()
            self.assertIn('description:', prompt)
            self.assertIn('AccountStatus tool with no arguments', prompt)
            self.assertIn('Do not change accounts', prompt)

    def test_lock_normalization_preserves_external_dependencies(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'codex-rs').mkdir()
            path = root / 'codex-rs' / 'Cargo.lock'
            path.write_text('[[package]]\nname = "local"\nversion = "0.0.0"\n'
                            '[[package]]\nname = "external"\nversion = "0.0.0"\nsource = "registry+x"\n')
            normalize_workspace_lock(root)
            text = path.read_text()
            self.assertIn('name = "local"\nversion = "0.162.1"', text)
            self.assertIn('name = "external"\nversion = "0.0.0"', text)
            normalize_workspace_lock(root)
            self.assertEqual(path.read_text(), text)


class LauncherLifecycleTests(unittest.IsolatedAsyncioTestCase):
    async def test_export_failure_preserves_lock_cleanup_and_returns_redacted_failure(self):
        import fcntl
        import json
        from unittest.mock import patch
        import launcher
        from proxy import Router
        from storage import atomic_auth
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            release = base / 'release'
            (release / 'bin').mkdir(parents=True)
            binary = release / 'bin' / 'codex'
            binary.write_text('#!/bin/sh\nexit 0\n')
            binary.chmod(0o700)
            state = base / 'state'
            root = base / 'profiles'
            raw = json.dumps({'tokens': {'account_id': 'synthetic-owner', 'access_token': 'synthetic-token'},
                              'last_refresh': '2026-10-13T10:00:00Z'}).encode()
            atomic_auth(root / 'accounts' / 'A' / 'auth.json', raw)
            with patch.object(launcher, 'NATIVE', release), patch.object(launcher, 'STATE', state), \
                    patch.object(launcher, 'ROOT', root), patch.object(launcher, 'config'), \
                    patch.object(Router, 'export_refreshed_credentials', side_effect=RuntimeError('private-secret')):
                with self.assertRaisesRegex(RuntimeError, 'Credential recovery required') as error:
                    await launcher.run_native(base, ['completion', 'bash'], 'codex')
            self.assertNotIn('private-secret', str(error.exception))
            marker = json.loads((state / 'codex-home' / 'custom-state' / 'credential-recovery.json').read_text())
            self.assertTrue(marker['required'])
            self.assertEqual((root / 'accounts' / 'A' / 'auth.json').read_bytes(), raw)
            with (state / 'session.lock').open('a') as lock:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)


    async def test_main_sigterm_cleans_tui_backend_descendants_socket_and_lock(self):
        import asyncio
        import fcntl
        import json
        import os
        import shutil
        import signal
        from storage import atomic_auth
        from supervisor import close_process
        with tempfile.TemporaryDirectory(prefix='duolife-', dir='/private/tmp') as temporary:
            base = Path(temporary)
            user_home = base / 'user-home'
            user_home.mkdir()
            workspace = base / 'workspace'
            workspace.mkdir()
            release = base / 'release'
            (release / 'bin').mkdir(parents=True)
            binary = release / 'bin' / 'codex'
            shutil.copyfile(Path(__file__).parent / 'fake_launcher_tree.py', binary)
            binary.chmod(0o700)
            state = base / 'state'
            root = base / 'profiles'
            raw = json.dumps({'tokens': {'account_id': 'synthetic-owner', 'access_token': 'synthetic-token'},
                              'last_refresh': '2026-10-13T10:00:00Z'}).encode()
            atomic_auth(root / 'accounts' / 'A' / 'auth.json', raw)
            # Exercise real main(), signal handlers, Router and supervisors. Only
            # installed-venv re-exec is replaced: this test uses system dependencies.
            bootstrap = ('import sys;sys.path.insert(0,sys.argv.pop(1));import launcher;'
                         'launcher.ensure_environment=lambda:None;sys.exit(launcher.main())')
            env = {'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'HOME': str(user_home),
                   'LANG': 'en_US.UTF-8', 'DUOCODEX_RELEASE_DIR': str(release),
                   'DUOCODEX_STATE_DIR': str(state), 'DUOCODEX_ROOT': str(root),
                   'DUOCODEX_TEST_TREE': str(base)}
            process = await asyncio.create_subprocess_exec(
                sys.executable, '-c', bootstrap, str(Path(__file__).resolve().parents[1]), '-C', str(workspace),
                env=env, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE, start_new_session=True)
            recorded = []
            try:
                async def ready():
                    while not (base / 'connected').exists():
                        if process.returncode is not None:
                            stdout, stderr = await process.communicate()
                            self.fail('Synthetic launcher exited before ready: ' + stderr.decode())
                        await asyncio.sleep(.01)
                await asyncio.wait_for(ready(), 5)
                for role in ('tui', 'backend'):
                    record = json.loads((base / (role + '-ready.json')).read_text())
                    recorded.extend(record.values())
                self.assertEqual(len(recorded), 4)
                self.assertTrue(list(state.glob('router-*.sock')))
                with (state / 'session.lock').open('a') as lock:
                    with self.assertRaises(BlockingIOError):
                        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                process.send_signal(signal.SIGTERM)
                stdout, stderr = await asyncio.wait_for(process.communicate(), 8)
                self.assertEqual(process.returncode, 143, stderr.decode())
                self.assertEqual(list(state.glob('router-*.sock')), [])
                with (state / 'session.lock').open('a') as lock:
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                self.assertEqual((root / 'accounts' / 'A' / 'auth.json').read_bytes(), raw)
                self.assertEqual((state / 'codex-home' / 'auth.json').read_bytes(), raw)
                async def all_gone():
                    while True:
                        live = []
                        for pid in recorded:
                            status = await asyncio.create_subprocess_exec('ps', '-o', 'stat=', '-p', str(pid),
                                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL)
                            output, _ = await status.communicate()
                            # A zombie has no live process/resources; the OS owns reaping.
                            if output.strip() and not output.strip().startswith(b'Z'):
                                live.append(pid)
                        if not live:
                            return
                        await asyncio.sleep(.02)
                await asyncio.wait_for(all_gone(), 3)
            finally:
                await close_process(process, grace=.1)
                # Fixture cleanup also handles assertion/startup failures; only
                # synthetic recorded owned groups are targeted.
                for role in ('tui', 'backend'):
                    path = base / (role + '-ready.json')
                    if path.exists():
                        pid = json.loads(path.read_text())['root']
                        try:
                            os.killpg(pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
