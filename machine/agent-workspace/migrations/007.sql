CREATE TABLE inbox_item(
 id TEXT PRIMARY KEY, request_id TEXT NOT NULL UNIQUE, payload TEXT NOT NULL,
 source_message_id TEXT NOT NULL REFERENCES message(id),
 kind TEXT NOT NULL CHECK(kind IN ('decision','pending')),
 text TEXT NOT NULL, state TEXT NOT NULL DEFAULT 'proposed' CHECK(state IN ('proposed','confirmed','completed')),
 due_at TEXT, timezone TEXT, version INTEGER NOT NULL DEFAULT 1,
 created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
PRAGMA user_version=7;
