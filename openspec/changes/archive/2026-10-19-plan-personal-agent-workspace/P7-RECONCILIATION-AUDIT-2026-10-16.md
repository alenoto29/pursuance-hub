# P7.5 · Audit riconciliazione · 16 ottobre 2026

**49/57. Blocco mantenuto per decisione owner: «Mantieni il blocco attuale».**
Nessuna modifica al contratto o al codice, nessun dispatch/provider call, replay o nuova sessione. Nessun commit/push. WIP, DB ed evidenze conservati.

## Riscontri

- DB aperto esclusivamente con SQLite `mode=ro`: run `c7100a72-e9fb-495b-9d6d-f59f24b867a7`, thread provider `01a14590-ba09-7053-a727-fdc7f5031760`, stored `failed/provider_error`, submitted=true, exit -15, remote_cancel_verified=false. Nessuna prova di esito remoto terminale. I quattro eventi storici chiamati turn.failed sono già normalizzati dal vecchio adapter: non recuperano la distinzione perduta tra diagnostico e terminale.
- 18 request,28 run,137 run_event; nessuna run attiva/in coda, nessun task operativo/artefatto in questo DB. Quarantena read-only invariata, entrambe le code restano protette.
- Lettura mirata mediante `mcp__codex_app__read_thread` del solo thread provider: errore «Could not determine whether ... exists. Unavailable or failed hosts: durable». Non attesta né assenza né terminazione remota; non è stata usata come riconciliazione.
- CLI locale0.163.0. Help ispezionato senza esecuzione di turni. L'adapter usa --ephemeral e disabilita daemon_auto_start. Nessuna lettura/copia credenziali Codex.
- Listener69490 verificato con lsof su127.0.0.1:4736; lock aperti nel data-dir p7-phone-fixture-20261016. Tailscale Running/SelfOnline true/Health[], Serve foreground privato443→4736,HTTPS200/TLS verify0. Prima verifica dal sandbox non risolveva il dominio privato; verifica read-only fuori sandbox riuscita. Nessun processo fermato o avviato.

## Confine delle capacità

La [documentazione non-interactive](https://learn.chatgpt.com/docs/non-interactive-mode) conferma che ephemeral evita la persistenza dei rollout. La [documentazione app-server](https://learn.chatgpt.com/docs/app-server) descrive thread/read sui dati salvati e turn/interrupt per un turno attivo identificato. Non stabiliscono un metodo per certificare l'esito remoto di questo exec ephemeral storico dopo l'uscita locale. È un limite delle prove disponibili, non una dimostrazione generale che qualunque recupero sia impossibile. Nessuna chiamata resume/start/fork/interrupt effettuata.

## Conseguenze nella change

7.5.2 sospensione/riconnessione fisica resta PASS già acquisito; nessuna ripetizione. Restano council remoto completo, verbale/pacchetto Markdown e download fisico iPhone. 8.1–8.7 mantengono le dipendenze OpenSpec: nessuna avanzata artificiale. Per riprendere serve nuova evidenza verificabile sul turno remoto oppure una futura istruzione owner esplicita che cambi il contratto. Non riproporre lo sblocco già rifiutato senza fatti nuovi.

Evidenze: `implementation-evidence/2026-10-16-p75-reconciliation-audit/verification.json`, decisione owner e checkpoint before-* con manifest SHA256. Nessun test ripetuto: nessun codice modificato; i risultati delle precedenti suite rimangono storici. Nessuna nuova prova fisica iPhone, quota/costo/modello effettivo ignoti. Incidente screenshot storico resta documentato e non risolto da questo audit.
