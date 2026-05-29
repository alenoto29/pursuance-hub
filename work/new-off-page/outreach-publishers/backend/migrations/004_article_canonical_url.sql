-- Migration 004: add url_canonical column for dedup across protocol/www/query-string variants.
-- Existing rows keep url_canonical NULL; backfill via tools/backfill_article_canonical.py.
-- New inserts (articles.py add_articles) populate it.

ALTER TABLE articles ADD COLUMN url_canonical TEXT;

CREATE UNIQUE INDEX IF NOT EXISTS idx_articles_url_canonical
    ON articles(url_canonical) WHERE url_canonical IS NOT NULL;

INSERT INTO schema_version (version, description) VALUES (4, 'add url_canonical column + partial unique index');
