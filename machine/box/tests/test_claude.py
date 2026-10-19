import json
import os
import unittest
from unittest import mock

import _helpers  # noqa: F401
from box.errorclass import ProviderError, classify
from box.providers.claude_cli import NO_TOOLS_ARGS, Claude, check_args


def stream(*events):
    return '\n'.join(json.dumps(e) for e in events) + '\n'


INIT_SUB = {'type': 'system', 'subtype': 'init', 'apiKeySource': 'none', 'tools': [], 'mcp_servers': []}
RESULT_OK = {'type': 'result', 'subtype': 'success', 'is_error': False, 'result': '{"verdict": "A", "why": "ok"}',
             'usage': {'input_tokens': 1200, 'cache_creation_input_tokens': 300, 'cache_read_input_tokens': 92,
                       'output_tokens': 250}, 'total_cost_usd': 0.04}
# recorded shapes: success, subscription limit, API-key login
STREAM_OK = stream(INIT_SUB, {'type': 'assistant', 'message': {'content': [{'type': 'text', 'text': 'x'}]}}, RESULT_OK)
STREAM_LIMIT = stream(INIT_SUB, {'type': 'assistant', 'error': 'rate_limit', 'message': {'content': []}},
                      {'type': 'result', 'subtype': 'success', 'is_error': True,
                       'result': "You've hit your limit · resets 5pm (Europe/Madrid)", 'usage': {}})
STREAM_APIKEY = stream(dict(INIT_SUB, apiKeySource='ANTHROPIC_API_KEY'), RESULT_OK)


class FakeRunner:
    def __init__(self, stdout, rc=0, stderr=''):
        self.stdout, self.rc, self.stderr, self.calls = stdout, rc, stderr, []

    def __call__(self, args, stdin, env, cwd, timeout):
        with open(args[args.index('--system-prompt-file') + 1]) as f:
            system = f.read()
        self.calls.append(dict(args=args, stdin=stdin, env=env, cwd=cwd, system=system))
        return self.rc, self.stdout, self.stderr


class ClaudeTest(unittest.TestCase):
    def test_args(self):
        args = Claude('claude').build_args('opus-x', '/tmp/s.txt')
        self.assertEqual(args[:5], ['claude', '-p', '--output-format', 'stream-json', '--verbose'])
        i = args.index('--tools')
        self.assertEqual(args[i:i + len(NO_TOOLS_ARGS)], NO_TOOLS_ARGS)
        self.assertEqual(args[args.index('--tools') + 1], '')
        self.assertEqual(args[args.index('--mcp-config') + 1], '{"mcpServers":{}}')
        self.assertEqual(args[args.index('--setting-sources') + 1], '')
        self.assertEqual(args[args.index('--model') + 1], 'opus-x')
        self.assertEqual(args[-2:], ['--system-prompt-file', '/tmp/s.txt'])
        with self.assertRaises(ProviderError):
            check_args(['claude', '-p', '--output-format', 'stream-json'])

    def test_success_env_and_usage(self):
        runner = FakeRunner(STREAM_OK)
        with mock.patch.dict(os.environ, {'ANTHROPIC_API_KEY': 'sk-ant', 'ANTHROPIC_AUTH_TOKEN': 't',
                                          'ANTHROPIC_BASE_URL': 'http://x', 'CLAUDE_CODE_USE_BEDROCK': '1'}):
            r = Claude('claude', runner=runner).call('sistema corto', 'domanda', 'm4')
        call = runner.calls[0]
        self.assertNotIn('ANTHROPIC_API_KEY', call['env'])
        for k in ('ANTHROPIC_AUTH_TOKEN', 'ANTHROPIC_BASE_URL', 'CLAUDE_CODE_USE_BEDROCK'):
            self.assertNotIn(k, call['env'])
        self.assertEqual(call['stdin'], 'domanda')
        self.assertEqual(call['system'], 'sistema corto')
        self.assertFalse(os.path.exists(call['cwd']))
        self.assertEqual((r.text, r.tokens_in, r.tokens_out), ('{"verdict": "A", "why": "ok"}', 1592, 250))

    def test_limit_is_quota_exhausted(self):
        with self.assertRaises(ProviderError) as cm:
            Claude('claude', runner=FakeRunner(STREAM_LIMIT)).call('s', 'p', 'm')
        self.assertEqual(classify(cm.exception)['reason'], 'quota_exhausted')

    def test_generic_failure_hides_result_text(self):
        s = stream(INIT_SUB, {'type': 'result', 'subtype': 'error_during_execution', 'is_error': True,
                              'result': 'risposta parziale con dati privati'})
        with self.assertRaises(ProviderError) as cm:
            Claude('claude', runner=FakeRunner(s)).call('s', 'p', 'm')
        self.assertNotIn('privati', str(cm.exception))
        self.assertIn('error_during_execution', str(cm.exception))

    def test_api_key_login_is_billing(self):
        with self.assertRaises(ProviderError) as cm:
            Claude('claude', runner=FakeRunner(STREAM_APIKEY)).call('s', 'p', 'm')
        c = classify(cm.exception)
        self.assertEqual(c['reason'], 'billing')
        self.assertFalse(c['retryable'])

    def test_no_init_is_billing(self):
        with self.assertRaises(ProviderError) as cm:
            Claude('claude', runner=FakeRunner(stream(RESULT_OK))).call('s', 'p', 'm')
        self.assertEqual(classify(cm.exception)['reason'], 'billing')

    def test_auth_failed(self):
        s = stream(INIT_SUB, {'type': 'assistant', 'error': 'authentication_failed'},
                   {'type': 'result', 'subtype': 'success', 'is_error': True, 'result': 'Invalid API key · Please run /login'})
        with self.assertRaises(ProviderError) as cm:
            Claude('claude', runner=FakeRunner(s)).call('s', 'p', 'm')
        self.assertEqual(classify(cm.exception)['reason'], 'auth')


if __name__ == '__main__':
    unittest.main()
