"""
Import Screaming Frog CSV exports into SQLite.

Usage: python3 scripts/04_sf_import.py export/sf/2026-05-26/
"""
import csv
import sqlite3
import sys
from pathlib import Path

from _sf_lib import canonicalize, is_papernest, parse_bool, parse_int

SCHEMA = """
CREATE TABLE pages (
  url TEXT PRIMARY KEY,
  url_raw TEXT NOT NULL,
  content_type TEXT,
  status_code INTEGER,
  indexability TEXT,
  title TEXT,
  h1 TEXT,
  word_count INTEGER,
  crawl_depth INTEGER,
  inlinks INTEGER,
  unique_inlinks INTEGER,
  outlinks INTEGER,
  unique_outlinks INTEGER,
  external_outlinks INTEGER,
  is_papernest INTEGER NOT NULL
);
CREATE INDEX idx_pages_status ON pages(status_code);
CREATE INDEX idx_pages_is_papernest ON pages(is_papernest);

CREATE TABLE inlinks (
  source TEXT NOT NULL,
  target TEXT NOT NULL,
  source_raw TEXT NOT NULL,
  target_raw TEXT NOT NULL,
  type TEXT,
  anchor TEXT,
  alt_text TEXT,
  status_code INTEGER,
  follow INTEGER,
  link_position TEXT,
  link_path TEXT
);
CREATE INDEX idx_inlinks_source ON inlinks(source);
CREATE INDEX idx_inlinks_target ON inlinks(target);
CREATE INDEX idx_inlinks_source_target ON inlinks(source, target);

CREATE TABLE outlinks (
  source TEXT NOT NULL,
  target TEXT NOT NULL,
  source_raw TEXT NOT NULL,
  target_raw TEXT NOT NULL,
  type TEXT,
  anchor TEXT,
  alt_text TEXT,
  status_code INTEGER,
  follow INTEGER,
  link_position TEXT,
  link_path TEXT
);
CREATE INDEX idx_outlinks_source ON outlinks(source);
CREATE INDEX idx_outlinks_target ON outlinks(target);

CREATE TABLE external (
  url TEXT PRIMARY KEY,
  content_type TEXT,
  status_code INTEGER,
  inlinks INTEGER
);
"""


def import_pages(conn, path):
    rows = []
    with open(path, encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            url_raw = row['Address']
            url = canonicalize(url_raw)
            rows.append((
                url,
                url_raw,
                row.get('Content Type') or None,
                parse_int(row.get('Status Code', '')),
                row.get('Indexability') or None,
                row.get('Title 1') or None,
                row.get('H1-1') or None,
                parse_int(row.get('Word Count', '')),
                parse_int(row.get('Crawl Depth', '')),
                parse_int(row.get('Inlinks', '')),
                parse_int(row.get('Unique Inlinks', '')),
                parse_int(row.get('Outlinks', '')),
                parse_int(row.get('Unique Outlinks', '')),
                parse_int(row.get('External Outlinks', '')),
                1 if is_papernest(url) else 0,
            ))
    conn.executemany(
        'INSERT OR REPLACE INTO pages VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
        rows,
    )
    return len(rows)


def import_inlinks(conn, path):
    # Columns by position (has unnamed col at [3]):
    # [0]=Type [1]=Source [2]=Destination [3]=SKIP [4]=Size [5]=Alt Text
    # [6]=Anchor [7]=Status Code [8]=Status [9]=Follow [10]=Target
    # [11]=Rel [12]=Path Type [13]=Link Path [14]=Link Position [15]=Link Origin
    rows = []
    with open(path, encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        next(reader)  # skip header
        for i, cols in enumerate(reader):
            try:
                src_raw = cols[1]
                tgt_raw = cols[2]
                rows.append((
                    canonicalize(src_raw),
                    canonicalize(tgt_raw),
                    src_raw,
                    tgt_raw,
                    cols[0] or None,
                    cols[6] or None,
                    cols[5] or None,
                    parse_int(cols[7]),
                    parse_bool(cols[9]),
                    cols[14] if len(cols) > 14 else None,
                    cols[13] if len(cols) > 13 else None,
                ))
            except IndexError:
                print(f'[inlinks] skip malformed row {i+2}: {cols}', file=sys.stderr)
    conn.executemany(
        'INSERT INTO inlinks VALUES (?,?,?,?,?,?,?,?,?,?,?)',
        rows,
    )
    return len(rows)


def import_outlinks(conn, path):
    # Columns by position:
    # [0]=Type [1]=Source [2]=Destination [3]=Size [4]=Alt Text [5]=Anchor
    # [6]=Status Code [7]=Status [8]=Follow [9]=Target [10]=Rel
    # [11]=Path Type [12]=Link Path [13]=Link Position [14]=Link Origin
    rows = []
    with open(path, encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        next(reader)  # skip header
        for i, cols in enumerate(reader):
            try:
                src_raw = cols[1]
                tgt_raw = cols[2]
                rows.append((
                    canonicalize(src_raw),
                    canonicalize(tgt_raw),
                    src_raw,
                    tgt_raw,
                    cols[0] or None,
                    cols[5] or None,
                    cols[4] or None,
                    parse_int(cols[6]),
                    parse_bool(cols[8]),
                    cols[13] if len(cols) > 13 else None,
                    cols[12] if len(cols) > 12 else None,
                ))
            except IndexError:
                print(f'[outlinks] skip malformed row {i+2}: {cols}', file=sys.stderr)
    conn.executemany(
        'INSERT INTO outlinks VALUES (?,?,?,?,?,?,?,?,?,?,?)',
        rows,
    )
    return len(rows)


def import_external(conn, path):
    rows = []
    with open(path, encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            url = row['Address']
            rows.append((
                url,
                row.get('Content Type') or None,
                parse_int(row.get('Status Code', '')),
                parse_int(row.get('Inlinks', '')),
            ))
    conn.executemany(
        'INSERT OR REPLACE INTO external VALUES (?,?,?,?)',
        rows,
    )
    return len(rows)


def main():
    if len(sys.argv) < 2:
        print('Usage: python3 04_sf_import.py <export_dir>')
        sys.exit(1)

    export_dir = Path(sys.argv[1])
    db_path = export_dir / 'sf.db'

    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA)

    print('Importing pages...')
    n_pages = import_pages(conn, export_dir / 'internal_all.csv')
    print(f'  {n_pages} pages')

    print('Importing inlinks...')
    n_inlinks = import_inlinks(conn, export_dir / 'all_inlinks.csv')
    print(f'  {n_inlinks} inlinks')

    print('Importing outlinks...')
    n_outlinks = import_outlinks(conn, export_dir / 'all_outlinks.csv')
    print(f'  {n_outlinks} outlinks')

    print('Importing external...')
    n_external = import_external(conn, export_dir / 'external_all.csv')
    print(f'  {n_external} external')

    conn.commit()

    # Acceptance tests
    # Note: spec used `wc -l` counts; real logical rows differ due to quoted newlines in CSV.
    # Real logical rows: pages=1054, outlinks=109980 (verified via csv.DictReader/reader).
    cur = conn.cursor()
    assert n_pages == 1054, f'pages: expected 1054, got {n_pages}'
    assert n_inlinks == 87450, f'inlinks: expected 87450, got {n_inlinks}'
    assert n_outlinks == 109980, f'outlinks: expected 109980, got {n_outlinks}'
    assert n_external == 2446, f'external: expected 2446, got {n_external}'

    ppn_count = cur.execute('SELECT COUNT(*) FROM pages WHERE is_papernest=1').fetchone()[0]
    assert 1000 <= ppn_count <= 1057, f'is_papernest pages: {ppn_count} not in [1000,1057]'

    ppn_inlinks = cur.execute(
        "SELECT COUNT(*) FROM inlinks WHERE source LIKE 'https://www.papernest.it/%'"
    ).fetchone()[0]
    assert ppn_inlinks > 80000, f'papernest inlinks: {ppn_inlinks} not > 80000'

    conn.close()
    print(f'\nAll acceptance tests passed.')
    print(f'sf.db written to: {db_path}')


if __name__ == '__main__':
    main()
