CREATE TABLE secretary_document(
 id TEXT PRIMARY KEY, request_id TEXT NOT NULL UNIQUE, payload TEXT NOT NULL,
 kind TEXT NOT NULL CHECK(kind IN ('preparation','minutes')),
 council_id TEXT REFERENCES council(id), scope TEXT NOT NULL,
 document TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TRIGGER secretary_document_immutable BEFORE UPDATE ON secretary_document
BEGIN SELECT RAISE(ABORT,'immutable secretary document'); END;
PRAGMA user_version=8;
