"""Single local consumer. Durable acceptance precedes dispatch; unknown never replays."""
import fcntl
import json
import threading
from contextlib import closing
import store
import context as prompt_context
import council

TERMINAL = ('completed', 'failed', 'cancelled', 'needs_reconciliation')


def event(db, run, kind, data=None):
    db.execute('INSERT INTO run_event(run_id,kind,data,created_at) VALUES (?,?,?,?)',
               (run['id'], kind, store.encoded(data or {}), store.now()))
    cid = db.execute('SELECT conversation_id FROM request WHERE id=?', (run['request_id'],)).fetchone()[0]
    db.execute('INSERT INTO event(conversation_id,request_id) VALUES (?,?)', (cid, run['request_id']))



def enqueue_council(db, cid, wid, text, request_id, meta):
    prompt, manifest = prompt_context.assemble(db, cid, wid, text, None, council_meta=meta)
    run_id, message_id = store.uid(), store.uid()
    db.execute('INSERT INTO request VALUES (?,?,?,?)', (request_id, cid, store.encoded({'council': meta['id'], 'card_id': meta['card_id']}), store.now()))
    db.execute('INSERT INTO message(id,conversation_id,author,text,request_id,mode,created_at) VALUES (?,?,NULL,?,?,?,?)',
               (message_id, cid, text, request_id, 'owner', store.now()))
    db.execute('INSERT INTO run(id,request_id,worker_id,profile_version,state,manifest,mode,prompt) VALUES (?,?,?,?,?,?,?,?)',
               (run_id, request_id, wid, manifest['profile_version'], 'queued', store.encoded(manifest), 'real', prompt))
    event(db, {'id': run_id, 'request_id': request_id}, 'queued')
    return run_id



class Worker:
    def __init__(self, database, adapter=None):
        self.database = database
        if adapter is None:
            from runtime import CodexRuntime
            adapter = CodexRuntime()
        self.adapter = adapter
        self.stop = threading.Event()
        self.active_stop = threading.Event()
        self.thread = None
        self.lock = None

    def acquire(self):
        self.lock = self.database.with_suffix('.worker.lock').open('a')
        try:
            fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self.lock.close()
            raise RuntimeError('A runtime worker already owns this database')

    def recover(self):
        with closing(store.connect(self.database)) as db, db:
            for r in db.execute("SELECT * FROM run WHERE mode='real' AND state IN ('running','cancel_requested')").fetchall():
                db.execute("UPDATE run SET state='needs_reconciliation',error='process_restarted',finished_at=? WHERE id=?", (store.now(), r['id']))
                event(db, r, 'needs_reconciliation', {'reason': 'process_restarted', 'replayed': False})

    def start(self):
        self.acquire()
        self.recover()
        self.thread = threading.Thread(target=self.loop, name='studio-runtime', daemon=True)
        self.thread.start()

    def close(self):
        self.stop.set()
        self.active_stop.set()
        if self.thread:
            self.thread.join(timeout=10)
        if self.lock and not (self.thread and self.thread.is_alive()):
            self.lock.close()

    def loop(self):
        while not self.stop.is_set():
            try:
                if not self.tick():
                    self.stop.wait(.2)
            except Exception:
                # A storage/callback fault cannot trigger a second submission.
                self.stop.set()
                self.active_stop.set()
                self.recover()
                return

    def tick(self):
        if self.stop.is_set():
            return False
        self.active_stop.clear()
        with closing(store.connect(self.database)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            if db.execute("SELECT 1 FROM task_run WHERE state IN ('running','cancel_requested','needs_reconciliation')").fetchone():
                return False
            council.pump(db, enqueue_council)
            if store.remote_outcome_unknown(db):
                return False
            # Unknown remote work cannot be proven stopped by this CLI contract.
            if db.execute("SELECT 1 FROM run WHERE mode='real' AND state IN ('running','cancel_requested','needs_reconciliation')").fetchone():
                return False
            row = db.execute("SELECT * FROM run WHERE state='queued' AND mode='real' ORDER BY rowid LIMIT 1").fetchone()
            if not row:
                return False
            run = dict(row)
            if store.context_stale(db, json.loads(run['manifest'])):
                db.execute("UPDATE run SET state='failed',error='context_changed',finished_at=? WHERE id=?", (store.now(), run['id']))
                event(db, run, 'failed', {'error': 'context_changed'})
                return True
            db.execute("UPDATE run SET state='running',started_at=? WHERE id=?", (store.now(), run['id']))
            event(db, run, 'running')
        # No SQLite write transaction held while waiting on the provider.
        def observe(kind, data=None):
            if isinstance(kind, dict):
                data = {k: v for k, v in kind.items() if k != 'type'}
                kind = kind['type']
            data = data or {}
            with closing(store.connect(self.database)) as db, db:
                row = db.execute('SELECT cancel_requested FROM run WHERE id=?', (run['id'],)).fetchone()
                if row[0]:
                    self.active_stop.set()
                if kind == 'thread.started':
                    db.execute('UPDATE run SET provider_thread_id=? WHERE id=?', (data.get('provider_thread_id'), run['id']))
                if kind in ('partial', 'text.partial'):
                    db.execute('UPDATE run SET partial_text=? WHERE id=?', (str(data.get('text', ''))[:16000], run['id']))
                event(db, run, kind, data)
        # Poll cancellation even while CLI sends no output.
        done = threading.Event()
        def watch():
            while not done.wait(.1):
                with closing(store.connect(self.database)) as db:
                    row = db.execute('SELECT cancel_requested FROM run WHERE id=?', (run['id'],)).fetchone()
                if self.stop.is_set() or row[0]:
                    self.active_stop.set()
                    return
        watcher = threading.Thread(target=watch, daemon=True)
        watcher.start()
        try:
            outcome = self.adapter.execute(run['prompt'], on_event=observe, stop_event=self.active_stop, timeout=120)
        except Exception:
            outcome = {'state': 'needs_reconciliation', 'error': 'adapter_exception', 'text': ''}
        finally:
            done.set()
            watcher.join(timeout=2)
        with closing(store.connect(self.database)) as db, db:
            state = outcome['state']
            if state not in TERMINAL:
                state = 'needs_reconciliation'
            message_id = None
            if state == 'completed' and outcome.get('text', '').strip():
                message_id = store.uid()
                cid = json.loads(run['manifest'])['conversation_id']
                parent = db.execute('SELECT id FROM message WHERE request_id=? AND author IS NULL', (run['request_id'],)).fetchone()[0]
                db.execute('INSERT INTO message(id,conversation_id,author,text,reply_to,request_id,mode,created_at) VALUES (?,?,?,?,?,?,?,?)',
                           (message_id, cid, run['worker_id'], outcome['text'], parent, run['request_id'], 'real', store.now()))
            elif state == 'completed':
                state = 'needs_reconciliation'
            db.execute("UPDATE run SET state=?,message_id=?,partial_text=CASE WHEN ?='completed' THEN '' ELSE partial_text END,provider_thread_id=coalesce(?,provider_thread_id),usage=?,error=?,finished_at=? WHERE id=?",
                       (state, message_id, state, outcome.get('provider_thread_id'), store.encoded(outcome.get('usage')), outcome.get('error'), store.now(), run['id']))
            event(db, run, state, {k: v for k, v in outcome.items() if k != 'text'})
            council.pump(db, enqueue_council)
        return True
