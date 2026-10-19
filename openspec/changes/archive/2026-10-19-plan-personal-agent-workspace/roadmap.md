> Stato corrente **57/57 · V1 chiusa** (owner, retro 8.7). Backlog successivo separato: [P8-RETRO](P8-RETRO-2026-10-17.md). Studio attivo come LaunchAgent `com.pursuance.studio` con Serve privato persistente; backup giornaliero `com.pursuance.studio.backup`. [Evidenze 8.1](P8-LIFECYCLE-2026-10-16.md), [8.2](P8-BACKUP-2026-10-16.md), [8.3](P8-RESTORE-2026-10-16.md), [8.4](P8-COSTS-2026-10-17.md).

# Roadmap 0→1 · baseline r3

2026-10-15 · Piano aggiornato dopo review; implementazione autorizzata dalla richiesta «vai fixa ste robe e continuiamo». Le caselle restano future finché esiste evidenza di completamento. Priorità aggiornata: tutti gli otto colleghi, DM e gruppi dalla prima esperienza.

Host definitivo: **l’altro Mac**, come chiarito dall’owner. 1.1–1.3 consegnati; prove 1.4/1.5 riuscite sul Mac di preparazione, da riconfermare sull’host definitivo prima di 1.6. Il prototipo 1.1 mantiene due varianti. Ogni riga sotto dettaglia consegna e prova di uscita. Le dipendenze sono ID: avanzare solo dopo la loro verifica, non perché la checklist esiste. Owner = responsabilità funzionale, non un dipendente umano o agente già installato.

Profili e regole: [blueprint](v1-blueprint.md), [registry](workers/registry.json), [istruzioni condivise](workers/shared-instructions.md). Nessuna data inventata. Le fasi 4 e 5 possono proseguire separatamente dopo il gate runtime; i loro gate confluiscono nel 5.6.

## Fase 1 · Prototipo del prodotto intero

- [x] **1.1 · Due varianti navigabili, otto colleghi e DM/gruppo** — owner `frontend`; dipende da: nessun prerequisito pendente.
  - [x] 1.1.1 Creare fixture neutre e sentinella DM privata; usare gli otto profili proposti.
  - [x] 1.1.2 Disegnare variante lista conversazioni e variante inbox segretaria con gli stessi dati.
  - [x] 1.1.3 Rendere navigabili lista → profilo → DM → gruppo → ritorno, conservando bozza/posizione.
  - [x] 1.1.4 Aggiungere selettore destinatari, coordinatore e anteprima share con annulla/conferma.
  - [x] 1.1.5 Mostrare esempio dichiaratamente simulato dei tre round e recap segretaria con fonti.
  - [x] 1.1.6 Preparare tabella stati/trigger/azioni/focus e controllare tastiera/viewport stretto.
  - [x] 1.1.7 Consegnare artefatto apribile, istruzioni avvio/stop/rimozione e ledger delle verifiche mock.
  - [x] 1.1.8 Simulare creazione progetto, brief versionato, scelta conversazioni autorizzate e aggiornamento visibile.
  - [x] 1.1.9 Simulare domanda esperto, waiting_for_input, risposta owner e ripresa; cambio requisito con revisione delle sole carte coinvolte.
  Consegna e verifica: Creazione/modifica brief e selezione conversazioni, domanda/risposta durante consiglio e revision trail sono percorribili in entrambe le varianti. Nessun provider o dispositivo fisico richiesto per il prototipo. Prototipo isolato con sole fixture: otto profili/DM, gruppo, condivisione selettiva, errore e interruzione; variante lista chat e variante inbox segretaria; banner simulazione su risposte; nessuna rete AI, dati personali o credenziali. Artefatto apribile e istruzioni di stop/rimozione. Destinatario, membri, coordinatore e fonti visibili. Bozza e posizione preservate tra DM e gruppo. Includere consiglio e recap segretaria simulati con provenienza, anteprima estratto/destinazione e sentinella privata fittizia esclusa dal gruppo. Fixture tabellate stato/trigger/azione/bozza/focus per vuoto, invio, attesa, errore, interruzione e ripresa; stessi tre scenari per le due varianti. Tastiera e viewport stretto verificabili senza dichiarare prova fisica iPhone.

Evidenza 1.1: [consegna prototipo](prototype-delivery.md), 17/17 verifiche browser PASS il 2026-10-15. Solo fixture locali; walkthrough reale ancora da svolgere.

- [x] **1.2 · Walkthrough delle tre azioni essenziali** — owner `ux`; dipende da: 1.1.
  - [x] 1.2.1 Scrivere tre consegne neutrali senza suggerire i pulsanti.
  - [x] 1.2.2 Raccogliere revisione e accettazione owner sulle due varianti; dettaglio errori/aiuti per azione non osservato, come dichiarato in baseline-r4.md.
  - [x] 1.2.3 Registrare preferenza e correzioni necessarie.
  Riscontro ricevuto: [feedback owner](walkthrough-feedback.md), A selezionata e correzione gruppo/Ponytail. Chiusura su accettazione owner e richiesta di procedere; dettaglio per azione non osservato, conservato come limite in [baseline r4](baseline-r4.md).
  Consegna e verifica: Alessandro prova parere privato, estratto condiviso nel gruppo, recupero decisione/pendenza; annotare esito per azione, aiuti e confusioni. Scegliere variante o registrare problemi da correggere; non inventare osservazioni.

Evidenza 1.2: [baseline owner r4](baseline-r4.md) e [feedback diretto](walkthrough-feedback.md); nessuna metrica di usabilità inventata.

- [x] **1.3 · Fissare baseline di flussi e profili** — owner `product`; dipende da: 1.2.
  - [x] 1.3.1 Confrontare osservazioni con profili, fonti e regole del blueprint.
  - [x] 1.3.2 Correggere ambiguità di destinatario, share, consiglio o task.
  - [x] 1.3.3 Salvare baseline/versione scelta e questioni future.
  Consegna e verifica: Mappa otto ruoli, fonti ammesse, routing menzioni/coordinatore, council esplicito e differenza chat/task rivista rispetto al walkthrough; nessun problema bloccante di destinatario o visibilità resta senza soluzione.

Evidenza 1.3: [baseline r4](baseline-r4.md), otto identità, A default, routing e contesto espliciti.

- [x] **1.4 · Scegliere stack locale con prova minima** — owner `tech`; dipende da: 1.3.
  - [x] 1.4.1 Verificare ambiente e opzioni di stack effettivamente disponibili.
  - [x] 1.4.2 Provare una pagina e una scrittura/lettura SQLite isolate.
  - [x] 1.4.3 Registrare scelta motivata e comando riproducibile.
  Consegna e verifica: Confronto manutenzione frontend semplice/alternativa motivata, SQLite e server; decisione reversibile scritta, comando di avvio e requisito versione verificati. Nessun provider richiesto per questa prova.

Evidenza 1.4: [scelta stack e prova](stack-spike.md), cinque check end-to-end PASS con riavvio del server e lettura SQLite.

- [x] **1.5 · Spike anticipato runtime** — owner `tech`; dipende da: 1.3.
  - [x] 1.5.1 Verificare documentazione ufficiale corrente, auth supportata, limiti e capacità dei candidati.
  - [x] 1.5.2 Provare una sola risposta neutra con run/esito osservabili e modalità di stop documentata.
  - [x] 1.5.3 Registrare candidato, costo noto/ignoto, vincoli e prossimo check se runtime indisponibile.
  Consegna e verifica: Una risposta isolata reale e contratto minimo start/result/error dimostrano fattibilità prima della fase 2. Auth mancante o prova non eseguibile lascia 1.5 bloccato, senza inventare successo; non blocca 1.1. Nessuna integrazione app, installazione di agenti o modifica DuoCodex. Le prove complete restano 3.1–3.7.

Evidenza 1.5: [spike Codex account](runtime-spike.md), risposta reale con thread ID e turn.completed, zero tool osservati; stop remoto e costo monetario non verificati.

- [x] **1.6 · Spike anticipato accesso iPhone** — owner `delivery`; dipende da: 1.3.
  - [x] 1.6.1 Verificare vincoli Mac/rete privata e costi correnti senza assumere piano gratuito.
  - [x] 1.6.2 Con sole fixture servire una pagina privata su iPhone fisico via rete mobile e osservare HTTPS, accesso owner-only, chiusura/riapertura.
  - [x] 1.6.3 Registrare dispositivo/browser, limiti host offline e stop della prova; se indisponibile lasciare blocker esplicito.
  Consegna e verifica: Prima della fase 2 esiste evidenza minima di accesso privato fuori casa o resta un blocker da risolvere. Non richiede app/PWA completa né provider AI; dispositivo e rete non richiesti in 1.1. Configurazione remota completa, installabilità e riconnessione restano 7.1–7.5.

**Gate fase 1:** tutti i criteri della fase verificati sì/no, evidenza salvata e problemi bloccanti chiusi. Non confondere una proposta con una prova passata.

## Fase 2 · Dati e chat locale affidabili

- [x] **2.1 · Creare progetto isolato e convenzioni dati** — owner `delivery`; dipende da: 1.4, 1.5, 1.6.
  - [x] 2.1.1 Creare directory app e istruzioni locali, senza modificare progetti attivi.
  - [x] 2.1.2 Separare source, fixture, DB, artefatti e credenziali.
  - [x] 2.1.3 Impostare ignore e comandi start/stop.
  Consegna e verifica: Creare personal/tools/agent-workspace solo nella futura implementazione; entry point locale, avvio/stop, fixture e dati privati esclusi da git; non toccare runtime esistenti.

- [x] **2.2 · Schema v1 e migrazione iniziale** — owner `backend`; dipende da: 2.1.
  - [x] 2.2.1 Disegnare entità, chiavi e vincoli.
  - [x] 2.2.2 Scrivere migrazione e seed vuoto/fittizio.
  - [x] 2.2.3 Aprire, scrivere, chiudere e riaprire DB; provare riferimenti invalidi.
  Consegna e verifica: Worker/profile version, Project/BriefRevision, ConversationContextGrant, conversation/membership, message e request/run persistono; ID e ordering server definiti; vincoli impediscono autore/membri inesistenti. Fixture vuota e schema riaperto senza perdita.

- [x] **2.3 · Importare registry e istruzioni versionate** — owner `backend`; dipende da: 2.2.
  - [x] 2.3.1 Validare registry e percorsi dei profili.
  - [x] 2.3.2 Salvare versione/hash delle istruzioni.
  - [x] 2.3.3 Rifiutare worker o file obbligatori mancanti.
  Consegna e verifica: Otto worker_id unici; fonti profilo esistenti; tools default vuoti; ogni richiesta registra versione profilo/shared e manifest; profilo mancante non avvia risposta.

- [x] **2.4 · API lettura conversazioni e invio deduplicato** — owner `backend`; dipende da: 2.3.
  - [x] 2.4.1 Definire payload, risposta e errori per lettura/invio.
  - [x] 2.4.2 Salvare richiesta e messaggio atomicamente.
  - [x] 2.4.3 Provare duplicato identico, chiave riutilizzata con intento diverso e destinatario invalido.
  Consegna e verifica: Lettura paginata e invio con request_id: ritrasmissione ritorna stessi message/run ID; vuoto o oversize rifiutato; destinatario non membro rifiutato; contratto errori documentato. Stessa chiave con payload diverso genera conflitto; i destinatari completati non si rilanciano.

- [x] **2.5 · Collegare elenco, profili e otto DM** — owner `frontend`; dipende da: 2.4.
  - [x] 2.5.1 Collegare lista/profilo/conversazione ai dati server.
  - [x] 2.5.2 Gestire vuoto, loading, errore e retry.
  - [x] 2.5.3 Ricaricare e controllare identità/storia di tutti gli otto.
  Consegna e verifica: Tutti gli otto apribili; autore e destinatario corretti; loading/vuoto/errore/retry visibili; refresh conserva storia persistita.

- [x] **2.6 · Gruppi e routing su fixture server** — owner `frontend`; dipende da: 2.5.
  - [x] 2.6.1 Creare gruppo con membri e coordinatore.
  - [x] 2.6.2 Instradare solo selezioni esplicite dal client validate dal server.
  - [x] 2.6.3 Provare nessuna menzione, più menzioni e testo citato/AI.
  Consegna e verifica: Creazione con membri/coordinatore validati; nessuna menzione→coordinatore; menzioni esplicite→solo selezionati; testo citato/AI non instrada; scelta membri nuova conversazione se cambia visibilità.

- [x] **2.7 · Reply/thread, bozze e recupero eventi** — owner `frontend`; dipende da: 2.6.
  - [x] 2.7.1 Collegare reply_to e paginazione.
  - [x] 2.7.2 Conservare bozze/posizione per conversazione.
  - [x] 2.7.3 Riprendere cursor eventi e scartare duplicati.
  Consegna e verifica: Risposta riferita a messaggio corretto; bozza per conversazione; cursor riprende senza doppie bolle; switching non scambia destinatario; cronologia lunga caricabile a pagine.

- [x] **2.7a · Implementare progetti e brief persistenti** — owner `backend`; dipende da: 2.7.
  - [x] 2.7a.1 Creare API e UI progetto: nome, brief incollato e lista conversazioni ammesse.
  - [x] 2.7a.2 Salvare revisioni immutabili del brief e grant/revoca per conversazione; mostrare versione attiva.
  - [x] 2.7a.3 Provare reload, aggiornamento e esclusione di una conversazione non scelta.
  Consegna e verifica: Da app si crea un progetto, si incolla/aggiorna il brief e si scelgono DM/gruppi autorizzati; reload conserva revisioni e scope. La membership del progetto non condivide cronologie dei DM. Ogni futura run pinna revisione e grant nel manifest; revoca esclude fonti dai nuovi contesti, run già in corso segnalata come versione precedente e arrestabile.

- [x] **2.7b · Implementare accesso locale e backup minimi** — owner `backend`; dipende da: 2.7a.
  - [x] 2.7b.1 Implementare sessione owner-only e controlli server su letture/mutazioni; servizio locale, controllo Origin/CSRF ove applicabile.
  - [x] 2.7b.2 Implementare backup SQLite coerente su directory isolata e comando restore senza dispatch.
  - [x] 2.7b.3 Provare accesso negato e restore fixture, documentare comandi e inventario minimo.
  Consegna e verifica: Controlli accesso locali e backup/restore eseguibili esistono prima del gate 2.8; sessione/permessi non affidati alla UI. Restore conserva profili, progetti, revisioni, conversazioni e messaggi senza avviare run. 7.2 estende alla rete privata; 8.2–8.3 aggiungono frequenza, artefatti, retention e migrazioni.

- [x] **2.8 · Gate chat locale persistente** — owner `qa`; dipende da: 2.7b.
  - [x] 2.8.1 Eseguire scenari chat/restart/duplicati e registrare evidence.
  - [x] 2.8.2 Provare accesso negato e restore di backup con sole fixture.
  - [x] 2.8.3 Chiudere difetti bloccanti prima di proseguire.
  Consegna e verifica: Riavvio conserva otto identità e storia; doppio invio, profilo sconosciuto, testo vuoto, interruzione e cambio conversazione hanno esito osservato. Distinguere simulato da reale in tutte le schermate. Prima di qualunque dato personale, provare backup e restore di fixture e autorizzazione di base; fino al gate remoto usare dati fittizi/domande neutre.

**Gate fase 2: PASS.** 9/9 test backend e 14/14 scenari browser, backup/restore fixture e accesso locale verificati. [Evidenze e limiti](P1-LOCAL-2026-10-15.md). Nessun provider AI collegato; fase 3 ancora aperta.

## Fase 3 · Runtime reale, senza strumenti esterni

- [x] **3.1 · Ispezionare candidati runtime e vincoli attuali** — owner `tech`; dipende da: 2.8.
  - [x] 3.1.1 Riverificare evidenze di 1.5 e fonti ufficiali se cambiate; evitare uno spike identico senza motivo.
  - [x] 3.1.2 Verificare modalità supportata, auth, costi e capacità osservabili.
  - [x] 3.1.3 Scegliere candidato o registrare impossibilità senza bypass.
  Consegna e verifica: Documentazione ufficiale datata e contratto locale verificati: autenticazione supportata, modalità, limiti/quote, costi, stato/cancel/approval disponibili. Nessuna chiave nei prompt; selezionare un candidato o registrare blocco U1.

- [x] **3.2 · Spike isolato di una risposta reale** — owner `backend`; dipende da: 3.1.
  - [x] 3.2.1 Riutilizzare la prova 1.5 e integrare solo verifiche mancanti nel candidato adattatore.
  - [x] 3.2.2 Registrare run, eventi, risposta finale ed errore osservato.
  - [x] 3.2.3 Provare timeout/stop secondo capacità effettiva.
  Consegna e verifica: Una domanda neutra senza file/account esterni produce risposta con run_id/esito osservato; timeout/errore/cancel non sono successo. Registrare capacità supportate e mancanti; nessuna modifica DuoCodex.

- [x] **3.3 · Fissare contratto adattatore e limiti** — owner `tech`; dipende da: 3.2.
  - [x] 3.3.1 Definire input/output/eventi e matrice capability.
  - [x] 3.3.2 Definire precedenza istruzioni, pack pertinenti e manifest.
  - [x] 3.3.3 Impostare limiti e rifiuto capability assenti.
  Consegna e verifica: Start/events/status/result/reconcile e cancel se supportato; errori normalizzati; una run attiva; limiti output/contesto/tempo e consumo osservabile. Decisione provider reversibile, costo ignoto esplicito. Contratto caricamento shared/profilo/knowledge shared e pack pertinenti, precedenza e hash/versioni espliciti; pacchetto mancante fallisce visibilmente. Questi profili restano proposti, non installati.

- [x] **3.4 · Collegare coda persistente e run** — owner `backend`; dipende da: 3.3.
  - [x] 3.4.1 Persistenza queued prima dell’avvio.
  - [x] 3.4.2 Associare eventi a task/run e risultato.
  - [x] 3.4.3 Riavviare dopo queue/start/submit e verificare riconciliazione.
  Consegna e verifica: Accettazione registrata prima dispatch; restart coda non duplica; running ignoto va in reconcile; processo telefono indipendente; eventi correlati a run.

- [x] **3.5 · Assemblare contesto per identità e conversazione** — owner `backend`; dipende da: 3.4.
  - [x] 3.5.1 Risolvere membership e scope lato server.
  - [x] 3.5.2 Caricare sezioni/versioni di shared, profilo e competenze.
  - [x] 3.5.3 Verificare manifest inviato, esclusioni e gestione contesto lungo.
  Consegna e verifica: Prompt include solo shared/profile versionati e fonti autorizzate; cap contesto esplicito prima di 5.3: richiesta eccedente rifiutata prima del dispatch con indicazione di ridurre input o aprire nuova conversazione; nessuna sintesi automatica o troncamento silenzioso; nessun DM estraneo, segreto o fonte non assegnata nel manifest. Verifica manifest reale inviato al provider, caricamento competenze pertinenti e differenze osservabili dei ruoli; contesto fuori scope escluso lato server prima della richiesta.

- [x] **3.6 · Risposte reali in tutti gli otto DM** — owner `frontend`; dipende da: 3.5.
  - [x] 3.6.1 Abilitare un DM reale con sole domande neutre.
  - [x] 3.6.2 Ripetere per gli altri sette senza cambiare identità o confini.
  - [x] 3.6.3 Gestire parziale/finale/errore/stop distintamente.
  Consegna e verifica: Otto prove con output attribuito e profilo corretto; risposta incompleta separata dal finale; errore/cancel visibili; simulazione usa adapter distinto e label sempre presente.

- [x] **3.7 · Gate runtime e isolamento** — owner `qa`; dipende da: 3.6.
  - [x] 3.7.1 Eseguire i distinti casi workers/evaluation-cases.md; controllare risposte, manifest e competenze effettivamente caricate.
  - [x] 3.7.2 Provare sentinella esclusa e destinatari non membri.
  - [x] 3.7.3 Provare crash/retry e archiviare evidence reale separata dal mock.
  Consegna e verifica: Registrare esito per ruolo dei casi in workers/evaluation-cases.md, segnali attesi e comportamenti inaccettabili, versione modello/profilo e manifest; una risposta nominata correttamente non basta. Registrare ripetizione rete e crash; sentinella privata DM A assente nel contesto/risposta di gruppo o DM B; strumento non supportato rifiutato; test del manifest oltre al testo generato.

**Gate fase 3: PASS.** 30 test backend/adattatore, 14 scenari browser di regressione, 8 scenari runtime con trasporto fixture e un bridge browser con provider reale. Otto casi ruolo PASS dopo tre correzioni/riprove versionate; crash/retry e isolamento verificati. [Evidenze e limiti](P3-RUNTIME-2026-10-15.md). Stop/status remoti non verificati: esiti incerti restano bloccati senza replay. Gate remoti 7.1–7.5 aperti.

## Fase 4 · Gruppi reali e Product Room completo

- [x] **4.1 · Persistenza gruppi e selezione destinatari reale** — owner `backend`; dipende da: 3.7.
  - [x] 4.1.1 Persistenza request fan-out e outcome per destinatario.
  - [x] 4.1.2 Applicare ordinamento visibile e run sequenziali.
  - [x] 4.1.3 Riprendere esito parziale senza riavviare contributi completati.
  Consegna e verifica: Una richiesta fan-out ha risposte collegate per destinatario; ordine visibile e conteggio atteso; fallimento di un collega non reinvia quelli completati; AI @mention non ricorsiva.

- [x] **4.2 · Gruppo reale con consulti selettivi** — owner `frontend`; dipende da: 4.1.
  - [x] 4.2.1 Collegare composer gruppo al routing reale.
  - [x] 4.2.2 Mostrare destinatari attesi, completati e falliti.
  - [x] 4.2.3 Provare gruppo piccolo e tutti gli otto.
  Consegna e verifica: Un gruppo a scelta e gruppo otto membri funzionano; senza menzioni risponde coordinatore; con una o più solo selezionati; ripresa mostra contributi mancanti o parziali.

- [x] **4.3 · Form brief e contratto council** — owner `product`; dipende da: 4.2.
  - [x] 4.3.1 Acquisire brief, fonti condivise, opzioni e scope.
  - [x] 4.3.2 Mostrare limiti/consumo noto o ignoto prima start.
  - [x] 4.3.3 Registrare sette votanti e segretaria solo se inclusa.
  Consegna e verifica: Azioni chat/consiglio distinte; obiettivo, fonti condivise, opzioni, pesi motivati, scope e limiti leggibili prima start; sette votanti, segretaria opzionale senza voto.

- [x] **4.3a · Domande owner e revisioni del consiglio** — owner `backend`; dipende da: 4.3.
  - [x] 4.3a.1 Persistire domanda con question_id, ruolo, round, revision_id e scope; sospendere avanzamento in waiting_for_input.
  - [x] 4.3a.2 Accettare risposta owner deduplicata, associare domanda/versione e riprendere contributi necessari senza replay di quelli validi.
  - [x] 4.3a.3 Su nuovo requisito registrare diff e motivazione, marcare carte coinvolte stale e ricalcolare solo esse e gli artefatti dipendenti.
  Consegna e verifica: Domanda e risposta restano dopo restart; risposta duplicata non riavvia contributi. Domanda della vecchia revisione non riprende silenziosamente una sessione cambiata. Revision trail conserva versioni precedenti, dipendenze e motivazione invalidazione. Carte non coinvolte restano valide; sintesi/handoff/verdetto dipendenti diventano stale finché aggiornati; nessun READY su carte stale. Identificare il set impattato fa parte del cambio requisito; se dubbio, includere esplicitamente tutte le carte dipendenti.

- [x] **4.4 · Orchestrare round 1 e barriera completa** — owner `backend`; dipende da: 4.3a.
  - [x] 4.4.1 Avviare discovery separata per i sette ruoli.
  - [x] 4.4.2 Validare firme e formato delle carte.
  - [x] 4.4.3 Bloccare passaggio se manca un contributo.
  Consegna e verifica: Sette discovery cards firmate; nessun round 2 finché round 1 incompleto; card mancante/invalida marcata, nessuna invenzione per completare.

- [x] **4.5 · Cruxes, round 2 e candidato handoff** — owner `backend`; dipende da: 4.4.
  - [x] 4.5.1 Derivare cruxes dalle carte senza inventare dissenso.
  - [x] 4.5.2 Raccogliere sette challenge cards.
  - [x] 4.5.3 Scrivere candidato risoluzione/handoff e validare DAG.
  Consegna e verifica: Cruxes derivati da contributi; sette challenge cards; sintesi e task graph salvati; dipendenze mancanti/cicliche rifiutate prima readiness.

- [x] **4.6 · Round 3, blocker e calcolo verdetto** — owner `backend`; dipende da: 4.5.
  - [x] 4.6.1 Raccogliere sette readiness cards sul candidato.
  - [x] 4.6.2 Gestire blocker e amendments con revisione interessata.
  - [x] 4.6.3 Calcolare punteggi e salvare report/handoff, marker finale per ultimo.
  Consegna e verifica: Sette readiness cards; arithmetic ricalcolabile; blocker prevale su punteggio; amendment rilevante richiede revisione ruolo; handoff/verdetto concordano; completion marker scritto ultimo.

- [x] **4.7 · Mostrare consiglio e riprendere sessione** — owner `frontend`; dipende da: 4.6.
  - [x] 4.7.1 Mostrare round, autori e risultati con stato server.
  - [x] 4.7.2 Riprendere sessione da riapertura/cursor.
  - [x] 4.7.3 Mostrare arresto richiesto, confermato o esito incerto.
  Consegna e verifica: Vista round/autori/cruxes/risoluzione, domanda owner e risposta con ripresa da waiting_for_input, revision trail e carte stale visibili; progresso da dati server; chiusura app e riapertura recuperano sessione; stop richiesto resta pending finché confermato.

- [x] **4.8 · Gate council completo e incompleto** — owner `qa`; dipende da: 4.7.
  - [x] 4.8.1 Provare council completo e controllare 21 carte.
  - [x] 4.8.2 Provare carta mancante, blocker e contesto cambiato.
  - [x] 4.8.3 Provare limite/stop e verificare assenza falso READY.
  Consegna e verifica: Caso completo 21 cards, report e handoff validi; casi domanda owner con restart e risposta duplicata, cambio requisito con invalidazione selettiva e revision trail, card mancante, blocker, modifica contesto, stop e budget limite non generano falso READY né ripartenze illimitate.

**Gate fase 4:** tutti i criteri della fase verificati sì/no, evidenza salvata e problemi bloccanti chiusi. Non confondere una proposta con una prova passata.

**PASS 16 ottobre 2026:** nuova sessione provider indipendente, 21 carte valide/21 chiamate, report/handoff/marker concordi e planning_only. Negativi, domanda/restart/dedup/revisione e browser già acquisiti riusati, non rieseguiti. [Evidenze e checkpoint](P4-GATE-2026-10-16.md). Nessuna ricostruzione della prova precedente, nessun replay di esiti incerti.

**Checkpoint metà percorso:** riassumere decisioni, dati cambiati, limiti runtime, guasti e costi ancora ignoti. Non è una nuova richiesta di autorizzazione; serve a conservare il quadro prima di memoria e incarichi.

## Fase 5 · Memoria e segretaria utile

- [x] **5.1 · Condivisione esplicita DM→progetto/gruppo** — owner `backend`; dipende da: 3.7.
  - [x] 5.1.1 Selezionare estratto e destinazione.
  - [x] 5.1.2 Mostrare anteprima e provenienza, poi applicare scelta esplicita.
  - [x] 5.1.3 Controllare contesto futuro senza cronologia privata implicita.
  Consegna e verifica: Anteprima estratto, fonte, ambito/destinatari e conferma; solo contenuto scelto entra nel contesto successivo. Nessun accesso alla storia completa implicito.

- [x] **5.2 · Memoria versionata e correzione/eliminazione** — owner `backend`; dipende da: 5.1.
  - [x] 5.2.1 Creare memoria proposta con fonte/ambito/versione.
  - [x] 5.2.2 Confermare o correggere tramite azione esplicita.
  - [x] 5.2.3 Eliminare e controllare futuri manifest/summary secondo retention.
  Consegna e verifica: Draft e confermata distinti; fonte/ambito/versione visibili; correzione cambia futuro manifest; cancellazione esclude dai futuri contesti e invalida eventuali riassunti; rigenerazione implementata in 5.3; retention backup dichiarata.

- [x] **5.3 · Riepiloghi di conversazione e limiti** — owner `backend`; dipende da: 5.2.
  - [x] 5.3.1 Definire copertura del summary e riferimenti originali.
  - [x] 5.3.2 Gestire token budget e omissioni dichiarate.
  - [x] 5.3.3 Rigenerare dopo correzioni o revoca di visibilità.
  Consegna e verifica: Riepilogo cita messaggi coperti e omissioni; storia lunga non fa fingere memoria completa; fonti negate/escluse non riappaiono dopo summary refresh.

- [x] **5.4 · Segretaria: scan/wrap/review su dati app** — owner `product`; dipende da: 5.3.
  - [x] 5.4.1 Implementare richieste on-demand scan/wrap/review su dati app.
  - [x] 5.4.2 Produrre delta, fonti, pendenze e prossimi passi brevi.
  - [x] 5.4.3 Distinguere proposta di decisione da decisione confermata.
  Consegna e verifica: Tre richieste reali producono delta, pendenze e max tre passi con riferimenti; decisioni implicite solo proposte; nessun accesso ad altri DM senza share; niente task creati implicitamente.

- [x] **5.5 · Inbox, decisioni e pendenze consultabili** — owner `frontend`; dipende da: 5.4.
  - [x] 5.5.1 Mostrare pendenze e decisioni con link autorizzati.
  - [x] 5.5.2 Collegare date esplicite al fuso corretto.
  - [x] 5.5.3 Consentire recupero da Home senza promettere push.
  Consegna e verifica: Link dal recap alle fonti consentite; pending/confermato/completato distinti; date esplicite con fuso, niente scadenze inventate; recupero di una decisione da Home.

- [x] **5.6 · Preparazione e verbale Product Room** — owner `product`; dipende da: 5.5, 4.8.
  - [x] 5.6.1 Preparare brief con fonti condivise.
  - [x] 5.6.2 Includere segretaria esplicitamente come verbalizzante.
  - [x] 5.6.3 Produrre recap che conserva blocker, dissensi e stato finale.
  Consegna e verifica: Segretaria prepara brief dalle fonti condivise e riassume il consiglio a cui è inclusa; dissensi e blocker conservati, non trasforma REVISE in consenso.

- [x] **5.7 · Gate segretaria e memoria** — owner `qa`; dipende da: 5.6.
  - [x] 5.7.1 Provare recap senza attività o senza fonti.
  - [x] 5.7.2 Provare correzione/eliminazione e DM non condiviso.
  - [x] 5.7.3 Registrare esiti, lunghezza e tracciabilità.
  Consegna e verifica: Eseguire scenari nessuna attività, fonti mancanti, decisione corretta, fatto eliminato e DM non condiviso; output onesto, fonti valide e limiti lunghezza verificati.

**Gate fase 5:** tutti i criteri della fase verificati sì/no, evidenza salvata e problemi bloccanti chiusi. Non confondere una proposta con una prova passata.

## Fase 6 · Incarichi delimitati e accesso strumenti

- [x] **6.1 · Scegliere primo incarico utile e scope strumenti** — owner `product`; dipende da: 5.7.
  - [x] 6.1.1 Scegliere consegna interna utile con Alessandro.
  - [x] 6.1.2 Definire owner, fonti, scope e acceptance.
  - [x] 6.1.3 Elencare solo strumenti indispensabili.
  Consegna e verifica: Un deliverable concreto per segretaria o Product Room, con owner/fonti/acceptance; preferire artefatto interno. Nessuna ricerca lavoro o modifica repo imposta.

- [x] **6.2 · Task operativo distinto da messaggio** — owner `backend`; dipende da: 6.1.
  - [x] 6.2.1 Separare azione assegna da normale invio chat.
  - [x] 6.2.2 Registrare task, responsabilità e autorizzazione.
  - [x] 6.2.3 Mostrare task dalla conversazione e verificarne deduplica.
  Consegna e verifica: Creazione esplicita con objective/owner/acceptance/scope; task_id persistito e visibile nella conversazione; autorizzazione collegata e nessuna doppia conferma se già valida.

- [x] **6.3 · Policy server e approval specifica** — owner `backend`; dipende da: 6.2.
  - [x] 6.3.1 Implementare allowlist e scope server.
  - [x] 6.3.2 Gestire approval specifica quando serve, senza duplicarla nello scope già valido.
  - [x] 6.3.3 Provare diniego, cambio azione e approvazione rifiutata.
  Consegna e verifica: Strumenti allowlist per progetto; diniego verificato fuori scope; approval legata ad azione/versione, invalida se azione cambia; nessun prompt può elevarla.

- [x] **6.4 · Tool read-only o artefatto interno iniziale** — owner `backend`; dipende da: 6.3.
  - [x] 6.4.1 Collegare un solo strumento o output interno necessario.
  - [x] 6.4.2 Validare percorsi/permessi e registrare artefatti.
  - [x] 6.4.3 Provare tentativo fuori scope.
  Consegna e verifica: Collegare solo strumento necessario nello scope scelto; output tracciato e accesso percorso verificato; niente invii/deploy/cambi repo estranei.

- [x] **6.5 · Riconciliazione e interruzione operativa** — owner `backend`; dipende da: 6.4.
  - [x] 6.5.1 Simulare timeout dopo submit.
  - [x] 6.5.2 Interrogare runtime o segnalare reconcile senza replay.
  - [x] 6.5.3 Provare stop pending e stop confermato.
  Consegna e verifica: Timeout dopo submit non rilancia; outcome unknown visibile; cancel confermato solo da runtime; recovery esplicita con prova esito; approvazione rifiutata non esegue.

- [x] **6.6 · Gate prima consegna utile** — owner `qa`; dipende da: 6.5.
  - [x] 6.6.1 Eseguire incarico completo e controllare artefatto.
  - [x] 6.6.2 Ripetere trasporto con stessa chiave e testare esito ignoto.
  - [x] 6.6.3 Conservare evidence dei criteri e chiudere blocker.
  Consegna e verifica: Almeno un incarico end-to-end con artefatto/fonti e controllo acceptance, più doppia richiesta ed esito ignoto; chat non crea effetti; verifiche documentate separatamente da simulazione.

**Gate fase 6:** tutti i criteri della fase verificati sì/no, evidenza salvata e problemi bloccanti chiusi. Non confondere una proposta con una prova passata.

## Fase 7 · iPhone fuori casa

- [x] **7.1 · Riconfermare vincoli e scegliere rete privata** — owner `delivery`; dipende da: 6.6.
  - [x] 7.1.1 Riprendere evidenza 1.6 e riconfermare budget, host autoritativo e uso personale; rifare lo spike solo se cambia un vincolo.
  - [x] 7.1.2 Verificare documentazione/prezzi correnti della rete candidata.
  - [x] 7.1.3 Registrare scelta, costi noti e incognite.
  Consegna e verifica: Verifica corrente ufficiale idoneità/prezzo rete, Mac autoritativo, availability e costo app <=10 € AI esclusa; consumo elettrico/backup espliciti; se incompatibile variante o blocco U2.

- [x] **7.2 · Autenticazione owner-only e confini rete** — owner `backend`; dipende da: 7.1.
  - [x] 7.2.1 Configurare route privata HTTPS e accesso owner-only.
  - [x] 7.2.2 Applicare policy a letture/mutazioni e ingressi fidati.
  - [x] 7.2.3 Provare client estraneo, header falsi, sessione/logout e richieste cross-origin.
  Consegna e verifica: HTTPS privato provato; server non accetta header identità da ingressi non fidati; letture/mutazioni autorizzate, Origin/CSRF dove applicabili; session/logout e nessun segreto client.

- [x] **7.3 · PWA iPhone e layout reale** — owner `frontend`; dipende da: 7.2.
  - [x] 7.3.1 Preparare manifest/icona e installazione Home Screen.
  - [x] 7.3.2 Provare su iPhone fisico touch, tastiera, safe areas e navigazione.
  - [x] 7.3.3 Annotare versione e correggere layout/focus.
  Consegna e verifica: Manifest/icona installabili provati su iPhone; keyboard, safe areas, scroll, touch, focus/etichette e ritorno DM senza perdita bozza; annotare versione dispositivo/browser.

- [x] **7.4 · Riconnessione e richieste non accettate** — owner `frontend`; dipende da: 7.3.
  - [x] 7.4.1 Provare rete mobile e chiusura app dopo accettazione.
  - [x] 7.4.2 Interrompere rete prima/dopo ack e rendere lo stato onesto.
  - [x] 7.4.3 Riprendere da server/cursor senza duplicati.
  Consegna e verifica: Rete mobile, app chiusa, rete persa prima/dopo ack e Mac offline distinguono non confermato da accettato; snapshot/event cursor recuperano risultati senza duplicazione.

- [x] **7.5 · Gate remoto completo** — owner `qa`; dipende da: 7.4.
  - [x] 7.5.1 Eseguire DM, gruppo, council e task da rete mobile.
  - [x] 7.5.2 Provare Mac sospeso/spento e riconnessione.
  - [x] 7.5.3 Archiviare evidence del dispositivo e controlli di accesso.
  Consegna e verifica: Da rete mobile prova DM, gruppo, consiglio e incarico; chiudi/riapri e verifica server truth; Mac spento/sospeso non genera progresso; accesso estraneo negato. Nessun emulatore spacciato per dispositivo reale.

**Gate fase 7: PASS.** Evidenze e limiti in P7-FINAL-GATE-2026-10-16.md;avvioR3/exportdalMacnonattribuitoaltelefono. Nessuna prova emulata conteggiata come fisica.

## Fase 8 · Uso quotidiano e versione 1

- [x] **8.1 · Avvio/stop controllati e riavvio Mac** — owner `delivery`; dipende da: 7.5.
  - [x] 8.1.1 Definire una sola istanza e ciclo start/stop.
  - [x] 8.1.2 Provare riavvio Mac e recupero rete/wake.
  - [x] 8.1.3 Verificare che gli esiti ignoti non siano rieseguiti.
  Consegna e verifica: Documentare e provare singola istanza, startup, arresto, wake/rete, crash recovery; non riavviare job dall’esito ignoto; dati restano esportabili se servizio fermato.
  **16 ottobre 2026:** 8.1.1 e 8.1.3 verificati (LaunchAgent `studioctl`, 121 test, stop/crash senza replay). 8.1.2 PASS: riavvio fisico owner, boot 23:48:09, servizio ripartito al login 23:49:13, iPhone apre Studio (conferma owner). [Evidenze](P8-LIFECYCLE-2026-10-16.md).

- [x] **8.2 · Backup coerente, export e retention** — owner `backend`; dipende da: 8.1.
  - [x] 8.2.1 Scegliere destinazione/frequenza e inventario artefatti.
  - [x] 8.2.2 Creare backup coerente ed export leggibile.
  - [x] 8.2.3 Documentare retention e assenza dati privati da git/log.
  Consegna e verifica: Backup DB/artefatti con inventario; export leggibile; frequenza/destinazione e dati sensibili esclusi da log/git; retention/cancellazione documentate, backup non promessi eterni.
  **16 ottobre 2026:** scelta owner Mac + iCloud Drive, giornaliero, 14 copie. LaunchAgent `com.pursuance.studio.backup` (controllo orario, un backup al giorno), inventario con SHA256 artefatti, copia iCloud verificata, export leggibile 46 file; 124 test PASS; run invariati, 0 provider. [Evidenze](P8-BACKUP-2026-10-16.md).

- [x] **8.3 · Restore isolato e migrazione/rollback** — owner `qa`; dipende da: 8.2.
  - [x] 8.3.1 Ripristinare copia isolata senza dispatch operativo.
  - [x] 8.3.2 Controllare conversazioni, task, profili e riferimenti artefatti.
  - [x] 8.3.3 Provare migrazione e percorso rollback/restore.
  Consegna e verifica: Ripristino su directory isolata recupera storia/profili/task/artefatti; schema migration da copia e rollback supportato o restore provato; nessun job reale riparte dal restore.
  **16 ottobre 2026:** restore del backup giornaliero su 4746 in simulazione, 19/19 PASS (conteggi = inventario, 95 messaggi via API, 3 consigli, task e artefatto SHA256 `16bd…`, stati run identici, nessun replay); copia schema 1 migrata a 9 e rollback via `pre-v2` identico all'originale. Limite: sorgente non committato, rollback codice in 8.6. [Evidenze](P8-RESTORE-2026-10-16.md).

- [x] **8.4 · Registro costi e limiti misurati** — owner `delivery`; dipende da: 8.3.
  - [x] 8.4.1 Raccogliere canoni reali app e spese backup/energia.
  - [x] 8.4.2 Separare AI e quota/consumo osservato.
  - [x] 8.4.3 Confrontare col tetto prima dell’uso regolare.
  Consegna e verifica: Canoni app itemizzati, AI separata; quota/consumo reale osservato o unknown; tetto 10 € verificato prima uso regolare, niente total cost zero presunto.
  **17 ottobre 2026:** owner: Tailscale Personal gratuito, iCloud+ già pagato con spazio, Mac acceso comunque → 0 € incrementali ≤ 10 € (canoni esistenti non attribuiti, non «costo zero»). AI esclusa per scelta owner; osservati 46 run reali, 620k token input, 11,8k output; quota ChatGPT ignota. [Evidenze](P8-COSTS-2026-10-17.md).

- [x] **8.5 · Cinque scenari reali di accettazione V1** — owner `qa`; dipende da: 8.4.
  - [x] 8.5.1 Eseguire i cinque scenari V1 indicati.
  - [x] 8.5.2 Collegare per ciascuno risultato ed evidence.
  - [x] 8.5.3 Chiudere blocker e registrare limiti residui non bloccanti.
  Consegna e verifica: DM esperto; gruppo selettivo; council sette ruoli; recap segretaria con decisione; task remoto con riapertura. Evidence per scenario, fonti e limiti, nessun difetto bloccante aperto.
  **17 ottobre 2026 (parziale):** da iPhone su 5G. Scenario 1 DM Frontend PASS, scenario 2 gruppo Product+Delivery PASS. Consiglio `28e485fb…` incomplete 13/35: due difetti di prompt emersi e corretti con approvazione owner (valori `ruin_risk`, dipendenze fuori lista; 126 test), poi `provider_error` certo con limiti Codex esauriti (owner). Nessun replay. [Evidenze](P8-SCENARIOS-2026-10-17.md).
  **17 ottobre pomeriggio:** quota ricaricata; R3 oltre cap 96 KB → contesto R3 compatto (R2 + propria R1 + candidato, 82–84 KB; 127 test); consiglio completed 21/21 READY 36/50. Scenario 4 verbale + wrap reale + decisione confermata in Inbox; scenario 5 incarico Markdown 162.671 byte, chiusura/riapertura app, download owner. **5/5 PASS**; limiti residui nel report.

- [x] **8.6 · Guida quotidiana e due laptop** — owner `delivery`; dipende da: 8.5.
  - [x] 8.6.1 Scrivere guida quotidiana e recupero guasti.
  - [x] 8.6.2 Documentare un solo DB autoritativo e passaggio tra due laptop.
  - [x] 8.6.3 Documentare aggiornamento source e ritorno alla versione precedente.
  Consegna e verifica: Guida start/stop/offline/restore/export/limiti; un solo host DB autoritativo, nessun DB live git-sync; source versioning e aggiornamento secondo policy repo, rollback documentato.
  **17 ottobre 2026:** `docs/daily-guide.md` (uso, guasti da 8.5, backup/restore/export, un solo DB, due laptop via tailnet, aggiornamento con snapshot tar e rollback; snapshot reale estratto = identico). Limite: sorgente non committato. [Evidenze](P8-GUIDE-2026-10-17.md).

- [x] **8.7 · Retro e backlog successivo separato** — owner `product`; dipende da: 8.6.
  - [x] 8.7.1 Raccogliere cosa ha funzionato e cosa ha creato attrito.
  - [x] 8.7.2 Separare limiti accettati da nuove feature.
  - [x] 8.7.3 Chiudere V1 solo con gate verificati; proporre backlog successivo.
  Consegna e verifica: Annotare cosa utile, confuso, mancante; V1 chiusa solo con acceptance verificata; calendario/email, push, git opt-in, ricerca e repo coding restano task separati con autorizzazioni proprie.

  **17 ottobre 2026:** owner: utile il DM con un esperto; attrito da troppi passi/linguaggio tecnico, quota/costi, risposte generiche. Backlog: contesto ai colleghi, UI più semplice, quota visibile, nuove integrazioni (change separate). V1 chiusa con limiti accettati. [Retro](P8-RETRO-2026-10-17.md).

**Gate fase 8:** tutti i criteri della fase verificati sì/no, evidenza salvata e problemi bloccanti chiusi. Non confondere una proposta con una prova passata.

**Gate fase 8: verificato 17 ottobre 2026**, 8.1–8.7 sì con evidenze P8-*; nessun blocker aperto.

## Opportunità successive, escluse dalla baseline

Connettore git read-only su progetti scelti (verificare e adattare scanner esistente); reminder automatici e push iPhone con prova reale; calendario/email; worker aggiuntivi; editing repo in workspace isolato; concorrenza reale. Ogni opportunità richiede bisogno concreto, scope dati/permessi, spike se serve e acceptance propria.

## Domande ancora aperte, con punto di risoluzione

- Runtime e modello: fattibilità 1.5, integrazione 3.1–3.3, tech. Blocca integrazione reale, non il prototipo.
- Preferenza Home e senso di “Slack”: 1.1–1.3, ux/product.
- Fonti segretaria: default solo app condivisa; ampliamenti separati, product.
- Rete, piano corrente e Mac: fattibilità 1.6, integrazione 7.1–7.5, delivery.
- Backup/elettricità nel budget: 8.2–8.4, delivery, prima uso regolare.

## Correzione host
[Handoff altro Mac](HANDOFF-OTHER-MAC.md): niente installazione Tailscale su questo dispositivo. Prove sorgente conservate, ma ambiente e login Codex sull’altro host non sono ancora verificati. La prima ripresa è 1.4/1.5 sul target, poi 1.6; 2.1 resta gated.

P4: 4.1–4.7 (incluso 4.3a) implementati/verificati, **31/57**. Gate **4.8 aperto**: percorso completo21 carte PASS con trasporto fixture; provider reale6 discovery valide poi failed/provider_error su Delivery, nessun marker né replay. Attesa prova completa provider, non equivalente alle fixture. Vedi [P4 evidenze](P4-COUNCIL-2026-10-16.md). Remoti7.1–7.5 aperti.

7.1 PASS 16 ottobre: conferma owner acquisita; [rete e costi/incognite](P7-NETWORK-2026-10-16.md). Prossimo7.2, prove HTTPS correnti aperte.

P7 accesso:7.2.2 verificato localmente,104 backend+14 regressione+3 browser proxy simulato PASS. [Evidenze](P7-ACCESS-2026-10-16.md). Gate7.2 aperto: Tailscale Stopped,HTTPS corrente non provato. Totale46/57 invariato.

Audit ripresa16 ottobre: owner «Mantieni il blocco attuale»;49/57 invariato, nessun nuovo dispatch o modifica contratto. [Riscontri e decisione](P7-RECONCILIATION-AUDIT-2026-10-16.md).

Aggiornamento verificato: nuovo council completo21/21 e verbale/pacchettoMarkdown esportati, downloadHTTPSMacPASS; downloadfisicoiPhone ancora pendente, nessuna nuova checkbox7.5 completata. [Evidenze](P7-NEW-COUNCIL-2026-10-16.md).
