# P8.1 · Avvio/stop controllati e riavvio Mac · 2026-10-16

Esecutore: Claude Code (Opus 5.5), su richiesta owner «Chiudi tu i processi codex nei terminali ttys000 e ttys001, poi parti con la 8.1». Le due sessioni Codex CLI terminali (PID 61536, 68545) sono state chiuse con SIGTERM; nessun figlio attivo, nessuna modifica a file Studio nell'ora precedente.

## Scelte owner (AskUserQuestion, 16 ottobre 2026)

| Domanda | Scelta |
|---|---|
| Ripartenza dopo riavvio Mac | Sì, al login (LaunchAgent utente) |
| Tailscale Serve | Persistente (`--bg`), solo tailnet |
| DB ufficiale | `data/p7-phone-fixture-20261016` (nome mantenuto: lo citano le evidenze P7) |
| Runtime default | Codex reale |

## Modifiche

- `app.py serve`: lock occupato → messaggio + exit 75 invece di traceback; SIGTERM → `SystemExit(0)` gestito da Waitress, poi `finally` chiude TaskWorker e Worker provider. Nessuna modifica a runtime, adapter, prompt, profili o schema.
- `studioctl`: install/start/stop/restart/status/logs/uninstall. Plist `com.pursuance.studio` 0600 fuori git; PATH esplicito con `~/.local/bin` per la CLI Codex 0.163.0.
- `tests/test_lifecycle.py`: processo `serve` reale (simulazione): seconda istanza exit 75, SIGTERM exit 0 con porta chiusa, riavvio sullo stesso data-dir.
- README: sezione «Servizio sul Mac · 8.1».

## Prove

| Prova | Esito |
|---|---|
| Backup pre-8.1 `backups/pre-8.1-20261016.sqlite3` | integrity ok, schema 9 |
| Suite backend | 121/121 PASS (120 precedenti + lifecycle) |
| Install → HTTPS tailnet `/` | 200 |
| Loopback senza identità Tailscale | 403 |
| `/api/bootstrap` senza sessione via tailnet | 401 |
| Seconda istanza manuale sullo stesso data-dir | exit 75, messaggio, DB intatto |
| `studioctl stop` → `start` | porta chiusa, poi in ascolto, nuovo PID |
| `kill -9` sul processo | launchd riparte con nuovo PID; HTTPS 200 |
| Stati run/task_run prima e dopo stop + crash | identici (run: 51 completed, 1 cancelled, 1 failed, 1 needs_reconciliation; task_run: 1 completed); nessun replay |
| stderr servizio | vuoto |

0 chiamate provider. Esiti remoti dei run archiviati invariati e ignoti.

## Stato sotto-task

- [x] 8.1.1 Una sola istanza e ciclo start/stop.
- [x] 8.1.2 Riavvio Mac e recupero rete: PASS (sezione finale).
- [x] 8.1.3 Esiti ignoti non rieseguiti: stati invariati dopo stop/crash; `recover()` e `test_worker_crash` già coprono running → needs_reconciliation senza replay.

**8.1 PASS.**

## Checklist 8.1.2 per l'owner

1. Riavvia il Mac (Menu Apple → Riavvia) e fai login.
2. Attendi circa 30 s, poi da Terminale: `cd ~/pursuance-hub/personal/tools/agent-workspace && ./studioctl status`. Atteso: `state = running`, porta 4736 in ascolto, Serve verso 127.0.0.1:4736.
3. Da iPhone su rete mobile, con Tailscale attivo: apri Studio dall'icona. Atteso: pagina caricata, sessione o login col token.
4. Riferisci l'esito: Claude verifica stati run/task invariati e chiude 8.1.

Limiti: prima del login il servizio non è disponibile; con il Mac sospeso o senza rete l'accesso remoto è indisponibile (già documentato in P7).

## Esito 8.1.2 · riavvio fisico (16 ottobre 2026, sera)

Owner: «Ho riavviato il Mac e fatto login, e da iPhone Studio si apre.»

| Verifica Claude | Esito |
|---|---|
| Boot (`kern.boottime`) | 23:48:09 CEST |
| Processo Studio avviato da launchd dopo login | 23:49:13, `state = running`, mai uscito |
| Porta 4736 | in ascolto solo 127.0.0.1 |
| Tailscale | Running, online; Serve persistente 443 → 127.0.0.1:4736, solo tailnet |
| HTTPS tailnet `/` | 200 |
| Loopback senza identità | 403 |
| Stati run / task_run | identici a prima del riavvio (51/1/1/1; 1 completed); nessun replay |
| Richieste totali | 44, ultima 20:31 UTC (precedente al riavvio): nessuna nuova esecuzione |
| stderr servizio | vuoto |

Apertura da iPhone: conferma owner, nessuno screenshot. Il wake da sospensione era già acquisito in 7.5.2 e non è stato ripetuto. 0 chiamate provider.
