Task **5.2–5.4 PASS**: dal messaggio usa **Proponi memoria**, conferma separatamente; correggere crea una nuova proposta, eliminare esclude dai contesti futuri. Fonte, ambito conversazione e revisioni sono visibili in **Memorie della conversazione**. Correzione/eliminazione omettono anche il tratto di storia potenzialmente derivato; messaggi originali e backup restano consultabili. **Riepiloghi della conversazione** genera esplicitamente estratti parziali con fonti/copertura/omissioni: massimo12 precedenti di240 caratteri e8 recenti interi. Cap96000 attivo; scope cambiato invalida, refresh non recupera fonti escluse. **Segretaria · scan / wrap / review** avvia una risposta reale su soli record autorizzati al suo DM; fonte e delta espliciti, decisioni implicite solo proposte, nessun task automatico. Costo/quota ignoti. Tre risposte reali neutre verificate senza replay. Inbox5.5 e verbale5.6 ancora da fare. Evidenze P5-MEMORY, P5-SUMMARY e P5-SECRETARY nella change.

# Studio · agent workspace

**Uso quotidiano, guasti, due laptop, aggiornamento e rollback: [docs/daily-guide.md](docs/daily-guide.md) (8.6).**
**Problemi aperti e backlog dopo V1: [docs/open-problems.md](docs/open-problems.md).**

Task **5.1** implementato: dal DM scegli **Condividi estratto**, incolla o seleziona il testo esatto e scegli gruppo/progetto. **Mostra anteprima** espone fonte, conversazioni e destinatari; **Conferma condivisione** autorizza solo quell’estratto nei contesti futuri. Nessuna risposta viene avviata. Dal menu **Estratti condivisi** puoi revocare; i nuovi contesti lo escludono, mentre storico e backup possono conservarlo. Nuovi grant di progetto richiedono nuova condivisione. Council/segretaria non ricevono altri DM implicitamente. Memoria e riepiloghi5.2–5.3 sono implementati, vedi sotto. Schema corrente009 con backup prima di ogni migrazione. Prove ed evidenze: `P5-SHARING-2026-10-16.md` nella change.

P4: chat locale con **DM e gruppi reali opt-in tramite Codex**, simulazione distinta e consiglio persistente a tre round. Otto DM, reply, progetti e brief versionati. Nessun incarico operativo. Il gate council reale completo è passato in una nuova sessione indipendente: 21 carte valide in 21 chiamate, READY solo planning_only. La precedente prova incompleta (sei discovery, poi provider_error) e le fixture restano evidenze separate e immutate; vedi `P4-GATE-2026-10-16.md` nella change. Solo fixture/domande neutre fino ai gate remoti. Non ripetere P0. DuoCodex separato.

## Avvio e arresto

Da questa directory (Python 3.14):

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py serve
```

Apri http://127.0.0.1:4736. Leggi localmente `data/owner.token` e incollalo nel login. Nessun segreto nell'URL, JS o log. Sessione otto ore, cookie HttpOnly/SameSite Strict. Esci cancella sessione e bozze di questo browser. Nessuna fiducia in header Tailscale: accesso remoto fase 7. Usa 127.0.0.1, non localhost. Lock per singola istanza sul data-dir. Ctrl+C ferma il servizio; stesso comando riapre il DB. Nessun servizio automatico creato.

Accesso remoto P7 verificato sul percorso HTTPS privato: `serve` accetta insieme `--remote-origin https://<host>.<tailnet>.ts.net` e `--tailscale-owner <login-esatto>`. Il bind resta loopback; usare soltanto Tailscale Serve privato, senza Funnel. Ogni richiesta richiede l'identità owner aggiunta da Serve; login richiede anche il token locale. Cookie remoto Secure, sessione/Origin/CSRF restano obbligatori. Non configurare proxy generici o esporre la porta LAN. Le opzioni non attivano Tailscale né Serve e non installano servizi. Con rete fermata l'accesso remoto è indisponibile. Test di confine: `tests/test_remote_access.py` (trasporto proxy simulato, nessuna prova TLS/iPhone). Costi/availability confermati in P7-NETWORK nella change.

Aggiornamento P7: **7.2 PASS**,13 controlli su Serve/TLS reale, incluso Chrome senza intercettazione; vedi P7-HTTPS-GATE nella change. **7.3 parziale**: manifest standalone e icone PNG192/512/Apple180, safe area e layout touch predisposti. Su iPhone con Tailscale attivo apri l'URL privato in Safari, accedi con il token e scegli Condividi → Aggiungi alla schermata Home; apri Studio dall'icona. Installazione, tastiera e ritorno alla bozza devono essere verificati sul dispositivo fisico. L'app richiede il Mac disponibile e la connessione privata; nessuna cache offline di conversazioni/credenziali o service worker aggiunto. Le verifiche Chrome con viewport mobile non chiudono il gate iPhone.

Source: app.py, store.py, migrations/, static/, tests/, requirements.txt. Profili canonici in workers/ (registry + istruzioni, versione da alzare a ogni modifica), snapshot nel DB. `data/` contiene DB/credenziali; `backups/`, `artifacts/`, `qa/`, `.venv/` ignorati. Fixture generate dai test in directory temporanee. Bozze, pending e posizioni in localStorage del browser, eliminati da Esci. DB autoritativo solo su questo Mac; Git sincronizza i sorgenti.

## Servizio sul Mac · 8.1

Scelte owner 16 ottobre 2026: ripartenza automatica al login, Tailscale Serve privato persistente, DB ufficiale `data/p7-phone-fixture-20261016`, runtime Codex reale di default.

```sh
./studioctl install --data-dir data/p7-phone-fixture-20261016 \
  --remote-origin https://<host>.<tailnet>.ts.net --tailscale-owner <login-esatto> --runtime codex
./studioctl status     # launchd, porta 4736, Serve
./studioctl stop       # SIGTERM: Waitress chiude, worker fermati; run interrotta → needs_reconciliation
./studioctl start | restart | logs | uninstall
```

`install` scrive `~/Library/LaunchAgents/com.pursuance.studio.plist` (0600, fuori git, contiene origin e login) e attiva `tailscale serve --bg http://127.0.0.1:4736`, solo tailnet, mai Funnel. Il LaunchAgent parte al login (dopo un riavvio con FileVault serve comunque il login), riparte dopo un crash (`KeepAlive` su uscita non riuscita, throttle 10 s) e resta fermo dopo uno stop pulito. Una sola istanza per data-dir: una seconda `serve` esce con codice 75 senza toccare il DB. Log in `~/Library/Logs/pursuance-studio/` (nessun token, solo il percorso del file). Dopo un riavvio, i run ancora `running` diventano `needs_reconciliation` e non vengono rieseguiti. Mac spento o sospeso = servizio indisponibile; nessun `caffeinate` aggiunto. `uninstall` esegue `tailscale serve reset` (azzera tutta la config Serve) e non tocca DB o backup. Test: `tests/test_lifecycle.py`. Evidenze: `P8-LIFECYCLE-2026-10-16.md` nella change.

## Backup e restore minimo

```sh
.venv/bin/python app.py backup --destination backups/fixture-2026-10-15.sqlite3
.venv/bin/python app.py restore --source backups/fixture-2026-10-15.sqlite3 --destination data/restored-fixture
.venv/bin/python app.py serve --data-dir data/restored-fixture --port 4737
```

SQLite backup API coerente anche a server attivo; destinazione nuova obbligatoria, integrità/FK/schema verificati. Restore crea nuova directory, non sovrascrive DB attivo e non avvia servizio/run. Conserva profili, manifest, progetti/revisioni/grant, conversazioni, messaggi e stati simulati. Credenziali nuove al primo avvio, sessioni precedenti escluse. Nessun allegato operativo P1. Vecchi backup conservano brief revocati ed estratti poi revocati: la revoca non li cancella. Rollback/restore provato: fase 8.3.

## Backup giornaliero, export e retention · 8.2

```sh
./studioctl backup-install --data-dir data/p7-phone-fixture-20261016 --mirror "$HOME/Library/Mobile Documents/com~apple~CloudDocs/Pursuance Studio Backups" --keep 14
./studioctl backup-now | backup-status | backup-uninstall
.venv/bin/python app.py export --data-dir data/p7-phone-fixture-20261016 --destination backups/exports/export-AAAAMMGG
```

Scelta owner: copia sul Mac in `backups/daily/` più copia in iCloud Drive (`Pursuance Studio Backups`), una al giorno, ultime 14 per destinazione. LaunchAgent separato `com.pursuance.studio.backup` (plist 0600): controlla ogni ora al minuto 15 e al login, crea un backup solo se oggi non esiste, quindi un Mac sospeso o spento recupera al primo momento utile; giorni con Mac sempre spento non hanno backup. Ogni `studio-AAAAMMGGTHHMMSS.sqlite3` (API backup SQLite, integrità/FK/schema verificati) ha un inventario `.json`: schema, conteggi per tabella, SHA256 del file e degli artefatti task, verificati contro il DB. La copia iCloud passa da un file temporaneo e viene confermata per SHA256. Retention: oltre 14 vengono cancellati i più vecchi con quel nome, mai altri file (`pre-8.1-*`, `pre-vN-*` restano finché li togli a mano). Nessun backup è eterno; iCloud conserva i dati sotto l'account Apple (cifratura end-to-end solo con Protezione dati avanzata attiva). Export leggibile su richiesta: conversazioni Markdown, documenti segretaria, artefatti Markdown originali, tutte le tabelle JSON tranne `owner_session`, `manifest.json` con SHA256. Token e chiave sessione stanno in file, non nel DB: non sono nei backup né nell'export. Log `backup.log` con soli nomi, conteggi e hash. `backups/` è ignorato da git. Test: `tests/test_backup_ops.py`. Evidenze: `P8-BACKUP-2026-10-16.md` nella change.

## Verifica

```sh
.venv/bin/python -m unittest discover -s tests -v
WORKSPACE_PYTHON="$PWD/.venv/bin/python" python3 tests/browser_gate.py
```

Browser gate: Playwright nel Python chiamante e Chrome locale; porte/dati temporanei, processi fermati, output anonimo in qa/. Contratti in docs/contracts.md; checklist autorevole openspec/changes/archive/2026-10-19-plan-personal-agent-workspace/ della root hub.

Server WSGI: Waitress 3.0.2, bind esclusivo loopback, scelta verificata con [documentazione Flask](https://flask.palletsprojects.com/en/stable/deploying/waitress/) e [release ufficiale PyPI](https://pypi.org/project/waitress/3.0.2/) il 15 ottobre 2026.

## DM, gruppi e consiglio · opt-in

```sh
.venv/bin/python app.py serve --runtime codex
```

Richiede CLI ufficiale 0.163.0 e login ChatGPT esistente; nessuna installazione o modifica credenziali automatica. Compatibilità one-turn0.163.0 verificata prima del pin; evidenze storiche0.162.1 conservate. Nel menu Prova scegli “Risposta reale · Codex” per un DM o gruppo. Senza destinatari risponde il coordinatore, con selezione rispondono solo i membri indicati; “Tutti” resta un consulto ordinario. L'app salva la coda prima dell'invio e continua anche se chiudi il browser. “Ferma run” cancella con certezza solo prima del dispatch; dopo avvio lo stop remoto non è verificato e lo stato resta da riconciliare. Un esito ignoto blocca ulteriori dispatch senza reinvii automatici. Nessun acquisto o fallback API. Usage token osservabile, costo euro e quota residua ignoti. [Contratto runtime](docs/runtime-contract.md).

Il contesto include solo ruolo, competenze pertinenti, storia corrente e brief autorizzati: oltre 96000 byte viene rifiutato prima dell'invio. Prima della migrazione v1→v2 l'app salva una copia coerente nel data-dir. Non rimuovere questa copia come parte dell'avvio.

Test live espliciti (consumano quota ChatGPT, domande neutre): `tests/real_gate.py --output <directory-evidenze>`. Non sono inclusi nella suite unittest; fake trasporto nei test non dimostra risposte provider reali. Vedi il report P3 della change per esiti e versioni profilo.

## Consiglio Product Room

Il pulsante “Consigli” apre un flusso distinto dalla chat. Inserisci obiettivo, fonti condivise come testo, opzioni, scope e pesi interi 1–3 con motivo. Sette votanti in discovery/challenge/readiness; segretaria opzionale registrata tra i partecipanti senza voto (il recap è fase 5). Sono simulazioni di ruolo sequenziali sul medesimo runtime, non agenti indipendenti. La sintesi è deterministica e conserva i riferimenti alle carte; nessun tool o esecuzione deriva da READY.

Minimo 21 chiamate, limite totale configurabile 21–63 (il form propone 35 per domande/revisioni). Token, euro e quota prima dell’avvio ignoti. Domande owner sospendono; risposte deduplicate riprendono la carta interessata. “Cambia requisiti” richiede motivo e ruoli impattati, conserva discovery non coinvolte e invalida carte dipendenti, report e marker. Revisioni non azzerano il consumo; unknown blocca sempre il consumer. Un errore certo rende il consiglio incompleto: nessun retry automatico. Una nuova revisione esplicita può rivedere contributi invalidi; nessuna revisione risolve un esito remoto incerto.

Schema 003 con backup `pre-v3-*` prima della migrazione. Council, revisioni, carte, domande, trail e artefatti restano nel DB autoritativo. Riapri da Consigli; i messaggi delle conversazioni council sono gestiti dalla macchina di stato. Stop prima dispatch è confermabile localmente; dopo avvio resta remoto non verificato. Il report READY è solo pianificazione e non autorizza azioni. Gate remoto 7.1–7.5 aperto.

Prove mirate senza provider: `tests/browser_council_integration_gate.py` (browser→backend→Worker, trasporto fixture), `tests/browser_council_gate.py` (soli snapshot HTTP). Prove provider esplicite: `tests/groups_live_gate.py` e `tests/council_live_gate.py`, entrambe richiedono `--output <nuova-directory>`. Quest’ultima conserva output anche incompleti ma elimina il DB temporaneo: non è uno strumento per recuperare sessioni operative. Non ripetere alla cieca gli esiti incerti. Vedi report P4 nella change per limiti ed esiti effettivi.

Gate UI5.1 senza listener: `WORKSPACE_PYTHON="$PWD/.venv/bin/python" python3 tests/browser_sharing_gate.py`. Browser→Flask test-client→SQLite con HTTP intercettato, distinto dalla regressione HTTP/Waitress e da qualsiasi prova provider.

## Home e segretaria · 5.5–5.6

Da ogni messaggio scegli **Aggiungi a Inbox**: salva una proposta di decisione o pendenza, poi confermala da **Home · Inbox e decisioni**. Il completamento è una dichiarazione owner, non una prova di esecuzione. Data facoltativa ISO con offset (es. `2026-10-20T15:00:00+02:00`) e fuso IANA (`Europe/Madrid`); se assente non viene inventata. **Apri fonte** recupera il messaggio esatto anche fuori pagina. **Fonti del recap** mostra solo record ancora autorizzati; il recap e le copie storiche possono conservare versioni precedenti. Nessun push o task automatico.

Dal menu Segretaria scegli **Prepara Product Room dalle fonti condivise**: seleziona brief/estratti già autorizzati alla segretaria. Preparazione estrattiva locale, nessuna chiamata AI. Il trasferimento richiede **Condividi con sette votanti e prepara form**, poi completamento opzioni/vincoli/pesi e avvio council separato. La copia condivisa è input esplicito; una revoca successiva non cancella i testi già confermati nel brief.

Nel consiglio con segretaria inclusa scegli **Crea verbale segretaria**. Sintesi locale con stato/verdetto originali, blocker/dissensi integrali e riferimenti alle carte; niente voto o consenso aggiuntivo. **Verbali salvati** conserva anche snapshot superati, distinti dal risultato corrente. Nuovo progresso/revisione invalida i vecchi verbali. Schema008, backup pre-v7/pre-v8; nessun servizio aggiunto.

Prove dedicate senza provider: `tests/browser_inbox_gate.py` e `tests/browser_secretary_documents_gate.py`, HTTP intercettato e dati temporanei. Le21 carte del secondo sono trasporto fixture, non provider.

## Primo incarico · pacchetto Product Room

Dal verbale corrente scegli **Prepara incarico Markdown**, descrivi l’obiettivo e apri l’anteprima di fonti e criteri. **Assegna e autorizza esportazione** accetta il task e autorizza solo quell’azione/versione; puoi anche salvarlo in attesa e approvare o rifiutare successivamente. Non serve una seconda conferma nello stesso ambito già approvato. Cambi a fonti o ambito richiedono nuova anteprima e incarico.

**Incarichi e risultati** e **Incarichi della conversazione** recuperano stato, responsabile, autorizzazione e file. L’esportazione prosegue con la pagina chiusa, finché `serve` resta attivo sul Mac. Produce un Markdown interno dal brief e dal verbale selezionati: nessuna nuova risposta AI, nessun tool Codex o scrittura nei sorgenti. Il file sta nel DB privato e si scarica con sessione owner; il backup SQLite lo include. Schema009 con copia coerente pre-v9.

Lo stop prima della pubblicazione viene confermato dall’esecutore locale; dopo la pubblicazione viene conservato l’effetto effettivo. Un’interruzione dubbia resta **needs_reconciliation** e blocca entrambe le code. **Verifica ricevuta senza rieseguire** può attestare il completamento solo da ricevuta/hash validi; senza prova resta incerto, senza retry. Il limite remoto Codex non cambia. Nessun daemon o servizio persistente viene installato.

Gate UI: `WORKSPACE_PYTHON="$PWD/.venv/bin/python" python3 tests/browser_tasks_gate.py`. Dati neutri;21 carte sorgenti sono fixture, l’export e il download Markdown sono reali locali. Include ACK perso, chiusura pagina, recupero e listener HTTP temporaneo fermato. Nessuna chiamata provider.
