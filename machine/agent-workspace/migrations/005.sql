CREATE TABLE memory(
 id TEXT PRIMARY KEY, request_id TEXT NOT NULL UNIQUE, payload TEXT NOT NULL,
 conversation_id TEXT NOT NULL REFERENCES conversation(id),
 source_message_id TEXT NOT NULL REFERENCES message(id),
 active_version INTEGER NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE memory_revision(
 memory_id TEXT NOT NULL REFERENCES memory(id), version INTEGER NOT NULL,
 text TEXT NOT NULL, state TEXT NOT NULL CHECK(state IN ('draft','confirmed','deleted')),
 created_at TEXT NOT NULL, PRIMARY KEY(memory_id,version)
);
CREATE TRIGGER memory_revision_immutable BEFORE UPDATE ON memory_revision
BEGIN SELECT RAISE(ABORT,'immutable memory revision'); END;
CREATE TABLE memory_exclusion(
 memory_id TEXT NOT NULL REFERENCES memory(id), version INTEGER NOT NULL,
 first_seq INTEGER NOT NULL, last_seq INTEGER NOT NULL,
 PRIMARY KEY(memory_id,version)
);
CREATE TABLE memory_scope(
 conversation_id TEXT PRIMARY KEY REFERENCES conversation(id), generation INTEGER NOT NULL
);
PRAGMA user_version=5;
