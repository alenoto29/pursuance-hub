import asyncio
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from proxy import Backend, Router, PRIVATE_ID, atomic_auth, managed_credentials
from duocodex import account_home, save
from websockets.asyncio.server import unix_serve
from websockets.asyncio.client import unix_connect


class ProxyTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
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

    async def call(self, method, params=None, request_id=None):
        if request_id is None:
            self.counter += 1
            request_id = self.counter
        await self.ws.send(json.dumps({'id': request_id, 'method': method, 'params': params or {}}))
        while True:
            message = json.loads(await asyncio.wait_for(self.ws.recv(), 5))
            if message.get('id') == request_id and 'method' not in message:
                return message

    async def test_same_thread_and_same_process_across_real_framing_switch(self):
        before = (await self.call('probe'))['result']
        await self.call('turn/start', {'threadId': 'same-native-thread', 'input': [{'type': 'text', 'text': 'First'}]})
        save(self.state / 'routing.json', {'account': 'B'})
        await self.call('turn/start', {'threadId': 'same-native-thread', 'input': [{'type': 'text', 'text': 'Second'}]})
        after = (await self.call('probe'))['result']
        self.assertEqual(before['pid'], after['pid'])
        self.assertEqual(after['account'], 'B')
        self.assertEqual(after['memory'], ['First', 'Second'])
        self.assertEqual(managed_credentials(self.home / 'auth.json')[1], 'B-id')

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
        self.assertIn('error', response)
        probe = (await self.call('probe'))['result']
        self.assertEqual(probe['account'], 'A')
        self.assertEqual(probe['memory'], ['First'])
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

    async def test_queue_start_obeys_activity_guard(self):
        self.router.active_threads.add('child')
        save(self.home / 'scenario.json', {'weekly': 100})
        response = await self.call('thread/queue/start', {'threadId': 'root'})
        self.assertIn('error', response)
        self.assertEqual(self.router.current, 'A')

    async def test_rollback_write_failure_blocks_future_inference(self):
        await self.router.refresh_quotas()
        save(self.home / 'scenario.json', {'reject_owner': 'B'})
        original = atomic_auth
        def fail_restore(path, raw):
            if json.loads(raw)['tokens']['account_id'] == 'A-id':
                raise OSError('Rollback disk failure')
            original(path, raw)
        with patch('proxy.atomic_auth', side_effect=fail_restore):
            with self.assertRaises(RuntimeError):
                await self.router.switch('B')
        self.assertTrue(self.router.blocked)
        response = await self.call('turn/start', {'threadId': 'root', 'input': []})
        self.assertIn('error', response)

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
