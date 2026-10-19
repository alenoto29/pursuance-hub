# Studio · guida quotidiana

Per Alessandro. Comandi da `~/pursuance-hub/personal/tools/agent-workspace` sul **MacBook Air** (host autoritativo). Evidenze e decisioni: `openspec/changes/archive/2026-10-19-plan-personal-agent-workspace/` (P8-*).

## 1. Ogni giorno

| Cosa | Come |
|---|---|
| Studio è acceso? | `./studioctl status` → `state = running`, porta 4736 in ascolto, Serve verso 127.0.0.1:4736 |
| Aprirlo da iPhone | Tailscale attivo sull'iPhone → icona Studio in Home. Funziona su 5G e su Wi-Fi |
| Aprirlo dal Mac | `https://macbook-air-di-alessandro.tail1cdbdc.ts.net`. `127.0.0.1:4736` risponde 403: è voluto |
| Login | token in `data/p7-phone-fixture-20261016/owner.token`, da incollare. Sessione di 8 ore; mai nell'URL o nelle note |
| Backup | automatico, uno al giorno. Controllo: `./studioctl backup-status` |

Il Mac deve essere **acceso, sveglio e online**. Se è chiuso o sospeso Studio non risponde: le richieste non partono e niente si accoda sul telefono. Studio riparte da solo dopo login, riavvio o crash.

## 2. Uso

- **DM**: modalità *Risposta reale · Codex* per una risposta vera (consuma quota ChatGPT). *Risposta simulata* per prove o messaggi da salvare senza AI. Ogni collega vede solo quella chat, quindi scrivi domande autosufficienti.
- **Gruppo**: scegli i destinatari nel selettore. Senza scelta risponde il coordinatore. Le @menzioni scritte nel testo non contano.
- **Consiglio** (Consigli Product Room): 21 chiamate minime, circa 5–10 minuti; puoi chiudere l'app. La scheda **non si aggiorna da sola**: tocca **Aggiorna consiglio** prima di decidere. Se diventa `incomplete`:
  1. Aggiorna consiglio → **Cambia requisiti**.
  2. Lascia brief, opzioni e pesi uguali (se li cambi, rivotano tutti).
  3. Scrivi il motivo e spunta solo il ruolo che ha sbagliato.
  4. Alza il limite chiamate (es. 50): ogni revisione rifà i round 2 e 3.
- **Decisioni**: dal messaggio → **Aggiungi a Inbox** → in **Home · Inbox e decisioni** → **Conferma voce**. La segretaria vede solo il proprio DM e ciò che le condividi esplicitamente.
- **Recap**: Segretaria · scan / wrap / review → *Richiedi wrap* (1 chiamata).
- **Pacchetto Markdown**: Consiglio → Verbali salvati → verbale *active* → Prepara incarico Markdown → Assegna e autorizza. Lo trovi in **Incarichi e risultati**.

## 3. Quando qualcosa non va

| Sintomo | Cosa fare |
|---|---|
| iPhone non apre Studio | Tailscale acceso sull'iPhone? Mac sveglio? `./studioctl status`; se `porta chiusa` → `./studioctl start` |
| Studio bloccato o strano | `./studioctl restart`, poi `./studioctl logs` |
| Mai | avviare `app.py serve` a mano sullo stesso data-dir (esce con codice 75) |
| Run **needs_reconciliation** / esito incerto | non rilanciare. Blocca i nuovi invii reali finché non decidi tu (archivio con ricevuta: vedi P7). Nessun replay automatico |
| `provider_error` dopo 1–2 s, nessun token | spesso quota ChatGPT finita: controlla l'utilizzo Codex nelle impostazioni ChatGPT e riprova quando si ricarica |
| «Contesto oltre 96000 byte» | in chat: Riepiloghi della conversazione o nuova conversazione. Nel consiglio: brief e fonti più corti, poi revisione |
| Carta del consiglio *invalid* | Cambia requisiti con solo quel ruolo (una chiamata). Se si ripete, va corretta l'istruzione del consiglio |
| Pulsante che non risponde su iPhone | chiudi la tastiera, scorri in fondo; dopo il tap guarda il messaggio in basso |

## 4. Backup, restore, export

- Automatico: `backups/daily/studio-*.sqlite3` + inventario `.json`, copia in iCloud Drive `Pursuance Studio Backups`, ultime 14 copie. Subito: `./studioctl backup-now`.
- Leggibile (Markdown/JSON): `.venv/bin/python app.py export --data-dir data/p7-phone-fixture-20261016 --destination backups/exports/export-AAAAMMGG`.
- Restore di prova, senza toccare il DB vero, su porta diversa:
  ```sh
  .venv/bin/python app.py restore --source backups/daily/<file>.sqlite3 --destination data/restore-AAAAMMGG
  .venv/bin/python app.py serve --data-dir data/restore-AAAAMMGG --port 4746
  ```
- Restore definitivo dopo una perdita di dati:
  1. `./studioctl stop`.
  2. Restore in una **nuova** directory, come sopra.
  3. `./studioctl install --data-dir data/<nuova> --remote-origin https://macbook-air-di-alessandro.tail1cdbdc.ts.net --tailscale-owner <login Tailscale>` (il login è nel plist attuale).
  4. Token e sessioni sono nuovi: rifai il login.
  5. `./studioctl backup-install --data-dir data/<nuova> --mirror "$HOME/Library/Mobile Documents/com~apple~CloudDocs/Pursuance Studio Backups"`.
- Backup e iCloud contengono dati privati: mai in git, mai condivisi. Revocare un estratto non lo cancella dai backup vecchi (rotazione di circa 14 giorni).

## 5. Due laptop

- **Un solo DB autoritativo**: `data/` su questo MacBook Air. Non copiarlo, non sincronizzarlo con git, iCloud o altro come DB «vivo». Le copie iCloud sono backup, non un secondo Studio.
- L'altro laptop **non** esegue Studio sul proprio DB. Per usarlo da lì: aggiungilo alla tailnet con lo stesso account e apri l'URL `ts.net` nel browser, come l'iPhone. Oggi nella tailnet ci sono solo questo Mac e l'iPhone.
- Il codice si sincronizza tra i laptop solo via git. Dal 2026-10-19 `personal/tools/agent-workspace/` è committato in locale; arriva sull'altro laptop solo dopo merge su `main` e push. Un commit includerebbe solo il sorgente: `.venv`, `data/`, `backups/`, `qa/`, `__pycache__` sono ignorati (verificato).
- Cambiare host: è un trasloco esplicito, non una sincronizzazione.
  1. Stop qui.
  2. Backup.
  3. Restore là.
  4. `studioctl install` là, `uninstall` qui.

## 6. Aggiornare il codice e tornare indietro

Prima di ogni modifica al sorgente:
```sh
./studioctl stop
mkdir -p backups/source
tar -czf backups/source/source-$(date +%Y%m%d-%H%M).tgz --exclude=./.venv --exclude=./data --exclude=./backups --exclude=./qa --exclude=./artifacts --exclude='__pycache__' .
./studioctl backup-now
```
Poi la modifica, poi `.venv/bin/python -m unittest discover -s tests` (tutti verdi), poi `./studioctl start`.

Se lo schema cambia, il primo avvio crea da solo `pre-vN-*.sqlite3` nel data-dir.

**Rollback**:
1. `./studioctl stop`.
2. Estrai lo snapshot **in questa stessa cartella**: `tar -xzf backups/source/<snapshot>.tgz`. Il codice trova profili e istruzioni risalendo all'hub, quindi estratto altrove non funziona.
3. Se l'aggiornamento aveva migrato il DB, il vecchio codice non lo legge: restore della copia `pre-vN-*` o del backup giornaliero precedente in una nuova directory, poi `studioctl install` su quella (sezione 4). I dati scritti dopo l'aggiornamento restano solo nel DB nuovo.
4. `./studioctl start`.

Con il sorgente in git: `git log -- personal/tools/agent-workspace` e `git checkout <commit> -- personal/tools/agent-workspace` sostituiscono lo snapshot tar. Restano invariati i passi sul DB.

## 7. Limiti e costi

- App: 0 € in più al mese (P8-COSTS). AI fuori tetto: quota ChatGPT non visibile da Studio.
- Un consiglio reale costa circa 21–36 chiamate (circa 430k token in input).
- Il round 2 dei consigli arriva a circa 88 KB su 96: brief e fonti lunghi possono fermarlo prima dell'invio (nessuna perdita).
- Nessuna notifica push, nessuna cache offline, nessun tool: le risposte sono solo testo.
- Calendario, email, git, ricerca, repo coding: fuori V1.
- Problemi aperti e backlog: [open-problems.md](open-problems.md).
