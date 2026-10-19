import asyncio
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys
import tempfile
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from harness.coordinator import AdmissionError, Coordinator, Policy, execute
from harness.adapters import CodexAdapter, GeminiAdapter, SimulatedAdapter, StdioRPC, engine_env


class CoordinatorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.first, self.second = self.root / 'first', self.root / 'second'
        self.first.mkdir(); self.second.mkdir()
        self.c = Coordinator(self.root / 'state')
        self.c.observe('simulated', 'owner', 'allowed', capabilities=SimulatedAdapter.capabilities,
                       authoritative=True)

    def tearDown(self):
        self.temp.cleanup()

    def session(self, workspace=None, provider='simulated', owner='owner', policy=Policy()):
        return self.c.session(workspace or self.first, provider, owner, 'simulated-v1', policy)

    def test_two_projects_one_owner_concurrent_lease(self):
        sessions = [self.session(self.first), self.session(self.second)]
        def admit(s):
            try:
                return self.c.admit(s)
            except AdmissionError:
                return None
        with ThreadPoolExecutor(2) as pool:
            runs = list(pool.map(admit, sessions))
        self.assertEqual(sum(r is not None for r in runs), 1)
        with self.c.transaction() as db:
            self.assertEqual(len(list(db.execute('SELECT DISTINCT workspace FROM sessions'))), 2)

    def test_unknown_remains_unknown_and_requires_explicit_choice(self):
        self.c.observe('simulated', 'owner', 'unknown', version=2, authoritative=True)
        s = self.session()
        with self.assertRaisesRegex(AdmissionError, 'unknown'):
            self.c.admit(s)
        run = self.c.admit(s, allow_unknown=True)
        self.assertEqual(self.c.status()['accounts'][0]['quota'], 'unknown')
        self.c.transition(run, 'cancelled')

    def test_stale_allowed_does_not_invent_freshness(self):
        self.c.observe('simulated', 'owner', 'allowed', version=2, observed=time.time() - 3600)
        with self.assertRaisesRegex(AdmissionError, 'stale'):
            self.c.admit(self.session())

    def test_denial_never_recovers_from_time_or_sparse_unknown(self):
        s = self.session()
        self.c.observe('simulated', 'owner', 'denied', version=2, observed=1)
        self.c.observe('simulated', 'owner', 'allowed', version=3)
        with self.assertRaisesRegex(AdmissionError, 'denied'):
            self.c.admit(s, allow_unknown=True)
        self.assertFalse(self.c.observe('simulated', 'owner', 'allowed', version=2, authoritative=True))
        self.c.observe('simulated', 'owner', 'allowed', version=4, authoritative=True)
        self.assertTrue(self.c.admit(s))

    def test_capability_generation_refresh_requires_review(self):
        s = self.session()
        self.c.observe('simulated', 'owner', 'allowed', version=2, generation=2,
                       capabilities=('native-policy',))
        with self.assertRaisesRegex(AdmissionError, 'changed'):
            self.c.admit(s)
        with self.assertRaisesRegex(AdmissionError, 'unavailable'):
            self.c.admit(self.session(), required=('approval',))

    def test_recovery_keeps_unknown_lease_and_requires_evidence(self):
        s = self.session()
        run = self.c.admit(s)
        self.c.transition(run, 'submitted')
        restarted = Coordinator(self.root / 'state')
        restarted.recover()
        self.assertEqual(restarted.status()['runs'][0]['state'], 'outcome-unknown')
        with self.assertRaises(AdmissionError):
            restarted.admit(s)
        with self.assertRaises(AdmissionError):
            restarted.transition(run, 'submitted')
        restarted.reconcile(run, evidence='Verified engine stopped and files reviewed', outcome='cancelled')
        self.assertTrue(restarted.admit(s))

    def test_checkpoint_requires_known_completion_and_review(self):
        s = self.session()
        run = self.c.admit(s)
        with self.assertRaises(AdmissionError):
            self.c.checkpoint(run, summary='No effects', artifacts=[])
        self.c.transition(run, 'submitted'); self.c.transition(run, 'completed')
        (self.first / 'artifact.txt').write_text('complete')
        checkpoint = self.c.checkpoint(run, summary='Requirements and finished effects', artifacts=['artifact.txt'])
        self.assertFalse(checkpoint['processContinuity'])
        self.c.observe('second-native', 'another', 'allowed', capabilities=('native-policy',))
        target = self.session(provider='second-native', owner='another')
        with self.assertRaises(AdmissionError):
            self.c.handoff(checkpoint, target)
        self.assertIn('No live shell', self.c.handoff(checkpoint, target, reviewed=True))
        (self.first / 'artifact.txt').write_text('changed')
        with self.assertRaisesRegex(AdmissionError, 'changed'):
            self.c.handoff(checkpoint, target, reviewed=True)

    def test_handoff_permission_and_workspace_mismatch_rejected(self):
        s = self.session(); run = self.c.admit(s)
        self.c.transition(run, 'submitted'); self.c.transition(run, 'completed')
        checkpoint = self.c.checkpoint(run, summary='Done', artifacts=[])
        target = self.session(policy=Policy('workspace-write'))
        with self.assertRaisesRegex(AdmissionError, 'Policy'):
            self.c.handoff(checkpoint, target, reviewed=True)
        with self.assertRaisesRegex(AdmissionError, 'workspaces'):
            self.c.handoff(checkpoint, self.session(self.second), reviewed=True)

    def test_status_excludes_prompts_owner_workspace_and_evidence(self):
        s = self.session(); run = self.c.admit(s)
        self.c.transition(run, 'submitted'); self.c.transition(run, 'outcome-unknown')
        self.c.reconcile(run, evidence='synthetic-secret-evidence', outcome='completed')
        status = json.dumps(self.c.status())
        self.assertNotIn('synthetic-secret-evidence', status)
        self.assertNotIn(str(self.first), status)
        self.assertNotIn('owner', status)
        self.assertFalse(self.c.status()['globalCapacityGuaranteed'])


class AdapterTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.workspace, self.home = self.root / 'workspace', self.root / 'engine'
        self.workspace.mkdir(); self.home.mkdir()
        self.c = Coordinator(self.root / 'state')
        self.c.observe('simulated', 'owner', 'allowed', capabilities=SimulatedAdapter.capabilities, authoritative=True)
        self.session = self.c.session(self.workspace, 'simulated', 'owner', 'simulated-v1', Policy())
        self.fake = Path(__file__).parent / 'fake_engine.py'

    async def asyncTearDown(self):
        self.temp.cleanup()

    def simulated(self, scenario='complete', **kwargs):
        return SimulatedAdapter(self.home, self.workspace, 'owner', scenario=scenario, **kwargs)

    async def test_complete_and_outcome_unknown_no_retry(self):
        a = self.simulated('outcome-unknown')
        with self.assertRaises(AdmissionError):
            await execute(self.c, self.session, a, 'possibly effectful')
        self.assertEqual(a.attempts, 1)
        self.assertTrue(a.closed)
        with self.assertRaises(AdmissionError):
            await execute(self.c, self.session, self.simulated(), 'must not replay')
        self.assertEqual(self.c.status()['runs'][0]['state'], 'outcome-unknown')

    async def test_unknown_or_quota_denial_never_falls_back(self):
        self.c.observe('simulated', 'owner', 'unknown', version=2, authoritative=True)
        with self.assertRaises(AdmissionError):
            await execute(self.c, self.session, self.simulated(), 'hello')
        a = self.simulated('quota-exhausted')
        with self.assertRaises(AdmissionError):
            await execute(self.c, self.session, a, 'hello', allow_unknown=True)
        self.assertEqual(a.attempts, 1)

    async def test_pre_submit_loss_releases_reservation(self):
        a = self.simulated('process-loss-before-submit')
        with self.assertRaises(AdmissionError):
            await execute(self.c, self.session, a, 'hello')
        run, _ = await execute(self.c, self.session, self.simulated(), 'new request')
        self.assertTrue(run)

    async def test_approval_wait_holds_owner_lease_and_isolated_context(self):
        entered, release = asyncio.Event(), asyncio.Event()
        async def approve(request):
            self.assertEqual(request['workspace'], str(self.workspace))
            entered.set(); await release.wait(); return True
        a = self.simulated('approval-wait', approval=approve)
        task = asyncio.create_task(execute(self.c, self.session, a, 'hello'))
        await asyncio.wait_for(entered.wait(), 2)
        with self.assertRaises(AdmissionError):
            self.c.admit(self.session)
        release.set(); await task

    async def test_cancel_reports_unknown_no_replay(self):
        a = self.simulated('cancel-wait')
        task = asyncio.create_task(execute(self.c, self.session, a, 'hello'))
        while not a.attempts:
            await asyncio.sleep(0)
        await a.cancel()
        with self.assertRaises(AdmissionError):
            await task
        self.assertEqual(self.c.status()['runs'][0]['state'], 'outcome-unknown')

    async def test_wrong_adapter_policy_or_account_rejected_before_dispatch(self):
        for field, value in [('owner', 'foreign'), ('model', 'different'), ('policy', Policy('workspace-write'))]:
            a = self.simulated(); setattr(a, field, value)
            with self.assertRaises(AdmissionError):
                await execute(self.c, self.session, a, 'hello')
            self.assertEqual(a.attempts, 0)

    async def test_codex_native_framing_early_completion_and_policy(self):
        (self.home / 'scenario.json').write_text(json.dumps({'require_policy': True}))
        a = CodexAdapter(self.fake, self.home, self.workspace, 'test-owner', 'exact-model')
        try:
            await a.open()
            self.assertEqual((await a.run('hello'))['status'], 'completed')
        finally:
            await a.close()
        self.assertIsNone(a.rpc.process)

    async def test_codex_denied_owner_exhaustion_and_model_mismatch(self):
        for scenario in ({'allowed': False}, {'allowed': None}, {'owner': 'foreign'}, {'used': 100}, {'model': 'different'}):
            (self.home / 'scenario.json').write_text(json.dumps(scenario))
            a = CodexAdapter(self.fake, self.home, self.workspace, 'test-owner', 'exact-model')
            try:
                with self.assertRaises(AdmissionError):
                    await a.open()
            finally:
                await a.close()

    async def test_codex_provider_endpoint_and_policy_mismatch_rejected_before_prompt(self):
        scenarios = ({'provider': 'custom-paid'}, {'provider': None},
                     {'config': {'openai_base_url': 'https://synthetic-api.invalid'}},
                     {'config': {'chatgpt_base_url': 'https://synthetic-proxy.invalid'}},
                     {'config': {'model_providers': {'openai': {'base_url': 'https://synthetic-paid.invalid'}}}},
                     {'config': {'model_providers': ['unverified']}},
                     {'sandbox': {'type': 'dangerFullAccess'}},
                     {'sandbox': {'type': 'readOnly', 'networkAccess': True}},
                     {'approvalPolicy': 'never'}, {'reviewer': 'auto_review'})
        for scenario in scenarios:
            (self.home / 'scenario.json').write_text(json.dumps(scenario))
            a = CodexAdapter(self.fake, self.home, self.workspace, 'test-owner', 'exact-model')
            try:
                with self.assertRaises(AdmissionError):
                    await a.open()
                self.assertIsNone(a.turn)
            finally:
                await a.close()

    async def test_codex_provider_explicitly_pinned(self):
        (self.home / 'scenario.json').write_text('{"require_provider":true}')
        a = CodexAdapter(self.fake, self.home, self.workspace, 'test-owner', 'exact-model')
        try:
            await a.open()
        finally:
            await a.close()

    async def test_codex_approvals_require_current_thread_and_turn_before_host(self):
        seen = []
        async def approve(message):
            seen.append(message)
            return 'accept'
        a = CodexAdapter(self.fake, self.home, self.workspace, 'owner', 'model', approval=approve)
        method = 'item/commandExecution/requestApproval'
        with self.assertRaises(AdmissionError):
            await a.on_approval({'method': method, 'params': {}})
        a.running, a.thread, a.turn = True, 'own-thread', 'own-turn'
        for turn in (None, 'foreign-turn'):
            with self.assertRaises(AdmissionError):
                await a.on_approval({'method': method, 'params': {'threadId': a.thread, 'turnId': turn}})
        self.assertEqual(seen, [])
        self.assertEqual(await a.on_approval({'method': method, 'params': {'threadId': a.thread, 'turnId': a.turn}}), {'decision': 'accept'})

    async def test_adapter_unverified_result_keeps_unknown_lease(self):
        a = self.simulated()
        async def incomplete(prompt):
            a.attempts += 1
            return {'status': 'failed'}
        a.run = incomplete
        with self.assertRaises(AdmissionError):
            await execute(self.c, self.session, a, 'hello')
        self.assertTrue(a.closed)
        self.assertEqual(self.c.status()['runs'][0]['state'], 'outcome-unknown')
        with self.assertRaises(AdmissionError):
            self.c.admit(self.session)

    async def test_codex_early_approval_binds_started_turn_before_start_response(self):
        seen = []
        async def approve(message):
            seen.append(message['params']['turnId'])
            return 'accept'
        (self.home / 'scenario.json').write_text('{"approval":true}')
        a = CodexAdapter(self.fake, self.home, self.workspace, 'test-owner', 'exact-model', approval=approve)
        try:
            await a.open()
            await a.run('hello')
            self.assertEqual(seen, ['turn-before-response'])
            with self.assertRaises(AdmissionError):
                await a.on_approval({'method': 'item/commandExecution/requestApproval',
                    'params': {'threadId': a.thread, 'turnId': a.turn}})
        finally:
            await a.close()

    async def test_codex_malformed_update_requires_full_refresh_not_sparse_recovery(self):
        a = CodexAdapter(self.fake, self.home, self.workspace, 'test-owner', 'exact-model')
        try:
            await a.open()
            a.on_event({'method': 'account/rateLimits/updated', 'params': {
                'accountId': 'foreign', 'rateLimits': {'limitId': 'codex'}}})
            a.on_event({'method': 'account/rateLimits/updated', 'params': {
                'rateLimits': {'limitId': 'codex', 'primary': {'usedPercent': 1}}}})
            with self.assertRaisesRegex(AdmissionError, 'unverified'):
                await a.run('never sent')
        finally:
            await a.close()

    async def test_gemini_probe_redacts_unrecognized_provider_metadata(self):
        (self.home / 'scenario.json').write_text(json.dumps({'capabilities': {
            'loadSession': True, 'token': 'synthetic-secret',
            'promptCapabilities': {'image': True, 'token': 'synthetic-secret'}},
            'authMethods': [{'id': 'oauth-personal'}, {'id': 'synthetic-secret'}]}))
        a = GeminiAdapter(self.fake, self.home, self.workspace, 'owner', 'model')
        result = await a.probe()
        self.assertNotIn('synthetic-secret', json.dumps(result))
        self.assertEqual(result['capabilities']['loadSession'], True)
        self.assertEqual(result['capabilities']['promptCapabilities']['image'], True)

    async def test_codex_sparse_denial_and_malformed_updates_never_reopen(self):
        a = CodexAdapter(self.fake, self.home, self.workspace, 'test-owner', 'exact-model')
        try:
            await a.open()
            a.on_event({'method': 'account/rateLimits/updated', 'params': {
                'ordinaryUsageAllowed': False, 'rateLimits': {'limitId': 'codex'}}})
            a.on_event({'method': 'account/rateLimits/updated', 'params': {'rateLimits': {
                'limitId': 'codex', 'primary': {'usedPercent': 1,
                'windowDurationMins': 300, 'resetsAt': 2000000000}}}})
            with self.assertRaisesRegex(AdmissionError, 'denial'):
                await a.run('must not submit')
            a.on_event({'method': 'account/rateLimits/updated', 'params': {
                'accountId': 'foreign', 'rateLimits': {'limitId': 'codex'}}})
            with self.assertRaisesRegex(AdmissionError, 'unverified'):
                await a.run('still must not submit')
            a.on_event({'method': 'account/rateLimits/updated', 'params': {
                'ordinaryUsageAllowed': True, 'rateLimits': {'limitId': 'codex'}}})
            self.assertIs(a.quota.permission, False)
            with self.assertRaisesRegex(AdmissionError, 'unverified'):
                await a.run('sparse recovery is not authoritative')
        finally:
            await a.close()

    async def test_invalid_prompt_rejected_before_engine_or_reservation(self):
        a = self.simulated()
        for prompt in (None, 'x' * (64 * 1024 + 1)):
            with self.assertRaisesRegex(AdmissionError, 'Prompt'):
                await execute(self.c, self.session, a, prompt)
        self.assertEqual(a.attempts, 0)
        self.assertEqual(self.c.status()['runs'], [])

    async def test_gemini_official_acp_probe_unknown_and_inference_blocked(self):
        a = GeminiAdapter(self.fake, self.home, self.workspace, 'google-owner', 'explicit-model')
        result = await a.probe()
        self.assertEqual(result['quota'], 'unknown')
        self.assertEqual(result['authMethods'], ['oauth-personal'])
        self.assertFalse(result['inferenceEnabled'])
        with self.assertRaisesRegex(AdmissionError, 'fallback'):
            await a.run('never sent')
        self.assertIsNone(a.rpc.process)

    async def test_gemini_future_protocol_rejected(self):
        (self.home / 'scenario.json').write_text(json.dumps({'protocol': 99}))
        a = GeminiAdapter(self.fake, self.home, self.workspace, 'owner', 'model')
        with self.assertRaisesRegex(AdmissionError, 'protocol'):
            await a.probe()
        self.assertIsNone(a.rpc.process)

    async def test_rpc_error_redaction_and_no_inherited_api_credentials(self):
        env = engine_env(self.home)
        self.assertNotIn('OPENAI_API_KEY', env)
        self.assertNotIn('GEMINI_API_KEY', env)
        rpc = StdioRPC([str(self.fake)], self.workspace, env)
        try:
            await rpc.start()
            with self.assertRaises(AdmissionError) as raised:
                await rpc.call('secret-error')
            self.assertNotIn('synthetic-token', str(raised.exception))
        finally:
            await rpc.close()

    async def test_rpc_write_lock_wait_obeys_absolute_request_timeout(self):
        rpc = StdioRPC([str(self.fake)], self.workspace, engine_env(self.home), timeout=.03)
        await rpc.write_lock.acquire()
        try:
            with self.assertRaisesRegex(AdmissionError, 'timeout'):
                await asyncio.wait_for(rpc.call('ping'), .2)
            self.assertEqual(rpc.pending, {})
        finally:
            rpc.write_lock.release()

    async def test_acp_foreign_approval_denied(self):
        a = GeminiAdapter(self.fake, self.home, self.workspace, 'owner', 'model')
        a.session_id = 'own-session'
        with self.assertRaises(AdmissionError):
            await a.on_approval({'method': 'session/request_permission', 'params': {'sessionId': 'foreign'}})
        self.assertEqual(await a.on_approval({'method': 'session/request_permission',
            'params': {'sessionId': 'own-session'}}), {'outcome': {'outcome': 'cancelled'}})

    async def test_denial_during_open_prevents_submission(self):
        a = self.simulated()
        async def open_with_denial():
            self.c.observe('simulated', 'owner', 'denied', version=2, authoritative=True)
        a.open = open_with_denial
        with self.assertRaisesRegex(AdmissionError, 'denied'):
            await execute(self.c, self.session, a, 'never sent')
        self.assertEqual(a.attempts, 0)
        self.assertTrue(a.closed)

    async def test_recovery_during_open_still_closes_engine(self):
        a = self.simulated()
        async def open_with_recovery():
            self.c.recover()
        a.open = open_with_recovery
        with self.assertRaisesRegex(AdmissionError, 'Reservation'):
            await execute(self.c, self.session, a, 'never sent')
        self.assertTrue(a.closed)
        self.assertEqual(a.attempts, 0)

    async def test_cleanup_failure_retains_unknown_owner_lease(self):
        a = self.simulated()
        async def broken_close():
            raise RuntimeError('synthetic cleanup failure')
        a.close = broken_close
        with self.assertRaisesRegex(AdmissionError, 'cleanup'):
            await execute(self.c, self.session, a, 'hello')
        self.assertEqual(self.c.status()['runs'][0]['state'], 'outcome-unknown')
        with self.assertRaises(AdmissionError):
            self.c.admit(self.session)

    async def test_lease_held_until_engine_cleanup_completes(self):
        a = self.simulated()
        entered, release = asyncio.Event(), asyncio.Event()
        async def slow_close():
            entered.set(); await release.wait(); a.closed = True
        a.close = slow_close
        task = asyncio.create_task(execute(self.c, self.session, a, 'hello'))
        await asyncio.wait_for(entered.wait(), 2)
        with self.assertRaises(AdmissionError):
            self.c.admit(self.session)
        release.set(); await task
        self.assertTrue(self.c.admit(self.session))

    async def test_capability_set_changes_invalidate_generation_implicitly(self):
        self.c.observe('simulated', 'owner', 'allowed', version=2, capabilities=('native-policy',))
        with self.assertRaisesRegex(AdmissionError, 'changed'):
            self.c.admit(self.session)

    async def test_shared_engine_home_across_owners_rejected(self):
        await execute(self.c, self.session, self.simulated(), 'hello')
        self.c.observe('simulated', 'other', 'allowed', capabilities=SimulatedAdapter.capabilities)
        s = self.c.session(self.workspace, 'simulated', 'other', 'simulated-v1', Policy())
        other = SimulatedAdapter(self.home, self.workspace, 'other')
        with self.assertRaisesRegex(AdmissionError, 'bound'):
            await execute(self.c, s, other, 'hello')
        self.assertEqual(other.attempts, 0)

    async def test_provider_denial_updates_coordinator(self):
        with self.assertRaises(AdmissionError):
            await execute(self.c, self.session, self.simulated('quota-exhausted'), 'hello')
        self.assertEqual(self.c.status()['accounts'][0]['quota'], 'denied')

    async def test_checkpoint_symlink_fifo_oversize_and_import_budget(self):
        run, _ = await execute(self.c, self.session, self.simulated(), 'hello')
        (self.workspace / 'link').symlink_to(self.home)
        with self.assertRaises(OSError):
            self.c.checkpoint(run, summary='Done', artifacts=['link/anything'])
        import os
        os.mkfifo(self.workspace / 'fifo')
        with self.assertRaises(AdmissionError):
            self.c.checkpoint(run, summary='Done', artifacts=['fifo'])
        with (self.workspace / 'large').open('wb') as stream:
            stream.truncate(8 * 1024 * 1024 + 1)
        with self.assertRaises(AdmissionError):
            self.c.checkpoint(run, summary='Done', artifacts=['large'])
        checkpoint = self.c.checkpoint(run, summary='Done', artifacts=[])
        checkpoint['summary'] = 'x' * (64 * 1024 + 1)
        with self.assertRaises(AdmissionError):
            self.c.handoff(checkpoint, self.session, reviewed=True)


if __name__ == '__main__':
    unittest.main()
