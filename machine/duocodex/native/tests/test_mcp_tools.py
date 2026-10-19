import concurrent.futures
import io
import json
import select
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

NATIVE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(NATIVE))
import mcp_tools
from mcp_tools import Tools, Protocol, MAX_FRAME, MAX_STATE, locked
from lsp import query


class ToolsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.workspace = self.root / 'workspace'
        self.workspace.mkdir()
        self.state = self.root / 'state'
        self.tools = Tools(self.workspace, self.state)

    def tearDown(self):
        self.temp.cleanup()

    def test_unsafe_tools_neither_listed_nor_callable(self):
        disabled = ('Read', 'Write', 'Edit', 'Glob', 'Grep', 'WebFetch', 'NotebookEdit', 'LSP')
        exposed = {item['name'] for item in mcp_tools.TOOL_LIST}
        for name in disabled:
            self.assertNotIn(name, exposed)
            with self.assertRaises(ValueError):
                self.tools.call(name, {'path': '.git/hooks/example', 'content': 'unsafe'})
        self.assertFalse((self.workspace / '.git').exists())

    def test_lsp_disabled_before_spawn_even_with_explicit_binary(self):
        with mock.patch('subprocess.Popen', side_effect=AssertionError('spawned')):
            with self.assertRaisesRegex(ValueError, 'policy'):
                query(self.workspace / 'x.py', self.workspace, 'diagnostics', bin_dir=self.root)

    def test_workspaces_isolated_and_aliases_canonical(self):
        other_workspace = self.root / 'other'
        other_workspace.mkdir()
        other = Tools(other_workspace, self.state)
        created = self.tools.call('TaskCreate', {'subject': 'private'})
        self.assertEqual(other.call('TaskList', {}), [])
        with self.assertRaises(ValueError):
            other.call('TaskUpdate', {'id': created['id'], 'status': 'completed'})
        alias = self.root / 'alias'
        alias.symlink_to(self.workspace, target_is_directory=True)
        self.assertEqual(Tools(alias, self.state).call('TaskList', {}), [created])

    def test_legacy_migration_preserved_and_explicit(self):
        legacy = {'old': {'id': 'old', 'subject': 'legacy', 'status': 'pending'}}
        (self.state / 'tasks.json').write_text(json.dumps(legacy))
        self.assertEqual(self.tools.call('TaskList', {}), [])
        self.assertEqual(self.tools.call('TaskList', {'board': 'unassigned'}), list(legacy.values()))
        self.assertEqual(json.loads((self.state / 'tasks.json').read_text()), legacy)
        self.assertEqual(Tools(self.workspace, self.state).call('TaskList', {'board': 'unassigned'}), list(legacy.values()))
        with self.assertRaises(ValueError):
            self.tools.call('TaskList', {'board': '../other'})

    def test_tasks_concurrent_persistence_and_update(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
            created = list(executor.map(lambda i: self.tools.call('TaskCreate', {'subject': str(i)}), range(32)))
        other = Tools(self.workspace, self.state)
        self.assertEqual(len(other.call('TaskList', {})), 32)
        task_id = created[0]['id']
        other.call('TaskUpdate', {'id': task_id, 'status': 'completed', 'description': 'done'})
        self.assertEqual(self.tools.call('TaskGet', {'id': task_id})['status'], 'completed')
        other.call('TaskUpdate', {'id': task_id, 'status': 'deleted'})
        with self.assertRaises(ValueError):
            other.call('TaskGet', {'id': task_id})

    def test_concurrent_updates_combine_distinct_fields(self):
        task = self.tools.call('TaskCreate', {'subject': 'old'})
        barrier = threading.Barrier(2)
        def update(fields):
            barrier.wait()
            return self.tools.call('TaskUpdate', {'id': task['id'], **fields})
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            list(executor.map(update, ({'subject': 'new'}, {'description': 'details'})))
        final = self.tools.call('TaskGet', {'id': task['id']})
        self.assertEqual((final['subject'], final['description']), ('new', 'details'))

    def test_task_count_budget(self):
        state = {'version': 2, 'boards': {self.tools.board: {str(i): {'id': str(i), 'subject': 'x'} for i in range(1000)}}}
        (self.state / 'tasks-v2.json').write_text(json.dumps(state))
        with self.assertRaisesRegex(ValueError, 'count limit'):
            self.tools.call('TaskCreate', {'subject': 'too many'})
        self.assertEqual(len(self.tools.call('TaskList', {})), 1000)

    def test_state_symlink_is_not_followed(self):
        outside = self.root / 'synthetic-private'
        outside.write_text('{"token":"fixture"}')
        (self.state / 'account-status.json').symlink_to(outside)
        with self.assertRaises(OSError):
            self.tools.call('AccountStatus', {})
        self.assertEqual(outside.read_text(), '{"token":"fixture"}')

    def test_task_size_bound_preserves_state(self):
        created = self.tools.call('TaskCreate', {'subject': 'old'})
        with self.assertRaises(ValueError):
            self.tools.call('TaskUpdate', {'id': created['id'], 'description': 'x' * MAX_STATE})
        self.assertEqual(self.tools.call('TaskGet', {'id': created['id']})['subject'], 'old')

    def test_oversized_state_rejected_before_json_parse(self):
        path = self.state / 'account-status.json'
        path.write_bytes(b'x' * (MAX_STATE + 1))
        with mock.patch('mcp_tools.json.loads', side_effect=AssertionError('parsed')):
            with self.assertRaisesRegex(ValueError, 'limit'):
                self.tools.call('AccountStatus', {})

    def test_status_redacts_unknown_fields_and_routing(self):
        (self.state / 'account-status.json').write_text(json.dumps({'A': {'email': 'person@example.com', 'access_token': 'synthetic-secret', 'remaining': 42}, 'raw': {'auth': 'synthetic-secret'}}))
        (self.state / 'routing.json').write_text(json.dumps({'account': 'auto', 'active': 'A', 'auth': 'synthetic-secret'}))
        result = self.tools.call('AccountStatus', {})
        self.assertNotIn('synthetic-secret', json.dumps(result))
        self.assertNotIn('person@example.com', json.dumps(result))
        self.assertEqual(result['routing']['active'], 'A')

    def test_account_selection_new_session_preserves_active_owner(self):
        (self.state / 'routing.json').write_text('{"account":"auto","active":"A"}')
        selected = self.tools.call('AccountSelect', {'account': 'B'})
        self.assertEqual(selected['effective'], 'new session')
        self.assertEqual(selected['reason'], 'session_owner_pinned')
        self.assertEqual(self.tools.call('AccountStatus', {})['routing'], {'account': 'B', 'active': 'A'})

    def test_status_retains_pinned_session_deferral(self):
        (self.state / 'account-status.json').write_text(json.dumps({'selectedAccount': 'A',
            'preferredAccount': 'B', 'switchingSupported': False, 'deferralReason': 'session_owner_pinned'}))
        status = self.tools.call('AccountStatus', {})['accounts']
        self.assertEqual(status['selectedAccount'], 'A')
        self.assertEqual(status['preferredAccount'], 'B')
        self.assertFalse(status['switchingSupported'])
        self.assertEqual(status['deferralReason'], 'session_owner_pinned')

    def test_lock_wait_deadline_and_cancellation(self):
        lock = self.state / 'held.lock'
        with locked(lock):
            start = time.monotonic()
            with self.assertRaises(TimeoutError):
                with locked(lock, timeout=.05):
                    self.fail('entered')
            self.assertLess(time.monotonic() - start, .25)
            cancel = threading.Event()
            cancel.set()
            with self.assertRaises(InterruptedError):
                with locked(lock, cancelled=cancel):
                    self.fail('entered')

    def test_interrupted_replace_preserves_complete_state(self):
        created = self.tools.call('TaskCreate', {'subject': 'old'})
        with mock.patch('mcp_tools.os.replace', side_effect=OSError('injected')):
            with self.assertRaises(OSError):
                self.tools.call('TaskUpdate', {'id': created['id'], 'subject': 'new'})
        self.assertEqual(self.tools.call('TaskGet', {'id': created['id']})['subject'], 'old')


class ProtocolTest(unittest.TestCase):
    def setUp(self):
        ToolsTest.setUp(self)
        self.protocol = Protocol(self.tools)

    def tearDown(self):
        ToolsTest.tearDown(self)

    def request(self, method, params=None, ident=0):
        return self.protocol.handle({'jsonrpc': '2.0', 'id': ident, 'method': method, 'params': params or {}})

    def initialize(self, version='2025-06-18'):
        result = self.request('initialize', {'protocolVersion': version, 'capabilities': {}, 'clientInfo': {'name': 'test', 'version': '1'}})
        self.protocol.handle({'jsonrpc': '2.0', 'method': 'notifications/initialized'})
        return result

    def test_all_declared_versions(self):
        for version in mcp_tools.VERSIONS:
            protocol = Protocol(self.tools)
            result = protocol.handle({'jsonrpc': '2.0', 'id': 0, 'method': 'initialize', 'params': {'protocolVersion': version, 'capabilities': {}, 'clientInfo': {'name': 'test', 'version': '1'}}})
            self.assertEqual(result['result']['protocolVersion'], version)

    def test_versions_and_zero_id(self):
        result = self.initialize('2099-01-01')
        self.assertEqual(result['id'], 0)
        self.assertEqual(result['result']['protocolVersion'], '2025-06-18')
        self.assertEqual(self.request('ping')['result'], {})

    def test_preinitialize_and_duplicate_initialize(self):
        self.assertEqual(self.request('tools/list')['error']['code'], -32002)
        self.assertEqual(self.request('ping')['result'], {})
        self.initialize()
        self.assertEqual(self.request('initialize', {'protocolVersion': '2025-06-18'})['error']['code'], -32600)

    def test_invalid_envelopes(self):
        for message in ([], {'id': 1, 'method': 'ping'}, {'jsonrpc': '2.0', 'id': True, 'method': 'ping'}, {'jsonrpc': '2.0', 'id': {}, 'method': 'ping'}):
            self.assertEqual(self.protocol.handle(message)['error']['code'], -32600)
        self.assertIsNone(self.protocol.handle({'jsonrpc': '2.0', 'method': 'notifications/cancelled', 'params': {'requestId': 'unknown'}}))

    def test_initialize_requires_typed_client_identity(self):
        for info in ({}, {'name': 'test'}, {'name': True, 'version': '1'}, {'name': 'test', 'version': 1}):
            result = self.request('initialize', {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': info})
            self.assertEqual(result['error']['code'], -32602)
            self.assertEqual(self.protocol.state, 'new')

    def test_oversized_frame_stops_without_draining_unbounded_tail(self):
        class EndlessTail:
            calls = 0
            def readline(self, limit):
                self.calls += 1
                if self.calls > 1:
                    raise AssertionError('drained attacker-controlled frame tail')
                return b'x' * limit
        stream = EndlessTail()
        result = list(mcp_tools.frames(stream))
        self.assertEqual(result[0][0]['error']['code'], -32600)
        self.assertEqual(stream.calls, 1)

    def test_nonstandard_json_constants_are_parse_errors(self):
        for constant in ('NaN', 'Infinity', '-Infinity'):
            stream = io.BytesIO(('{"jsonrpc":"2.0","method":"ping","id":' + constant + '}\n').encode())
            result = list(mcp_tools.frames(stream))
            self.assertEqual(result[0][0]['error']['code'], -32700)

    def test_invalid_tool_arguments(self):
        self.initialize()
        for args in ({'subject': 7}, {'subject': 'x', 'unexpected': True}, {}):
            result = self.request('tools/call', {'name': 'TaskCreate', 'arguments': args})
            self.assertTrue(result['result']['isError'])

    def test_disabled_regex_network_and_lsp_leave_status_responsive(self):
        self.initialize()
        start = time.monotonic()
        for name in ('Grep', 'WebFetch', 'LSP'):
            result = self.request('tools/call', {'name': name, 'arguments': {'pattern': '(a+)+$', 'url': 'http://127.0.0.1/', 'path': 'x.py'}})
            self.assertTrue(result['result']['isError'])
        result = self.request('tools/call', {'name': 'AccountStatus'})
        self.assertNotIn('isError', result['result'])
        self.assertLess(time.monotonic() - start, .25)

    def test_control_ping_cancels_waiting_task_without_mutation(self):
        process = subprocess.Popen([sys.executable, str(NATIVE / 'mcp_tools.py'), '--workspace', str(self.workspace), '--state-dir', str(self.state)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        def send(method, ident=None, params=None):
            message = {'jsonrpc': '2.0', 'method': method, 'params': params or {}}
            if ident is not None:
                message['id'] = ident
            process.stdin.write(json.dumps(message).encode() + b'\n')
            process.stdin.flush()
        def receive():
            self.assertTrue(select.select([process.stdout], [], [], .5)[0], 'control response stalled')
            return json.loads(process.stdout.readline())
        try:
            send('initialize', 0, {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'test', 'version': '1'}})
            receive()
            send('notifications/initialized')
            with locked(self.state / 'tasks.lock'):
                send('tools/call', 1, {'name': 'TaskCreate', 'arguments': {'subject': 'cancel-me'}})
                send('ping', 2)
                self.assertEqual(receive()['id'], 2)
                send('notifications/cancelled', params={'requestId': 1})
                send('ping', 3)
                self.assertEqual(receive()['id'], 3)
                time.sleep(.05)
            send('tools/call', 4, {'name': 'TaskList'})
            result = receive()
            self.assertEqual(result['id'], 4)
            self.assertEqual(json.loads(result['result']['content'][0]['text']), [])
        finally:
            process.stdin.close()
            process.wait(timeout=3)
            process.stdout.close()
            process.stderr.close()
        self.assertEqual(process.returncode, 0)

    def test_account_status_bypasses_saturated_task_workers(self):
        process = subprocess.Popen([sys.executable, str(NATIVE / 'mcp_tools.py'), '--workspace', str(self.workspace), '--state-dir', str(self.state)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        def send(ident, method, params=None):
            message = {'jsonrpc': '2.0', 'method': method, 'params': params or {}}
            if ident is not None:
                message['id'] = ident
            process.stdin.write(json.dumps(message).encode() + b'\n')
            process.stdin.flush()
        def receive():
            self.assertTrue(select.select([process.stdout], [], [], .5)[0], 'account status waited for task workers')
            return json.loads(process.stdout.readline())
        try:
            send(0, 'initialize', {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'test', 'version': '1'}})
            receive()
            send(None, 'notifications/initialized')
            with locked(self.state / 'tasks.lock'):
                for ident in range(1, 5):
                    send(ident, 'tools/call', {'name': 'TaskCreate', 'arguments': {'subject': 'waiting'}})
                send(5, 'tools/call', {'name': 'AccountStatus'})
                self.assertEqual(receive()['id'], 5)
                for ident in range(1, 5):
                    send(None, 'notifications/cancelled', {'requestId': ident})
        finally:
            process.stdin.close()
            process.wait(timeout=3)
            process.stdout.close()
            process.stderr.close()

    def test_stdout_backpressure_has_bounded_shutdown(self):
        process = subprocess.Popen([sys.executable, str(NATIVE / 'mcp_tools.py'), '--workspace', str(self.workspace), '--state-dir', str(self.state)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        def flood():
            try:
                for i in range(5000):
                    process.stdin.write(json.dumps({'jsonrpc': '2.0', 'id': i, 'method': 'ping'}).encode() + b'\n')
                process.stdin.flush()
            except (BrokenPipeError, ValueError):
                pass
        writer = threading.Thread(target=flood, daemon=True)
        writer.start()
        try:
            process.wait(timeout=4)
            self.assertEqual(process.returncode, 1)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
            writer.join(timeout=1)
            self.assertFalse(writer.is_alive())
            try:
                process.stdin.close()
            except BrokenPipeError:
                pass
            process.stdout.close()
            process.stderr.close()

    def test_notification_flood_keeps_no_request_state(self):
        self.initialize()
        for i in range(1000):
            self.assertIsNone(self.protocol.handle({'jsonrpc': '2.0', 'method': 'notifications/cancelled', 'params': {'requestId': i}}))
        self.assertEqual(self.protocol.__dict__.keys(), {'tools', 'state'})
        self.assertEqual(self.request('ping')['result'], {})

    def test_stdio_bounded_frames_and_parse_vs_envelope_errors(self):
        initialize = {'jsonrpc': '2.0', 'id': 0, 'method': 'initialize', 'params': {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'test', 'version': '1'}}}
        frames = '{\n[]\n' + '[' * 2000 + ']' * 2000 + '\n' + json.dumps(initialize) + '\n{"jsonrpc":"2.0","method":"notifications/initialized"}\n{"jsonrpc":"2.0","id":2,"method":"ping"}\n'
        process = subprocess.run([sys.executable, str(NATIVE / 'mcp_tools.py'), '--workspace', str(self.workspace), '--state-dir', str(self.state)], input=frames, text=True, capture_output=True, timeout=5, check=True)
        rows = [json.loads(row) for row in process.stdout.splitlines()]
        self.assertEqual([row['error']['code'] for row in rows[:2]], [-32700, -32600])
        self.assertIn(rows[2]['error']['code'], (-32600, -32700))
        self.assertEqual(rows[-1]['result'], {})


if __name__ == '__main__':
    unittest.main()
