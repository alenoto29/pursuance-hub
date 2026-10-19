# Task 1.4 · scelta reversibile dello stack · 2026-10-15

Esito: **PASS**, cinque verifiche end-to-end con fixture e browser. Scelta per la prima slice: **HTML/CSS/JavaScript senza build + Python/Flask + SQLite tramite `sqlite3`**. La scelta è reversibile prima della fondazione app e va riconfermata se gli spike runtime/rete mostrano un vincolo concreto.

## Confronto sui vincoli reali

| Candidato | Manutenzione nel contesto attuale | Esito |
|---|---|---|
| HTML/CSS/JS + Flask + sqlite3 | Conserva il frontend del mock, Python già disponibile, SQL senza server separato; venv e lock dipendenze espliciti | Scelto e provato |
| HTML/CSS/JS + Node/TypeScript + SQLite | Coerente col viewer Product Room esistente e linguaggio unico; Node 25.6 disponibile, ma `node:sqlite` risulta ancora sperimentale nella versione verificata. Driver alternativo/TypeScript richiedono ulteriori dipendenze o tooling | Alternativa valida, non necessaria per questa slice |
| React/Vite con backend | Introduce build e componenti, non risolve di per sé privacy, persistenza o stato delle run; il mock attuale non ne dimostra il bisogno | Rimandato finché emerge un requisito |

Non è una scelta contro TypeScript o React in generale: qui il primo obiettivo è verificare un percorso dati locale mantenendo il frontend già rivisto. Se il runtime richiede un SDK Node o la UI diventa difficile da mantenere, rivalutare prima di migrare dati reali. Nessun framework multi-agent o DB cloud aggiunto.

## Ambiente effettivamente provato

- Python 3.14.3, SQLite Python 3.50.4.
- Flask 3.1.3 in `.tmp/workspace-stack-spike/.venv`, dipendenze transitive fissate in `requirements.txt` della stessa directory. Nessuna installazione globale.
- Node v25.6.0: import `node:sqlite` riuscito, versione SQLite 3.51.2, warning sperimentale osservato. Nessun adapter Node implementato.
- Requisito minimo della prova dichiarato: Python 3.14.x con modulo `sqlite3` disponibile, ambiente virtuale e dipendenze fissate. Un altro Python/laptop resta da provare; non si deduce compatibilità testata dalla sola versione minima di Flask.

## Artefatto e riproduzione

Directory `.tmp/workspace-stack-spike/`, separata dal mock e dall’app futura. Solo una tabella `notes` fittizia: non è lo schema di conversazioni o agenti.

Dalla root repository:

```sh
python3 -m venv .tmp/workspace-stack-spike/.venv
.tmp/workspace-stack-spike/.venv/bin/python -m pip install -r .tmp/workspace-stack-spike/requirements.txt
.tmp/workspace-stack-spike/.venv/bin/python .tmp/workspace-stack-spike/app.py --port 4734
```

Aprire http://127.0.0.1:4734, salvare una nota fittizia e ricaricare. Arrestare con Ctrl+C; riavviare con lo stesso comando e DB per ritrovare la nota. Il DB manuale è `fixture.sqlite3` accanto allo script e non entra in git. Per rimuovere la prova, fermare il processo e spostare la sola directory dello spike nel Cestino.

Verifica automatica (Python con Playwright già disponibile e Chrome locale):

```sh
python3 .tmp/workspace-stack-spike/verify_spike.py
```

Il test usa porte locali assegnate dal sistema e DB temporaneo, chiude i due processi server e rimuove solo la sua fixture. Risultati e screenshot rimangono in `qa/`. Il server manuale non è stato lasciato in esecuzione.

## Prove eseguite

Evidenza `.tmp/workspace-stack-spike/qa/results.json`, 2026-10-15T14:05:00 UTC:

1. Pagina servita via HTTP reale e DB inizialmente vuoto.
2. Browser → POST → SQL parametrizzato → lettura; reload conserva la nota; apostrofo e HTML restano dati.
3. Input vuoto, oversize, tipo errato e origine estranea non scrivono nuove righe.
4. Processo arrestato e riavviato: stessa riga, stesso ID, un solo record; `PRAGMA integrity_check` = `ok`.
5. Nessun errore JS, viewport 390px senza overflow orizzontale; screenshot desktop/mobile ispezionabili.

## Limiti e prossimo gate

Werkzeug viene usato solo per questo esperimento locale, con debug disattivato. Prima dell’app operativa serve un server WSGI idoneo, da scegliere/provare nella fondazione; i documenti Flask indicano esplicitamente che il development server non è destinato all’uso operativo. L’autenticazione owner-only appartiene a 2.7b; loopback e controllo Origin di questa fixture non ne sono la prova.

Nessuna chat, runtime AI, grant server o backup/restore implementato. Nessun iPhone fisico provato. Questa pagina non sostituisce il prototipo Studio sulla porta 4733. L’app persistente 2.1 resta vincolata agli spike **1.5 runtime** e **1.6 iPhone privato**.

## Fonti primarie controllate

- [Python 3.14 sqlite3](https://docs.python.org/3.14/library/sqlite3.html): database su disco senza processo server dedicato, commit/riapertura e parametri SQL.
- [Installazione Flask](https://flask.palletsprojects.com/en/stable/installation/): venv, dipendenze e requisiti dichiarati; la compatibilità locale è provata separatamente sopra.
- [Deployment Flask](https://flask.palletsprojects.com/en/stable/deploying/): confine tra sviluppo locale e deployment operativo.
- [Waitress per Flask](https://flask.palletsprojects.com/en/stable/deploying/waitress/): candidato WSGI da verificare in seguito, non installato né dichiarato testato qui.
- [Node v25.6 SQLite](https://nodejs.org/download/release/v25.6.0/docs/api/sqlite.html): modulo in active development/experimental nella versione locale.
