"""SQLite storage and versioned local instruction snapshots. No runtime dispatch."""
import hashlib
import json
import sqlite3
import uuid
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HUB = ROOT.parents[1]  # pursuance-hub/machine/agent-workspace
# Worker registry and profiles live with the code since V1 (moved from the archived OpenSpec change).
CHANGE = ROOT
WORKERS = ('product', 'ux', 'tech', 'frontend', 'backend', 'qa', 'delivery', 'secretary')


def uid():
    return str(uuid.uuid4())


def now():
    return datetime.now(timezone.utc).isoformat()


def encoded(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'))


def connect(path):
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    return db


def initialize(path, change=CHANGE):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with closing(connect(path)) as db, db:
        version = db.execute('PRAGMA user_version').fetchone()[0]
        if version == 0:
            db.executescript('BEGIN IMMEDIATE;\n' + (ROOT / 'migrations/001.sql').read_text() + '\nCOMMIT;')
        elif version not in (1, 2, 3, 4, 5, 6, 7, 8, 9):
            raise ValueError('Unsupported database schema')
        if db.execute('PRAGMA user_version').fetchone()[0] == 1:
            # A coherent snapshot is taken before altering any existing database.
            backup(path, path.with_name('pre-v2-' + uid() + '.sqlite3'))
            db.execute('PRAGMA foreign_keys=OFF')
            db.executescript('BEGIN IMMEDIATE;\n' + (ROOT / 'migrations/002.sql').read_text() + '\nCOMMIT;')
            db.execute('PRAGMA foreign_keys=ON')
            if db.execute('PRAGMA foreign_key_check').fetchall():
                raise ValueError('Invalid migrated references')
        if db.execute('PRAGMA user_version').fetchone()[0] == 2:
            backup(path, path.with_name('pre-v3-' + uid() + '.sqlite3'))
            db.executescript('BEGIN IMMEDIATE;\n' + (ROOT / 'migrations/003.sql').read_text() + '\nCOMMIT;')
            if db.execute('PRAGMA foreign_key_check').fetchall():
                raise ValueError('Invalid council migration references')
        if db.execute('PRAGMA user_version').fetchone()[0] == 3:
            backup(path, path.with_name('pre-v4-' + uid() + '.sqlite3'))
            db.executescript('BEGIN IMMEDIATE;\n' + (ROOT / 'migrations/004.sql').read_text() + '\nCOMMIT;')
        if db.execute('PRAGMA user_version').fetchone()[0] == 4:
            backup(path, path.with_name('pre-v5-' + uid() + '.sqlite3'))
            db.executescript('BEGIN IMMEDIATE;\n' + (ROOT / 'migrations/005.sql').read_text() + '\nCOMMIT;')
        if db.execute('PRAGMA user_version').fetchone()[0] == 5:
            backup(path, path.with_name('pre-v6-' + uid() + '.sqlite3'))
            db.executescript('BEGIN IMMEDIATE;\n' + (ROOT / 'migrations/006.sql').read_text() + '\nCOMMIT;')
        if db.execute('PRAGMA user_version').fetchone()[0] == 6:
            backup(path, path.with_name('pre-v7-' + uid() + '.sqlite3'))
            db.executescript('BEGIN IMMEDIATE;\n' + (ROOT / 'migrations/007.sql').read_text() + '\nCOMMIT;')
        if db.execute('PRAGMA user_version').fetchone()[0] == 7:
            backup(path, path.with_name('pre-v8-' + uid() + '.sqlite3'))
            db.executescript('BEGIN IMMEDIATE;\n' + (ROOT / 'migrations/008.sql').read_text() + '\nCOMMIT;')
        if db.execute('PRAGMA user_version').fetchone()[0] == 8:
            backup(path, path.with_name('pre-v9-' + uid() + '.sqlite3'))
            db.executescript('BEGIN IMMEDIATE;\n' + (ROOT / 'migrations/009.sql').read_text() + '\nCOMMIT;')
        import_workers(db, change)
        for worker in WORKERS:
            cid = 'dm-' + worker
            name = db.execute('SELECT name FROM worker WHERE id=?', (worker,)).fetchone()[0]
            db.execute('INSERT OR IGNORE INTO conversation VALUES (?,?,?,?)', (cid, name, 'dm', worker))
            db.execute('INSERT OR IGNORE INTO membership VALUES (?,?)', (cid, worker))
        db.execute("INSERT OR IGNORE INTO conversation VALUES ('product-room','Product Room','group','product')")
        for worker in WORKERS[:-1]:
            db.execute("INSERT OR IGNORE INTO membership VALUES ('product-room',?)", (worker,))
    path.chmod(0o600)


def snapshots(change=CHANGE):
    registry = json.loads((change / 'workers/registry.json').read_text())['workers']
    if len(registry) != 8 or {w['worker_id'] for w in registry} != set(WORKERS):
        raise ValueError('Registry must contain eight distinct workers')
    result = []
    for worker in registry:
        if worker['default_tools'] != []:
            raise ValueError('P1 tools must be empty')
        files = [(change / worker['profile_path']), (change / worker['shared_instructions'])]
        files += [HUB / ref for ref in worker['source_refs']]
        records = []
        for file in files:
            resolved = file.resolve(strict=True)
            resolved.relative_to(HUB)
            raw = resolved.read_bytes()
            records.append({'path': str(resolved.relative_to(HUB)), 'sha256': hashlib.sha256(raw).hexdigest()})
        result.append((worker, records, files[0].read_text() + '\n\n' + files[1].read_text()))
    return result


def import_workers(db, change=CHANGE):
    for worker, files, instructions in snapshots(change):
        wid, version = worker['worker_id'], worker['profile_version']
        manifest = encoded({'profile_version': version, 'files': files, 'tools': [], 'scope': worker['default_context_scope']})
        old = db.execute('SELECT manifest FROM profile WHERE worker_id=? AND version=?', (wid, version)).fetchone()
        if old and old[0] != manifest:
            raise ValueError(f'Instructions changed without profile version increment: {wid}')
        db.execute('INSERT INTO worker VALUES (?,?,?) ON CONFLICT(id) DO UPDATE SET name=excluded.name,active_profile=excluded.active_profile', (wid, worker['display_name'], version))
        db.execute('INSERT OR IGNORE INTO profile VALUES (?,?,?,?)', (wid, version, manifest, instructions))


def validate_sources(db, wid):
    row = db.execute('SELECT p.* FROM profile p JOIN worker w ON p.worker_id=w.id AND p.version=w.active_profile WHERE w.id=?', (wid,)).fetchone()
    if not row:
        raise ValueError('Missing worker profile')
    manifest = json.loads(row['manifest'])
    for source in manifest['files']:
        path = HUB / source['path']
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != source['sha256']:
            raise ValueError('Missing or changed instruction source: ' + source['path'])
    return manifest


def project_context(db, cid):
    return [dict(r) for r in db.execute('''SELECT g.id AS grant_id,p.id AS project_id,p.name,b.id AS brief_id,b.revision,b.text
        FROM context_grant g JOIN project p ON p.id=g.project_id JOIN brief_revision b ON b.project_id=p.id
        WHERE g.active=1 AND g.conversation_id=? AND b.revision=(SELECT max(revision) FROM brief_revision WHERE project_id=p.id) ORDER BY p.id''', (cid,))]


def shared_context(db, cid):
    # Share audiences are pinned at preview. Project grants can narrow visibility,
    # but newly added or re-created grants never widen an existing share.
    if db.execute('SELECT 1 FROM council WHERE conversation_id=?', (cid,)).fetchone():
        return []  # Explicit council/secretary preparation belongs to task 5.6.
    result = []
    for row in db.execute("SELECT * FROM shared_excerpt WHERE state='confirmed' ORDER BY id"):
        preview = json.loads(row['preview'])
        for audience in preview['audience']:
            if audience['conversation_id'] != cid:
                continue
            if audience['grant_id'] is not None and not db.execute(
                'SELECT 1 FROM context_grant WHERE id=? AND active=1', (audience['grant_id'],)
            ).fetchone():
                continue
            result.append({'id': row['id'], 'text': row['excerpt'], 'source': preview['source'],
                           'destination': preview['destination'], 'confirmed_at': row['confirmed_at']})
    return result


def context_stale(db, manifest):
    cid = manifest['conversation_id']
    return (project_context(db, cid) != manifest['projects'] or
            shared_context(db, cid) != manifest.get('shared_excerpts', []) or
            memory_generation(db, cid) != manifest.get('memory_generation', 0) or
            ('summary_id' in manifest and (summary_context(db,cid) or {}).get('id') != manifest['summary_id']))


def backup(source, destination):
    destination = Path(destination)
    if destination.exists():
        raise ValueError('Destination already exists')
    destination.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        with closing(connect(source)) as src, closing(connect(destination)) as dst, dst:
            src.backup(dst)
            if dst.execute('PRAGMA integrity_check').fetchone()[0] != 'ok' or dst.execute('PRAGMA foreign_key_check').fetchall():
                raise ValueError('Invalid backup')
            if dst.execute('PRAGMA user_version').fetchone()[0] not in (1, 2, 3, 4, 5, 6, 7, 8, 9):
                raise ValueError('Unsupported backup schema')
        destination.chmod(0o600)
    except Exception:
        destination.unlink(missing_ok=True)
        raise


def memory_generation(db, cid):
    row = db.execute('SELECT generation FROM memory_scope WHERE conversation_id=?', (cid,)).fetchone()
    return row[0] if row else 0


def memory_context(db, cid):
    return [dict(r) for r in db.execute("""SELECT m.id,m.conversation_id,m.source_message_id,
        r.version,r.text,r.created_at FROM memory m JOIN memory_revision r
        ON r.memory_id=m.id AND r.version=m.active_version
        WHERE m.conversation_id=? AND r.state='confirmed' ORDER BY m.id""", (cid,))]


def authorized_history(db, cid):
    rows = [dict(r) for r in db.execute('SELECT id,author,text,mode,seq,reply_to FROM message WHERE conversation_id=? ORDER BY seq', (cid,))]
    ranges = db.execute("""SELECT e.first_seq,e.last_seq FROM memory_exclusion e
        JOIN memory m ON m.id=e.memory_id WHERE m.conversation_id=?""", (cid,)).fetchall()
    current_shares = shared_context(db,cid)
    current_projects = project_context(db,cid)
    omitted, history = set(), []
    for row in rows:
        exclude = any(a <= row['seq'] <= b for a,b in ranges) or row['reply_to'] in omitted
        run = db.execute('SELECT manifest FROM run WHERE message_id=?', (row['id'],)).fetchone() if row['author'] else None
        if run:
            manifest = json.loads(run[0])
            exclude |= bool(set(manifest.get('history_ids', [])) & omitted)
            exclude |= any(e not in current_shares for e in manifest.get('shared_excerpts', []))
            exclude |= any(e not in current_projects for e in manifest.get('projects', []))
            summary = manifest.get('summary') or {}
            exclude |= bool(set(summary.get('covered_message_ids', [])) & omitted)
            for entry in manifest.get('memories', []):
                active = db.execute('SELECT active_version FROM memory WHERE id=?', (entry['id'],)).fetchone()
                exclude |= not active or active[0] != entry['version']
        if exclude:
            omitted.add(row['id'])
        else:
            history.append({k:v for k,v in row.items() if k not in ('seq','reply_to')})
    return history, {'message_ids': sorted(omitted), 'reason': 'memory correction/deletion, withdrawn context and derived replies' if omitted else None}


def summary_scope(db,cid):
    return encoded({'projects':project_context(db,cid),'shares':shared_context(db,cid),
                    'memory_generation':memory_generation(db,cid)})


def summary_context(db,cid):
    row=db.execute('SELECT * FROM conversation_summary WHERE conversation_id=? ORDER BY version DESC LIMIT 1',(cid,)).fetchone()
    if not row or row['scope'] != summary_scope(db,cid):
        return None
    data=json.loads(row['payload'])
    return {'id':row['id'],'version':row['version'],'created_at':row['created_at'],**data}



def legacy_unknown_evidence(db, run_id):
    """Narrow text-only legacy exception; never a remote reconciliation."""
    row = db.execute('SELECT * FROM run WHERE id=?', (run_id,)).fetchone()
    if not row:
        return None
    run = dict(row)
    legacy = run['state'] == 'failed' and run['error'] == 'provider_error'
    owner_stop = (run['state'] == 'needs_reconciliation' and run['error'] == 'local_stop_remote_unknown'
                  and run['cancel_requested'] == 1)
    if run['mode'] != 'real' or not (legacy or owner_stop):
        return None
    manifest = json.loads(run['manifest'])
    if manifest.get('tools') != []:
        return None
    events = [dict(x) for x in db.execute('SELECT * FROM run_event WHERE run_id=? AND kind!=? ORDER BY seq',
                                         (run_id, 'owner_abandoned_unknown'))]
    failures = [x for x in events if x['kind'] == ('failed' if legacy else 'needs_reconciliation')]
    if not failures:
        return None
    outcome = json.loads(failures[-1]['data'])
    if (outcome.get('submitted') is not True or outcome.get('local_process_stopped') is not True
            or outcome.get('terminal_event') is not None):
        return None
    if owner_stop and outcome.get('error') != 'local_stop_remote_unknown':
        return None
    return {'run_id': run_id, 'owner_stop': owner_stop, 'evidence_sha256': hashlib.sha256(encoded({'run': run, 'events': events}).encode()).hexdigest()}


def unknown_archive(db, run_id):
    evidence = legacy_unknown_evidence(db, run_id)
    if not evidence:
        return None
    for row in db.execute("SELECT data,created_at FROM run_event WHERE run_id=? AND kind='owner_abandoned_unknown' ORDER BY seq", (run_id,)):
        data = json.loads(row['data'])
        if (data.get('evidence_sha256') == evidence['evidence_sha256']
                and (not evidence['owner_stop'] or data.get('confirm_run_id') == run_id)
                and data.get('acknowledge_remote_unknown') is True and data.get('allow_new_work') is True
                and data.get('actor') == 'authenticated_owner' and data.get('reason', '').strip()):
            return {**data, 'created_at': row['created_at']}
    return None


def abandon_legacy_unknown(db, run_id, reason, acknowledge=False, allow_new=False, confirm_run_id=None):
    if not isinstance(reason, str) or not reason.strip() or len(reason) > 2000 or acknowledge is not True or allow_new is not True:
        raise ValueError('Explicit reason, unknown-outcome acknowledgment and new-work authorization required')
    existing = unknown_archive(db, run_id)
    if existing:
        return existing
    evidence = legacy_unknown_evidence(db, run_id)
    if not evidence:
        raise ValueError('Only a locally stopped legacy text-only unknown result can be archived')
    if evidence['owner_stop'] and confirm_run_id != run_id:
        raise ValueError('Explicit confirmation of this exact owner-stopped run ID required')
    data = {**evidence, 'confirm_run_id': confirm_run_id, 'reason': reason.strip(), 'acknowledge_remote_unknown': True,
            'allow_new_work': True, 'actor': 'authenticated_owner', 'remote_outcome': 'unknown',
            'remote_cancel_verified': False, 'replayed': False, 'cost_eur': None}
    created = now()
    db.execute('INSERT INTO run_event(run_id,kind,data,created_at) VALUES (?,?,?,?)',
               (run_id, 'owner_abandoned_unknown', encoded(data), created))
    return {**data, 'created_at': created}


def archived_council(db, council_id):
    return any(unknown_archive(db, x[0]) for x in db.execute('SELECT run_id FROM council_card WHERE council_id=? AND run_id IS NOT NULL', (council_id,)).fetchall())


def remote_outcome_unknown(db, council_id=None):
    """Unacknowledged unknowns block; archived legacy councils remain frozen."""
    rows = db.execute("""
        SELECT r.id FROM run r WHERE r.mode='real'
        AND (? IS NULL OR EXISTS (SELECT 1 FROM council_card c
                                  WHERE c.run_id=r.id AND c.council_id=?))
        AND (r.state='needs_reconciliation' OR
             (r.state='failed' AND r.error='provider_error' AND EXISTS (
                 SELECT 1 FROM run_event e WHERE e.run_id=r.id AND e.kind='failed'
                 AND json_extract(e.data,'$.submitted')=1
                 AND json_extract(e.data,'$.terminal_event') IS NULL)))
    """, (council_id, council_id)).fetchall()
    return next((row for row in rows if not unknown_archive(db, row[0])), None)


def runtime_dispatch_blocker(db):
    """Keep ALL active/uncertain states blocking except exact validated owner archives.

    A receipt for run A never exempts run B. Missing/changed fingerprints and
    all unacknowledged needs_reconciliation rows remain unconditional blockers.
    """
    unresolved = remote_outcome_unknown(db)
    if unresolved:
        return unresolved
    for row in db.execute("SELECT id,state FROM run WHERE mode='real' AND state IN ('running','cancel_requested','needs_reconciliation')").fetchall():
        if row['state'] != 'needs_reconciliation' or not unknown_archive(db, row['id']):
            return row
    return None
