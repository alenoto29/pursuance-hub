CREATE TABLE operational_task(
 id TEXT PRIMARY KEY, request_id TEXT NOT NULL UNIQUE, payload TEXT NOT NULL,
 conversation_id TEXT NOT NULL REFERENCES conversation(id),
 council_id TEXT NOT NULL REFERENCES council(id), minutes_id TEXT NOT NULL REFERENCES secretary_document(id),
 specification TEXT NOT NULL, action_hash TEXT NOT NULL, inputs TEXT NOT NULL,
 content_sha256 TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE task_approval(
 task_id TEXT PRIMARY KEY REFERENCES operational_task(id), action_hash TEXT NOT NULL,
 decision TEXT NOT NULL CHECK(decision IN ('pending','approved','denied')), decided_at TEXT
);
CREATE TABLE task_run(
 id TEXT PRIMARY KEY, task_id TEXT NOT NULL UNIQUE REFERENCES operational_task(id),
 state TEXT NOT NULL CHECK(state IN ('waiting_for_approval','queued','running','cancel_requested','completed','failed','cancelled','needs_reconciliation')),
 error TEXT, started_at TEXT, finished_at TEXT
);
CREATE TABLE task_artifact(
 id TEXT PRIMARY KEY, task_id TEXT NOT NULL UNIQUE REFERENCES operational_task(id),
 run_id TEXT NOT NULL UNIQUE REFERENCES task_run(id), action_hash TEXT NOT NULL,
 filename TEXT NOT NULL, content TEXT NOT NULL, sha256 TEXT NOT NULL,
 byte_length INTEGER NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE task_event(
 seq INTEGER PRIMARY KEY AUTOINCREMENT, task_id TEXT NOT NULL REFERENCES operational_task(id),
 kind TEXT NOT NULL, data TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TRIGGER task_immutable BEFORE UPDATE ON operational_task
BEGIN SELECT RAISE(ABORT,'immutable task'); END;
CREATE TRIGGER task_artifact_immutable BEFORE UPDATE ON task_artifact
BEGIN SELECT RAISE(ABORT,'immutable artifact'); END;
PRAGMA user_version=9;
