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
from workspace import add, all_items, clip_metrics, daily_job_exists, enqueue_campaign, ensure_daily_plan, items, jobs, log_agent, save_clip_metrics, update_status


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
                ensure_daily_plan()
                todos, events = items('todo'), items('event')
                inbox = all_items()
                local_jobs = jobs()
                open_approvals = sum(x['kind'] == 'approval' and x['status'] == 'open' for x in inbox)
                campaign_active = any(x['status'] in ('queued', 'running') for x in local_jobs)
                campaign_queued_today = daily_job_exists('love-and-justice-ep1')
                queue_disabled = not campaign_path_ready() or campaign_active or campaign_queued_today
                page = ['<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Clip desk</title>',
                        '<style>body{font:16px system-ui;max-width:1120px;margin:22px auto;padding:14px;background:#0b1220;color:#eef2ff}header{position:sticky;top:0;background:#0b1220ee;padding:8px 0;z-index:2}nav{display:flex;gap:10px;flex-wrap:wrap}nav a,.pill{color:#bfdbfe;background:#172554;padding:7px 12px;border-radius:999px;text-decoration:none}section{scroll-margin-top:90px;margin:24px 0}article,.panel{padding:18px;margin:12px 0;background:#172235;border:1px solid #26364f;border-radius:14px}video{max-width:100%;max-height:550px}button,input,select,textarea{font:inherit;padding:10px;margin:5px;border-radius:8px;border:1px solid #42536e;background:#0f172a;color:#eef2ff}textarea{width:min(96%,650px);min-height:70px}button{cursor:pointer;background:#1d4ed8;border:0}.muted{color:#a9b8cf}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:12px}.done{opacity:.58}.error{border-color:#ef4444}.approval{border-color:#f59e0b}small{color:#9fb0ca}</style>',
                        '<header><h1>Clip desk</h1><p class="muted">Cabina locale · clip, roadmap, calendario e messaggi. Nessuna pubblicazione automatica.</p><nav><a href="#roadmap">Oggi</a><a href="#clips">Clip</a><a href="#calendar">Calendario</a><a href="#inbox">Inbox '+(f'<b>{open_approvals} approvazioni</b>' if open_approvals else '')+'</a></nav></header>']
                page.append('<section id="roadmap"><h2>Roadmap di oggi</h2><p class="muted">Il worker locale resta in ascolto; avvia soltanto attività aggiunte esplicitamente alla coda.</p>')
                button = '<button disabled' if queue_disabled else '<button'
                page.append(form('queue-campaign', {'campaign':'love-and-justice-ep1'}, button+'>Avvia i 4 profili locali per Love &amp; Justice</button>'))
                for job in local_jobs:
                    detail = job['detail']
                    if job['status'] == 'running':
                        incomplete = [p for p in (STATE/'runs').glob('*/') if (p/'transcript.json').exists() and not (p/'selection.json').exists()]
                        if incomplete:
                            current = max(incomplete, key=lambda p:p.stat().st_mtime)
                            detail = f'Selezione locale in corso · {len(list(current.glob("chunk-*.json")))} blocchi salvati e riutilizzabili.'
                    page.append(f'<article><b>{e(job["title"])}</b> · {e(job["status"])}<p class="muted">{e(detail)}</p><small>{e(job["updated_at"])}</small></article>')
                page.append('<div class="grid">')
                for item in todos:
                    cls = 'done' if item['status'] == 'done' else ''
                    page.append(f'<article class="{cls}"><b>{e(item["title"])}</b><p class="muted">{e(item["body"])}</p><small>{e(item["due_at"])}</small>')
                    status = 'open' if item['status'] == 'done' else 'done'
                    page.append(form('item-status', {'id': item['id'], 'status': status}, f'<button>{"Riporta aperto" if status == "open" else "Completa"}</button>')+'</article>')
                page.append('</div>'+form('new-item', {'kind':'todo'}, '<h3>Aggiungi task</h3><input name="title" required maxlength="180" placeholder="Cosa va fatto?"><textarea name="body" maxlength="4000" placeholder="Note / criterio di completamento"></textarea><input name="due_at" type="datetime-local"><button>Aggiungi alla roadmap</button>')+'</section>')
                page.append('<section id="calendar"><h2>Calendario</h2><div class="grid">')
                for item in events:
                    page.append(f'<article><b>{e(item["title"])}</b><p>{e(item["due_at"])}</p><p class="muted">{e(item["body"])}</p></article>')
                page.append('</div>'+form('new-item', {'kind':'event'}, '<h3>Nuovo appuntamento</h3><input name="title" required maxlength="180" placeholder="Titolo"><input name="due_at" type="datetime-local" required><textarea name="body" maxlength="4000" placeholder="Note"></textarea><button>Salva appuntamento</button>')+'</section>')
                page.append('<section id="inbox"><h2>Inbox · messaggi, approvazioni ed errori</h2><p class="muted">Le note restano salvate localmente; Codex le legge quando riprende un task. Gli errori e le approvazioni aperte sono evidenziati.</p>')
                page.append(form('new-item', {'kind':'message'}, '<textarea name="title" required maxlength="180" placeholder="Scrivi una nota o un messaggio per Codex"></textarea><button>Invia alla inbox</button>'))
                for item in inbox:
                    cls = 'error' if item['kind']=='error' else ('approval' if item['kind']=='approval' else '')
                    page.append(f'<article class="{cls}"><b>{e(item["kind"].upper())}: {e(item["title"])}</b><p>{e(item["body"])}</p><small>{e(item["created_at"])}</small>')
                    if item['kind']=='approval' and item['status']=='open':
                        page.append(form('item-status', {'id':item['id'],'status':'approved'}, '<button>Approva</button>')+form('item-status', {'id':item['id'],'status':'rejected'}, '<button>Rifiuta</button>'))
                    page.append('</article>')
                page.append('</section>')
                paused = (STATE / 'paused').exists()
                page.append(form('pause', {'paused': '0' if paused else '1'}, f'<button>{"Riprendi" if paused else "Pausa dopo lo step corrente"}</button>'))
                runs = sorted((STATE / 'runs').glob('*/selection.json'), key=lambda p:p.stat().st_mtime, reverse=True) if (STATE / 'runs').exists() else []
                runs = [(p, read_json(p)) for p in runs]
                runs = [(p, data) for p, data in runs if not data.get('synthetic') and not data.get('fixture_model') and data.get('clips')]
                page.append('<section id="clips"><h2>Tutte le clip</h2>')
                for path, data in runs:
                    rid = data['run_id']; summary = report(rid)
                    page.append(f'<h2>{e(data["source"]["title"])}</h2><p>{e(rid)} · {e(data["model"])} · {data["selection_seconds"]} s</p>')
                    terms_path = STATE/'campaigns/love-and-justice-ep1/config.json'
                    terms = read_json(terms_path).get('campaign', {}) if terms_path.exists() and data['source'].get('title') == 'Love & Justice Episode 1' else {}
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
                            metrics = clip_metrics(rid, clip['id'])
                            estimate = None
                            qualified = metrics.get('qualified_views')
                            rate, cap = terms.get('payout_per_1000_qualified_views'), terms.get('payout_cap_usd_per_video')
                            if qualified is not None and rate is not None and cap is not None:
                                estimate = min(qualified * rate / 1000, cap)
                            page.append(f'<h4>Dati performance · aggiornati {e(metrics.get("updated_at", "mai"))}</h4>')
                            if estimate is not None:
                                page.append(f'<p>Payout stimato: ${estimate:.2f} · da qualified views inseriti.</p>')
                            page.append(form('metrics', {'run':rid,'clip':clip['id']},
                                f'<input name="views" type="number" min="0" value="{e(metrics.get("views") or "")}" placeholder="Views"><input name="qualified_views" type="number" min="0" value="{e(metrics.get("qualified_views") or "")}" placeholder="Qualified views"><input name="likes" type="number" min="0" value="{e(metrics.get("likes") or "")}" placeholder="Like"><input name="actual_payout" type="number" min="0" step="0.01" value="{e(metrics.get("actual_payout") if metrics.get("actual_payout") is not None else "")}" placeholder="Payout effettivo $"><button>Salva dati</button>'))
                        except (ValueError, FileNotFoundError) as error:
                            page.append(f'<p>Anteprima non disponibile: {e(str(error))}</p>')
                        page.append('</article>')
                    page.append(form('export', {'run': rid}, '<button>Esporta clip approvate e report</button>'))
                page.append('</section>')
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
                elif self.path == '/new-item':
                    add(fields['kind'], fields.get('title',''), fields.get('body',''), fields.get('due_at',''))
                elif self.path == '/queue-campaign':
                    enqueue_campaign(fields.get('campaign',''))
                elif self.path == '/metrics':
                    save_clip_metrics(fields['run'],fields['clip'],fields)
                elif self.path == '/item-status':
                    update_status(fields['id'], fields['status'])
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


def campaign_path_ready():
    from pathlib import Path
    return (Path(__file__).resolve().parent / '.tmp/campaigns/love-and-justice-ep1/source.mp4').is_file()
