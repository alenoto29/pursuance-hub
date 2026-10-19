"""Task 1.4: isolated fixture persistence spike, not the workspace application."""
import argparse
import json
import sqlite3
from pathlib import Path

from flask import Flask, jsonify, request
from werkzeug.serving import make_server


PAGE = """<!doctype html>
<html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<link rel="icon" href="data:,"><title>Studio · prova di persistenza</title>
<style>
body{font:16px/1.6 'Avenir Next',sans-serif;background:#f4f6f1;color:#183238;margin:0}
main{max-width:660px;margin:8vh auto;padding:28px;background:white;border:1px solid #dce5dc;border-radius:12px}
h1{font:32px Georgia,serif}label,textarea{display:block}textarea{box-sizing:border-box;width:100%;padding:12px;font:inherit}
button{padding:12px 18px;background:#28614f;color:white;border:0;border-radius:6px;margin-top:12px}
li{white-space:pre-wrap;overflow-wrap:anywhere}small{color:#576d62}#status{min-height:26px}
</style>
<main><small>SPIKE LOCALE 1.4 · SOLO DATI FITTIZI</small>
<h1>Una nota che resta.</h1><p>Salva una nota di prova, ricarica e rileggila da SQLite.</p>
<form><label for="note">Nota di prova</label><textarea id="note" maxlength="4000" rows="3" required></textarea>
<button>Salva nota</button></form><p id="status" role="status"></p>
<h2>Note salvate</h2><ol id="notes"></ol>
<p><small>Questo esperimento non è una chat: nessun agente o account collegato.</small></p></main>
<script>
const form=document.querySelector('form'), input=document.querySelector('#note');
const status=document.querySelector('#status'), list=document.querySelector('#notes');
async function load(){
  const response=await fetch('/api/notes');
  if(!response.ok)throw Error('Lettura non riuscita');
  list.replaceChildren();
  for(const note of await response.json()){
    const row=document.createElement('li');row.textContent=note.text;row.dataset.id=note.id;list.append(row);
  }
}
form.addEventListener('submit',async event=>{
  event.preventDefault();form.querySelector('button').disabled=true;
  try{
    const response=await fetch('/api/notes',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:input.value})});
    if(!response.ok)throw Error((await response.json()).error);
    await load();input.value='';status.textContent='Nota salvata in SQLite.';
  }catch(error){status.textContent=error.message;}
  finally{form.querySelector('button').disabled=false;input.focus();}
});
load().catch(error=>{status.textContent=error.message;});
</script></html>"""


def create_app(database):
    app = Flask(__name__, static_folder=None)
    app.config['MAX_CONTENT_LENGTH'] = 20_000
    with sqlite3.connect(database) as db:
        db.execute('CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, text TEXT NOT NULL)')

    @app.get('/')
    def index():
        return PAGE

    @app.get('/api/notes')
    def read_notes():
        with sqlite3.connect(database) as db:
            rows = db.execute('SELECT id, text FROM notes ORDER BY id').fetchall()
        return jsonify([{'id': row[0], 'text': row[1]} for row in rows])

    @app.post('/api/notes')
    def save_note():
        # A fixture-only loopback boundary, not owner authentication.
        if request.headers.get('Origin') not in (None, request.host_url.rstrip('/')):
            return jsonify(error='Origine non ammessa'), 403
        payload = request.get_json(silent=True)
        text = payload.get('text') if isinstance(payload, dict) else None
        if not isinstance(text, str) or not text.strip() or len(text) > 4000:
            return jsonify(error='Inserisci da 1 a 4.000 caratteri.'), 400
        with sqlite3.connect(database) as db:
            cursor = db.execute('INSERT INTO notes (text) VALUES (?)', (text.strip(),))
            note_id = cursor.lastrowid
        return jsonify(id=note_id, text=text.strip()), 201

    return app


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db', type=Path, default=Path(__file__).parent / 'fixture.sqlite3')
    parser.add_argument('--port', type=int, default=4734)
    args = parser.parse_args()
    with make_server('127.0.0.1', args.port, create_app(args.db)) as server:
        print(json.dumps({'port': server.server_port, 'database': str(args.db.resolve())}), flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
