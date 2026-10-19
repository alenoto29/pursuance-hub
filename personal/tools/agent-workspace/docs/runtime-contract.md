# Contratto runtime P3

Pin corrente: CLI ufficiale Codex **0.163.0**, `codex exec --json`, modello `gpt-6.1-sol`, sessione ChatGPT già salvata sul Mac definitivo. Le evidenze P0–P6 sotto usano storicamente **0.162.1**, preservata come versione verificata precedente. Nessuna API key, lettura/copia di credenziali, pagamento API o fallback provider. Auth e versione verificate prima di ogni lancio; versione differente o login non ChatGPT falliscono prima della richiesta. Quota e importo monetario restano ignoti; usage registra token, non euro.

Compatibilità P7.5: versione locale0.163.0 rilevata prima del dispatch. OpenAI Docs cercata e pagine ufficiali non-interactive/auth/CLI aperte prima di manuali e probe. Copia isolata dell'adattatore con nuovo pin esatto e sei ulteriori feature false (daemon_auto_start, tool_suggest, tool_call_mcp_elicitation, skill_mcp_dependency_install, auth_elicitation, multi_agent_v2) completa una NUOVA richiesta neutra con nonce in4.63s, exit0, senza tool osservati. Identico codice poi applicato; nessun range o fallback di versione.107 test backend PASS, incluso rifiuto prima dispatch di versioni precedenti/future e auth nonChatGPT. Questa è compatibilità one-turn, non una nuova verifica council21carte o remoto; costo/quota/modello effettivo ignoti e stop remoto non verificato. Prompt, parsing, modello, profili e policy unknown invariati. Evidenza P7-RUNTIME-COMPAT-2026-10-16 nella change.

Il successo neutro P0 resta l'evidenza acquisita: `.tmp/workspace-runtime-spike/result.json` e `events.jsonl`, documentati in `openspec/changes/archive/2026-10-19-plan-personal-agent-workspace/runtime-spike.md`. Non è stato ripetuto il 2+2. Le prove aggiuntive ERROR, timeout e stop sono in `implementation-evidence/2026-10-15-p3/adapter-probes.json` nella change. Un modello deliberatamente non valido ha prodotto un error-item non ammesso: processo fermato, esito conservativo `needs_reconciliation`; non si dichiara una cancellazione o una risposta remota completata.

## Interfaccia

`runtime.execute(prompt, on_event=None, stop_event=None, timeout=120)` restituisce un dizionario:

| Campo | Significato |
| --- | --- |
| requested_model / effective_model | modello richiesto immutabile / null: JSONL non conferma il modello effettivo |
| state | completed, failed, cancelled oppure needs_reconciliation |
| text | risposta solo su completed, stringa vuota negli altri casi |
| provider_thread_id | identificatore nativo osservato, oppure null |
| usage | oggetto usage del turn.completed, oppure null; nessun prezzo dedotto |
| error | codice locale sanificato, oppure null; niente stderr o errori provider grezzi |
| submitted | processo exec avviato: possibile invio, non prova di accettazione server |
| exit_code | codice processo, oppure null se non avviato |
| local_process_stopped | nessun processo adapter ancora attivo al ritorno |
| remote_cancel_verified | sempre false |

`on_event` riceve thread.started (provider_thread_id), turn.started, turn.completed (usage), turn.failed (errore sanificato), error (diagnostico intermedio sanificato) e text.partial (snapshot testo, complete=false). Lo snapshot sostituisce la porzione corrente, non è un delta da concatenare; il chiamante può conservarlo come testo incompleto. turn.completed nel callback è provvisorio: il chiamante pubblica soltanto dopo il risultato completed. Gli item reasoning e i diagnostici non sono inoltrati. L'adattatore non conserva transcript, stderr o prompt. Il chiamante conserva manifest e risultato per la propria run persistente.

Successo richiede **turn.completed, almeno un agent_message e exit 0**, senza errore. Solo turn.failed esplicito, senza errori locali o terminali contraddittori e con uscita naturale del processo, produce failed. Top-level error è un diagnostico intermedio e non attesta esito terminale. Interruzione, timeout, protocollo inatteso, tentativo tool, output troppo grande, callback fallita o uscita senza conferma completa produce needs_reconciliation dopo aver fermato il processo locale. cancelled esiste soltanto per stop prima di avviare exec. Un risultato dubbio non viene mai ripetuto o ripreso automaticamente. Non esiste endpoint remoto verificato per status/cancel/resume: il solo thread ID non riconcilia l'esito remoto.

## Isolamento e capacità

Ogni invocazione usa un cwd temporaneo vuoto fuori dal repository, istruzioni controllate esterne al cwd, stdin per il prompt, sessione ephemeral, sandbox read-only e approval never. Config utente e rules ignorate; document discovery azzerata, host skills escluse, tool shell, web, image, app, plugin, hook, memoria, multi-agent, browser, computer, code mode, sleep e goals disabilitati come nello spike P0. Il processo eredita soltanto PATH/HOME/TMPDIR/LANG/LC_ALL/CODEX_HOME; tutte le variabili API key e del provider vengono escluse. L'auth resta gestita dalla CLI; non viene letta dall'applicazione.

Gli unici item ammessi sono agent_message/reasoning/plan e i due diagnostici startup già osservati in P0. Un item sconosciuto, qualsiasi tool o richiesta approval ferma il processo e non esegue un handler applicativo. Nessun task operativo, council o azione con effetti è disponibile. Questo perimetro non è una sandbox contro processi ostili dello stesso account Mac; i gate remoti restano aperti e i dati usati restano fixture neutre.

Testo risposta massimo 16000 byte UTF-8; superamento = runtime_text_limit e needs_reconciliation, mai troncamento spacciato per risposta completa. Input massimo 128 KiB; output totale stdout+stderr massimo 1 MiB e riga JSON massimo 128 KiB. stdout e stderr drenati senza bloccare; timeout e stop controllati anche senza righe complete. Stop usa SIGTERM al gruppo locale, poi SIGKILL dopo due secondi se necessario; l'arresto locale non certifica lo stato server. Nessun retry/resume/replay implementato.

Le capacità più ampie documentate per CLI/app-server (tool, approval interattivi, resume, provider API key) non sono attivate dall'adattatore. Il client ChatGPT UI non offre qui un contratto di integrazione verificato; app-server richiederebbe gestire più capacità e protocolli senza beneficio per questo turno isolato. La scelta CLI riusa l'invocazione reale P0 senza dipendere dal runtime DuoCodex.

Fonti ufficiali di riferimento, verificate il 15 ottobre 2026 dal coordinatore: [CLI reference](https://learn.chatgpt.com/docs/cli/reference), [non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode), [auth](https://learn.chatgpt.com/docs/auth), [pricing](https://learn.chatgpt.com/docs/pricing). I flag effettivi sono stati confrontati anche con `codex exec --help` della versione locale; le evidenze runtime prevalgono sulle capacità genericamente documentate.

## Estensione P4

Lo stesso adattatore senza nuovi flag esegue risposte di gruppo e carte council testuali. Nessuna capacità tool, remote-status/cancel/resume o account è stata ampliata. L’app orchestra una run alla volta e usa policy specifica per la carta, separata dal testo di chat. I ruoli council sono simulazioni funzionali sequenziali; sintesi e validazioni sono locali. Documentazione ufficiale riletta prima dell’estensione: [non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode), 16 ottobre 2026 locale. Il provider reale ha completato11 risposte gruppo e6 discovery; settima run failed/provider_error, consiglio incompleto senza replay. Non è una prova di council reale completo.

## Verifica gate P4 · prosecuzione 16 ottobre 2026

Nuova sessione indipendente: 21 carte provider valide, sette per round, 21 chiamate senza retry/replay. Report/handoff/marker READY concordi e solo planning_only; hash prompt/fonti, sequenzialità, isolamento, DAG e aritmetica verificati. La prova precedente incompleta resta immutata. Nessun flag, modello richiesto o capacità adapter modificato. Stop/status remoti, modello effettivo, costo e quota restano non verificati o ignoti. Evidenze: `openspec/changes/archive/2026-10-19-plan-personal-agent-workspace/P4-GATE-2026-10-16.md`.

## P5 · estratti espliciti (5.1)

Assemblaggio `p5-sharing-v1`: le nuove richieste di chat includono solo estratti
confermati e autorizzati, con provenienza e audience fissata alla preview. Policy e
hash dei prompt cambiano; adapter, modello richiesto, strumenti e flag restano invariati.
Council escluso dal trasferimento automatico. Il controllo stale prima del dispatch
comprende gli estratti; revoche su run avviate richiedono stop senza certificare quello
remoto. Nessuna nuova chiamata provider o replay live in questa consegna.

OpenAI Docs applicata prima delle modifiche, con lettura effettiva della
[documentazione ufficiale non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode)
il 16 ottobre 2026 locale. Restano validi i limiti della CLI già verificati in P3/P4:
nessuna nuova capacità remota dichiarata. Evidenze e contesti provider del gate4.8
restano storici, immutati, planning_only.

## P5 · memoria, riepiloghi e recap (5.2–5.4)

Policy applicativa corrente `p5-secretary-v1`. Le memorie sono dati per conversazione
con fonte e versione; riepiloghi estrattivi parziali con copertura dichiarata, invalidati
quando cambiano autorizzazioni/memoria. Scan/wrap/review ricevono soltanto record app
consentiti al DM segretaria e manifest esplicito del delta. Nessuno scanner della skill
secretary originale eseguito. Snapshot/profili storici e adapter invariati, nessun nuovo
flag o tool. OpenAI Docs applicata prima delle modifiche: pagina ufficiale
[non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode) cercata e
aperta il16 ottobre2026. Nessuna nuova capacità CLI desunta dalla documentazione.

Tre nuove richieste provider scan/wrap/review su fixture neutra completate e ispezionate:
fonti autorizzate citate, decisioni proposte e limiti espliciti, nessun task automatico.
Non sono replay dei council o delle prove precedenti. Stop/status remoti, quota,
costo euro e modello effettivo restano non verificati/ignoti. Evidenze5.2–5.4 separate
nella change; gate4.8 acquisito planning_only e gate remoti aperti.

## P6 · executor interno distinto

Il nuovo TaskWorker esporta soltanto un Markdown interno dai record selezionati,
con autorizzazione e ricevuta specifiche. Non chiama Codex, non abilita tool e non
modifica prompt, flag, profili o auth. queue_worker coordina il claim con gli stati
operativi locali sotto transazione SQLite; unknown di una delle due code blocca
entrambi i dispatch. Il consumer locale è gestito da serve, non da un nuovo servizio.
La sua ricevuta locale può riconciliare l’esportazione senza replay; non offre
status/cancel remoto Codex. OpenAI Docs cercata e pagina ufficiale
[non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode) aperta
prima delle modifiche.0 nuove chiamate provider per fase6.

## P7.5 · Correzione classificazione esiti (16 ottobre 2026)

`error` non imposta il flag di fallimento terminale. Un successivo completamento valido può riuscire; EOF/nonzero senza terminale resta incerto. Errori locali (stop, timeout, parsing, callback, limiti/tool) prevalgono su qualunque fallimento precedente. Terminali completed+failed contraddittori e processo terminato da segnale restano needs_reconciliation.

Il risultato espone terminal_event e al massimo32 diagnostics con event_type, elapsed_ms, detail_sha256, detail_bytes. Nessun messaggio/codice provider libero o stderr grezzo viene copiato. Eventi e risultato sono già correlati dal Worker a run_id/request_id e timestamp nel DB; nessun nuovo servizio telemetry, dipendenza o retry. Le impronte distinguono dettagli identici, non certificano la causa. Domande diagnostiche: errore intermedio o terminale? quale interruzione locale? quando/quanto spesso e su quale run?

I failed/provider_error storici con submitted=true e senza terminal_event sono messi in quarantena tramite lettura dei run_event: stop di entrambe le code e rifiuto delle revisioni correlate. DB e stati storici non sono riscritti. Non usare una nuova sessione/data-dir per aggirare la quarantena; non esiste qui un contratto verificato di status/cancel remoto. La causa storica resta ignota.

OpenAI Docs cercata e pagina non-interactive effettivamente aperta prima delle modifiche: https://learn.chatgpt.com/docs/non-interactive-mode. Documenta error e turn.failed come tipi distinti; le precedenze conservative sono policy applicativa verificata su fixture. Versione, modello, flag, auth e capacità remote invariati.

## Owner-approved archival of the legacy text-only result

Later explicit owner instruction «faccimao nuovo test, teniamola in archivio come storico fa niente» supersedes keep-quarantine for the identified legacy result. POST /api/runs/{id}/archive-unknown requires authenticated owner+Origin/CSRF, reason, acknowledge_remote_unknown=true, allow_new_work=true. Only a legacy failed/provider_error with tools=[], submitted=true, local_process_stopped=true and no terminal_event is eligible. It appends owner_abandoned_unknown to existing run_event with full original run/event fingerprint; historical run/council/event rows are not rewritten.

The archived council is shown as archived_unknown with stored_state retained in the response, cannot be answered/revised/dispatched/stopped into another state, and remains frozen on context updates. The abandoned run remains failed/provider_error historically; unknown_archive explicitly says remote_outcome=unknown, remote_cancel_verified=false, cost_eur=null, replayed=false. A duplicate archival operation returns the same receipt. A changed fingerprint or any other unresolved unknown keeps the queues blocked. No general bypass for active/tool/operational unknowns was added.

This is an application administrative decision, not remote reconciliation or a verified Codex cancel/status capability. Owner-authorized new work is separate; old requests/council never replay. OpenAI Docs non-interactive page searched and opened before the change.119backend and8runtimebrowserfixturePASS. New council trigger over privateHTTPS fromMac is not claimed to be a physical-phone trigger.

Owner explicitly confirmed pressing Ferma onR2 and then selected «Archivia anche questo e avvia un test nuovo». Narrow extension:the exact run ID must be confirmed separately for needs_reconciliation/local_stop_remote_unknown with cancel_requested=1,tools=[],submitted=true,local_process_stopped=true and matching outcome error. All active and uncertain states remain checked by runtime_dispatch_blocker;only a valid exact-run fingerprint receipt exempts that archived run. A different unknown or changed fingerprint still blocks all queues.120backendPASS. No general unknown bypass or automatic abandonment. The original narrow code revision removing raw-state guards was rejected by automatic review;it was not applied. Approved alternative centralizes all three original blocking states with exact receipt validation.
