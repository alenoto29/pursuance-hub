# Studio — spike stack 1.4

Scelta e prova: `openspec/changes/plan-personal-agent-workspace/stack-spike.md` dalla root. Python/Flask, SQLite e frontend senza build. Solo note fittizie; nessun agente reale.

Dalla root:

```sh
.tmp/workspace-stack-spike/.venv/bin/python .tmp/workspace-stack-spike/app.py --port 4734
```

Apri http://127.0.0.1:4734. Ctrl+C ferma il server; il prossimo avvio rilegge `fixture.sqlite3`. Non usare dati personali. Per ricreare la venv usa `requirements.txt` fissato dopo la prova. Per rimuovere ferma il processo e sposta nel Cestino soltanto questa directory.

Prova automatica: `python3 .tmp/workspace-stack-spike/verify_spike.py`, usa Python globale con Playwright e Chrome. Salva evidenza in `qa/`, ferma i processi temporanei e rimuove il proprio DB di test. Non modifica il mock su 4733.

Cinque controlli passati: pagina vuota, save/reload, input degeneri/XSS, riavvio con ID persistente e integrità SQLite, viewport senza overflow/errori JS. Il test non copre owner auth, AI, iPhone o backup.

Quiz facoltativo: perché il reload del mock cancella i messaggi mentre questa nota resta? Perché qui il dato passa a SQLite e non vive solo nella memoria del browser. Il riavvio provato dimostra persistenza del dato, non autorizzazioni o capacità degli agenti.
