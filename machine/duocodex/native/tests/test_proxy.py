import asyncio
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from proxy import Backend, Router, PRIVATE_ID, atomic_auth, managed_credentials, METHODS
from duocodex import account_home, save
from websockets.asyncio.server import unix_serve
from websockets.asyncio.client import unix_connect


class ProxyTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.methods_patch = patch.dict(METHODS, {'probe': 'native', 'approvalProbe': 'native'})
        self.methods_patch.start()
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.home = self.root / 'native'
        self.home.mkdir()
        self.state = self.home / 'state'
        self.state.mkdir()
        for name in ('A', 'B'):
            profile = account_home(self.root, name)
            atomic_auth(profile / 'auth.json', json.dumps({'tokens': {
                'account_id': f'{name}-id', 'access_token': 'fake-token'},
                'last_refresh': '2026-10-13T10:00:00Z'}).encode())
        binary = Path(__file__).parent / 'fake_native.py'
        self.router = Router(binary, self.root, self.home, self.state)
        self.router.install_initial_credentials()
        self.socket = str(self.root / 'test.sock')
        self.server = await unix_serve(self.router.serve, self.socket)
        self.ws = await unix_connect(self.socket, uri='ws://localhost/rpc')
        await self.call('initialize', request_id='initialize')
        await self.ws.send(json.dumps({'method': 'initialized', 'params': {}}))
        self.counter = 0

    async def asyncTearDown(self):
        await self.ws.close()
        self.server.close()
        await self.server.wait_closed()
        self.temp.cleanup()
        self.methods_patch.stop()

    async def call(self, method, params=None, request_id=None):
        if request_id is None:
            self.counter += 1
            request_id = self.counter
        await self.ws.send(json.dumps({'id': request_id, 'method': method, 'params': params or {}}))
        while True:
            message = json.loads(await asyncio.wait_for(self.ws.recv(), 5))
            if message.get('id') == request_id and 'method' not in message:
                return message

    async def test_session_owner_stays_pinned_despite_future_preference(self):
        before = (await self.call('probe'))['result']
        await self.call('turn/start', {'threadId': 'same-native-thread', 'input': [{'type': 'text', 'text': 'First'}]})
        save(self.state / 'routing.json', {'account': 'B'})
        await self.call('turn/start', {'threadId': 'same-native-thread', 'input': [{'type': 'text', 'text': 'Second'}]})
        after = (await self.call('probe'))['result']
        self.assertEqual(before['pid'], after['pid'])
        self.assertEqual(after['account'], 'A')
        self.assertEqual(after['memory'], ['First', 'Second'])
        with self.assertRaisesRegex(RuntimeError, 'disabled'):
            await self.router.switch('B')

    async def test_background_child_pins_current_account(self):
        await self.call('turn/start', {'threadId': 'parent', 'input': [{'type': 'text', 'text': 'First'}]})
        self.router.active_threads.add('child')
        save(self.state / 'routing.json', {'account': 'B'})
        await self.call('turn/start', {'threadId': 'parent', 'input': [{'type': 'text', 'text': 'Pinned'}]})
        self.assertEqual((await self.call('probe'))['result']['account'], 'A')
        self.assertIn('child', self.router.active_threads)

    async def test_exhausted_current_with_child_does_not_switch_or_submit(self):
        self.router.active_threads.add('child')
        save(self.home / 'scenario.json', {'weekly': 100})
        response = await self.call('turn/start', {'threadId': 'root', 'input': [{'type': 'text', 'text': 'No'}]})
        self.assertIn('error', response)
        probe = (await self.call('probe'))['result']
        self.assertEqual(probe['account'], 'A')
        self.assertEqual(probe['memory'], [])

    async def test_failed_switch_rolls_back_without_submit(self):
        await self.call('turn/start', {'threadId': 'root', 'input': [{'type': 'text', 'text': 'First'}]})
        save(self.state / 'routing.json', {'account': 'B'})
        save(self.home / 'scenario.json', {'reject_owner': 'B'})
        response = await self.call('turn/start', {'threadId': 'root', 'input': [{'type': 'text', 'text': 'Do not replay'}]})
        self.assertIn('result', response)
        probe = (await self.call('probe'))['result']
        self.assertEqual(probe['account'], 'A')
        self.assertEqual(probe['memory'], ['First', 'Do not replay'])
        self.assertFalse(self.router.blocked)

    async def test_bidirectional_approval_is_forwarded(self):
        await self.ws.send(json.dumps({'id': 99, 'method': 'approvalProbe', 'params': {}}))
        approval = json.loads(await self.ws.recv())
        self.assertEqual(approval['id'], 'server-approval')
        self.assertEqual(approval['params']['command'], 'echo approved')
        await self.ws.send(json.dumps({'id': approval['id'], 'result': {'decision': 'accept'}}))
        for _ in range(3):
            message = json.loads(await self.ws.recv())
            if message.get('method') == 'serverRequest/resolved':
                break
        self.assertNotIn('server-approval', self.router.waiting_requests)

    async def test_private_rpc_responses_never_reach_frontend(self):
        result = await self.router.backend.call('probe')
        self.assertIn('pid', result)
        with self.assertRaises(asyncio.TimeoutError):
            await asyncio.wait_for(self.ws.recv(), .05)

    async def test_newer_profile_is_not_overwritten_by_stale_engine(self):
        newer = json.dumps({'tokens': {'account_id': 'A-id', 'access_token': 'newer'},
                            'last_refresh': '2026-10-13T12:00:00Z'}).encode()
        path = self.root / 'accounts' / 'A' / 'auth.json'
        atomic_auth(path, newer)
        await self.router.backend.close()
        self.router.export_refreshed_credentials()
        self.assertEqual(path.read_bytes(), newer)

    async def test_status_contains_no_credentials(self):
        await self.router.refresh_quotas()
        status = (self.state / 'account-status.json').read_text()
        self.assertNotIn('fake-token', status)
        self.assertNotIn('access_token', status)

    async def test_rejected_steer_keeps_existing_thread_active(self):
        self.router.active_threads.add('root')
        self.router.starting_requests[999] = ('root', True)
        await self.router.on_backend({'id': 999, 'error': {'code': -1, 'message': 'Wrong turn'}})
        self.assertIn('root', self.router.active_threads)
        await self.ws.recv()

    async def test_failed_reservation_preserves_work_observed_after_admission(self):
        self.router.starting_requests[998] = ('root', False)
        self.router.starting_details[998] = ('turn/start', self.router.activity_version)
        await self.router.on_backend({'method': 'turn/started', 'params': {'threadId': 'root'}})
        await self.router.on_backend({'id': 998, 'error': {'code': -1, 'message': 'Rejected'}})
        self.assertIn('root', self.router.active_threads)
        self.assertNotIn(998, self.router.starting_requests)

    async def test_queue_start_obeys_activity_guard(self):
        self.router.active_threads.add('child')
        save(self.home / 'scenario.json', {'weekly': 100})
        response = await self.call('thread/queue/start', {'threadId': 'root'})
        self.assertIn('error', response)
        self.assertEqual(self.router.current, 'A')

    async def test_disabled_switch_never_mutates_credentials(self):
        before = (self.home / 'auth.json').read_bytes()
        with self.assertRaisesRegex(RuntimeError, 'disabled'):
            await self.router.switch('B')
        self.assertEqual((self.home / 'auth.json').read_bytes(), before)

    async def test_interrupt_bypasses_suspended_probe_and_cancels_admission(self):
        entered, release = asyncio.Event(), asyncio.Event()
        original = self.router.other_quota
        async def suspended(name):
            entered.set()
            await release.wait()
            return await original(name)
        with patch.object(self.router, 'other_quota', suspended):
            await self.ws.send(json.dumps({'id': 100, 'method': 'turn/start', 'params': {'threadId': 'root', 'input': []}}))
            await asyncio.wait_for(entered.wait(), 2)
            await self.ws.send(json.dumps({'id': 101, 'method': 'turn/interrupt', 'params': {'threadId': 'root'}}))
            response = json.loads(await asyncio.wait_for(self.ws.recv(), .5))
            self.assertEqual(response['id'], 101)
            release.set()
            response = json.loads(await asyncio.wait_for(self.ws.recv(), 3))
            self.assertEqual(response['id'], 100)
            self.assertIn('cancelled', response['error']['message'])
        self.assertEqual((await self.call('probe'))['result']['memory'], [])
        response = await self.call('turn/start', {'threadId': 'root', 'input': [{'type': 'text', 'text': 'Explicit new request'}]})
        self.assertIn('result', response)

    async def test_unsupported_autonomous_modes_reject_but_pause_forwards(self):
        for method in ('thread/realtime/start', 'thread/goal/set', 'thread/goal/resume'):
            self.assertIn('error', await self.call(method, {'threadId': 'root'}))
        self.assertIn('result', await self.call('thread/goal/pause', {'threadId': 'root'}))

    async def test_detached_review_has_no_phantom_parent_activity(self):
        self.router.starting_requests[700] = ('parent', False)
        await self.router.on_backend({'method': 'turn/started', 'params': {'threadId': 'review-child'}})
        await self.router.on_backend({'method': 'turn/completed', 'params': {'threadId': 'review-child'}})
        await self.router.on_backend({'id': 700, 'result': {'reviewThreadId': 'review-child'}})
        self.assertNotIn('parent', self.router.active_threads)
        self.assertNotIn(700, self.router.starting_requests)

    async def test_recovery_retains_newer_engine_refresh(self):
        raw = json.dumps({'tokens': {'account_id': 'A-id', 'access_token': 'refreshed-synthetic'},
                          'last_refresh': '2026-10-13T12:00:00Z'}).encode()
        atomic_auth(self.home / 'auth.json', raw)
        self.router.install_initial_credentials()
        self.assertEqual((self.root / 'accounts' / 'A' / 'auth.json').read_bytes(), raw)

    async def test_authoritative_denial_blocks_submission_with_positive_windows(self):
        save(self.home / 'scenario.json', {'ordinaryUsageAllowed': False})
        response=await self.call('turn/start',{'threadId':'root','input':[{'type':'text','text':'Denied'}]})
        self.assertIn('error',response)
        self.assertEqual((await self.call('probe'))['result']['memory'],[])

    async def test_sparse_update_during_other_probe_preserves_denial(self):
        save(self.home / 'scenario.json', {'weekly': 100})
        original=self.router.other_quota
        async def update(name):
            await self.router.on_backend({'method':'account/rateLimits/updated','params':{'rateLimits':{
                'primary':{'usedPercent':10,'windowDurationMins':300,'resetsAt':2000000000}}}})
            return await original(name)
        with patch.object(self.router,'other_quota',update):
            response=await self.call('turn/start',{'threadId':'root','input':[]})
        self.assertIn('error',response)
        self.assertEqual(self.router.available['A'][1]['remaining'],0)

    async def test_duplicate_owner_rejected_without_email_identity(self):
        raw=(self.root/'accounts'/'A'/'auth.json').read_bytes()
        atomic_auth(self.root/'accounts'/'B'/'auth.json',raw)
        await self.router.refresh_quotas()
        self.assertEqual(self.router.available,{})
        self.assertEqual(self.router.errors['A'],'duplicate_quota_owner')

    async def test_wrong_backend_quota_owner_rejected(self):
        original=self.router.backend.call
        async def wrong(method,params=None):
            result=await original(method,params)
            if method=='account/rateLimits/read':
                result['accountId']='wrong-owner'
            return result
        with patch.object(self.router.backend,'call',wrong):
            await self.router.refresh_quotas()
        self.assertNotIn('A',self.router.available)
        self.assertEqual(self.router.errors['A'],'quota_unavailable_or_owner_mismatch')

    async def test_foreign_method_and_paid_reset_credit_rejected(self):
        for method in ('future/automaticInference','account/rateLimitResetCredit/consume'):
            self.assertIn('error',await self.call(method))

    async def test_slow_frontend_output_does_not_block_private_responses(self):
        release=asyncio.Event()
        class SlowFrontend:
            async def send(self,raw):
                await release.wait()
            async def close(self,**kwargs):
                await release.wait()
        original=self.router.frontend
        self.router.frontend=SlowFrontend()
        try:
            for i in range(70):
                await asyncio.wait_for(self.router.on_backend({'method':'notification','params':{'index':i}}),.1)
            result=await asyncio.wait_for(self.router.backend.call('probe'),.5)
            self.assertIn('pid',result)
            self.assertLessEqual(self.router.frontend_queue.qsize(),64)
            self.assertTrue(self.router.blocked)
        finally:
            release.set()
            self.router.frontend=original

    async def test_approval_answer_bypasses_suspended_quota_probe(self):
        await self.call('approvalProbe')
        # The helper consumes the approval notification; it remains tracked.
        entered, release = asyncio.Event(), asyncio.Event()
        original = self.router.backend.call
        async def suspended(method, params=None):
            if method == 'account/rateLimits/read':
                entered.set()
                await release.wait()
            return await original(method, params)
        with patch.object(self.router.backend, 'call', suspended):
            await self.ws.send(json.dumps({'id': 110, 'method': 'turn/start', 'params': {
                'threadId': 'root', 'input': [{'type': 'text', 'text': 'Explicit start'}]}}))
            await asyncio.wait_for(entered.wait(), 2)
            await self.ws.send(json.dumps({'id': 'server-approval', 'result': {'decision': 'accept'}}))
            resolved = json.loads(await asyncio.wait_for(self.ws.recv(), .5))
            self.assertEqual(resolved['method'], 'serverRequest/resolved')
            release.set()
            while (message := json.loads(await asyncio.wait_for(self.ws.recv(), 3))).get('id') != 110:
                pass
            self.assertIn('result', message)

    async def test_concurrent_starts_are_submitted_in_order(self):
        for request, text in ((111, 'First'), (112, 'Second')):
            await self.ws.send(json.dumps({'id': request, 'method': 'turn/start', 'params': {
                'threadId': 'root', 'input': [{'type': 'text', 'text': text}]}}))
        completed = []
        while len(completed) < 2:
            message = json.loads(await asyncio.wait_for(self.ws.recv(), 5))
            if message.get('id') in (111, 112) and 'method' not in message:
                completed.append(message['id'])
        self.assertEqual(completed, [111, 112])
        self.assertEqual((await self.call('probe'))['result']['memory'], ['First', 'Second'])

    async def test_same_email_different_owners_remain_distinct(self):
        original = self.router.other_quota
        async def same_email(name):
            account, quota = await original(name)
            account['email'] = 'A@example.test'
            return account, quota
        with patch.object(self.router, 'other_quota', same_email):
            await self.router.refresh_quotas()
        self.assertEqual(set(self.router.available), {'A', 'B'})
        self.assertNotEqual(self.router.snapshots['A'].owner, self.router.snapshots['B'].owner)

    async def test_private_error_strings_do_not_enter_exported_status_or_admission(self):
        original = self.router.backend.call
        async def private_error(method, params=None):
            if method == 'account/rateLimits/read':
                raise RuntimeError('Bearer synthetic-secret-token')
            return await original(method, params)
        with patch.object(self.router.backend, 'call', private_error):
            response = await self.call('turn/start', {'threadId': 'root', 'input': []})
        self.assertNotIn('synthetic-secret-token', json.dumps(response))
        self.assertNotIn('synthetic-secret-token', (self.state / 'account-status.json').read_text())

    async def test_custom_provider_and_inline_endpoint_cannot_bypass_quota(self):
        for params in ({'modelProvider': 'paid-cloud'}, {'allowProviderModelFallback': True},
                       {'config': {'model_providers.openai.base_url': 'https://paid.invalid'}},
                       {'config': {'model_provider': 'paid-cloud'}}):
            for method in ('thread/start', 'thread/resume', 'turn/start'):
                response = await self.call(method, {'threadId': 'root', **params})
                self.assertIn('error', response)
        self.assertEqual((await self.call('probe'))['result']['memory'], [])

    async def test_effective_custom_provider_and_endpoint_pause_native_inference(self):
        for config in ({'model_provider': 'paid-cloud'}, {'openai_base_url': 'https://private.invalid'},
                       {'model_providers': {'openai': {'base_url': 'https://paid.invalid'}}},
                       {'forced_login_method': 'api'}):
            save(self.home / 'scenario.json', {'config': config})
            response = await self.call('turn/start', {'threadId': 'root', 'input': []})
            self.assertIn('error', response)
        self.assertEqual((await self.call('probe'))['result']['memory'], [])
        for method in ('config/value/write', 'config/batchWrite', 'thread/settings/update'):
            self.assertIn('error', await self.call(method))

    async def test_stalled_backend_send_is_part_of_call_deadline(self):
        async def stalled(message):
            await asyncio.Event().wait()
        with patch.object(self.router.backend, 'send', stalled):
            with self.assertRaisesRegex(RuntimeError, 'Timeout backend operation probe'):
                await asyncio.wait_for(self.router.backend.call('probe', timeout=.05), .2)
        self.assertEqual(self.router.backend.pending, {})

    async def test_invalid_then_valid_sparse_cannot_reopen_inflight_admission(self):
        await self.router.refresh_quotas()
        original = self.router.backend.call
        async def sequence(method, params=None):
            result = await original(method, params)
            if method == 'account/rateLimits/read':
                await self.router.on_backend({'method': 'account/rateLimits/updated',
                                             'params': {'rateLimits': {'primary': 'bad'}}})
                await self.router.on_backend({'method': 'account/rateLimits/updated', 'params': {
                    'ordinaryUsageAllowed': True, 'rateLimits': {
                        'primary': {'usedPercent': 20, 'windowDurationMins': 300, 'resetsAt': 2000000000}}}})
            return result
        with patch.object(self.router.backend, 'call', sequence):
            await self.router.refresh_quotas()
        self.assertNotIn('A', self.router.available)
        self.assertIn('A', self.router.quota_unverified)
        await self.router.refresh_quotas()
        self.assertIn('A', self.router.available)
        self.assertNotIn('A', self.router.quota_unverified)

    async def test_unknown_included_permission_blocks_native_admission(self):
        save(self.home / 'scenario.json', {'ordinaryUsageAllowed': None})
        response = await self.call('turn/start', {'threadId': 'root', 'input': []})
        self.assertIn('error', response)
        self.assertEqual((await self.call('probe'))['result']['memory'], [])

    async def test_invalid_quota_notification_invalidates_cached_eligibility(self):
        await self.router.refresh_quotas()
        await self.router.on_backend({'method': 'account/rateLimits/updated',
                                     'params': {'rateLimits': {'primary': 'bad'}}})
        self.assertNotIn('A', self.router.available)

    async def test_new_denial_notification_wins_over_inflight_full_read(self):
        await self.router.refresh_quotas()
        original = self.router.backend.call
        async def outdated(method, params=None):
            result = await original(method, params)
            if method == 'account/rateLimits/read':
                await self.router.on_backend({'method': 'account/rateLimits/updated',
                                             'params': {'ordinaryUsageAllowed': False,
                                                        'rateLimits': {'primary': {'usedPercent': 20}}}})
            return result
        with patch.object(self.router.backend, 'call', outdated):
            await self.router.refresh_quotas()
        self.assertFalse(self.router.snapshots['A'].permission)
        self.assertTrue(self.router.available['A'][0]['blocked'])

    async def test_review_response_before_events_reconciles_child_and_parent(self):
        self.router.starting_requests[701] = ('parent', False)
        self.router.starting_details[701] = ('review/start', self.router.activity_version)
        await self.router.on_backend({'id': 701, 'result': {'reviewThreadId': 'child'}})
        self.assertIn('child', self.router.active_threads)
        self.assertNotIn('parent', self.router.active_threads)
        await self.router.on_backend({'method': 'turn/completed', 'params': {'threadId': 'child'}})
        self.assertNotIn('child', self.router.active_threads)
        self.router.active_threads.add('parent')
        self.router.starting_requests[702] = ('parent', True)
        self.router.starting_details[702] = ('review/start', self.router.activity_version)
        await self.router.on_backend({'id': 702, 'result': {'reviewThreadId': 'parent'}})
        self.assertIn('parent', self.router.active_threads)

    async def test_ambiguous_equal_refresh_version_stops_recovery(self):
        changed = json.dumps({'tokens': {'account_id': 'A-id', 'access_token': 'different-synthetic'},
                              'last_refresh': '2026-10-13T10:00:00Z'}).encode()
        atomic_auth(self.home / 'auth.json', changed)
        with self.assertRaisesRegex(RuntimeError, 'Ambiguous'):
            self.router.install_initial_credentials()

    async def test_malformed_auth_is_rejected_without_secret_errors(self):
        path = self.home / 'broken.json'
        for value in ([], None, 'fake-secret', {'tokens': {'account_id': True, 'access_token': 'fake-secret'}},
                      {'auth_mode': 'apikey', 'tokens': {'account_id': 'id', 'access_token': 'fake-secret'}}):
            path.write_text(json.dumps(value))
            with self.assertRaises(RuntimeError) as error:
                managed_credentials(path)
            self.assertNotIn('fake-secret', str(error.exception))


if __name__ == '__main__':
    unittest.main()
