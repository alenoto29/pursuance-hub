"""Fixture-only private mobile probe; requires Tailscale Serve and an explicit owner."""
import argparse
import hmac
import json
import os
import secrets
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, make_response, request
from werkzeug.serving import make_server

BASE = Path(__file__).resolve().parent


def create_app(owner_login, ledger=None):
    if not owner_login or not owner_login.strip():
        raise ValueError('An explicit owner login is required; no anonymous mode.')
    app = Flask(__name__, static_folder=None)

    @app.get('/')
    def probe():
        # Serve strips client-supplied identity headers. Only trust its local proxy.
        supplied = request.headers.get('Tailscale-User-Login', '')
        allowed = request.remote_addr == '127.0.0.1' and hmac.compare_digest(
            supplied.encode(), owner_login.encode(),
        )
        timestamp = datetime.now(timezone.utc).isoformat()
        code = secrets.token_hex(3).upper() if allowed else None
        if ledger:
            with Path(ledger).open('a') as out:
                out.write(json.dumps({'timestamp_utc': timestamp, 'allowed': allowed,
                                      'code': code}) + '\n')
        if not allowed:
            response = make_response('Accesso negato: usa il collegamento privato con il tuo account.', 403)
        else:
            response = make_response(f'''<!doctype html><html lang="it">
<meta charset="utf-8"><meta name="viewport" content="width=device-width">
<link rel="icon" href="data:,"><title>Studio · prova privata iPhone</title>
<style>body{{font:18px/1.6 'Avenir Next',sans-serif;background:#f4f6f1;color:#183238;padding:24px}}
main{{max-width:560px;margin:auto}}code{{font-size:38px;display:block;letter-spacing:4px}}</style>
<main><p>STUDIO · SPIKE 1.6 · SOLO FIXTURE</p><h1>Il tuo Mac è raggiungibile.</h1>
<p>Codice di questa lettura:</p><code>{code}</code><p>UTC: {timestamp}</p>
<p>Ricarica per ottenere un nuovo codice. Chiudi Safari e riapri il link per provare il ritorno.</p>
<p>Nessuna chat, dato personale o agente AI è esposto da questa pagina.</p></main></html>''')
        response.headers['Cache-Control'] = 'no-store'
        response.headers['X-Content-Type-Options'] = 'nosniff'
        return response

    return app


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=4735)
    args = parser.parse_args()
    owner = os.environ.get('STUDIO_OWNER_LOGIN', '')
    app = create_app(owner, BASE / 'requests.jsonl')
    with make_server('127.0.0.1', args.port, app) as server:
        print(f'Fixture-only probe listening on 127.0.0.1:{server.server_port}', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
