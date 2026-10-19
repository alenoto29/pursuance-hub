"""End-to-end through box.cli.main with fake providers (no network, no quota)."""
import contextlib
import io
import json
import os
import tempfile
import unittest
from unittest import mock

from _helpers import FakeClaude, FakeCodex, FakeOllama, write_config
from box import cli, classes
from box.providers import Reply


def R(text, tin=10, tout=5):
    return Reply(text, tin, tout, 'm')


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cfg_path = write_config(self.tmp.name)
        self.env = mock.patch.dict(os.environ, {'BOX_CONFIG': str(self.cfg_path),
                                                'BOX_DB': os.path.join(self.tmp.name, 'm.sqlite')})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def main(self, argv, providers=None, stdin=None):
        out, err = io.StringIO(), io.StringIO()
        providers = providers or dict(ollama=FakeOllama(), codex=FakeCodex(), claude=FakeClaude())
        with mock.patch.object(cli, 'build_providers', return_value=providers), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            if stdin is not None:
                with mock.patch('sys.stdin', io.StringIO(stdin)):
                    code = cli.main(argv)
            else:
                code = cli.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_run_ok(self):
        code, out, err = self.main(['run', '--class', 'summarize', 'testo lungo'],
                                   dict(ollama=FakeOllama(chat=[R('Riassunto.')]), codex=None, claude=None))
        self.assertEqual((code, out, err), (0, 'Riassunto.\n', ''))

    def test_run_stdin(self):
        self.cfg_path.write_text(self.cfg_path.read_text().replace('keys = []', 'keys = ["x"]'))
        code, out, _ = self.main(['run', '--class', 'extract'], stdin='dati {"x": 1}\n')
        self.assertEqual((code, out), (0, '{"x": 1}\n'))

    def test_run_router(self):
        self.cfg_path.write_text(self.cfg_path.read_text().replace('keys = []', 'keys = ["y"]'))
        p = dict(ollama=FakeOllama(decide=[('extract', 0.9, 100)]), codex=None, claude=None)
        code, out, _ = self.main(['run', 'estrai il JSON da questo testo {"y": 2}'], p)
        self.assertEqual((code, out), (0, '{"y": 2}\n'))

    def test_unknown_class_exit(self):
        code, out, err = self.main(['run', '--class', 'inesistente', 'x'])
        self.assertEqual((code, out), (2, ''))
        self.assertIn('Classi disponibili', err)

    def test_rejected_exit(self):
        p = dict(ollama=FakeOllama(chat=[R('no')]), codex=FakeCodex(R('no ancora')), claude=None)
        code, out, err = self.main(['run', '--class', 'extract', 'senza json'], p)
        self.assertEqual((code, out), (1, ''))
        self.assertIn('NON VALIDO', err)
        self.assertIn('no ancora', err)

    def test_bad_config_exit(self):
        self.cfg_path.write_text(self.cfg_path.read_text().replace('num_ctx = 8192\n', '', 1))
        code, _, err = self.main(['run', '--class', 'summarize', 'x'])
        self.assertEqual(code, 2)
        self.assertIn('num_ctx', err)

    def test_stats_unknown_quota(self):
        p = dict(ollama=FakeOllama(chat=[R('Riassunto.', 651, 227)]), codex=FakeCodex(R('def f(): pass', 3500, 259)),
                 claude=None)
        self.main(['run', '--class', 'summarize', 'testo'], p)
        self.main(['run', '--class', 'code', 'scrivi f'], p)
        code, out, _ = self.main(['stats'])
        self.assertEqual(code, 0)
        self.assertIn('T1     ollama', out)
        self.assertIn('T3     codex:A', out)
        self.assertIn('3500', out)
        self.assertIn('Chiamate T4 oggi: 0/10', out)
        self.assertIn('Cooldown: nessuno', out)
        self.assertRegex(out, r'codex:A\s+ignota')
        self.assertRegex(out, r'codex:B\s+ignota')
        self.assertRegex(out, r'claude:pro\s+ignota')

    def test_claude_quota_readable(self):
        q = {'quota': {'status': 'allowed', 'rateLimitType': 'five_hour',
                       'unifiedWindows': {'five_hour': {'resetsAt': 1792420800, 'utilization': 0.13},
                                          'seven_day': {'resetsAt': 1792695600, 'utilization': 0.18}}},
             'observed_at': 1792400000}
        s = cli.describe_quota(q)
        self.assertIn('five_hour 13% usata', s)
        self.assertIn('seven_day 18% usata', s)
        self.assertNotIn('{', s)

    def test_doctor_no_inference(self):
        calls = []

        def runner(args, stdin, env, cwd, timeout):
            calls.append(args)
            if args[-1] == '--version':
                return 0, args[0] + ' 1.2.3\n', ''
            if args[1:] == ['login', 'status']:
                return 0, 'Logged in using ChatGPT\n', ''
            if args[1:] == ['auth', 'status']:
                return 0, json.dumps({'loggedIn': True, 'authMethod': 'claude.ai', 'subscriptionType': 'pro',
                                      'email': 'nascosta@example.com'}), ''
            raise AssertionError(args)

        class O:
            url = 'http://x'
            def installed(self): return ['tev1:0.8b-q8_0']
            def version(self): return '0.40.6'

        home_a = os.path.join(self.tmp.name, 'codex-a')
        os.mkdir(home_a)
        text = self.cfg_path.read_text().replace('home = "~/.codex"', f'home = "{home_a}"')
        self.cfg_path.write_text(text.replace('home = "~/.codex-b"', 'home = "/nonexistent/codex-b"'))
        cfg = classes.load(self.cfg_path)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(cli.cmd_doctor(cfg, None, runner=runner, ollama=O()), 0)
        s = out.getvalue()
        self.assertIn('ollama: 0.40.6', s)
        self.assertRegex(s, r'router\s+tev1:0.8b-q8_0\s+installato')
        self.assertRegex(s, r'T1\s+qwen3:8b\s+NON installato')
        self.assertIn('account A: Logged in using ChatGPT', s)
        self.assertIn('account B: home non trovata', s)
        self.assertIn('login: sì · claude.ai · pro', s)
        self.assertNotIn('nascosta', s)
        self.assertIn('portachiavi', s)
        for a in calls:   # only version / login status, never exec or -p
            self.assertNotIn('exec', a)
            self.assertNotIn('-p', a)


if __name__ == '__main__':
    unittest.main()
