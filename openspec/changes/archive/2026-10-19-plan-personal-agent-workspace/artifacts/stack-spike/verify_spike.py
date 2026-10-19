"""Exercise the browser -> HTTP -> SQLite path and process restart with fixture data."""
import json
import sqlite3
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

BASE = Path(__file__).resolve().parent
OUT = BASE / 'qa'
OUT.mkdir(exist_ok=True)


def start(database):
    process = subprocess.Popen(
        [str(BASE / '.venv/bin/python'), str(BASE / 'app.py'), '--port', '0', '--db', str(database)],
        stdout=subprocess.PIPE, stderr=(OUT / 'server.log').open('a'), text=True,
    )
    line = process.stdout.readline()
    if not line:
        process.wait(timeout=5)
        raise RuntimeError('Server failed to start; see qa/server.log')
    return process, f"http://127.0.0.1:{json.loads(line)['port']}"


def stop(process):
    process.terminate()
    process.wait(timeout=5)


def main():
    checks, errors = [], []
    with tempfile.TemporaryDirectory(prefix='persistence-', dir=OUT) as temporary:
        database = Path(temporary) / 'notes.sqlite3'
        process, address = start(database)
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(
                    executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless=True,
                )
                page = browser.new_page(viewport={'width': 1100, 'height': 800})
                page.on('pageerror', lambda error: errors.append(str(error)))
                page.goto(address)
                expect(page.locator('h1')).to_have_text('Una nota che resta.')
                expect(page.locator('#notes li')).to_have_count(0)
                checks.append('Empty database serves an actual page and empty list')
                fixture = "Nota fittizia: l'apostrofo e <img src=x onerror=window.injected=1> restano testo."
                page.locator('#note').fill(fixture)
                page.locator('form button').click()
                expect(page.locator('#notes li')).to_have_text(fixture)
                assert page.evaluate('window.injected === undefined')
                page.reload()
                expect(page.locator('#notes li')).to_have_text(fixture)
                note_id = page.locator('#notes li').get_attribute('data-id')
                checks.append('Browser write, parameterized SQL, escaped HTML and reload read')
                for payload in [{'text': ''}, {'text': 'x' * 4001}, {'text': 12}, []]:
                    response = page.request.post(address + '/api/notes', data=payload)
                    assert response.status == 400
                assert page.request.post(address + '/api/notes', data={'text': 'foreign'},
                                         headers={'Origin': 'https://example.invalid'}).status == 403
                assert len(page.request.get(address + '/api/notes').json()) == 1
                checks.append('Empty/oversized/wrong-type input and foreign origin do not write')
                stop(process)
                process, address = start(database)
                page.goto(address)
                expect(page.locator('#notes li')).to_have_text(fixture)
                assert page.locator('#notes li').get_attribute('data-id') == note_id
                with sqlite3.connect(database) as db:
                    assert db.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
                    assert db.execute('SELECT COUNT(*) FROM notes').fetchone()[0] == 1
                checks.append('New server process reopens the same SQLite row and stable ID; integrity OK')
                page.screenshot(path=str(OUT / 'persistent-note.png'), full_page=True)
                page.set_viewport_size({'width': 390, 'height': 844})
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                page.screenshot(path=str(OUT / 'persistent-note-mobile.png'), full_page=True)
                assert not errors
                checks.append('No page errors; 390px viewport has no horizontal overflow')
                browser.close()
        finally:
            if process.poll() is None:
                stop(process)
    result = {'status': 'PASS', 'timestamp_utc': datetime.now(timezone.utc).isoformat(),
              'checks': checks, 'python': sys.version.split()[0], 'sqlite': sqlite3.sqlite_version,
              'environment': 'Actual loopback HTTP and Chrome headless; fixture only; both server processes stopped',
              'not_tested': ['real AI', 'owner authentication', 'remote iPhone', 'backup restore', 'production WSGI server']}
    (OUT / 'results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
