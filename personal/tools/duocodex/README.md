# DuoCodex — harness personale nativo

Una copia della vera CLI Codex, compilata dalla release open-source0.162.1 con una patch opt-in: interfaccia nativa, tool e un unico backend che usa due account ChatGPT. Il router cambia account tra i turni mantenendo la stessa chat e le shell aperte. Nessuna API Anthropic o account Claude necessario.

## Sul laptop già configurato

```bash
duocodex -C ~/pursuance-hub
```

La UI è quella nativa, con banner DuoCodex, editor, cronologia, slash command, approvazioni e quote nel footer. `/mcp` mostra le integrazioni: verificati il toolbox duocodex con14 tool e le app native dell’account. `/model`, `/permissions`, `/status`, `/agents`, `/review`, resume e fork restano nativi. La cartella di lavoro compare nella UI. La prima volta Codex può chiedere fiducia nella cartella: la scelta è registrata nel profilo dedicato.

## Installazione sul secondo laptop

Dopo il pull del repository:

```bash
sh personal/tools/duocodex/bootstrap.sh
duocodex login A
duocodex login B
duocodex -C ~/pursuance-hub
```

Richiede macOS Intel o Apple Silicon, Python3.10+, Node/npm e Xcode Command Line Tools. Lo script prepara Python e language server, installa Rust1.95 in una directory locale, scarica il sorgente pinato, applica la patch, compila e crea il comando in ~/.local/bin. La prima build ha impiegato circa20min su questo laptop. Il runtime code-mode ufficiale è riusato solo se della stessa versione, altrimenti scaricato dalla release ufficiale con verifica SHA256. Non richiede che Codex sia già installato sull’altro laptop. La directory ~/.local/bin deve essere nel PATH.

Durante i login scegli i due rispettivi account nel browser. I login sono locali a ciascun laptop. **Le quote appartengono agli account e sono condivise fra i due PC**: il secondo laptop non aggiunge quota. Git sincronizza codice, patch e installer; non credenziali, conversazioni o binari compilati.

## Tool e capacità

Nativi: shell/TTY e polling dei processi, patch e accesso ai file, immagini, ricerca web, piani, skills, subagent, MCP, app e approvazioni. Sono quelli del vero harness Codex, non chiamate al solo modello.

Aggiunti via MCP: Read, Write, Edit, Glob, Grep, NotebookEdit, WebFetch, LSP, TaskCreate, TaskGet, TaskList, TaskUpdate, AccountStatus e AccountSelect. Scritture e letture strutturate sono limitate al workspace; i task sono persistenti nel runtime locale. LSP interroga language server reali per Python, TypeScript/JavaScript e HTML/CSS/JSON. I file skills locali Codex e Claude sono collegati senza copiare credenziali; MCP aggiunti dall’utente e preferenze modello restano nel config dedicato. [Matrice completa](native/tool-matrix.md).

Sono capacità equivalenti, non codice/prompt proprietario di Claude Code. Servizi cloud esclusivi Anthropic e plugin che richiedono quel provider non diventano tool ChatGPT automaticamente. La ricerca nativa e WebFetch locale restano disponibili; non viene duplicato Bash fuori dal sandbox né sostituita l’orchestrazione Agent con un semplice subprocess.

## Account e quote

Scrivi normalmente: prima della richiesta il router legge le quote reali di entrambi. Usa il margine residuo più basso delle finestre restituite. Dopo la prima scelta mantiene l’account se l’altro non migliora il margine di oltre10 punti. Dati mancanti, blocchi o finestre esaurite escludono un account. A/B con la stessa email vengono esclusi.

Per vedere entrambi, scrivi “mostrami le quote dei due account”: il modello può chiamare AccountStatus. “Usa B dal prossimo turno” chiama AccountSelect. `duocodex status` mostra l’ultimo snapshot locale con timestamp, email e reset. Il footer nativo mostra la quota dell’account attualmente selezionato. Le quote non vengono ristampate a ogni messaggio. `--bucket NOME` seleziona un bucket realmente disponibile; il client non può inferire il bucket di ogni modello.

Il cambio modifica l’autenticazione gestita del **medesimo processo**. Non crea una nuova chat, non trasferisce il registro come testo e non riavvia il backend. Con root/subagent attivi o un’approvazione pendente, il router mantiene l’account corrente. Se quell’account esaurisce la quota mentre un agente è attivo, blocca nuove richieste; attendi/ferma l’agente e continua con una nuova istruzione. Nessun retry automatico di operazioni che potrebbero avere già avuto effetti.

Una CLI batch `exec`, `review` o `cloud` sceglie l’account una volta prima di avviare quel job. La TUI sceglie tra richieste; nessun cambio a metà job. Una sola istanza nativa per runtime locale mantiene coerenti account e config. Chiudi la finestra dopo aver terminato/fermato i lavori: il router e il backend sono locali alla sessione del launcher. Riprendi una chat salvata con `duocodex resume`.

## Dati e manutenzione

Tutto il runtime è in ~/.local/share/duocodex: accounts/A e B; native/home per sessioni/config/task; native/source per il sorgente completo; native/build per toolchain e cache; native/bin per binari e licenza. ~/.codex e Claude restano separati. La prima build è dev-small, non ottimizzata: conserva tutti i tool ma evita il costo della build release. Il progetto versiona [provenienza](native/upstream.json), [patch](native/upstream.patch), build script e toolbox. Il grande sorgente upstream e i binari non entrano nel repository. Un upgrade richiede aggiornare consapevolmente pin/patch/runtime.

Il prototipo precedente è disponibile con `duocodex --legacy`; i suoi registri testuali rimangono locali e non sono importati automaticamente nei thread nativi.

## Verifica

```bash
python3 -m unittest discover -s personal/tools/duocodex/tests -v
DUOCODEX_LSP_BIN_DIR="$HOME/.local/share/duocodex/native/runtime/lsp/node_modules/.bin" \
  "$HOME/.local/share/duocodex/native/runtime/venv/bin/python" \
  -m unittest discover -s personal/tools/duocodex/native/tests -v
```

Verificati: build sorgente, bridge WebSocket Unix, approvazioni, quota/activity guard, rollback, persistenza dei task, confini del workspace e language server reali Python/TypeScript. Test dal vivo A→B: stesso thread ID e backend PID; A avvia la sessione shell85345, B la riprende e legge i marker iniziale/finale senza riavviarla. UI nativa verificata in TTY: banner DuoCodex, quote nel footer e toolbox MCP con14 tool connessi. Il test opzionale [live_check.py](native/live_check.py) usa inferenza dei due abbonamenti e una shell di sola lettura.

Fonti: [Codex open source](https://learn.chatgpt.com/docs/open-source), [App Server](https://learn.chatgpt.com/docs/app-server), [Claude tools reference](https://code.claude.com/docs/en/tools-reference). La patch managed-auth è una personalizzazione del fork, non un’API upstream di switching.
