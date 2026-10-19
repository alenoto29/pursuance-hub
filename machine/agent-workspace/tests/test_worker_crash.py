"""Actual OS crash/restart with transport fixture only; never calls a provider."""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import closing
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import store
from app import create_app
from queue_worker import Worker

ORIGIN = 'http://127.0.0.1:4736'
CHILD = '''
import os,sys,time
from pathlib import Path
from queue_worker import Worker
class BlockingTransportFixture:
    def execute(self, prompt, on_event, stop_event, timeout):
        with Path(sys.argv[3]).open('a') as out:
            out.write('dispatch\\n'); out.flush(); os.fsync(out.fileno())
        while True:
            time.sleep(.05)
w = Worker(Path(sys.argv[1]), BlockingTransportFixture())
if sys.argv[2] == 'before_dispatch':
    w.acquire()
    Path(sys.argv[4]).write_text('locked')
else:
    w.start()
while True:
    time.sleep(.05)
'''


class WorkerCrashTest(unittest.TestCase):
    def test_sigkill_durable_queue_and_unknown_never_redispatched(self):
        with tempfile.TemporaryDirectory(prefix='studio-crash-fixture-') as temp:
            directory = Path(temp)
            app = create_app(directory / 'data', ORIGIN, runtime_enabled=True)
            client = app.test_client()
            token = (directory / 'data' / 'owner.token').read_text()
            login = client.post('/login', base_url=ORIGIN, json={'token': token}, headers={'Origin': ORIGIN})
            headers = {'Origin': ORIGIN, 'X-CSRF-Token': login.json['csrf']}
            def send(rid, cid):
                response = client.post('/api/conversations/' + cid + '/messages', base_url=ORIGIN,
                    headers=headers, json={'request_id': rid, 'text': 'Fixture neutra di persistenza.', 'mode': 'real'})
                self.assertEqual(response.status_code, 201)
                return response.json['runs'][0]['id']
            first = send('fixture-first', 'dm-product')
            later = send('fixture-later', 'dm-ux')
            database = app.config['DATABASE']
            dispatches, ready = directory / 'dispatches', directory / 'ready'
            def row(run):
                with closing(store.connect(database)) as db:
                    return dict(db.execute('SELECT * FROM run WHERE id=?', (run,)).fetchone())
            def wait_for(predicate):
                deadline = time.monotonic() + 8
                while time.monotonic() < deadline:
                    if predicate():
                        return
                    time.sleep(.025)
                self.fail('Fixture subprocess did not reach expected durable state')
            def launch(mode):
                child = subprocess.Popen([sys.executable, '-c', CHILD, str(database), mode,
                                          str(dispatches), str(ready)], cwd=store.ROOT,
                                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                         stderr=subprocess.PIPE)
                def cleanup():
                    if child.poll() is None:
                        child.kill()
                        child.wait(timeout=5)
                    child.stderr.close()
                self.addCleanup(cleanup)
                return child
            # Crash while owning the real flock but before selecting/dispatching a run.
            child = launch('before_dispatch')
            wait_for(ready.exists)
            self.assertEqual(row(first)['state'], 'queued')
            child.send_signal(signal.SIGKILL)
            self.assertEqual(child.wait(timeout=5), -signal.SIGKILL)
            self.assertEqual(row(first)['state'], 'queued')
            self.assertFalse(dispatches.exists())
            # New process acquires OS-released flock and dispatches the accepted run once.
            child = launch('dispatch')
            wait_for(lambda: dispatches.exists() and row(first)['state'] == 'running')
            self.assertEqual(dispatches.read_text().splitlines(), ['dispatch'])
            self.assertEqual(row(later)['state'], 'queued')
            child.send_signal(signal.SIGKILL)
            self.assertEqual(child.wait(timeout=5), -signal.SIGKILL)
            class MustNeverDispatch:
                def __init__(self):
                    self.calls = 0
                def execute(self, *args, **kwargs):
                    self.calls += 1
                    raise AssertionError('Unknown run must not be replayed')
            transport = MustNeverDispatch()
            replacement = Worker(database, transport)
            replacement.acquire()  # Actual flock released by SIGKILL, no manual unlock.
            try:
                replacement.recover()
                self.assertFalse(replacement.tick())
                self.assertFalse(replacement.tick())
                self.assertEqual(row(first)['state'], 'needs_reconciliation')
                self.assertEqual(row(first)['error'], 'process_restarted')
                self.assertEqual(row(later)['state'], 'queued')
                self.assertEqual(transport.calls, 0)
                self.assertEqual(dispatches.read_text().splitlines(), ['dispatch'])
                with closing(store.connect(database)) as db:
                    self.assertEqual(db.execute("SELECT count(*) FROM message WHERE mode='real'").fetchone()[0], 0)
                    events = [r[0] for r in db.execute('SELECT kind FROM run_event WHERE run_id=? ORDER BY seq', (first,))]
                self.assertEqual(events, ['queued', 'running', 'needs_reconciliation'])
            finally:
                replacement.close()
            evidence_path = os.environ.get('WORKSPACE_CRASH_EVIDENCE')
            if evidence_path:
                evidence = {'recorded_at': datetime.now(timezone.utc).isoformat(),
                    'kind': 'transport_fixture_not_provider_evidence', 'provider_calls': 0,
                    'real_os_sigkill_count': 2, 'queued_survived_before_dispatch_crash': True,
                    'os_released_worker_lock': True, 'initial_transport_dispatch_count': 1,
                    'post_restart_transport_dispatch_count': transport.calls,
                    'recovered_state': row(first)['state'], 'later_run_state': row(later)['state'],
                    'run_events': events, 'real_reply_messages': 0, 'remote_cancel_verified': False,
                    'limitation': 'Fixture process only. Does not prove remote cancellation or termination of a detached provider CLI after host SIGKILL.'}
                target = Path(evidence_path)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(json.dumps(evidence, indent=2) + '\n')


if __name__ == '__main__':
    unittest.main()
