"""8.2: daily coherent backup with inventory, verified mirror copy, retention and a readable export.
Never starts the service or a run. Prints only paths, counts and hashes, never message content."""
import hashlib
import json
import os
import re
import shutil
import tempfile
from contextlib import closing
from datetime import datetime
from pathlib import Path

import store

PATTERN = re.compile(r'^studio-(\d{8}T\d{6})\.sqlite3$')
SKIP_TABLES = {'owner_session', 'sqlite_sequence'}


def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            digest.update(chunk)
    return digest.hexdigest()


def inventory(db_path):
    with closing(store.connect(db_path)) as db:
        tables = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
        artifacts = []
        for r in db.execute('SELECT id,task_id,filename,content,sha256,byte_length FROM task_artifact ORDER BY created_at'):
            data = r['content'].encode()
            if hashlib.sha256(data).hexdigest() != r['sha256'] or len(data) != r['byte_length']:
                raise ValueError(f'Artifact {r["id"]} does not match its recorded hash')
            artifacts.append({'id': r['id'], 'task_id': r['task_id'], 'filename': r['filename'],
                              'sha256': r['sha256'], 'bytes': r['byte_length']})
        return {'schema': db.execute('PRAGMA user_version').fetchone()[0],
                'counts': {t: db.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0] for t in tables if t not in SKIP_TABLES},
                'task_artifacts': artifacts,
                'note': 'Council artifacts, secretary documents and messages are rows inside the SQLite file.'}


def backups(directory):
    directory = Path(directory)
    return sorted(p for p in directory.iterdir() if PATTERN.match(p.name)) if directory.is_dir() else []


def prune(directory, keep):
    removed = []
    for old in backups(directory)[:-keep] if keep > 0 else []:
        old.unlink()
        old.with_suffix('.json').unlink(missing_ok=True)
        removed.append(old.name)
    return removed


def copy_verified(source, directory):
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    target = directory / source.name
    fd, tmp = tempfile.mkstemp(dir=directory, prefix='.partial-')
    os.close(fd)
    try:
        shutil.copyfile(source, tmp)
        os.chmod(tmp, 0o600)
        if sha256(tmp) != sha256(source):
            raise ValueError(f'Mirror copy of {source.name} differs')
        os.replace(tmp, target)
    finally:
        Path(tmp).unlink(missing_ok=True)
    return target


def daily(data_dir, destination, mirror=None, keep=14, force=False, clock=datetime.now):
    destination = Path(destination)
    stamp = clock()
    today = stamp.strftime('%Y%m%d')
    existing = [p for p in backups(destination) if p.name[7:15] == today]
    if existing and not force:
        print(f'Backup di oggi già presente: {existing[-1].name}. Nessuna nuova copia.')
        result = {'created': None, 'latest': existing[-1]}
    else:
        target = destination / f'studio-{stamp.strftime("%Y%m%dT%H%M%S")}.sqlite3'
        store.backup(Path(data_dir) / 'workspace.sqlite3', target)
        info = inventory(target) | {'file': target.name, 'sha256': sha256(target), 'bytes': target.stat().st_size,
                                     'source': str(Path(data_dir).resolve()), 'created_local': stamp.isoformat()}
        sidecar = target.with_suffix('.json')
        sidecar.write_text(json.dumps(info, indent=2, ensure_ascii=False) + '\n')
        sidecar.chmod(0o600)
        print(f'Backup {target.name}: schema {info["schema"]}, {info["bytes"]} byte, sha256 {info["sha256"]}, '
              f'{len(info["task_artifacts"])} artefatti task verificati.')
        result = {'created': target, 'latest': target}
    if mirror:
        mirror = Path(mirror)
        for item in backups(destination)[-keep:]:
            # Never re-read existing mirror copies: iCloud evicts them (dataless) and a background
            # read fails with EDEADLK. New copies are still verified by SHA256 in copy_verified.
            existing = mirror / item.name
            if not existing.exists() or existing.stat().st_size != item.stat().st_size:
                copy_verified(item, mirror)
                if item.with_suffix('.json').exists():
                    copy_verified(item.with_suffix('.json'), mirror)
        result['mirror_removed'] = prune(mirror, keep)
        print(f'Copia verificata in {mirror}: {len(backups(mirror))} backup.')
    result['removed'] = prune(destination, keep)
    if result['removed']:
        print(f'Retention {keep}: rimossi {len(result["removed"])} backup locali.')
    return result


def slug(text):
    return re.sub(r'[^A-Za-z0-9]+', '-', text).strip('-')[:40] or 'x'


def export(source_db, destination):
    """Readable export from a coherent snapshot: Markdown conversations/documents, task artifact files, JSON tables."""
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False, mode=0o700)
    files = {}

    def write(rel, text):
        path = destination / rel
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        path.write_text(text)
        path.chmod(0o600)
        files[rel] = sha256(path)

    with tempfile.TemporaryDirectory() as tmp:
        snapshot = Path(tmp) / 'snapshot.sqlite3'
        store.backup(source_db, snapshot)
        info = inventory(snapshot)
        with closing(store.connect(snapshot)) as db:
            names = {r['id']: r['name'] for r in db.execute('SELECT id,name FROM worker')}
            for c in db.execute('SELECT id,name,kind,coordinator FROM conversation ORDER BY rowid').fetchall():
                members = [names.get(r[0], r[0]) for r in db.execute('SELECT worker_id FROM membership WHERE conversation_id=?', (c['id'],))]
                lines = [f'# {c["name"]}', '', f'- id: `{c["id"]}`', f'- tipo: {c["kind"]}',
                         f'- coordinatore: {names.get(c["coordinator"], c["coordinator"])}', f'- membri: {", ".join(members)}', '']
                for m in db.execute('SELECT id,author,text,mode,reply_to,created_at FROM message WHERE conversation_id=? ORDER BY seq', (c['id'],)):
                    who = names.get(m['author'], m['author']) if m['author'] else 'Owner'
                    reply = f' · risposta a `{m["reply_to"]}`' if m['reply_to'] else ''
                    lines += [f'## {who} · {m["created_at"]} · {m["mode"]}{reply}', f'<!-- {m["id"]} -->', '', m['text'], '']
                write(f'conversations/{slug(c["name"])}-{c["id"][:8]}.md', '\n'.join(lines))
            for d in db.execute('SELECT id,kind,council_id,created_at,document FROM secretary_document ORDER BY created_at'):
                write(f'secretary/{d["kind"]}-{d["id"][:8]}.json', json.dumps(dict(d), indent=2, ensure_ascii=False) + '\n')
            for a in db.execute('SELECT filename,content FROM task_artifact ORDER BY created_at'):
                write(f'artifacts/{Path(a["filename"]).name}', a['content'])
            for (table,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall():
                if table not in SKIP_TABLES:
                    rows = [dict(r) for r in db.execute(f'SELECT * FROM "{table}"')]
                    write(f'tables/{table}.json', json.dumps(rows, indent=1, ensure_ascii=False) + '\n')
    manifest = info | {'source': str(Path(source_db).resolve()), 'excluded': sorted(SKIP_TABLES), 'files': files}
    write('manifest.json', json.dumps(manifest, indent=2, ensure_ascii=False) + '\n')
    print(f'Export in {destination}: {len(files)} file, schema {info["schema"]}. Contiene dati privati: non sincronizzare con git.')
    return manifest
