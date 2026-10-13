# DuoCodex — prototipo

Un terminale per scrivere a Codex usando due account ChatGPT separati. Python standard library; richiede la CLI `codex`. Protocollo verificato con `codex-cli 0.162.1` il 13 ottobre 2026.

## Avvio

```bash
sh personal/tools/duocodex/install.sh
duocodex login A
duocodex login B
duocodex status
duocodex
```

Durante ciascun login scegli **il rispettivo account nel browser**: se il browser propone quello precedente, cambia account. `status` mostra le email per verificarlo. Due login con la stessa email vengono esclusi dal routing. Il comando non importa il login già usato dalla desktop app: accedi una volta a entrambi i profili dedicati.

Esegui `duocodex` dalla cartella del progetto su cui vuoi lavorare, oppure `duocodex -C /percorso/progetto`. Ogni progetto conserva la propria conversazione. Sul secondo laptop esegui nuovamente installazione e login: Git sincronizza il codice, non credenziali e conversazioni locali.

## Comandi nella chat

| Comando | Risultato |
|---|---|
| `/status` | Aggiorna e mostra disponibilità, durata delle finestre e reset |
| `/account auto` | Selezione automatica, default |
| `/account A` o `/account B` | Preferenza manuale, rispettando comunque i limiti |
| `/new` | Archivia il registro locale corrente e apre una nuova conversazione |
| `/quit` | Chiude il client |
| Ctrl-C durante un turno | Chiede a Codex di interrompere il turno; una seconda pressione chiude |

Vicino al prompt compare una sola riga con le percentuali **residue**, senza ristampare email e tabelle a ogni richiesta:

```text
A*: 5h 100% · sett. 100%   |   B: 5h 66% · sett. 90%
Tu >
```

L'asterisco indica l'account dell'ultimo turno. Al primo avvio, senza turni precedenti, nessun account ha l'asterisco. Email, bucket e orari di reset sono disponibili con `/status` o `duocodex status`; le quote vengono comunque lette prima e dopo ciascun turno. Un cambio account mostra una breve notifica. Se nessun account è disponibile, mostra anche il motivo e i reset.

Una riga per richiesta, risposte in streaming, comandi e risultati visibili. Le operazioni shell mostrano `Eseguo: ...` e il risultato; ricerca web e tool MCP mostrano la loro attività. Le approvazioni di comandi/file e le domande dell'agente sono gestite nel terminale. Le richieste del protocollo non supportate vengono rifiutate esplicitamente. Il prototipo usa workspace-write e on-request; non è la TUI nativa e non include tutti i suoi slash command, allegati, editor o flussi MCP.

Il modello gira **dentro l'harness del vero Codex app-server**, che gestisce shell, modifiche ai file e gli altri tool disponibili. Una risposta a `ciao` può usare solo testo. Le prove reali del 13 ottobre 2026 hanno verificato una chiamata shell di sola lettura, con comando, output ed exit code: il tool calling è attivo. I profili separati non importano automaticamente i tuoi MCP/plugin globali.

La cartella di lavoro compare all'avvio: lancia `duocodex` dentro il progetto che vuoi modificare oppure usa `-C`. Avviarlo dalla home significa lavorare sulla home, senza le istruzioni specifiche di un repository.

## Come sceglie l'account

Prima di ogni richiesta legge `account/rateLimits/read`. Usa il bucket `codex` e tutte le finestre restituite, senza presumere che la prima sia sempre di cinque ore. Per ogni account prende la percentuale residua più bassa tra le finestre. Esclude account senza login ChatGPT, dati incompleti, blocchi espliciti del server o almeno una finestra esaurita.

Parte con l'account avente più margine; a parità, preferisce quello il cui reset della finestra più lunga arriva prima. Mantiene l'account attuale finché l'altro non offre oltre 10 punti percentuali di margine in più, salvo esaurimento dell'account corrente. Esempio: A ha 80% sulle cinque ore ma 5% sulla settimana, B ha 40% e 60%: sceglie B. È un criterio trasparente, non una previsione del consumo del prossimo task.

`--bucket NOME` permette di scegliere un altro bucket effettivamente restituito. `--model NOME` imposta un modello comune; omesso, Codex usa il suo default nei due profili dedicati. Il client non può dedurre automaticamente quale bucket corrisponda a ogni modello: verifica i bucket di `status` quando cambi modello. Un bucket assente non viene sostituito con un altro.

Le quote rimangono quelle dei rispettivi account. Quando entrambi sono esauriti, non invia richieste e mostra i reset disponibili. Non usa API key né acquista crediti. I reset sono visualizzati nel fuso locale del terminale.

## Continuità e limiti del prototipo

Sullo stesso account riprende il thread esistente. Quando cambia account crea un thread nuovo e passa come testo il registro completo delle richieste originali, risposte e item dei tool ricevuti. Il registro non viene troncato silenziosamente. Rimane comunque un **handoff testuale**, non il trasferimento dello stato interno del modello, dei tool aperti o della sua memoria nascosta. Istruzioni di progetto vengono rilette da Codex; i profili dedicati non copiano la configurazione globale, i plugin e gli MCP del tuo login desktop.

Il trasferimento aggiunge contesto e può consumare quota o superare la context window con conversazioni molto lunghe; in quel caso la richiesta fallisce e il registro resta disponibile. `/new` permette di iniziare una nuova conversazione, conservando un archivio della precedente. Non ci sono sintesi automatiche a perdita di informazione.

Se un turno fallisce o viene interrotto, il client salva quanto ricevuto e aspetta una nuova istruzione: **non ripete automaticamente operazioni su un altro account**. Dopo un crash tenta di riconciliare il turno tramite `thread/read`; se non riesce, si ferma conservando il marker pendente. Se l'invio non era stato confermato, registra l'esito sconosciuto, recupera gli item disponibili e apre un nuovo thread al prossimo invio. Prima di continuare, controlla lo stato reale dei file. Un lock impedisce due istanze dello stesso client sullo stesso progetto.

## Dati e verifica

Login, log diagnostici e registri stanno in `~/.local/share/duocodex/`, con directory 0700 e file del client 0600. I registri contengono il testo delle tue richieste e gli output dei tool: conservarli localmente fa parte del funzionamento. Nessun dato viene copiato in Git. `~/.codex` e il login desktop restano indipendenti.

```bash
python3 -m unittest discover -s personal/tools/duocodex/tests -v
```

Test offline con subprocess che simula il protocollo: selezione quote, esaurimento settimanale, dati mancanti, duplicati, isolamento, persistenza, handoff, fallimenti, recupero e visualizzazione compatta. Smoke test sul vero app-server: handshake, account/read e thread/start; dopo i login, prove di inferenza con shell di sola lettura sui due account. Il trasferimento del registro è coperto dai test offline; non è ancora stato collaudato dal vivo per lunghe sessioni agentiche.

Fonti del protocollo: [App Server](https://learn.chatgpt.com/docs/app-server), [Autenticazione](https://learn.chatgpt.com/docs/auth).
