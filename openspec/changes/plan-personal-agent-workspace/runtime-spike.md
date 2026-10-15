# Task 1.5 · Codex con account owner · 2026-10-15

Esito: **PASS limitato alla fattibilità di una risposta isolata**. Autorizzazione diretta Alessandro: «codex con il mio account». Nessuna app collegata e nessuno degli otto worker dichiarato operativo.

## Contratto e risultato osservati

- CLI ufficiale locale `codex-cli 0.162.1`; il link in `~/.local/bin/codex` punta al pacchetto standalone Codex, non al wrapper DuoCodex.
- `codex login status`: sessione ChatGPT confermata; login API key non rilevato. Nessun token o file credenziali letto, copiato o stampato.
- Avvio con `codex exec --json`, configurazione utente ignorata per l’invocazione, auth forzata a ChatGPT e ambiente ripulito dalle variabili API key. Modello richiesto: `gpt-6.1-sol`, già scelto nella configurazione locale; il modello effettivo server non è riportato autonomamente dagli eventi della prova.
- Directory temporanea vuota fuori repository, sandbox read-only, nessuna istruzione progetto caricata (`project_doc_max_bytes=0`). Shell, immagini, browser, app/plugin, hook, memoria, multi-agent e ricerca web disabilitati nell’invocazione. Nessun file/account di lavoro fornito nel prompt.
- Domanda fittizia: `Quanto fa 2 + 2?`, JSON con risposta, frase italiana e nonce di correlazione. Risultato verificato: `answer=4`, `message="Due più due fa quattro."`, nonce uguale a quello inviato.
- Thread nativo: `01a13feb-06f8-7a73-ab73-992a543e5f47`.
- ID locale della prova: `11c72dab-c446-41ce-af2f-38cd59d814c7`. È un ID del wrapper, non una run ID attribuita dal provider.
- Sequenza osservata: `thread.started` → avvisi di configurazione → `turn.started` → `item.completed` di tipo `agent_message` → `turn.completed`; exit code 0, 7,27 secondi. Nessuna chiamata strumento negli eventi.
- Usage esposto: 11.486 input token, 0 cached input, 53 output, 0 reasoning output. Il volume input include overhead non attribuibile dal JSONL al solo breve prompt; non si certifica un manifest completo delle istruzioni effettive.

## Stato, errore e stop

Il wrapper registra la richiesta prima dell’avvio e non ripete una prova già registrata. Un turno avviato che termina senza esito va in `needs_reconciliation`; nessun retry automatico. I file effimeri della CLI non sono una coda persistente dell’app.

Per la prova il limite locale è 120 secondi; il wrapper può inviare SIGTERM al gruppo del processo che ha creato. Questo arresta il client locale: **non dimostra cancellazione remota né rimborso quota**. Integrazione futura: `cancel_supported=false` fino a verifica di un’operazione nativa e del suo esito. Il consiglio non deve promettere uno stop remoto sulla base di questa prova. L’interruzione remota non è stata testata con un secondo turno a pagamento/quota.

Gli errori di bootstrap non sono successi. Sono stati conservati due tentativi precedenti alla risposta:

1. Config rifiutata prima di qualsiasi evento: la versione installata non riconosce `tools.view_image` in strict config; usato il flag locale `features.view_image=false`.
2. Avvio interrotto prima di `turn.started`: un avviso `item.type=error` era stato scambiato dal wrapper per un tool; stdin ereditato lasciava inoltre la CLI in attesa. Corretti classificazione degli avvisi e stdin chiuso. Archivio conservato; non viene rivendicato un esito remoto per quel thread. Nessun turno iniziato osservato in quel tentativo.

Una sola risposta finale e un solo `turn.started` sono presenti fra i tentativi registrati. Il wrapper ora rifiuta ulteriori invocazioni quando trova il risultato completato; i retry espliciti sono ammessi solo per gli esatti casi di bootstrap codificati, mai per un turno avviato.

## Limiti e costi

Il metodo account riusa l’autenticazione salvata secondo il flusso ufficiale. Quota residua, canone effettivo, costo monetario di questa richiesta e idoneità del piano non sono esposti/accertati dal risultato: **unknown**, non zero o illimitati. Nessun acquisto, API key o cambio account effettuato.

Due avvisi non fatali sono rimasti visibili: `skip_host_skill_discovery` è in sviluppo; code mode è indisponibile con il suo host disabilitato. Il turno ha comunque completato la risposta senza tool. Prima dell’integrazione, 3.1–3.3 devono ricontrollare queste opzioni sulla versione installata e verificare il manifest/isolamento effettivo. La prova non carica né valuta le competenze dei profili e non abilita strumenti operativi.

## Evidenze locali e riproduzione

Directory `.tmp/workspace-runtime-spike/` (gitignored, solo su questo Mac):

- `result.json`: esito, ID, token, risposta e capacità non verificate.
- `events.jsonl`: sequenza CLI reale.
- `invocation.json`, `prompt.txt`, `schema.json`, `instructions.txt`: input esatti della prova, senza credenziali.
- `stderr.log` e due cartelle `config-failure-*`: bootstrap conservato.
- `run_once.py`: wrapper standalone; **non rilanciare** per controllare una run già conclusa. Leggere il risultato, non consumare un altro turno.

Nessun processo della prova rimasto attivo; directory di lavoro temporanea rimossa. Il Codex installato e la configurazione personale non sono stati modificati. Nessuna modifica a DuoCodex.

## Fonti ufficiali controllate

- [Modalità non interattiva](https://learn.chatgpt.com/docs/non-interactive-mode): exec, JSONL, output schema e riuso dell’autenticazione salvata.
- [Autenticazione](https://learn.chatgpt.com/docs/auth): login con account e confine delle credenziali.
- [Configurazione](https://learn.chatgpt.com/docs/config-file/config-reference): login forzato, controllo shell, contesto progetto e web; la prova locale evidenzia la differenza di nome per view_image.

## Prossimo gate

**1.6: accesso privato da iPhone fisico su rete mobile**. Richiesta disponibilità dispositivo inviata ad Alessandro. Nessun tunnel o servizio di rete installato/configurato. La fondazione 2.1 resta subordinata a quel gate; il PASS 1.5 non certifica l’app V1.
