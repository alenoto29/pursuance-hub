"""One test per scenario of specs/model-box-routing + providers (fake providers, no network)."""
import json
import unittest

from _helpers import EXAMPLE, BoxCase, FakeClaude, FakeCodex, FakeOllama
from box.errorclass import ProviderError
from box.providers import Reply, Unavailable

SUM_CLASS = ('\n[classes.sum]\ndescription = "Add two amounts."\nstart_tier = "T1"\nmax_tier = "T3"\n'
             'validator = "json_keys"\nkeys = ["a", "b"]\ncompute = "sum_fields"\n'
             'system = "Extract a and b as JSON numbers."\nmax_input_tokens = 2000\nthink = false\n')
USAGE_LIMIT = {'error': {'type': 'usage_limit_reached', 'message': 'The usage limit has been reached'}}


def R(text, tin=10, tout=5):
    return Reply(text, tin, tout, 'm')


def statuses(led, out):
    return [(r['tier'], r['status']) for r in led.rows(out.run_id)]


class LadderTest(BoxCase, unittest.TestCase):
    def test_job_ok_stdout_only_answer(self):
        box, led = self.box(ollama=FakeOllama(chat=[R('Riassunto.')]))
        out = box.run('testo lungo', 'summarize')
        self.assertEqual((out.status, out.exit_code, out.text, out.message), ('ok', 0, 'Riassunto.', ''))

    def test_unknown_class(self):
        o = FakeOllama()
        box, led = self.box(ollama=o)
        out = box.run('x', 'inesistente')
        self.assertEqual(out.exit_code, 2)
        self.assertIn('summarize', out.message)
        self.assertEqual((o.chat_s.calls, o.decide_s.calls), ([], []))
        self.assertEqual(led.rows(), [])

    def test_classify_starts_local_never_t4(self):
        claude = FakeClaude()
        box, led = self.box(ollama=FakeOllama(chat=[R('Positive')]), claude=claude)
        out = box.run('che bella giornata', 'classify')
        self.assertEqual((out.text, statuses(led, out)), ('positive', [('T1', 'ok')]))
        self.assertEqual(claude.s.calls, [])

    def test_t0_handler_no_llm(self):
        o = FakeOllama()
        box, led = self.box(ollama=o, text=EXAMPLE.replace('keys = []', 'keys = ["nome"]'))
        out = box.run('dati: {"nome": "Enel", "prezzo": 0.1}', 'extract')
        self.assertEqual(json.loads(out.text), {'nome': 'Enel', 'prezzo': 0.1})
        r = led.rows(out.run_id)[0]
        self.assertEqual((r['tier'], r['tokens_in'], r['tokens_out'], r['status']), ('T0', 0, 0, 'ok'))
        self.assertEqual(o.chat_s.calls, [])

    def test_escalation_rows(self):
        box, led = self.box(ollama=FakeOllama(chat=[R('x' * 2000)]), codex=FakeCodex(R('Breve.')))
        out = box.run('testo', 'summarize')
        rows = led.rows(out.run_id)
        self.assertEqual([(r['attempt'], r['tier'], r['status']) for r in rows], [(1, 'T1', 'rejected'), (2, 'T3', 'ok')])
        self.assertEqual(len({r['run_id'] for r in rows}), 1)
        self.assertEqual(rows[1]['account'], 'A')

    def test_validator_rejects_non_json(self):
        box, led = self.box(ollama=FakeOllama(chat=[R('non è json')]), codex=FakeCodex(R('{"k": 1}')))
        out = box.run('nessun json qui', 'extract')
        self.assertEqual(statuses(led, out), [('T0', 'skipped'), ('T1', 'rejected'), ('T3', 'ok')])
        self.assertEqual(out.text, '{"k": 1}')

    def test_auth_stops_without_escalation(self):
        claude = FakeClaude()
        box, led = self.box(codex=FakeCodex(ProviderError('Unauthorized', status=401)), claude=claude)
        out = box.run('A o B?', 'judge')
        self.assertEqual((out.status, out.exit_code), ('error', 4))
        self.assertIn('auth', out.message)
        self.assertEqual(claude.s.calls, [])

    def test_max_tier_rejected(self):
        box, led = self.box(ollama=FakeOllama(chat=[R('nope')]), codex=FakeCodex(R('ancora nope')))
        out = box.run('senza json', 'extract')
        self.assertEqual((out.status, out.exit_code), ('rejected', 1))
        self.assertIn('NON VALIDO', out.message)
        self.assertIn('ancora nope', out.message)
        self.assertEqual(out.text, '')

    def test_ollama_not_running_next_tier(self):
        box, led = self.box(ollama=FakeOllama(chat=[Unavailable('Ollama non raggiungibile')]), codex=FakeCodex(R('Breve.')))
        out = box.run('testo', 'summarize')
        self.assertEqual((out.exit_code, statuses(led, out)), (0, [('T1', 'skipped'), ('T3', 'ok')]))

    def test_model_fallback(self):
        text = EXAMPLE.replace('fallback = ""', 'fallback = "piccolo:1b"')
        o = FakeOllama(chat=[ProviderError("ollama http 404: model 'x' not found", status=404), R('Breve.')])
        box, led = self.box(ollama=o, text=text)
        out = box.run('testo', 'summarize')
        self.assertEqual([c[1]['model'] for c in o.chat_s.calls], ['qwen3:8b', 'piccolo:1b'])
        self.assertEqual(led.rows(out.run_id)[-1]['model'], 'piccolo:1b')

    def test_model_swap_in_config_only(self):
        o = FakeOllama(chat=[R('Breve.')])
        box, led = self.box(ollama=o, text=EXAMPLE.replace('name = "qwen3:8b"', 'name = "altro:7b"'))
        out = box.run('testo', 'summarize')
        self.assertEqual(o.chat_s.calls[0][1]['model'], 'altro:7b')
        self.assertEqual(led.rows(out.run_id)[0]['model'], 'altro:7b')

    def test_timeout_retried_once(self):
        o = FakeOllama(chat=[ProviderError('ollama timed out', code='ETIMEDOUT'), R('Breve.')])
        box, led = self.box(ollama=o)
        out = box.run('testo', 'summarize')
        self.assertEqual(statuses(led, out), [('T1', 'error'), ('T1', 'ok')])
        self.assertEqual(len(o.chat_s.calls), 2)

    def test_timeout_twice_tier_unavailable(self):
        t = ProviderError('ollama timed out', code='ETIMEDOUT')
        box, led = self.box(ollama=FakeOllama(chat=[t, t]), codex=FakeCodex(R('Breve.')))
        out = box.run('testo', 'summarize')
        self.assertEqual(statuses(led, out), [('T1', 'error'), ('T1', 'error'), ('T3', 'ok')])

    def test_thinking_per_class(self):
        o = FakeOllama(chat=[R('{"a": 1}'), R('Fai così.')])
        box, _ = self.box(ollama=o)
        box.run('niente json', 'extract')
        box.run('cosa faccio oggi?', 'personal')
        self.assertEqual([c[1]['think'] for c in o.chat_s.calls], [False, True])
        self.assertEqual([c[1]['want_json'] for c in o.chat_s.calls], [True, False])
        self.assertEqual({c[1]['num_ctx'] for c in o.chat_s.calls}, {8192})


class AccountsTest(BoxCase, unittest.TestCase):
    def test_quota_exhausted_rotates_and_persists(self):
        codex = FakeCodex(ProviderError('limit', status=429, body=USAGE_LIMIT), R('fatto'), R('fatto 2'))
        box, led = self.box(codex=codex)
        out = box.run('scrivi una funzione', 'code')
        self.assertEqual([c[1]['home'] for c in codex.s.calls], ['~/.codex', '~/.codex-b'])
        self.assertEqual([(r['account'], r['status'], r['error_reason']) for r in led.rows(out.run_id)],
                         [('A', 'error', 'quota_exhausted'), ('B', 'ok', None)])
        out2 = box.run('altra funzione', 'code')   # next run within the cooldown starts from B
        self.assertEqual(codex.s.calls[-1][1]['home'], '~/.codex-b')
        self.assertEqual([(r['account'], r['status']) for r in led.rows(out2.run_id)], [('B', 'ok')])

    def test_ledger_error_has_no_home_path(self):
        e = ProviderError('Error: cannot read /Users/me/.local/share/duocodex/accounts/A/auth.json: denied', status=401)
        box, led = self.box(codex=FakeCodex(e))
        out = box.run('x', 'code')
        err = led.rows(out.run_id)[0]['error']
        self.assertNotIn('/Users', err)
        self.assertIn('<path>', err)

    def test_absurd_reset_capped_one_hour(self):
        body = {'error': dict(USAGE_LIMIT['error'], resets_in_seconds=9_999_999)}
        box, led = self.box(codex=FakeCodex(ProviderError('limit', status=429, body=body), R('ok')))
        box.run('x', 'code')
        self.assertEqual(led.get_cooldowns()['codex:A'] - box.clock(), 3600)

    def test_reset_go_duration(self):
        e = ProviderError('rate limited', status=429, headers={'x-ratelimit-reset-requests': '6m0s'})
        box, led = self.box(codex=FakeCodex(e, R('ok')))
        box.run('x', 'code')
        self.assertEqual(led.get_cooldowns()['codex:A'] - box.clock(), 360)
        self.assertEqual(led.get_quota('codex:A')['quota']['reset_at'] - box.clock(), 360)
        self.assertIsNone(led.get_quota('codex:B'))   # never stated -> unknown

    def test_observed_rate_limits_recorded(self):
        limits = {'primary': {'used_percent': 40.0, 'window_minutes': 300, 'resets_at': 1_800_003_600}}
        box, led = self.box(codex=FakeCodex(Reply('ok', 100, 10, '', quota=limits)))
        box.run('x', 'code')
        self.assertEqual(led.get_quota('codex:A')['quota'], limits)


class CapsTest(BoxCase, unittest.TestCase):
    def test_run_token_cap(self):
        # spec scenario: 18k used on a 20k cap, next attempt estimated ~5k -> budget (no overhead here)
        text = EXAMPLE.replace('run_token_cap = 40000', 'run_token_cap = 20000').replace('overhead_tokens = 900', 'overhead_tokens = 0')
        claude = FakeClaude()
        prompt = 'p' * 19_500   # ~5k tokens with the system prompt
        box, led = self.box(codex=FakeCodex(R('non json', 13_000, 5_000)), claude=claude, text=text)
        out = box.run(prompt, 'judge')
        self.assertEqual((out.status, out.exit_code), ('budget', 3))
        self.assertEqual(claude.s.calls, [])
        self.assertEqual(statuses(led, out), [('T3', 'rejected'), ('T4', 'budget')])

    def test_overhead_added_to_estimate(self):
        # a 5-word prompt still costs Codex its ~14k agent prompt: a 14k cap must stop T3 before calling it
        codex = FakeCodex()
        box, led = self.box(codex=codex, text=EXAMPLE.replace('run_token_cap = 40000', 'run_token_cap = 14000'))
        out = box.run('Rispondi solo con: ok', 'code')
        self.assertEqual((out.status, out.exit_code), ('budget', 3))
        self.assertEqual(codex.s.calls, [])
        self.assertIn('14000', led.rows(out.run_id)[0]['error'])

    def test_overhead_floor_follows_ledger(self):
        # the CLI grew: recent Codex calls cost >= 25k in, config still says 14k -> the estimate uses 25k
        codex = FakeCodex()
        box, led = self.box(codex=codex, text=EXAMPLE.replace('run_token_cap = 40000', 'run_token_cap = 24000'))
        for i, tin in enumerate((25_100, 25_000, 26_000)):
            led.record('old', i + 1, 'ok', tier='T3', provider='codex', account='A', tokens_in=tin)
        out = box.run('Rispondi solo con: ok', 'code')
        self.assertEqual(out.status, 'budget')
        self.assertEqual(codex.s.calls, [])
        self.assertIn('~250', led.rows(out.run_id)[0]['error'])   # 25000 floor + prompt

    def test_measured_t3_then_t4_fits_default_cap(self):
        # measured 2026-10-19: Codex 14.3k in for a tiny prompt; after a rejection T4 (+900) still fits 40k
        claude = FakeClaude(R('{"verdict": "A", "why": "x"}', 879, 4))
        box, led = self.box(codex=FakeCodex(R('non json', 14_297, 5)), claude=claude)
        out = box.run('A o B?', 'judge')
        self.assertEqual((out.status, statuses(led, out)), ('ok', [('T3', 'rejected'), ('T4', 'ok')]))

    def test_local_tokens_unlimited(self):
        box, led = self.box(ollama=FakeOllama(chat=[R('x' * 2000, 50_000, 1_000)]), codex=FakeCodex(R('Breve.')))
        out = box.run('testo', 'summarize')
        self.assertEqual((out.status, statuses(led, out)), ('ok', [('T1', 'rejected'), ('T3', 'ok')]))

    def test_prompt_too_long(self):
        o = FakeOllama()
        box, led = self.box(ollama=o)
        out = box.run('x' * 30_000, 'summarize')
        self.assertEqual((out.status, out.exit_code), ('budget', 3))
        self.assertIn('7500', out.message)
        self.assertIn('6000', out.message)
        self.assertEqual(o.chat_s.calls, [])

    def test_t4_daily_cap(self):
        claude = FakeClaude()
        box, led = self.box(codex=FakeCodex(R('non json')), claude=claude)
        for i in range(10):
            led.record('old', i + 1, 'ok', tier='T4', provider='claude')
        out = box.run('A o B?', 'judge')
        self.assertEqual((out.status, out.exit_code), ('budget', 3))
        self.assertIn('T4', out.message)
        self.assertEqual(claude.s.calls, [])

    def test_t4_once_never_retried(self):
        claude = FakeClaude(ProviderError('claude -p timed out', code='ETIMEDOUT'))
        box, led = self.box(codex=FakeCodex(R('non json')), claude=claude)
        out = box.run('A o B?', 'judge')
        self.assertEqual(len(claude.s.calls), 1)
        self.assertEqual(out.status, 'rejected')
        self.assertEqual(statuses(led, out), [('T3', 'rejected'), ('T4', 'error')])

    def test_t4_ok(self):
        box, led = self.box(codex=FakeCodex(R('non json')), claude=FakeClaude(R('{"verdict": "A", "why": "costa meno"}')))
        out = box.run('A o B?', 'judge')
        self.assertEqual((out.status, json.loads(out.text)['verdict']), ('ok', 'A'))
        self.assertEqual(led.rows(out.run_id)[-1]['model'], 'opus')


class CacheTest(BoxCase, unittest.TestCase):
    def test_second_identical_cached(self):
        o = FakeOllama(chat=[R('Riassunto.', 100, 20)])
        box, led = self.box(ollama=o)
        box.run('testo   da riassumere', 'summarize')
        out = box.run('testo da riassumere', 'summarize')   # same after whitespace normalization
        self.assertEqual((out.status, out.exit_code, out.text), ('cached', 0, 'Riassunto.'))
        r = led.rows(out.run_id)
        self.assertEqual([(x['status'], x['tokens_in'], x['tokens_out']) for x in r], [('cached', 0, 0)])
        self.assertEqual(len(o.chat_s.calls), 1)

    def test_no_cache_forces(self):
        o = FakeOllama(chat=[R('Uno.'), R('Due.')])
        box, _ = self.box(ollama=o)
        box.run('t', 'summarize')
        self.assertEqual(box.run('t', 'summarize', no_cache=True).text, 'Due.')

    def test_ttl_expiry(self):
        o = FakeOllama(chat=[R('Uno.'), R('Due.')])
        box, _ = self.box(ollama=o)
        box.run('t', 'summarize')
        box.clock.t += 7 * 86400 + 1
        self.assertEqual(box.run('t', 'summarize').text, 'Due.')

    def test_rejected_not_cached(self):
        box, led = self.box(ollama=FakeOllama(chat=[R('nope')]), codex=FakeCodex(R('nope 2')))
        box.run('senza json', 'extract')
        self.assertEqual(led.db.execute('SELECT COUNT(*) FROM box_cache').fetchone()[0], 0)


class ComputeTest(BoxCase, unittest.TestCase):
    def test_numbers_from_handler(self):
        o = FakeOllama(chat=[R('{"a": 10, "b": 5.5, "total": 99}')])
        box, _ = self.box(ollama=o, text=EXAMPLE + SUM_CLASS)
        out = box.run('offerta A 10 euro, offerta B 5,5 euro: totale?', 'sum')
        self.assertEqual(json.loads(out.text), {'a': 10, 'b': 5.5, 'total': 15.5})
        self.assertIs(o.chat_s.calls[0][1]['want_json'], True)

    def test_incomplete_extraction_escalates(self):
        box, led = self.box(ollama=FakeOllama(chat=[R('{"a": 10}')]), codex=FakeCodex(R('{"a": 10, "b": 2}')),
                            text=EXAMPLE + SUM_CLASS)
        out = box.run('A 10, B 2', 'sum')
        self.assertEqual(statuses(led, out), [('T1', 'rejected'), ('T3', 'ok')])
        self.assertEqual(json.loads(out.text)['total'], 12)


if __name__ == '__main__':
    unittest.main()
