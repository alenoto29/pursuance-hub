"""8.3 isolated restore + migration/rollback. Copies only, simulation runtime, ports 4746/4747. Never touches the live data-dir."""
import hashlib, http.cookiejar, json, socket, sqlite3, subprocess, sys, time, urllib.request
from pathlib import Path

APP = Path('/Users/alenoto29/pursuance-hub/personal/tools/agent-workspace')
HUB = APP.parents[2]
PY = str(APP / '.venv/bin/python')
WORK = HUB / '.tmp' / sys.argv[2]
OUT = Path(sys.argv[1])
BACKUP = sorted((APP / 'backups/daily').glob('studio-*.sqlite3'))[-1]
LEGACY = APP / 'data/mobile-preview/workspace.sqlite3'
EXPECTED_ARTIFACT = '16bd4d20dfeead772dd06c3508c11e061e6720ac834285a3b78cd4a741227e72'
report = {'backup': BACKUP.name, 'checks': []}


def check(name, ok, detail=None):
    report['checks'].append({'check': name, 'pass': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name, detail if detail is not None else '')


def run(*args):
    r = subprocess.run([PY, str(APP / 'app.py'), *map(str, args)], cwd=APP, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr)
    return r.stdout.strip()


def q(db, sql):
    with sqlite3.connect(f'file:{db}?mode=ro', uri=True) as c:
        return c.execute(sql).fetchall()


def states(db):
    return {'run': q(db, 'SELECT state,count(*) FROM run GROUP BY 1 ORDER BY 1'),
            'task_run': q(db, 'SELECT state,count(*) FROM task_run GROUP BY 1 ORDER BY 1'),
            'request': q(db, 'SELECT count(*) FROM request')[0][0], 'message': q(db, 'SELECT count(*) FROM message')[0][0],
            'run_event': q(db, 'SELECT count(*) FROM run_event')[0][0], 'task_event': q(db, 'SELECT count(*) FROM task_event')[0][0]}


def dump_sha(db):
    with sqlite3.connect(f'file:{db}?mode=ro', uri=True) as c:
        return hashlib.sha256('\n'.join(c.iterdump()).encode()).hexdigest()


class Server:
    def __init__(self, data, port):
        self.port, self.origin = port, f'http://127.0.0.1:{port}'
        self.proc = subprocess.Popen([PY, '-u', str(APP / 'app.py'), 'serve', '--data-dir', str(data), '--port', str(port)],
                                     cwd=APP, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for _ in range(200):
            with socket.socket() as s:
                if s.connect_ex(('127.0.0.1', port)) == 0:
                    break
            assert self.proc.poll() is None, self.proc.stdout.read()
            time.sleep(.1)
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        self.csrf = self.call('POST', '/login', {'token': (data / 'owner.token').read_text()})[0]['csrf']

    def call(self, method, path, payload=None, raw=False):
        req = urllib.request.Request(self.origin + path, method=method, data=json.dumps(payload).encode() if payload is not None else None,
                                     headers={'Origin': self.origin, 'Content-Type': 'application/json', 'X-CSRF-Token': getattr(self, 'csrf', '')})
        with self.opener.open(req) as r:
            body = r.read()
            return (body if raw else json.loads(body)), r.headers

    def stop(self):
        self.proc.terminate()
        code = self.proc.wait(30)
        return code


WORK.mkdir(parents=True, exist_ok=True)
# 8.3.1 / 8.3.2 · restore the latest daily backup into an isolated directory and serve it in simulation on 4746.
restored = WORK / 'restored'
print(run('restore', '--source', BACKUP, '--destination', restored))
db = restored / 'workspace.sqlite3'
inventory = json.loads(BACKUP.with_suffix('.json').read_text())
counts = {t: q(db, f'SELECT count(*) FROM "{t}"')[0][0] for t in inventory['counts']}
check('restored table counts == backup inventory', counts == inventory['counts'], {k: v for k, v in counts.items() if v != inventory['counts'][k]} or 'all equal')
check('restore schema 9 integrity ok', q(db, 'PRAGMA user_version')[0][0] == 9 and q(db, 'PRAGMA integrity_check')[0][0] == 'ok')
check('fresh credentials, not copied', (restored / 'owner.token').exists() is False, 'token created only at first serve')
before = states(db)
srv = Server(restored, 4746)
boot = srv.call('GET', '/api/bootstrap')[0]
check('bootstrap: 8 workers, simulation mode', len(boot['workers']) == 8 and boot['mode'] == 'simulation', {'conversations': len(boot['conversations'])})
check('bootstrap conversations == DB', len(boot['conversations']) == q(db, 'SELECT count(*) FROM conversation')[0][0])
total = 0
for c in boot['conversations']:
    cursor, n = '', 0
    while True:
        page = srv.call('GET', f'/api/conversations/{c["id"]}/messages?limit=100' + (f'&before={cursor}' if cursor else ''))[0]
        n += len(page['messages'])
        if not page['before']:
            break
        cursor = page['before']
    total += n
check('all messages readable via API', total == before['message'], {'api': total, 'db': before['message']})
check('profiles + snapshots present', q(db, 'SELECT count(*) FROM profile')[0][0] == inventory['counts']['profile'], inventory['counts']['profile'])
councils = srv.call('GET', '/api/councils')[0]
check('councils listed', len(councils.get('councils', councils)) == inventory['counts']['council'], inventory['counts']['council'])
tasks = srv.call('GET', '/api/tasks')[0]['tasks']
check('tasks listed with state', len(tasks) == 1 and tasks[0]['run']['state'] == 'completed', [t['run']['state'] for t in tasks])
body, headers = srv.call('GET', f'/api/tasks/{tasks[0]["id"]}/artifact', raw=True)
check('artifact download sha256 matches', hashlib.sha256(body).hexdigest() == EXPECTED_ARTIFACT == headers.get('X-Artifact-SHA256'), {'bytes': len(body), 'body_sha256': hashlib.sha256(body).hexdigest(), 'header': headers.get('X-Artifact-SHA256')})
time.sleep(5)
check('serve SIGTERM exit 0', srv.stop() == 0)
after = states(db)
check('no dispatch: run/task_run/request/message/events unchanged', before == after, after)
check('needs_reconciliation preserved, not replayed', ('needs_reconciliation', 1) in after['run'])

# 8.3.3 · migration on a copy (schema 1 → 9) and rollback by restoring the automatic pre-migration copy.
migrated = WORK / 'migrated'
print(run('restore', '--source', LEGACY, '--destination', migrated))
legacy_sha, legacy_msgs = dump_sha(LEGACY), q(LEGACY, 'SELECT count(*) FROM message')[0][0]
check('legacy source schema 1', q(migrated / 'workspace.sqlite3', 'PRAGMA user_version')[0][0] == 1)
srv = Server(migrated, 4747)
msgs = srv.call('GET', '/api/conversations/' + srv.call('GET', '/api/bootstrap')[0]['conversations'][0]['id'] + '/messages')[0]
check('serve SIGTERM exit 0 (migrated)', srv.stop() == 0)
mdb = migrated / 'workspace.sqlite3'
check('migrated to schema 9, integrity/FK ok', q(mdb, 'PRAGMA user_version')[0][0] == 9 and q(mdb, 'PRAGMA integrity_check')[0][0] == 'ok' and not q(mdb, 'PRAGMA foreign_key_check'))
check('messages preserved by migration', q(mdb, 'SELECT count(*) FROM message')[0][0] == legacy_msgs, legacy_msgs)
pre = sorted(migrated.glob('pre-v*.sqlite3'))
check('pre-migration copies v2..v9 created', len(pre) == 8, [p.name[:6] for p in pre])
rollback = WORK / 'rollback'
print(run('restore', '--source', next(migrated.glob('pre-v2-*.sqlite3')), '--destination', rollback))
check('rollback restore == original schema-1 DB (iterdump sha256)', dump_sha(rollback / 'workspace.sqlite3') == legacy_sha, legacy_sha)
report['before'], report['after'] = before, after
report['result'] = 'PASS' if all(c['pass'] for c in report['checks']) else 'FAIL'
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
print(report['result'], OUT)
