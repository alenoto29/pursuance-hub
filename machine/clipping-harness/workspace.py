"""Persistent local workspace data for tasks, calendar and agent messages."""
from datetime import datetime
import sqlite3
import subprocess
import uuid

from core import STATE


def connect():
    STATE.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(STATE / 'state.sqlite')
    db.row_factory = sqlite3.Row
    db.execute('''CREATE TABLE IF NOT EXISTS workspace_items (
        id TEXT PRIMARY KEY, kind TEXT NOT NULL, title TEXT NOT NULL, body TEXT NOT NULL DEFAULT '',
        status TEXT NOT NULL DEFAULT 'open', due_at TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL)''')
    db.execute('CREATE INDEX IF NOT EXISTS workspace_items_due ON workspace_items(kind,status,due_at)')
    db.execute('''CREATE TABLE IF NOT EXISTS local_jobs (
        id TEXT PRIMARY KEY, kind TEXT NOT NULL, title TEXT NOT NULL, status TEXT NOT NULL,
        detail TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL, updated_at TEXT NOT NULL)''')
    db.execute('''CREATE TABLE IF NOT EXISTS clip_metrics (
        run_id TEXT NOT NULL, clip_id TEXT NOT NULL, views INTEGER, qualified_views INTEGER,
        likes INTEGER, actual_payout REAL, updated_at TEXT NOT NULL, PRIMARY KEY(run_id,clip_id))''')
    return db


def now():
    return datetime.now().astimezone().isoformat(timespec='minutes')


def notify(title, message):
    def quote(value):
        return value.replace('\\', '\\\\').replace('"', '\\"').replace('\n', ' ')[:180]
    script = f'display notification "{quote(message)}" with title "{quote(title)}"'
    try:
        subprocess.run(['osascript', '-e', script], capture_output=True, timeout=5, check=False)
    except (OSError, subprocess.TimeoutExpired):
        pass


def add(kind, title, body='', due_at=''):
    if kind not in ('todo', 'event', 'message'):
        raise ValueError('Unsupported workspace item')
    title, body, due_at = title.strip(), body.strip(), due_at.strip()
    if not title or len(title) > 180 or len(body) > 4000 or len(due_at) > 40:
        raise ValueError('Invalid title, message or date')
    if kind == 'event' and due_at:
        datetime.fromisoformat(due_at)
    stamp = now()
    item_id = uuid.uuid4().hex[:12]
    with connect() as db:
        db.execute('INSERT INTO workspace_items VALUES (?,?,?,?,?,?,?,?)',
                   (item_id, kind, title, body, 'open', due_at, stamp, stamp))
    return item_id


def update_status(item_id, status):
    if status not in ('open', 'done', 'approved', 'rejected'):
        raise ValueError('Invalid status')
    with connect() as db:
        changed = db.execute('UPDATE workspace_items SET status=?,updated_at=? WHERE id=? AND kind IN (\'todo\',\'event\',\'approval\')',
                             (status, now(), item_id)).rowcount
    if not changed:
        raise ValueError('Workspace item not found')


def items(kind, limit=100):
    with connect() as db:
        return [dict(row) for row in db.execute(
            'SELECT * FROM workspace_items WHERE kind=? ORDER BY CASE WHEN due_at=\'\' THEN 1 ELSE 0 END,due_at ASC,created_at DESC LIMIT ?',
            (kind, limit))]


def all_items(limit=100):
    with connect() as db:
        return [dict(row) for row in db.execute(
            'SELECT * FROM workspace_items WHERE kind IN (\'agent\',\'error\',\'approval\',\'message\') ORDER BY created_at DESC LIMIT ?',
            (limit,))]


def ensure_daily_plan(day=None):
    day = day or datetime.now().astimezone().date().isoformat()
    defaults = [
        ('Verificare brief e sorgente autorizzata', 'Gate: nessuna sorgente viene processata senza autorizzazione esplicita.'),
        ('Selezionare momenti candidati nelle durate 15/20/30/60 s', 'Il modello propone la scena; il validatore controlla la durata.'),
        ('Generare anteprime verticali con sottotitoli', '1080×1920, hook iniziale, significato e audio da verificare.'),
        ('Revisionare le clip e annotare correzioni', 'La revisione umana resta necessaria prima dell’export.'),
        ('Esportare solo clip approvate e registrare risultati', 'Pubblicazione e invio alla campagna restano azioni manuali.'),
    ]
    with connect() as db:
        count = db.execute("SELECT COUNT(*) FROM workspace_items WHERE kind='todo' AND due_at LIKE ?", (day+'%',)).fetchone()[0]
        if count == 0:
            for title, body in defaults:
                add_id = uuid.uuid4().hex[:12]
                stamp = now()
                db.execute('INSERT INTO workspace_items VALUES (?,?,?,?,?,?,?,?)',
                           (add_id, 'todo', title, body, 'open', day, stamp, stamp))


def log_agent(title, body='', kind='agent'):
    if kind not in ('agent', 'error', 'approval'):
        raise ValueError('Invalid agent message kind')
    stamp = now()
    item_id = uuid.uuid4().hex[:12]
    status = 'open' if kind == 'approval' else 'logged'
    with connect() as db:
        db.execute('INSERT INTO workspace_items VALUES (?,?,?,?,?,?,?,?)',
                   (item_id, kind, title[:180], body[:4000], status, stamp, stamp, stamp))
    if kind in ('approval', 'error'):
        notify('Clipping: ' + ('approvazione richiesta' if kind == 'approval' else 'errore'), title)
    return item_id


def enqueue_campaign(campaign_id):
    if campaign_id != 'love-and-justice-ep1':
        raise ValueError('Unknown local campaign')
    stamp = now()
    with connect() as db:
        active = db.execute("SELECT id FROM local_jobs WHERE kind='campaign' AND status IN ('queued','running') LIMIT 1").fetchone()
        if active:
            raise ValueError('A campaign job is already queued or running')
        item_id = uuid.uuid4().hex[:12]
        db.execute('INSERT INTO local_jobs VALUES (?,?,?,?,?,?,?)',
                   (item_id, 'campaign', campaign_id, 'queued', '', stamp, stamp))
    return item_id


def jobs(limit=50):
    with connect() as db:
        return [dict(row) for row in db.execute('SELECT * FROM local_jobs ORDER BY created_at DESC LIMIT ?', (limit,))]


def daily_job_exists(campaign_id):
    with connect() as db:
        return db.execute("SELECT 1 FROM local_jobs WHERE kind='campaign' AND title=? AND status IN ('queued','running','review','done') AND substr(created_at,1,10)=? LIMIT 1",
                          (campaign_id,datetime.now().astimezone().date().isoformat())).fetchone() is not None


def clip_metrics(run_id, clip_id):
    from core import read_json, run_dir
    directory = run_dir(run_id)
    selection = read_json(directory/'selection.json')
    if not any(clip['id'] == clip_id for clip in selection['clips']):
        raise ValueError('Clip not found in this run')
    with connect() as db:
        row = db.execute('SELECT * FROM clip_metrics WHERE run_id=? AND clip_id=?', (run_id,clip_id)).fetchone()
        return dict(row) if row else {}


def save_clip_metrics(run_id, clip_id, fields):
    from core import numeric, read_json, run_dir
    directory = run_dir(run_id)
    selection = read_json(directory/'selection.json')
    if not any(clip['id'] == clip_id for clip in selection['clips']):
        raise ValueError('Clip not found in this run')
    values = {}
    for key in ('views','qualified_views','likes'):
        raw = fields.get(key, '').strip()
        if raw == '':
            values[key] = None
        elif not raw.isdigit() or len(raw) > 12:
            raise ValueError('Views and likes must be non-negative whole numbers')
        else:
            values[key] = int(raw)
    raw = fields.get('actual_payout','').strip()
    if raw == '':
        values['actual_payout'] = None
    else:
        try:
            amount = float(raw)
        except ValueError as error:
            raise ValueError('Payout must be a non-negative amount') from error
        if not numeric(amount) or amount < 0 or amount > 1000000:
            raise ValueError('Payout must be a non-negative amount')
        values['actual_payout'] = amount
    stamp = now()
    with connect() as db:
        db.execute('''INSERT INTO clip_metrics VALUES (?,?,?,?,?,?,?)
            ON CONFLICT(run_id,clip_id) DO UPDATE SET views=excluded.views,qualified_views=excluded.qualified_views,
            likes=excluded.likes,actual_payout=excluded.actual_payout,updated_at=excluded.updated_at''',
            (run_id,clip_id,values['views'],values['qualified_views'],values['likes'],values['actual_payout'],stamp))


def next_job():
    with connect() as db:
        row = db.execute("SELECT * FROM local_jobs WHERE status='queued' ORDER BY created_at LIMIT 1").fetchone()
        if row is None:
            return None
        db.execute("UPDATE local_jobs SET status='running',updated_at=? WHERE id=? AND status='queued'", (now(),row['id']))
        return dict(row)


def recover_interrupted_jobs():
    with connect() as db:
        return db.execute("UPDATE local_jobs SET status='queued',detail='Ripresa da checkpoint dopo interruzione del worker',updated_at=? WHERE status='running'",
                          (now(),)).rowcount


def finish_job(job_id, status, detail=''):
    if status not in ('review','done','error'):
        raise ValueError('Invalid local job status')
    with connect() as db:
        changed = db.execute('UPDATE local_jobs SET status=?,detail=?,updated_at=? WHERE id=? AND status=\'running\'',
                             (status,detail[:4000],now(),job_id)).rowcount
    if not changed:
        raise ValueError('Running local job not found')
    title = 'Video pronto per revisione' if status=='review' else ('Job completato senza clip candidate' if status=='done' else 'Task video non riuscito')
    log_agent(title,detail,kind='error' if status=='error' else 'agent')
    if status == 'review':
        notify('Clipping: anteprime pronte', 'Apri la dashboard per revisionare le clip')
