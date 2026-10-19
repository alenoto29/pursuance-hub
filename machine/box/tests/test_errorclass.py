import unittest

import _helpers  # noqa: F401
from box.errorclass import ProviderError, REASONS, classify, parse_reset

T = 1_800_000_000.0   # an epoch-seconds "now"


def reason(err):
    return classify(err, T)['reason']


class ReasonTest(unittest.TestCase):
    def test_auth(self):
        self.assertEqual(reason(ProviderError('Unauthorized', status=401)), 'auth')
        self.assertEqual(reason(ProviderError('Incorrect API key provided', status=400)), 'auth')
        self.assertEqual(reason(ProviderError('Not logged in', code='not_logged_in')), 'auth')

    def test_billing(self):
        self.assertEqual(reason(ProviderError('Your credit balance is too low', status=400)), 'billing')
        self.assertEqual(reason(ProviderError('insufficient_quota', status=429, body={'error': {'code': 'insufficient_quota'}})), 'billing')
        self.assertEqual(reason(ProviderError('api key in use', code='billing')), 'billing')

    def test_rate_limit(self):
        self.assertEqual(reason(ProviderError('Too many requests', status=429)), 'rate_limit')
        self.assertEqual(reason(ProviderError('Quota exceeded for quota metric per minute', status=429)), 'rate_limit')

    def test_quota_exhausted_codex(self):
        e = ProviderError('limit', status=429, body={'error': {'type': 'usage_limit_reached', 'message': 'The usage limit has been reached'}})
        c = classify(e, T)
        self.assertEqual(c['reason'], 'quota_exhausted')
        self.assertFalse(c['retryable'])
        self.assertTrue(c['should_rotate_credential'])
        self.assertEqual(reason(ProviderError("You've hit your usage limit. Try again in 3 days.")), 'quota_exhausted')

    def test_quota_exhausted_claude(self):
        self.assertEqual(reason(ProviderError("You've hit your limit · resets 5pm (Europe/Madrid)")), 'quota_exhausted')
        self.assertEqual(reason(ProviderError('x', status=429, code='usage_limit_reached')), 'quota_exhausted')

    def test_overloaded_server_timeout(self):
        self.assertEqual(reason(ProviderError('busy', status=529)), 'overloaded')
        self.assertEqual(reason(ProviderError('boom', status=500)), 'server_error')
        self.assertEqual(reason(ProviderError('cloudflare', status=522)), 'server_error')
        self.assertEqual(reason(ProviderError('gateway', status=504)), 'timeout')
        self.assertEqual(reason(TimeoutError('timed out')), 'timeout')
        self.assertEqual(reason(ProviderError('read timed out', code='ETIMEDOUT')), 'timeout')

    def test_context_overflow(self):
        self.assertEqual(reason(ProviderError('prompt is too long: 215000 tokens > 200000 maximum', status=400)), 'context_overflow')
        self.assertEqual(reason(ProviderError('big', status=413)), 'context_overflow')

    def test_model_not_found(self):
        self.assertEqual(reason(ProviderError('model "x" not found', status=404)), 'model_not_found')

    def test_content_policy(self):
        self.assertEqual(reason(ProviderError('flagged by moderation', status=400)), 'content_policy_blocked')
        # a transport status wins over the word
        self.assertEqual(reason(ProviderError('omni-moderation unavailable', status=503)), 'overloaded')

    def test_format_error(self):
        self.assertEqual(reason(ProviderError('bad request body', status=400)), 'format_error')

    def test_local_memory_and_error(self):
        self.assertEqual(reason(ProviderError('alloc failed', status=500, local_memory=True)), 'local_memory')
        c = classify(AttributeError("'NoneType' object has no attribute 'x'"), T)
        self.assertEqual(c['reason'], 'local_error')
        self.assertTrue(c['message'].startswith('AttributeError: '))

    def test_unknown(self):
        c = classify(ProviderError('something odd'), T)
        self.assertEqual(c['reason'], 'unknown')
        self.assertTrue(c['retryable'])

    def test_action_table_matches_starnet(self):
        self.assertEqual(set(REASONS), {'auth', 'billing', 'rate_limit', 'quota_exhausted', 'overloaded', 'server_error',
                                        'timeout', 'context_overflow', 'model_not_found', 'content_policy_blocked',
                                        'format_error', 'local_memory', 'local_error', 'unknown'})
        retryable = {r for r, f in REASONS.items() if f['retryable']}
        self.assertEqual(retryable, {'rate_limit', 'overloaded', 'server_error', 'timeout', 'unknown'})
        rotate = {r for r, f in REASONS.items() if f['should_rotate_credential']}
        self.assertEqual(rotate, {'auth', 'billing', 'rate_limit', 'quota_exhausted'})
        fallback = {r for r, f in REASONS.items() if f['should_fallback']}
        self.assertEqual(fallback, {'quota_exhausted', 'overloaded', 'server_error', 'model_not_found', 'local_memory'})


class ResetTest(unittest.TestCase):
    def test_parse_reset_formats(self):
        self.assertEqual(parse_reset(str(int(T * 1000) + 5000), T), T + 5)       # epoch ms
        self.assertEqual(parse_reset(str(T + 5), T), T + 5)                       # epoch s
        self.assertEqual(parse_reset('20', T), T + 20)                            # delta s
        self.assertEqual(parse_reset('6m0s', T), T + 360)                         # Go duration
        self.assertEqual(parse_reset('1h30m', T), T + 5400)
        self.assertAlmostEqual(parse_reset('1.5s', T), T + 1.5)
        self.assertEqual(parse_reset('2027-01-15T10:00:00Z', T), 1800007200.0)    # RFC3339 = 2027-01-15 10:00 UTC
        self.assertIsNone(parse_reset('', T))
        self.assertIsNone(parse_reset('not-a-time', T))

    def test_reset_from_error(self):
        self.assertEqual(classify(ProviderError('slow down', status=429, headers={'x-ratelimit-reset-requests': '6m0s'}), T)['reset_at'], T + 360)
        self.assertEqual(classify(ProviderError('rate limited, resets in 6m0s', status=429), T)['reset_at'], T + 360)
        self.assertEqual(classify(ProviderError('slow', status=429, headers={'Retry-After': '30'}), T)['reset_at'], T + 30)
        body = {'error': {'type': 'usage_limit_reached', 'resets_in_seconds': 9_999_999}}
        self.assertEqual(classify(ProviderError('x', status=429, body=body), T)['reset_at'], T + 9_999_999)
        self.assertIsNone(classify(ProviderError('nope', status=500), T)['reset_at'])


if __name__ == '__main__':
    unittest.main()
