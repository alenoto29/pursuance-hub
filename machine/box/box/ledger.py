"""SQLite ledger: first piece of the machine's shared DB.

The box owns only `jobs`, `box_cache`, `box_cooldown`. `jobs` never holds prompt or answer text,
only hashes, labels and numbers; contents live at most in `box_cache`, which can be emptied.
"""
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
  id INTEGER PRIMARY KEY,
  run_id TEXT NOT NULL,
  attempt INTEGER NOT NULL,
  created_at TEXT NOT NULL,
  class TEXT, tier TEXT, provider TEXT, account TEXT, model TEXT,
  status TEXT NOT NULL,
  tokens_in INTEGER NOT NULL DEFAULT 0,
  tokens_out INTEGER NOT NULL DEFAULT 0,
  duration_ms INTEGER NOT NULL DEFAULT 0,
  error_reason TEXT, error TEXT,
  prompt_hash TEXT
);
CREATE INDEX IF NOT EXISTS jobs_created ON jobs(created_at);
CREATE TABLE IF NOT EXISTS box_cache (
  key TEXT PRIMARY KEY,
  class TEXT, tier TEXT, provider TEXT,
  output TEXT NOT NULL,
  created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS box_cooldown (
  account TEXT PRIMARY KEY,
  until REAL NOT NULL DEFAULT 0,
  quota TEXT,
  quota_at REAL
);
"""

STATUSES = ('ok', 'rejected', 'error', 'cached', 'budget', 'skipped')


def iso(ts):
    return datetime.fromtimestamp(ts, timezone.utc).isoformat(timespec='seconds')


class Ledger:
    def __init__(self, path, clock):
        self.clock = clock
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(path))
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.executescript(SCHEMA)

    def close(self):
        self.db.close()

    # ---- jobs ----
    def record(self, run_id, attempt, status, cls=None, tier=None, provider=None, account=None, model=None,
               tokens_in=0, tokens_out=0, duration_ms=0, error_reason=None, error=None, prompt_hash=None):
        if status not in STATUSES:
            raise ValueError(f'ledger: stato {status!r} non valido')
        self.db.execute(
            'INSERT INTO jobs (run_id, attempt, created_at, class, tier, provider, account, model, status,'
            ' tokens_in, tokens_out, duration_ms, error_reason, error, prompt_hash)'
            ' VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
            (run_id, attempt, iso(self.clock()), cls, tier, provider, account, model, status,
             int(tokens_in or 0), int(tokens_out or 0), int(duration_ms or 0), error_reason,
             (str(error)[:500] if error else None), prompt_hash))
        self.db.commit()

    def rows(self, run_id=None):
        q, args = 'SELECT * FROM jobs', ()
        if run_id:
            q, args = q + ' WHERE run_id = ?', (run_id,)
        cur = self.db.execute(q + ' ORDER BY id', args)
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]

    def t4_calls_since(self, since_ts):
        return self.db.execute(
            "SELECT COUNT(*) FROM jobs WHERE tier = 'T4' AND status IN ('ok','rejected','error') AND created_at >= ?",
            (iso(since_ts),)).fetchone()[0]

    def usage_since(self, since_ts):
        """-> [(tier, provider, account, calls, tokens_in, tokens_out)] for real attempts since a timestamp."""
        return self.db.execute(
            "SELECT tier, provider, COALESCE(account,''), COUNT(*), SUM(tokens_in), SUM(tokens_out) FROM jobs"
            " WHERE created_at >= ? AND status IN ('ok','rejected','error')"
            " GROUP BY tier, provider, account ORDER BY tier, provider, account",
            (iso(since_ts),)).fetchall()

    def min_recent_tokens_in(self, tier, n=5):
        """Smallest tokens_in among the last n real calls of a tier: a measured floor for the CLI's fixed prompt."""
        r = self.db.execute(
            "SELECT MIN(tokens_in) FROM (SELECT tokens_in FROM jobs WHERE tier = ? AND status IN ('ok','rejected')"
            " AND tokens_in > 0 ORDER BY id DESC LIMIT ?)", (tier, n)).fetchone()
        return r[0] or 0

    # ---- cache ----
    def cache_get(self, key, ttl_s):
        r = self.db.execute('SELECT output, tier, provider, created_at FROM box_cache WHERE key = ?', (key,)).fetchone()
        if not r or self.clock() - r[3] > ttl_s:
            return None
        return {'output': r[0], 'tier': r[1], 'provider': r[2]}

    def cache_put(self, key, cls, tier, provider, output):
        self.db.execute('INSERT OR REPLACE INTO box_cache (key, class, tier, provider, output, created_at)'
                        ' VALUES (?,?,?,?,?,?)', (key, cls, tier, provider, output, self.clock()))
        self.db.commit()

    # ---- cooldown + observed quota (store for CredPool) ----
    def get_cooldowns(self):
        return {a: u for a, u in self.db.execute('SELECT account, until FROM box_cooldown WHERE until > 0')}

    def set_cooldown(self, account, until):
        self.db.execute('INSERT INTO box_cooldown (account, until) VALUES (?, ?)'
                        ' ON CONFLICT(account) DO UPDATE SET until = excluded.until', (account, until))
        self.db.commit()

    def set_quota(self, account, quota):
        self.db.execute('INSERT INTO box_cooldown (account, quota, quota_at) VALUES (?, ?, ?)'
                        ' ON CONFLICT(account) DO UPDATE SET quota = excluded.quota, quota_at = excluded.quota_at',
                        (account, json.dumps(quota, sort_keys=True), self.clock()))
        self.db.commit()

    def get_quota(self, account):
        r = self.db.execute('SELECT quota, quota_at FROM box_cooldown WHERE account = ?', (account,)).fetchone()
        if not r or not r[0]:
            return None
        return {'quota': json.loads(r[0]), 'observed_at': r[1]}
