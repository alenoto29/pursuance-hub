CREATE TABLE conversation_summary(
 id TEXT PRIMARY KEY, request_id TEXT NOT NULL UNIQUE,
 conversation_id TEXT NOT NULL REFERENCES conversation(id),
 version INTEGER NOT NULL, scope TEXT NOT NULL, payload TEXT NOT NULL,
 created_at TEXT NOT NULL, UNIQUE(conversation_id,version)
);
CREATE TRIGGER summary_immutable BEFORE UPDATE ON conversation_summary
BEGIN SELECT RAISE(ABORT,'immutable summary'); END;
PRAGMA user_version=6;
