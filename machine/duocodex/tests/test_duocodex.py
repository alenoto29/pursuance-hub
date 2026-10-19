import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from duocodex import Client, RpcError, account_env, handoff, select_account, windows


def quota(short=80, weekly=80, reset=2000005000):
    return [{'remaining': short, 'minutes': 300, 'reset': 2000000000},
            {'remaining': weekly, 'minutes': 10080, 'reset': reset}]


class RoutingTests(unittest.TestCase):
    def test_weekly_exhaustion_and_forced_account(self):
        available = {'A': quota(90, 0), 'B': quota(50, 50)}
        self.assertEqual(select_account(available, 'A'), 'B')
        self.assertIsNone(select_account(available, forced='A'))

    def test_both_exhausted_or_unknown(self):
        self.assertIsNone(select_account({'A': quota(0), 'B': quota(80, 0)}))
        self.assertIsNone(select_account({}))

    def test_hysteresis_and_switch(self):
        self.assertEqual(select_account({'A': quota(50, 50), 'B': quota(60, 60)}, 'A'), 'A')
        self.assertEqual(select_account({'A': quota(50, 50), 'B': quota(61, 61)}, 'A'), 'B')

    def test_tie_favors_earlier_weekly_reset(self):
        self.assertEqual(select_account({'A': quota(reset=2000006000), 'B': quota()}), 'B')

    def test_windows_are_server_defined_and_missing_data_is_not_capacity(self):
        valid = {'usedPercent': 12, 'windowDurationMins': 60, 'resetsAt': 2000000000}
        result = {'rateLimitsByLimitId': {'codex': {'primary': valid}}}
        self.assertEqual(windows(result, 'codex')[0]['minutes'], 60)
        for broken in ({}, {'usedPercent': None}, {**valid, 'usedPercent': float('nan')},
                       {**valid, 'windowDurationMins': 0}, {**valid, 'usedPercent': -1}):
            with self.assertRaises(ValueError):
                windows({'rateLimits': {'primary': broken}}, 'codex')
        with self.assertRaises(ValueError):
            windows(result, 'different-model')
        blocked = windows({'rateLimits': {'primary': valid, 'spendControlReached': True}}, 'codex')
        self.assertIsNone(select_account({'A': blocked}))
        self.assertEqual(blocked[0]['reset'], valid['resetsAt'])

    def test_handoff_does_not_truncate(self):
        evidence = 'evidence' * 20000
        text = handoff([{'items': [{'output': evidence}]}], 'Continue')
        self.assertIn(evidence, text)
        self.assertTrue(text.endswith('Continue'))

    def test_subscription_env_removes_api_fallback(self):
        from unittest.mock import patch
        with patch.dict('os.environ', {'OPENAI_API_KEY': 'fake-secret', 'CODEX_ACCESS_TOKEN': 'fake-token'}):
            env = account_env(Path('/fake/A'))
        self.assertNotIn('OPENAI_API_KEY', env)
        self.assertNotIn('CODEX_ACCESS_TOKEN', env)
        self.assertEqual(env['CODEX_HOME'], '/fake/A')


class ClientTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.stdout = contextlib.redirect_stdout(io.StringIO())
        self.stdout.__enter__()
        self.binary = str(Path(__file__).parent / 'fake_codex.py')
        self.client = Client(self.root, self.root / 'project', self.binary, ask=lambda _: 'n')

    def tearDown(self):
        self.client.close()
        self.stdout.__exit__(None, None, None)
        self.temp.cleanup()

    def scenario(self, name, **values):
        (self.root / 'accounts' / name / 'scenario.json').write_text(json.dumps(values))

    def requests(self, name, method):
        path = self.root / 'accounts' / name / 'requests.jsonl'
        return [r for r in map(json.loads, path.read_text().splitlines()) if r['method'] == method]

    def test_switch_transfers_evidence_and_resume_stays_on_account(self):
        self.client.submit('First instruction')
        self.client.submit('Second instruction')
        self.assertEqual(len(self.requests('A', 'thread/start')), 1)
        self.assertEqual(len(self.requests('A', 'thread/resume')), 1)
        self.scenario('A', weekly=100)
        self.client.submit('Continue on B')
        wire = self.requests('B', 'turn/start')[0]['params']['input'][0]['text']
        self.assertIn('First instruction', wire)
        self.assertIn('Second instruction', wire)
        self.assertIn('echo done', wire)
        self.assertIn('Completed.', wire)
        self.assertEqual(self.client.state['account'], 'B')
        self.assertFalse(self.client.state['pending'])
        self.assertEqual(len(self.client.state['turns']), 3)
        self.assertEqual(self.client.path.stat().st_mode & 0o777, 0o600)

    def test_failed_turn_is_saved_without_retry(self):
        self.scenario('A', fail=True)
        self.client.submit('Change something')
        self.assertEqual(self.client.state['turns'][-1]['status'], 'failed')
        self.assertEqual(len(self.requests('A', 'turn/start')), 1)
        self.assertEqual(len(self.requests('B', 'turn/start')), 0)

    def test_duplicate_accounts_and_exhaustion_do_not_submit(self):
        self.scenario('B', email='A@example.test')
        self.client.submit('Should not run')
        self.assertEqual(len(self.requests('A', 'turn/start')), 0)
        self.scenario('A', weekly=100)
        self.scenario('B', short=100)
        self.client.submit('Still should not run')
        self.assertEqual(len(self.requests('B', 'turn/start')), 0)

    def test_pending_turn_blocks_replay_and_can_be_reconciled(self):
        self.client.submit('One command')
        self.client.state['pending'] = True
        self.client.persist()
        with self.assertRaises(RuntimeError):
            self.client.submit('Do not replay')
        self.client.recover()
        self.assertFalse(self.client.state['pending'])
        self.assertEqual(len(self.requests('A', 'turn/start')), 1)
        self.assertEqual(self.client.state['turns'][-1]['status'], 'completed')

    def test_restart_resumes_saved_account_and_history(self):
        self.client.submit('Persist across restart')
        self.client.close()
        self.client = Client(self.root, self.root / 'project', self.binary)
        self.client.submit('Continue after restart')
        self.assertEqual(len(self.requests('A', 'thread/start')), 1)
        self.assertEqual(len(self.requests('A', 'thread/resume')), 1)
        self.assertEqual(len(self.client.state['turns']), 2)

    def test_unacknowledged_submission_is_preserved_as_unknown(self):
        self.scenario('A', reject_start=True)
        with self.assertRaises(RpcError):
            self.client.submit('Unknown outcome')
        self.assertTrue(self.client.state['pending'])
        self.client.recover()
        self.assertEqual(self.client.state['turns'][-1]['status'], 'unknown')
        self.assertFalse(self.client.state['pending'])
        self.assertIsNone(self.client.state['threadId'])

    def test_unacknowledged_completed_turn_preserves_tool_results(self):
        self.client.submit('Operation with effects')
        turn = self.client.state['turns'][-1]
        turn.update(turnId=None, items=[])
        self.client.state['pending'] = True
        self.client.recover()
        self.assertFalse(self.client.state['pending'])
        self.assertIn('echo done', json.dumps(turn['items']))
        self.assertIsNone(self.client.state['threadId'])

    def test_unacknowledged_active_turn_remains_blocked(self):
        self.client.submit('Operation with effects')
        turn = self.client.state['turns'][-1]
        thread_path = self.root / 'accounts' / 'A' / (turn['threadId'] + '.json')
        thread = json.loads(thread_path.read_text())
        thread['turns'][-1]['status'] = 'inProgress'
        thread_path.write_text(json.dumps(thread))
        turn['turnId'] = None
        self.client.state['pending'] = True
        with self.assertRaises(RuntimeError):
            self.client.recover()
        self.assertTrue(self.client.state['pending'])

    def test_unknown_server_request_is_not_approved(self):
        server = Mock()
        self.client.servers['A'].send = server.send
        self.client.event('A', {'id': 99, 'method': 'unknown/approval', 'params': {}})
        self.assertIn('error', server.send.call_args.args[0])

    def test_new_archives_previous_conversation(self):
        self.client.submit('Keep this evidence')
        self.client.new()
        files = list(self.client.path.parent.glob('archive-*.json'))
        self.assertEqual(len(files), 1)
        self.assertEqual(json.loads(files[0].read_text())['turns'][0]['prompt'], 'Keep this evidence')
        self.assertEqual(self.client.state['turns'], [])

    def test_project_lock_prevents_concurrent_clients(self):
        with self.assertRaises(RuntimeError):
            Client(self.root, self.root / 'project', self.binary)

    def test_normal_turn_does_not_print_quota_tables(self):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.client.submit('Hello')
        rendered = output.getvalue()
        self.assertNotIn('@example.test', rendered)
        self.assertNotIn('ripristino', rendered)
        self.assertNotIn('bucket', rendered)
        self.assertIn('Eseguo: echo done', rendered)
        self.assertIn('Comando completato.', rendered)

    def test_compact_status_and_explicit_details(self):
        self.client.submit('Hello')
        line = self.client.status_line()
        self.assertIn('A*: 5h 80% · sett. 80%', line)
        self.assertIn('B: 5h 80% · sett. 80%', line)
        self.assertNotIn('\n', line)
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.client.refresh(show=True)
        self.assertIn('A@example.test', output.getvalue())
        self.assertIn('ripristino', output.getvalue())
        self.assertIn('settimana', output.getvalue())

    def test_unavailable_accounts_show_reason_instead_of_silent_failure(self):
        self.scenario('A', weekly=100)
        self.scenario('B', weekly=100)
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.client.submit('No capacity')
        self.assertIn('ripristino', output.getvalue())
        self.assertIn('Nessun account selezionabile', output.getvalue())

    def test_mcp_and_search_activities_are_visible(self):
        self.client.submit('Prepare state')
        self.client.active = 'A'
        with contextlib.redirect_stdout(io.StringIO()) as output:
            for item in [{'id': 'mcp', 'type': 'mcpToolCall', 'server': 'github', 'tool': 'read'},
                         {'id': 'search', 'type': 'webSearch', 'query': 'OpenAI docs'}]:
                self.client.event('A', {'method': 'item/started', 'params': {
                    'threadId': self.client.state['threadId'], 'item': item}})
        self.assertIn('Tool: github / read', output.getvalue())
        self.assertIn('Ricerca web: OpenAI docs', output.getvalue())


if __name__ == '__main__':
    unittest.main()
