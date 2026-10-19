import json
import os
import tempfile
import unittest
from unittest import mock

import _helpers  # noqa: F401
from box.errorclass import ProviderError, classify
from box.providers import Unavailable
from box.providers.codex_exec import Codex, check_args, parse_events

# recorded `codex exec --json` stream (shape of codex-cli 0.16x)
STREAM_OK = '\n'.join(json.dumps(e) for e in [
    {'type': 'thread.started', 'thread_id': 't1'},
    {'type': 'turn.started'},
    {'type': 'item.completed', 'item': {'id': 'i0', 'type': 'reasoning', 'text': 'thinking'}},
    {'type': 'item.completed', 'item': {'id': 'i1', 'type': 'agent_message', 'text': 'Risposta finale'}},
    {'type': 'turn.completed', 'usage': {'input_tokens': 3500, 'cached_input_tokens': 2000, 'output_tokens': 259}},
]) + '\n'
LIMITS = {'limit_id': 'codex', 'primary': {'used_percent': 85.0, 'window_minutes': 300, 'resets_at': 1791941043},
          'secondary': {'used_percent': 13.0, 'window_minutes': 10080, 'resets_at': 1792527843}}
STREAM_LIMIT = '\n'.join(json.dumps(e) for e in [
    {'type': 'thread.started', 'thread_id': 't2'},
    {'type': 'turn.started'},
    {'type': 'event_msg', 'payload': {'type': 'token_count', 'rate_limits': LIMITS}},
    {'type': 'error', 'message': json.dumps({'error': {'type': 'usage_limit_reached',
                                                       'message': 'The usage limit has been reached',
                                                       'resets_in_seconds': 360}})},
    {'type': 'turn.failed', 'error': {'message': json.dumps({'error': {'type': 'usage_limit_reached',
                                                                       'message': 'The usage limit has been reached',
                                                                       'resets_in_seconds': 360}})}},
]) + '\n'


class FakeRunner:
    def __init__(self, rc=0, stdout=STREAM_OK, stderr='', last='Risposta finale', exc=None):
        self.rc, self.stdout, self.stderr, self.last, self.exc = rc, stdout, stderr, last, exc
        self.calls = []

    def __call__(self, args, stdin, env, cwd, timeout):
        self.calls.append(dict(args=args, stdin=stdin, env=env, cwd=cwd, timeout=timeout, cwd_files=os.listdir(cwd)))
        if self.exc:
            raise self.exc
        out = args[args.index('-o') + 1]
        if self.last is not None:
            with open(out, 'w') as f:
                f.write(self.last)
        return self.rc, self.stdout, self.stderr


class CodexTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = os.path.join(self.tmp.name, 'codex-a')
        os.mkdir(self.home)

    def tearDown(self):
        self.tmp.cleanup()

    def test_args(self):
        args = Codex('codex').build_args('', '/tmp/x')
        self.assertEqual(args[:2], ['codex', 'exec'])
        for flag in ('--skip-git-repo-check', '--ephemeral', '--json'):
            self.assertIn(flag, args)
        self.assertEqual(args[args.index('--sandbox') + 1], 'read-only')
        self.assertEqual(args[args.index('-o') + 1], '/tmp/x')
        self.assertEqual(args[-1], '-')   # prompt from stdin
        self.assertNotIn('-m', args)
        self.assertEqual(Codex('codex').build_args('mx', '/o')[-3:], ['-m', 'mx', '-'])
        self.assertFalse(any('device' in a for a in args))

    def test_guard_refuses_without_sandbox(self):
        with self.assertRaises(ProviderError) as cm:
            check_args(['codex', 'exec', '--skip-git-repo-check', '--ephemeral', '--json', '-'])
        self.assertEqual(classify(cm.exception)['reason'], 'local_error')
        with self.assertRaises(ProviderError):
            check_args(['codex', 'exec', '--sandbox', 'danger-full-access', '--ephemeral', '--skip-git-repo-check'])
        with self.assertRaises(ProviderError):
            check_args(['codex', 'exec', '--sandbox', 'read-only', '--ephemeral', '--skip-git-repo-check',
                        '--dangerously-bypass-approvals-and-sandbox'])

    def test_guard_runs_before_process(self):
        runner = FakeRunner()
        c = Codex('codex', runner=runner)
        c.build_args = lambda model, out: ['codex', 'exec', '--json', '-']
        with self.assertRaises(ProviderError):
            c.call(self.home, 's', 'p')
        self.assertEqual(runner.calls, [])

    def test_env_and_cwd(self):
        runner = FakeRunner()
        with mock.patch.dict(os.environ, {'OPENAI_API_KEY': 'sk-x', 'CODEX_API_KEY': 'y', 'PATH': '/usr/bin',
                                          'OPENAI_BASE_URL': 'http://evil', 'CODEX_ACCESS_TOKEN': 't'}):
            r = Codex('codex', 60, runner).call(self.home, 'sistema', 'domanda')
        call = runner.calls[0]
        self.assertNotIn('OPENAI_API_KEY', call['env'])
        for k in ('CODEX_API_KEY', 'OPENAI_BASE_URL', 'CODEX_ACCESS_TOKEN'):
            self.assertNotIn(k, call['env'])
        self.assertEqual(call['env']['CODEX_HOME'], self.home)
        self.assertEqual(call['env']['PATH'], '/usr/bin')
        self.assertEqual(call['cwd_files'], [])           # empty temp working dir
        self.assertFalse(os.path.exists(call['cwd']))      # removed afterwards
        self.assertTrue(call['stdin'].startswith('sistema') and call['stdin'].endswith('domanda'))
        self.assertEqual((r.text, r.tokens_in, r.tokens_out), ('Risposta finale', 3500, 259))

    def test_parse_events_fallback_text(self):
        text, tin, tout, err, limits = parse_events(STREAM_OK)
        self.assertEqual((text, tin, tout, err, limits), ('Risposta finale', 3500, 259, None, None))
        r = Codex('codex', runner=FakeRunner(last='')).call(self.home, 's', 'p')
        self.assertEqual(r.text, 'Risposta finale')

    def test_usage_limit(self):
        runner = FakeRunner(rc=1, stdout=STREAM_LIMIT, last=None)
        with self.assertRaises(ProviderError) as cm:
            Codex('codex', runner=runner).call(self.home, 's', 'p')
        c = classify(cm.exception, 1000.0)
        self.assertEqual(c['reason'], 'quota_exhausted')
        self.assertEqual(c['reset_at'], 1360.0)
        self.assertEqual(cm.exception.quota['primary']['used_percent'], 85.0)

    def test_missing_home_and_cli(self):
        with self.assertRaises(Unavailable):
            Codex('codex', runner=FakeRunner()).call(os.path.join(self.tmp.name, 'nope'), 's', 'p')
        with self.assertRaises(Unavailable):
            Codex('codex', runner=FakeRunner(exc=FileNotFoundError())).call(self.home, 's', 'p')

    def test_auth_error(self):
        runner = FakeRunner(rc=1, stdout='', stderr='Error: unexpected status 401 Unauthorized', last=None)
        with self.assertRaises(ProviderError) as cm:
            Codex('codex', runner=runner).call(self.home, 's', 'p')
        self.assertEqual(classify(cm.exception)['reason'], 'auth')


if __name__ == '__main__':
    unittest.main()
