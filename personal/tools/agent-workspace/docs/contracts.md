# Contratti P1

Schema v1 SQL 001 + PRAGMA user_version. UUID server, DM stabili dm-{worker_id}, ordering messaggi seq e cursor eventi monotoni (gap validi). Autore NULL = owner autenticato; autore worker vincolato a membership. reply_to stessa conversazione. Brief immutabili via trigger, grant revocati conservati. Gruppi a membri fissi e coordinatore membro. Nessun task operativo dalla chat.

Profili dal registry della change; shared/profile/source_refs validati e hashati, snapshot istruzioni nel DB. Modifiche fonti richiedono incremento profile_version. Nuova richiesta verifica hash/file, registra versione, hash/fonti, conversation/reply, brief_revision/grant e mode simulation. Competenze sono riferimenti validati, non istruzioni già caricate da un modello. Assembly/cap provider fase 3. Nessun altro DM nel manifest. Revoca cambia manifest futuri; quelli precedenti immutati. Fixture sincrone e atomiche: nessuna run attiva al cambio brief; stop di runtime reale fase 3.

Letture/mutazioni richiedono sessione owner. Host esatto e loopback; modalità locale senza fiducia header identità/proxy. Mutazioni: Origin esatto + X-CSRF-Token restituito da login/bootstrap (login solo Origin+token owner). Cookie HttpOnly/SameSite Strict, durata otto ore; HTTP solo loopback. No CORS, no-store, CSP/no framing. File privati solo owner Mac. Processi ostili sotto stesso account Mac fuori confine.

Modalità remota P7 opt-in: `--remote-origin https://<host>.<tailnet>.ts.net --tailscale-owner <login-esatto>` insieme, solo `serve`. Origine HTTPS canonica senza path/porta/userinfo; errore di configurazione prima di inizializzare il DB. Waitress rimane su 127.0.0.1, considera soltanto X-Forwarded-Proto da quel peer, elimina gli altri header proxy e non riscrive Host o REMOTE_ADDR. L'app richiede peer 127.0.0.1, Host/schema esatti e Tailscale-User-Login owner su ogni route, inclusi shell/login/static, poi token/sessione e Origin/CSRF usuali. Identità sola non autentica una sessione. Serve rimuove gli header identità in ingresso e inserisce l'identità Tailscale; mai usare Funnel. Cookie remoto `__Host-agent_workspace`, Secure/HttpOnly/SameSite Strict, Path=/, nessun Domain. Logout revoca la sessione nel DB. Accesso loopback con identità arbitraria è escluso solo per processi ostili sullo stesso Mac/account, non per LAN/tailnet; token/sessione restano comunque richiesti. Nessun ProxyFix globale. Le prove WSGI simulate non attestano TLS né iPhone: gate7.2 corrente aperto finché HTTPS reale non verificato.

| Metodo / percorso | Contratto |
| --- | --- |
| POST /login | {token}; csrf e cookie |
| POST /logout | cancella sessione |
| GET /api/bootstrap | worker/profili e conversazioni/membri, csrf, mode |
| POST /api/conversations | {name,members:[worker_id],coordinator}; nuovo gruppo |
| GET /api/conversations/{id}/messages | ?before=seq&limit=30 max100; ordine cronologico, before precedente, cursor, context |
| POST /api/conversations/{id}/messages | {request_id,text,recipients:[],reply_to:null,fixture:success\|error\|interrupt}; request/messages/runs 201 nuova, 200 duplicata |
| GET /api/requests/{id} | risultato e manifest per destinatario |
| GET /api/events | ?conversation_id=id&after=cursor; max100; risolvi request, unisci per message.id |
| GET /api/projects | progetti, revisioni, conversazioni autorizzate |
| POST /api/projects | {name,brief,conversations:[]} |
| PUT /api/projects/{id} | come POST + expected_revision; nuova revisione e grant/revoca atomici; conflitto se obsoleta |

Testo trimmed 1–8000 caratteri, request_id 1–120, destinatari unici membri. Lista vuota → coordinatore; esplicita → selezionati. Nessun parsing @nomi o ricorsione AI. DM unico collega. Payload canonicalizzato con recipients ordinati, chiave globale legata anche a conversazione/fixture/reply. Intento diverso →409. Commit richiesta/messaggi/run/evento atomico. Fixture error/interrupt produce failed/cancelled senza risposta. Retry non riesegue destinatari completati né trasforma fixture failed in successo. Nessun dispatch esterno o council. Browser conserva pending prima del submit, cattura cid e riusa chiave al retry; cambio bozza non modifica pending. Tutto testo via textContent.

Errori JSON {error:{code,message}}: 400 invalid_input/invalid_json/invalid_cursor/invalid_recipient/invalid_reply/invalid_fixture; 401 unauthorized; 403 untrusted_host/origin_denied/csrf_denied; 404 not_found; 409 request_conflict/revision_conflict/profile_unavailable/constraint_conflict; 413 body >128kB. Rete senza risposta = accettazione non confermata, nessuna bolla ottimistica. Recupera/riprova usa stessa chiave. Recupera testo nella bozza prepara nuovo intento e avvisa che quello precedente potrebbe già esistere.

## P3 · runtime DM opt-in

Schema 002 (user_version=2) conserva i record P1 e allarga modalità e stati; prima della migrazione viene creata una copia SQLite coerente `pre-v2-<uuid>.sqlite3` nella directory dati ignorata. Nessuno snapshot storico viene riscritto. Restore supporta v1/v2, senza dispatch; il primo serve migra v1. Il solo `serve --runtime codex` abilita il consumer e i DM reali; avvio normale rimane simulazione. Un lock OS per DB protegge il consumer, una run alla volta. I gruppi reali, strumenti e approval operativi non sono supportati.

POST messages accetta `mode: simulation|real` (default simulation), reale solo DM e fixture success. Payload/hash della richiesta includono mode; replay identico restituisce ID/stato corrente, conflitto per intento diverso. Accettazione queued, prompt esatto e manifest sono committati prima del dispatch. Dopo riavvio queued rimane eseguibile; running/cancel_requested diventa needs_reconciliation senza replay. Lo stato ignoto blocca ulteriori dispatch. La riconciliazione dichiara il limite CLI e non inventa un esito; non esiste comando per saltare questo blocco. Il processo può continuare senza browser aperto; Mac spento/sospeso non offre esecuzione.

`POST /api/runs/{id}/cancel {}`: queued→cancelled prima dispatch; running→cancel_requested; stop locale termina in needs_reconciliation, mai cancellazione remota confermata. `POST /api/runs/{id}/reconcile {}`: restituisce stato durevole ed evento di capability remota assente, nessun nuovo start. Entrambi richiedono sessione+Origin+CSRF. GET requests espone events correlati, partial_text, thread, usage/error normalizzati, context_stale; non espone il prompt grezzo. Eventi globali aggiornano la richiesta via cursor; risultato finale solo dopo completamento adapter. Testo parziale è separato dalla risposta finale.

Policy app (`context.POLICY_VERSION`) → shared-instructions → profilo versionato → knowledge shared e pack/provenienza del solo ruolo → dati autorizzati (brief/grant e cronologia della sola conversazione, con ID e testo attuale). Tutti i pack pertinenti sono piccoli e caricati integralmente. Manifest `loaded` registra full/bytes/hash effettivi, `prompt_sha256` vincola l'input esatto. I file registry sono pin nel profilo; knowledge shared e registro shared hanno versione content-addressed (hash nel manifest di ogni run), distinta dalla profile_version. Policy ha versione e hash. Nessun riassunto/troncamento automatico: cap completo 96000 byte UTF-8, superamento 413 context_limit senza accettazione né dispatch; ridurre input/brief o aprire nuova conversazione.

La skill segretaria è solo provenienza validata, omessa dal prompt con motivazione nel manifest: si carica il profilo adattato, mai lo scanner o una skill globale. I profili rimangono proposti/non installati nell'ambiente: l'app li legge, non configura agenti host. Nessuna lettura credenziali, account, altri DM o filesystem di lavoro dal modello. Le istruzioni di base native Codex e il modello effettivo non sono integralmente osservabili nel JSONL: il manifest prova il contenuto applicativo consegnato a stdin, non il prompt server completo.

Queued con contesto progetto cambiato fallisce prima dispatch; aggiornamento/revoca di un brief usato da una run attiva richiede stop, conserva il manifest iniziale e mostra context_stale. Storico ed evidenze immutabili possono conservare revisioni revocate. Dopo SIGKILL una CLI figlia potrebbe restare orfana: lo stato unknown non prova il suo arresto. Nessun replay né servizio persistente aggiunto.

## P4 · gruppi e consiglio

Schema 003, backup coerente v2 prima migration e restore schema1/2/3 senza dispatch. Nessuno snapshot profilo storico modificato. Mode real ora ammette gruppi: una request, run per membro selezionato nell’ordine membership; contesti fissati prima fan-out, assenza selezione→coordinatore. expected/completed/failed e singoli esiti persistenti. Retry non rilancia neppure gli esiti falliti; unknown globale blocca le rimanenti queued. @nomi generati o citati non instradano.

POST `/api/councils` {request_id,conversation_id,brief:{objective,scope,sources:[],options:[{id,label}],weights:{role:1..3},weight_reason,max_runs:21..63,secretary:false}}. GET `/api/councils` {councils:[snapshot]}; GET `/api/councils/{id}` snapshot completo. POST `/{id}/answer` {request_id,question_id,revision_id,answer}; POST `/{id}/revise` {request_id,expected_revision,brief,reason,impacted_roles:[]}; POST `/{id}/cancel` {}. Tutte le API hanno medesime sessione/Host/Origin/CSRF della chat. Mutazioni deduplicate per intento; revisione domanda obsoleta→409. Avvio/risposte/revisioni richiedono runtime abilitato; consultazione/stop restano disponibili. Nessuna chat ordinaria alle conversazioni council gestite.

Ogni carta riceve policy council, shared/profile/competence e metadata autorizzati: brief, carte valide pertinenti, risposte della revisione corrente, cruxes e candidato. Nessuna cronologia raw council (include carte obsolete), altro DM o lettura automatica URL/file elencati in sources. Prompt esatto/hash e revision/card ID nel manifest; strumenti invariati e vuoti. Sette carte JSON firmate per round, schema rigoroso, nessuna sostituzione in caso di invalidità. Domande sono record persistenti con ruolo/round/revisione/scope; la sessione attende senza dispatch. Risposta owner genera solo carta interessata e conserva storico. Discovery non coinvolte restano valide dopo revisione selettiva; tutti i round successivi dipendono dal round condiviso e vengono invalidati. Options/pesi cambiati richiedono tutti i ruoli; in dubbio selezionare tutti. Consumo totale non si azzera, massimo63 e nessun loop automatico.

Nei round1/2 senza domanda owner, tasks richiede almeno un task delimitato con acceptance; array vuoto respinto. Prompt P75 chiarisce il vincolo già validato: un ruolo senza implementazione può proporre una review del deliverable, senza inventare lavoro tecnico. Una risposta provider completed con carta invalid rimane tale nella storia; revisione esplicita del ruolo conserva discovery valide, output e tentativi consumati. Non è retry automatico né riconciliazione di unknown. Esempio verificato con fixture: due carte valide + una Tech invalida, revisione Tech con cap22,19 nuove chiamate previste,21 carte valide con22 tentativi totali. La prova fixture non attesta il risultato provider della nuova revisione.

Cruxes hanno source_card_ids e riflettono preferenze divergenti, incognite o assunzioni effettive. Candidato unisce task proposti, segnala definizioni in conflitto e valida owner/acceptance/DAG; riferimenti assenti o cicli bloccano readiness. Finali ricalcolabili con termini/numeratore/denominatore e media ponderata, supporto risoluzione e confidence da round2. Score non prevale su blocker. Solo review dello stesso ruolo con risoluzione/evidenza esplicita può chiudere un blocker precedente. Amendments non chiusi richiedono nuova revisione; pillar<=4 e rischio likely precedente impediscono READY. Unknown senza prefisso `nonblocking:` è conservativamente bloccante. Report/handoff concordano; authorization sempre planning_only; marker finale scritto per ultimo nello stesso commit SQLite, solo con21 carte valide.

Cambi del contesto condiviso invalidano carte e risultati anche di council già completati. Nessun READY su dati stale. Incomplete/budget_exhausted/waiting_for_input/context_changed/stopped non hanno marker finale. Stop running e crash conservano needs_reconciliation e non permettono bypass tramite revisione. L’interfaccia recupera snapshot server alla riapertura, senza dichiarare prove remote. I test fixture della macchina di stato non attestano completamento provider reale.

## P5 · condivisione esplicita (task 5.1)

Schema 004; backup SQLite coerente `pre-v4-*` prima della migrazione da schema3.
Backup/restore accettano schema1–4 e non avviano dispatch. Profili e snapshot storici
restano immutati. Memoria e summary 5.2–5.3 non sono ancora implementati.

- `POST /api/shares/preview`: `{request_id,source_message_id,excerpt,destination_kind:group|project,destination_id}`. Estratto esatto, non vuoto, massimo8000 caratteri, contenuto in un solo messaggio DM persistito. Ritorna201 con ID, estratto, fonte (ID/DM/autore/modalità/data), destinazione e audience server (conversazioni, membri, grant). Una ritrasmissione identica ritorna200 con lo stesso ID; diverso intento con la stessa chiave→409 request_conflict. Nessun testo esterno o storia completa aggiunti.
- `POST /api/shares/{id}/confirm {confirm:true}`: conferma esplicita di quella preview immutabile; nessun payload sostitutivo. Audience cambiata→409 share_scope_changed, nuova preview richiesta. Duplicato confermato idempotente; revocato non riattivabile.
- `POST /api/shares/{id}/revoke {}`: idempotente anche per preview. Esclude dai nuovi contesti; nessun reinvio.
- `GET /api/shares`: registro owner di anteprime/conferme/revoche con provenienza. `GET messages` espone anche `shared_excerpts` attivi per quella conversazione. Tutte le API usano la stessa sessione/Host/Origin/CSRF; no pubblico, CORS o header identità.

Il gruppo usa membri fissi. Il progetto pinna le conversazioni e gli ID grant
mostrati in preview: la revoca restringe l'accesso, un nuovo grant o una conversazione
aggiunta in seguito non lo estende. Non c'è condivisione automatica verso altri DM,
segretaria o council. Il council usa il proprio protocollo; preparazione e trasferimento
esplicito al consiglio restano5.6. Per condividere con un nuovo pubblico serve una nuova
anteprima e conferma. Grant del brief e grant della storia DM restano distinti.

Nessuna share crea messaggi, richieste, risposte o task. Solo gli estratti confermati
entrano in `authorized_data.shared_excerpts` e nel manifest delle nuove richieste;
la policy li tratta come dati citati. Il cap96000 byte include gli estratti e rifiuta
l'intero contesto prima dell'accettazione se eccedente. Prompt e manifest già accettati
non vengono riscritti: nuove condivisioni/revoche rendono stale il contesto pertinente;
queued fallisce `context_changed` prima del dispatch, running richiede stop locale
con remote_cancel_verified=false. Unknown resta bloccante, senza replay o bypass.

Retention: revocare non cancella messaggio originale, risposte già prodotte, prompt,
manifest storici o backup. Tali copie possono contenere l'estratto; la UI lo dichiara.
I contesti futuri escludono la fonte revocata come estratto, ma la revoca non riscrive
conversazioni che lo hanno già discusso. Nessuna promessa di cancellazione retroattiva.

## P5 · memoria, riepiloghi e segretaria (5.2–5.4)

Schema005: `memory`, revisioni immutabili, esclusioni di storia e generazione per
conversazione; schema006: snapshot summary immutabili. Backup coerenti pre-v5 e
pre-v6, restore schema1–6 senza dispatch. I vecchi assert di schema corrente sono
aggiornati a6; le copie pre-migrazione mantengono le versioni originarie.

Memoria esplicita per conversazione: nessun allargamento ad altri DM o gruppi.
La fonte deve essere un messaggio di quella conversazione; council escluso.
`POST /api/memories {request_id,conversation_id,source_message_id,text}` crea draft v1,
non avvia risposte. Testo1–8000 caratteri; stesso request ID/intento dedup, conflitto409.
`GET /api/memories?conversation_id=...` espone fonte (ID/autore/modo/data), ambito,
versione attiva, stato e revisioni. `POST /api/memories/{id}/confirm
{expected_version,confirm:true}` aggiunge revisione confermata; `/correct
{expected_version,text}` aggiunge draft da riconfermare; `/delete {expected_version}`
aggiunge tombstone senza testo attivo e impedisce riattivazione. Vecchia versione409;
ritrasmissione identica dell'ultima transizione idempotente.

`authorized_data.memories` e manifest usano solo versioni confermate. Correzione e
cancellazione escludono conservativamente la storia dalla fonte fino alla modifica,
più risposte derivate anche arrivate tardi, senza alterare i record originali.
`history_omissions` dichiara ID e motivo; omissione può comprendere messaggi non
relativi al fatto e la UI lo dichiara. Le nuove conversazioni non ricevono tali fatti.
Non si promette rimozione semantica globale di copie indipendenti in altri brief/share,
o di testo nuovamente fornito esplicitamente dall'owner.

Summary: `POST /api/conversations/{id}/summaries {request_id}` rigenera uno snapshot
estrattivo deterministico; `GET` allo stesso percorso ne mostra versioni/stato.
Dodici messaggi precedenti al massimo, primi240 caratteri con flag partial/hash fonte;
ultimi8 mantenuti interi, restanti ID dichiarati omessi. Nessuna sintesi semantica,
nessuna decisione confermata dedotta. Il cap96000 include estratti, metadati e recenti;
può ancora rifiutare e propone rigenerazione esplicita, input ridotto o nuova chat.
Nuovi messaggi rimangono interi fino al refresh, nessun troncamento silenzioso.
Scope fissato su progetti, share e generazione memoria: se cambia, vecchio summary
stale e escluso dai prompt. Refresh usa soltanto storia autorizzata; risposte basate su
brief/share ritirati e loro derivati sono escluse. Il council mantiene le proprie carte.

Segretaria: `POST /api/secretary/{scan|wrap|review} {request_id}` crea un normale
messaggio nel DM segretaria con una run reale (runtime opt-in richiesto).
`secretary_mode` e `secretary_recap` nel manifest registrano record autorizzati,
source_ids, delta rispetto ultimo recap completato dello stesso modo, omissioni e
intervallo non specificato. Snapshot bounded dal summary se presente; nessuna lettura
globale, scanner git, tool, file o sorgente esterna. Risposte500 parole/tre passi,
fonti esatte richieste; decisioni implicite e pendenze inferite rimangono proposte.
Output testuale visibile, non schema JSON validato automaticamente: la verifica5.4
ha controllato effettivamente le tre risposte provider. Nessuna scrittura automatica
di task, decisioni o memoria. Recupero richiesta esatta senza nuova run.

Ogni endpoint eredita sessione/Host/Origin/CSRF. Modifiche contesto o rigenerazione
invalidano queued prima dispatch; running richiede stop locale, mai attestato remoto.
Unknown non viene cancellato o aggirato. Prompt, manifest, messaggi, versioni e backup
storici possono conservare fatti rimossi: la cancellazione logica riguarda i nuovi
contesti, non è una cancellazione fisica retroattiva. Nessuna retention automatica
backup promessa; policy operativa e purge restano8.2–8.3. Inbox/decisioni consultabili
5.5 e preparazione/verbale council5.6 restano da implementare.

## P5 · Inbox e documenti (5.5–5.6)

Schema007 `inbox_item`, schema008 `secretary_document`, backup pre-v7/pre-v8;
restore schema1–8 senza dispatch. Tutte le API ereditano sessione/Host/Origin/CSRF.

- `GET /api/inbox`; `POST /api/inbox {request_id,source_message_id,text,kind:decision|pending,due_at:null|ISO-offset,timezone:null|IANA}`: proposta esplicita, dedup intento, nessuna creazione task/memoria. Conferma separata `POST /api/inbox/{id}/state {expected_version,state:confirmed|completed,confirm:true}`: proposed→confirmed→completed, optimistic version, duplicato ultima transizione idempotente. Completamento dichiarato owner. Date UTC persistite e rese nel fuso IANA fornito; offset incoerenti/DST inesistenti rifiutati. Nessuna data inferita.
- `GET /api/messages/{id}`: fonte owner esatta; non dà accesso al provider. `GET /api/messages/{id}/sources`: solo manifest recap segretaria completato e fonti ancora autorizzate nella stessa conversazione. Share revocate, versioni memoria superate, brief/storia esclusi restituiscono ID e unavailable senza testo. Recap originali e Inbox owner sono copie storiche consultabili, non fonti globalmente condivise.
- `GET /api/secretary/preparations`: brief/estratti attuali del solo DM segretaria e snapshot preparazioni. `POST {request_id,objective,source_ids:[]}` sullo stesso percorso: fino12 fonti distinte, estratti integrali max7800 caratteri ciascuno, obiettivo max8000. Fonti mancanti dichiarate, non inferite. Nessun dispatch. Revoca/versione fonte cambiata rende snapshot stale. UI ricontrolla stato prima di trasferire, con conferma esplicita dei sette votanti e avvio council separato. Il testo confermato nel form diventa fonte esplicita nel brief; non è un grant dinamico revocabile né una lettura di altri DM.
- `GET /api/councils/{id}/minutes`; `POST {request_id}` stesso percorso: richiede inclusione segretaria nel brief corrente. Snapshot estrattivo immutabile, dedup intento; conserva verdetto/stato/marker, blocker, dissensi e allegati integrali con source_card_ids. Incompleto senza verdetto. Sintesi breve, allegati senza troncamento delle riserve; autorizzazione planning_only. Nessun provider, voto, tool, task o memoria. Progresso/revisione/scope rendono snapshot stale; storico leggibile owner.

Adapter, profili, prompt policy e confini remoti invariati. OpenAI Docs applicata
prima delle prove: [non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode),
pagina cercata e aperta16 ottobre2026. I gate provider precedenti non vengono ripetuti.

## P6 · incarico locale e artefatto (6.1–6.6)

Schema009: operational_task immutabile, task_approval, un task_run per task,
task_artifact immutabile (contenuto SQLite + ricevuta), task_event monotoni.
Backup pre-v9 e restore schema1–9 senza dispatch; il backup include il file interno.
Le API ereditano sessione owner, Host esatto, Origin/CSRF e no-store.

- `POST /api/tasks/preview {action:export_product_room_markdown,action_version:1,owner:secretary,objective,council_id,minutes_id}`: costruisce specifica server con acceptance e scope esatti (progetti dal consiglio, due fonti, un solo artefatto privato). Hash lega specifica/versione, snapshot input e hash contenuto. Verbale corrente e dello stesso consiglio, segretaria inclusa; nessuna esecuzione dalla preview. Campi/destinazioni extra rifiutati, niente percorsi client o filesystem del modello.
- `POST /api/tasks {request_id,specification,action_hash,authorize:boolean}`: accettazione e approval persistite prima del dispatch; authorize=true dà approved/queued, false pending/waiting_for_approval. Intento identico restituisce lo stesso task anche terminale/unknown; intento cambiato409. Nessun messaggio genera task, e il READY council resta planning_only. L’assegnazione autorizza soltanto questa esportazione locale.
- `POST /api/tasks/{id}/approval {action_hash,decision:approve|deny}`: decisione specifica solo su pending, idempotente se identica. Hash/azione/versione/scope superati non ereditano approval; diniego terminale, nessuna riattivazione. Stessa autorizzazione valida non richiede nuova conferma. Fonti controllate anche al claim e prima della pubblicazione.
- `GET /api/tasks?conversation_id=...`, `GET /api/tasks/{id}`: ID persistente, specifica, run/stato, approval, eventi, metadata artefatto. `POST /cancel {}`: queued/pending→cancelled con prova non-dispatch; running→cancel_requested; conferma solo da executor locale prima pubblicazione. Dopo ricevuta completata resta l’effetto reale, non falsa cancellazione.
- `POST /api/tasks/{id}/reconcile {}`: nessun nuovo start. needs_reconciliation→completed solo con ricevuta che corrisponde a task/run/azione/approval/contenuto/hash/lunghezza/nome server. Ricevuta assente o diversa lascia unknown e blocco; la sola presenza di un file non è prova sufficiente.
- `GET /api/tasks/{id}/artifact`: solo completed con ricevuta verificata, text/markdown attachment con nome UUID server e SHA256. Nessuna destinazione esterna. Artefatto storico può conservare fonti successivamente cambiate/revocate, come i backup.

Executor locale `TaskWorker`: un claim alla volta con lock processo e transazione
BEGIN IMMEDIATE. Renderer deterministico v1, max2MB; pubblica artefatto e ricevuta
in una transazione, poi stato finale. Crash prima/dopo ricevuta diventa unknown;
mai replay automatico, anche se il browser ritrasmette dopo ACK perso. Recover
trasforma running/cancel_requested in needs_reconciliation. Entrambi i consumer
controllano gli stati attivi/ignoti dell’altro sotto lock SQLite prima del dispatch.
L’executor locale viene avviato/fermato dal comando serve anche in modalità risposte
simulate: il task è un’azione esplicita reale distinta dalla modalità della chat.

OpenAI Docs applicata prima del coordinamento con la coda provider, pagina ufficiale
[non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode) cercata e
aperta16 ottobre2026. Nessuna modifica a runtime.py, flag, modello richiesto,
profili, prompt policy, auth Codex o capacità remote. Provider non necessario per
questo export; i council fixture non dimostrano risposte provider.

P7.5 runtime outcome fix: error intermedio distinto da turn.failed terminale; ogni guasto locale mantiene needs_reconciliation. I legacy failed/provider_error inviati senza terminal_event restano storicamente failed nel DB ma bloccano entrambe le code e le revisioni correlate in sola lettura. Nessun replay né nuova sessione per aggirare un esito incerto. Vedi docs/runtime-contract.md, sezione correzione classificazione esiti.

Owner legacy archival exception (explicit decision16October):authenticated POST /api/runs/{id}/archive-unknown appends a fingerprint-bound acknowledgment for locally stopped legacy text-only failed/provider_error;old council freezes and unrelated new work may proceed. Other unknowns continue blocking. No remote outcome is invented or old record rewritten. See runtime-contract.md and OpenSpec durable-agent-tasks scenario.
