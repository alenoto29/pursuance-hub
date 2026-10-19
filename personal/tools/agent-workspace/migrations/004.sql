CREATE TABLE shared_excerpt(
 id TEXT PRIMARY KEY, request_id TEXT NOT NULL UNIQUE, payload TEXT NOT NULL,
 source_message_id TEXT NOT NULL REFERENCES message(id), excerpt TEXT NOT NULL,
 destination_kind TEXT NOT NULL CHECK(destination_kind IN ('group','project')),
 destination_id TEXT NOT NULL, preview TEXT NOT NULL,
 state TEXT NOT NULL CHECK(state IN ('preview','confirmed','revoked')),
 created_at TEXT NOT NULL, confirmed_at TEXT
);
CREATE TRIGGER excerpt_content_immutable BEFORE UPDATE OF request_id,payload,source_message_id,excerpt,destination_kind,destination_id,preview ON shared_excerpt
BEGIN SELECT RAISE(ABORT,'immutable excerpt'); END;
PRAGMA user_version=4;
