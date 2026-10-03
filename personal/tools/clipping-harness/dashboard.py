"""Local review dashboard. Private network access requires an authenticated proxy."""
import html
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import secrets
from urllib.parse import parse_qs, urlparse

from core import STATE, read_json, run_dir
from media import current_artifact
from review import export, label, report


def serve(port=8765):
    token = secrets.token_urlsafe(32)
    allowed_hosts = {'127.0.0.1', 'localhost'}
    if os.environ.get('CLIPPING_REVIEW_HOST'):
        allowed_hosts.add(os.environ['CLIPPING_REVIEW_HOST'])

    class Handler(BaseHTTPRequestHandler):
        timeout = 10

        def reply(self, status, body, kind='text/html; charset=utf-8'):
            self.send_response(status)
            self.send_header('Content-Type', kind)
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Content-Security-Policy', "default-src 'self'; style-src 'unsafe-inline'; frame-ancestors 'none'; form-action 'self'")
            self.end_headers()
            self.wfile.write(body if isinstance(body, bytes) else body.encode())

        def allowed_host(self):
            host = self.headers.get('Host', '').split(':')[0]
            return host in allowed_hosts

        def do_GET(self):
            if not self.allowed_host():
                return self.reply(403, 'Host not allowed')
            try:
                parsed = urlparse(self.path)
                if parsed.path == '/media':
                    q = parse_qs(parsed.query)
                    _, path = current_artifact(q['run'][0], q['clip'][0])
                    # Range support is required for browser video seeking.
                    size = path.stat().st_size
                    start, end = 0, size - 1
                    value = self.headers.get('Range', '')
                    if value:
                        import re
                        m = re.fullmatch(r'bytes=(\d+)-(\d*)', value)
                        if not m:
                            return self.reply(416, 'Unsupported range')
                        start = int(m[1]); end = min(int(m[2]) if m[2] else end, end)
                        if not 0 <= start <= end < size:
                            return self.reply(416, 'Invalid range')
                    self.send_response(206 if value else 200)
                    self.send_header('Content-Type', 'video/mp4')
                    self.send_header('Accept-Ranges', 'bytes')
                    self.send_header('Content-Length', str(end - start + 1))
                    if value:
                        self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
                    self.end_headers()
                    with path.open('rb') as stream:
                        stream.seek(start)
                        remaining = end - start + 1
                        while remaining:
                            block = stream.read(min(65536, remaining))
                            if not block: break
                            self.wfile.write(block); remaining -= len(block)
                    return
                if parsed.path != '/':
                    return self.reply(404, 'Not found')
                e = html.escape
                def form(action, fields, content):
                    hidden = ''.join(f'<input type="hidden" name="{e(k)}" value="{e(str(v), quote=True)}">' for k,v in dict(fields, token=token).items())
                    return f'<form method="post" action="/{action}">{hidden}{content}</form>'
                page = ['<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Clipping harness</title>',
                        '<style>body{font:16px system-ui;max-width:850px;margin:24px auto;padding:16px;background:#101827;color:#eef2ff}article{padding:20px;margin:16px 0;background:#1e293b;border-radius:12px}video{max-width:100%;max-height:550px}button,input,select{font:inherit;padding:10px;margin:5px}a{color:#93c5fd}</style>',
                        '<h1>Clipping harness</h1><p>Anteprime locali · nessuna pubblicazione automatica</p>']
                paused = (STATE / 'paused').exists()
                page.append(form('pause', {'paused': '0' if paused else '1'}, f'<button>{"Riprendi" if paused else "Pausa dopo lo step corrente"}</button>'))
                runs = sorted((STATE / 'runs').glob('*/selection.json'), key=lambda p:p.stat().st_mtime, reverse=True) if (STATE / 'runs').exists() else []
                for path in runs:
                    data = read_json(path); rid = data['run_id']; summary = report(rid)
                    page.append(f'<h2>{e(data["source"]["title"])}</h2><p>{e(rid)} · {e(data["model"])} · {data["selection_seconds"]} s</p>')
                    if data['synthetic']: page.append('<p>Materiale sintetico: non dimostra qualità editoriale reale.</p>')
                    for warning in data['warnings']: page.append(f'<p>Da verificare: {e(warning)}</p>')
                    for clip in data['clips']:
                        page.append(f'<article><h3>{e(clip["title"])}</h3><p>{clip["start"]}–{clip["end"]} s · {e(clip["reason"])}</p>')
                        try:
                            artifact, _ = current_artifact(rid, clip['id'])
                            page.append(f'<video controls preload="metadata" src="/media?run={rid}&amp;clip={clip["id"]}"></video>')
                            human = next(x for x in summary['clips'] if x['id']==clip['id'])
                            page.append(f'<p>Stato: {e(human["review"]["decision"] if human["review"] else "da revisionare")}</p>')
                            page.append(form('review', {'run': rid, 'clip': clip['id'], 'fingerprint': artifact['fingerprint']},
                                '<p>Controlla significato, tagli, sottotitoli e audio.</p><select name="decision"><option value="needs_edit">Da correggere</option><option value="approved">Approva</option><option value="rejected">Scarta</option></select><input name="note" placeholder="Motivo / correzioni" maxlength="2000"><input name="seconds" type="number" min="0" value="0" aria-label="Secondi di correzione"><button>Salva valutazione</button>'))
                        except (ValueError, FileNotFoundError) as error:
                            page.append(f'<p>Anteprima non disponibile: {e(str(error))}</p>')
                        page.append('</article>')
                    page.append(form('export', {'run': rid}, '<button>Esporta clip approvate e report</button>'))
                page.append('</html>')
                self.reply(200, ''.join(page))
            except (ValueError, KeyError, IndexError, FileNotFoundError) as error:
                self.reply(400, html.escape(str(error)))
            except BrokenPipeError:
                pass

        def do_POST(self):
            if not self.allowed_host():
                return self.reply(403, 'Host not allowed')
            try:
                length = int(self.headers.get('Content-Length', '0'))
                if not 0 < length <= 8192:
                    raise ValueError('Invalid request size')
                if self.headers.get('Content-Type', '').split(';')[0] != 'application/x-www-form-urlencoded':
                    raise ValueError('Unsupported form')
                fields = {k:v[0] for k,v in parse_qs(self.rfile.read(length).decode(), keep_blank_values=True).items()}
                if not secrets.compare_digest(fields.get('token', ''), token):
                    return self.reply(403, 'Invalid review token')
                if self.path == '/review':
                    label(fields['run'], fields['clip'], fields['decision'], fields.get('note',''), float(fields.get('seconds',0)), fields['fingerprint'])
                elif self.path == '/pause':
                    STATE.mkdir(parents=True, exist_ok=True)
                    if fields['paused'] == '1': (STATE / 'paused').touch()
                    else: (STATE / 'paused').unlink(missing_ok=True)
                elif self.path == '/export':
                    target = export(fields['run'])
                    return self.reply(200, '<p>Export salvato localmente: ' + html.escape(str(target)) + '</p><a href="/">Torna alle anteprime</a>')
                else:
                    return self.reply(404, 'Not found')
                self.send_response(303); self.send_header('Location','/'); self.end_headers()
            except (ValueError, KeyError, FileNotFoundError) as error:
                self.reply(400, html.escape(str(error)))

    server = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    print(f'Review dashboard: http://127.0.0.1:{port}', flush=True)
    server.serve_forever()
