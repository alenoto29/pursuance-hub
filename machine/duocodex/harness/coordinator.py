"""Transactional local leases and outcome journal; never retries submitted work."""
from contextlib import contextmanager
from dataclasses import asdict, dataclass
import hashlib
import json
import fcntl
import os
from pathlib import Path
import sqlite3
import stat
import time
import uuid


class AdmissionError(RuntimeError):
    pass


class QuotaDenied(AdmissionError):
    """Allowlisted authoritative included-usage denial, never a raw payload."""


def artifact_hash(workspace, name):
    """Bounded regular-file read through no-follow directory descriptors."""
    relative = Path(name)
    if relative.is_absolute() or not relative.parts or any(p in ('.', '..') for p in relative.parts):
        raise AdmissionError('Unsafe artifact path')
    directory = os.open(workspace, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    descriptor = None
    try:
        for component in relative.parts[:-1]:
            child = os.open(component, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
            os.close(directory)
            directory = child
        descriptor = os.open(relative.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        metadata = os.fstat(descriptor)
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_size > 8 * 1024 * 1024:
            raise AdmissionError('Artifact must be a bounded regular file')
        hasher, consumed = hashlib.sha256(), 0
        while chunk := os.read(descriptor, min(65536, 8 * 1024 * 1024 + 1 - consumed)):
            consumed += len(chunk)
            if consumed > 8 * 1024 * 1024:
                raise AdmissionError('Artifact grew beyond budget')
            hasher.update(chunk)
        after = os.fstat(descriptor)
        if (metadata.st_size, metadata.st_mtime_ns, metadata.st_ctime_ns) != (after.st_size, after.st_mtime_ns, after.st_ctime_ns):
            raise AdmissionError('Artifact changed during checkpoint')
        return hasher.hexdigest()
    finally:
        if descriptor is not None:
            os.close(descriptor)
        os.close(directory)


@dataclass(frozen=True)
class Policy:
    sandbox: str = 'read-only'
    approvals: str = 'on-request'
    network: bool = False

    def __post_init__(self):
        if self.sandbox not in ('read-only', 'workspace-write') or self.approvals not in ('on-request', 'never'):
            raise ValueError('Unsupported session policy')
        if not isinstance(self.network, bool):
            raise ValueError('Network policy must be boolean')


class Coordinator:
    """One local database, isolated workspace sessions, exclusive quota-owner leases.

    Reservations are local concurrency guards, not global quota guarantees. Unknown
    outcomes retain their lease until explicit reconciliation; wall clocks never
    restore denied quota or release a possibly live run.
    """
    def __init__(self, state):
        self.state = Path(state)
        self.state.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.db = self.state / 'coordinator.sqlite3'
        with self.transaction() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS accounts (
                    provider TEXT, owner TEXT, generation INTEGER, capabilities TEXT,
                    quota TEXT NOT NULL, observed REAL, version INTEGER DEFAULT 0,
                    PRIMARY KEY(provider, owner));
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY, workspace TEXT, provider TEXT, owner TEXT,
                    model TEXT, policy TEXT, generation INTEGER);
                CREATE TABLE IF NOT EXISTS runs (
                    id TEXT PRIMARY KEY, session TEXT, provider TEXT, owner TEXT,
                    state TEXT, reason TEXT, created REAL, checkpoint TEXT);
                CREATE UNIQUE INDEX IF NOT EXISTS owner_lease ON runs(provider, owner)
                    WHERE state IN ('reserved','submitted','approval','outcome-unknown');
                CREATE TABLE IF NOT EXISTS homes (
                    home TEXT PRIMARY KEY, provider TEXT, owner TEXT);
            ''')
        self.db.chmod(0o600)

    @contextmanager
    def transaction(self):
        db = sqlite3.connect(self.db, timeout=5, isolation_level=None)
        db.row_factory = sqlite3.Row
        try:
            db.execute('BEGIN IMMEDIATE')
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def observe(self, provider, owner, quota='unknown', *, capabilities=None, generation=None,
                version=1, authoritative=False, observed=None):
        if not provider or not owner or quota not in ('allowed', 'denied', 'unknown'):
            raise ValueError('Invalid quota observation')
        with self.transaction() as db:
            old = db.execute('SELECT * FROM accounts WHERE provider=? AND owner=?', (provider, owner)).fetchone()
            if old and version <= old['version']:
                return False
            # Only a newer authoritative observation can clear known denial.
            if old and old['quota'] == 'denied' and not authoritative:
                quota = 'denied'
            generation = generation if generation is not None else (old['generation'] if old else 1)
            capabilities = capabilities if capabilities is not None else (json.loads(old['capabilities']) if old else ())
            changed = old and set(capabilities) != set(json.loads(old['capabilities']))
            if old and (generation < old['generation'] or (changed and generation <= old['generation'])):
                generation = old['generation'] + 1
            db.execute('INSERT OR REPLACE INTO accounts VALUES (?,?,?,?,?,?,?)',
                       (provider, owner, generation, json.dumps(sorted(capabilities)), quota,
                        time.time() if observed is None else observed, version))
        return True

    def deny(self, provider, owner):
        with self.transaction() as db:
            db.execute("UPDATE accounts SET quota='denied',observed=?,version=version+1 WHERE provider=? AND owner=?",
                       (time.time(), provider, owner))

    def bind_home(self, home, workspace, provider, owner):
        home, workspace = Path(home).resolve(), Path(workspace).resolve(strict=True)
        if home.is_relative_to(workspace) or workspace.is_relative_to(home):
            raise AdmissionError('Engine state and workspace must be disjoint')
        with self.transaction() as db:
            old = db.execute('SELECT * FROM homes WHERE home=?', (str(home),)).fetchone()
            if old and (old['provider'], old['owner']) != (provider, owner):
                raise AdmissionError('Engine home is bound to another provider/account')
            db.execute('INSERT OR IGNORE INTO homes VALUES (?,?,?)', (str(home), provider, owner))

    def session(self, workspace, provider, owner, model, policy):
        workspace = str(Path(workspace).resolve(strict=True))
        if not model or model == 'auto':
            raise AdmissionError('Explicit model required; no automatic model fallback')
        with self.transaction() as db:
            account = db.execute('SELECT * FROM accounts WHERE provider=? AND owner=?', (provider, owner)).fetchone()
            if not account:
                raise AdmissionError('Account must be registered explicitly')
            session = uuid.uuid4().hex
            db.execute('INSERT INTO sessions VALUES (?,?,?,?,?,?,?)',
                       (session, workspace, provider, owner, model, json.dumps(asdict(policy)), account['generation']))
        return session

    def admit(self, session, *, allow_unknown=False, required=(), max_age=120):
        with self.transaction() as db:
            s = db.execute('SELECT * FROM sessions WHERE id=?', (session,)).fetchone()
            if not s:
                raise AdmissionError('Unknown session')
            a = db.execute('SELECT * FROM accounts WHERE provider=? AND owner=?', (s['provider'], s['owner'])).fetchone()
            if a['generation'] != s['generation']:
                raise AdmissionError('Capabilities changed; create a reviewed session')
            if not set(required).issubset(json.loads(a['capabilities'])):
                raise AdmissionError('Required capability unavailable')
            if a['quota'] == 'denied':
                raise AdmissionError('Quota denied; pause, queue or export a safe checkpoint')
            stale = a['observed'] is None or time.time() - a['observed'] > max_age
            if (a['quota'] == 'unknown' or stale) and not allow_unknown:
                raise AdmissionError('Quota unknown or stale; explicit unknown-quota admission required')
            run = uuid.uuid4().hex
            try:
                db.execute('INSERT INTO runs VALUES (?,?,?,?,?,?,?,NULL)',
                           (run, session, s['provider'], s['owner'], 'reserved', 'local-only', time.time()))
            except sqlite3.IntegrityError:
                raise AdmissionError('Account locally leased; queue or wait for reconciliation') from None
        return run

    def transition(self, run, state, *, reason=None):
        edges = {'reserved': {'submitted', 'cancelled'}, 'submitted': {'approval', 'completed', 'outcome-unknown'},
                 'approval': {'submitted', 'completed', 'outcome-unknown'},
                 'outcome-unknown': set(), 'completed': set(), 'cancelled': set()}
        with self.transaction() as db:
            old = db.execute('SELECT state FROM runs WHERE id=?', (run,)).fetchone()
            if not old or state not in edges[old['state']]:
                raise AdmissionError('Invalid transition; unknown outcomes require explicit reconciliation')
            db.execute('UPDATE runs SET state=?, reason=? WHERE id=?', (state, reason, run))

    def submit(self, run, *, allow_unknown=False):
        """Revalidate after engine setup, atomically with the submitted journal."""
        with self.transaction() as db:
            r = db.execute('SELECT * FROM runs WHERE id=?', (run,)).fetchone()
            if not r or r['state'] != 'reserved':
                raise AdmissionError('Reservation no longer valid; no request submitted')
            s = db.execute('SELECT * FROM sessions WHERE id=?', (r['session'],)).fetchone()
            a = db.execute('SELECT * FROM accounts WHERE provider=? AND owner=?', (s['provider'], s['owner'])).fetchone()
            if a['generation'] != s['generation'] or 'native-policy' not in json.loads(a['capabilities']):
                raise AdmissionError('Capabilities changed during engine setup')
            if a['quota'] == 'denied':
                raise AdmissionError('Authoritative quota denied during engine setup')
            if (a['quota'] == 'unknown' or a['observed'] is None or time.time() - a['observed'] > 120) and not allow_unknown:
                raise AdmissionError('Quota unknown or stale during engine setup')
            db.execute("UPDATE runs SET state='submitted' WHERE id=?", (run,))

    def failed(self, run, *, submitted, closed):
        with self.transaction() as db:
            r = db.execute('SELECT state FROM runs WHERE id=?', (run,)).fetchone()
            if r and r['state'] in ('reserved', 'submitted', 'approval'):
                state = 'cancelled' if not submitted and closed else 'outcome-unknown'
                db.execute('UPDATE runs SET state=?,reason=? WHERE id=?',
                           (state, 'unsubmitted-and-closed' if state == 'cancelled' else 'provider-outcome-unverified', run))

    def reconcile(self, run, *, evidence, outcome):
        if not evidence or len(evidence) > 4096 or outcome not in ('completed', 'cancelled'):
            raise AdmissionError('Bounded explicit reconciliation evidence required')
        with self.transaction() as db:
            old = db.execute('SELECT state FROM runs WHERE id=?', (run,)).fetchone()
            if not old or old['state'] != 'outcome-unknown':
                raise AdmissionError('Only unknown outcomes can be reconciled')
            # Store evidence digest, not prompts, private payloads or credentials.
            db.execute('UPDATE runs SET state=?, reason=? WHERE id=?',
                       (outcome, 'reconciled:' + hashlib.sha256(evidence.encode()).hexdigest(), run))

    def recover(self):
        """Explicit recovery after verifying no native engine remains. Never replay."""
        with self.transaction() as db:
            db.execute("UPDATE runs SET state='outcome-unknown',reason='recovery-requires-reconciliation' "
                       "WHERE state IN ('submitted','approval')")
            # A reserved run was never sent by this contract.
            db.execute("UPDATE runs SET state='cancelled',reason='unsubmitted-reservation' WHERE state='reserved'")

    def checkpoint(self, run, *, summary, artifacts):
        if len(summary.encode()) > 64 * 1024 or len(artifacts) > 100:
            raise AdmissionError('Checkpoint too large; explicitly curate context')
        with self.transaction() as db:
            row = db.execute('SELECT runs.state,sessions.* FROM runs JOIN sessions ON runs.session=sessions.id '
                             'WHERE runs.id=?', (run,)).fetchone()
            if not row or row['state'] != 'completed':
                raise AdmissionError('Checkpoint requires a known completed run')
            files = []
            workspace = Path(row['workspace'])
            for name in artifacts:
                files.append({'path': name, 'sha256': artifact_hash(workspace, name)})
            checkpoint = {'version': 1, 'workspace': row['workspace'], 'summary': summary, 'artifacts': files,
                          'policy': json.loads(row['policy']), 'sourceProvider': row['provider'],
                          'processContinuity': False, 'reviewRequired': True}
            db.execute('UPDATE runs SET checkpoint=? WHERE id=?', (json.dumps(checkpoint), run))
        return checkpoint

    def handoff(self, checkpoint, session, *, reviewed=False):
        if not reviewed:
            raise AdmissionError('Checkpoint contents and permission differences require explicit review')
        if (not isinstance(checkpoint, dict) or not isinstance(checkpoint.get('summary'), str)
                or len(checkpoint['summary'].encode()) > 64 * 1024
                or not isinstance(checkpoint.get('artifacts'), list) or len(checkpoint['artifacts']) > 100):
            raise AdmissionError('Invalid or oversized checkpoint')
        with self.transaction() as db:
            s = db.execute('SELECT * FROM sessions WHERE id=?', (session,)).fetchone()
            if not s or checkpoint.get('version') != 1 or checkpoint.get('processContinuity') is not False:
                raise AdmissionError('Unsupported checkpoint')
            if checkpoint['workspace'] != s['workspace']:
                raise AdmissionError('Artifact transfer across workspaces requires explicit copying and review')
            if checkpoint['policy'] != json.loads(s['policy']):
                raise AdmissionError('Policy differs; prepare a separately reviewed checkpoint')
            for artifact in checkpoint['artifacts']:
                if artifact_hash(s['workspace'], artifact['path']) != artifact['sha256']:
                    raise AdmissionError('Artifact changed since checkpoint')
        return ('Reviewed checkpoint; verify current files and do not repeat completed effects. '
                'No live shell, REPL, approvals or provider session migrated.\n' + checkpoint['summary'])

    def status(self):
        with self.transaction() as db:
            accounts = [dict(a) for a in db.execute('SELECT provider,generation,quota,observed,version FROM accounts')]
            runs = [dict(r) for r in db.execute('SELECT id,state,created FROM runs')]
        return {'scope': 'local-only', 'globalCapacityGuaranteed': False, 'accounts': accounts, 'runs': runs}


async def execute(coordinator, session, adapter, prompt, *, allow_unknown=False):
    """One attempt. Persist submission before any effectful provider call."""
    if not isinstance(prompt, str) or len(prompt.encode()) > 64 * 1024:
        raise AdmissionError('Prompt too large or invalid; curate requirements explicitly')
    with coordinator.transaction() as db:
        s = db.execute('SELECT * FROM sessions WHERE id=?', (session,)).fetchone()
        if (not s or s['provider'] != adapter.provider or s['owner'] != adapter.owner
                or s['workspace'] != str(adapter.workspace) or s['model'] != adapter.model
                or json.loads(s['policy']) != asdict(adapter.policy)):
            raise AdmissionError('Adapter identity/model/workspace/policy differs from admitted session')
    adapter.validate_policy()
    coordinator.bind_home(adapter.home, adapter.workspace, adapter.provider, adapter.owner)
    adapter.home.mkdir(parents=True, exist_ok=True, mode=0o700)
    home_lock = (adapter.home / '.duocodex-engine.lock').open('a')
    try:
        fcntl.flock(home_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        home_lock.close()
        raise AdmissionError('Engine home is already in use') from None
    try:
        run = coordinator.admit(session, allow_unknown=allow_unknown, required=('native-policy',))
    except BaseException:
        home_lock.close()
        raise
    submitted, error = False, None
    try:
        await adapter.open()
        coordinator.submit(run, allow_unknown=allow_unknown)
        submitted = True
        result = await adapter.run(prompt)
        if not isinstance(result, dict) or result.get('status') != 'completed':
            raise AdmissionError('Adapter completion unverified; retain lease and reconcile; no replay')
    except BaseException as exception:
        error = exception
        if isinstance(exception, QuotaDenied):
            coordinator.deny(adapter.provider, adapter.owner)
    # Retain owner lease through engine cleanup, including setup/journal failures.
    try:
        await adapter.close()
    except BaseException as cleanup_error:
        coordinator.failed(run, submitted=submitted, closed=False)
        home_lock.close()
        raise AdmissionError('Engine cleanup unverified; lease retained; no replay') from cleanup_error
    home_lock.close()
    if error:
        coordinator.failed(run, submitted=submitted, closed=True)
        raise error
    coordinator.transition(run, 'completed')
    return run, result
