> **Baseline r3 (2026-10-15):** per prodotto, ordine di sviluppo, ruoli, DM/gruppi e segretaria prevalgono [v1-blueprint.md](v1-blueprint.md) e [roadmap.md](roadmap.md). Implementazione ora autorizzata con primo task 1.1; i non-goals di fase sotto sono storici. Il testo sotto conserva la proposta precedente: non attesta capacità, prezzi o servizi attualmente verificati. Il dominio del primo uso ora è Product Room + segretaria; ricerca lavoro resta futura. Le sorgenti esterne qui elencate appartengono alla precedente sessione e non sono state riverificate in questo council.

## Context

Fonte dei vincoli: dialogo diretto con Alessandro, 2026-10-15. Unico utente; iPhone; Mac che può restare acceso; massimo 10 €/mese per l'app con modelli AI esclusi; nessuna scadenza. Questa sessione produce fondamenta e piano. Ricerca lavoro e fix DuoCodex sono esempi di capacità future, non incarichi da eseguire adesso.

Il consiglio simulato Roast Room ha discusso tre opzioni: ricostruzione ampia con REA, sviluppo incrementale, strumenti attuali. I round storici precedono la precisazione finale su budget e perimetro; la ratifica usa i fatti aggiornati.

## Goals / Non-Goals

**Goals:**

- Un posto personale dove riconoscere i ruoli, delegare, vedere lo stato e recuperare prove del risultato.
- Esperienza Slack già nel primo prototipo: navigazione tra conversazioni, un collega riconoscibile, DM e incarico visibile.
- Esistenza degli incarichi indipendente dall'apertura dell'app.
- Crescita da un adattatore simulato a un motore reale, poi piccoli gruppi.
- Cambiare motore senza riscrivere conversazioni e dati.

**Non-Goals:**

In questa fase: scrivere codice applicativo, installare REA, impostare agenti o accedere ad account. Nella prima versione futura: parità Slack, chiamate, audio/video, marketplace, team umani, app nativa/App Store, multi-tenant, motore di memoria vettoriale, agenti che si autoassegnano lavoro senza limiti.

## Decisions

Tutte le scelte tecniche sotto sono **proposte reversibili**, non ADR approvati.

### 1. App su Mac, interfaccia sul telefono

```mermaid
flowchart LR
    I["iPhone · PWA"] <-->|"HTTPS privato"| G["Servizio app sul Mac"]
    G <--> D[("SQLite · conversazioni e incarichi")]
    G <--> W["Esecutore locale"]
    W <--> A["Adattatore runtime"]
    A <--> R["Motore AI scelto in una fase futura"]
    W --> F["Artefatti nel workspace autorizzato"]
```

La chiusura dell'app interrompe la visualizzazione, non il lavoro accettato dal Mac. Il telefono visualizza e comanda; il Mac conserva e lavora. Mac spento, sospeso o disconnesso significa servizio indisponibile: nessuna promessa di funzionare offline su entrambi.

Scelta iniziale proposta: un servizio Node/TypeScript, frontend responsive HTML/CSS/TypeScript, SQLite locale, un processo worker gestito dal servizio. Interfaccia provider separata, senza framework di orchestrazione generale. Queste sono scelte di semplicità per un utente; confronto prima dell'implementazione con lo stack effettivamente più mantenibile. React, se il prototipo dimostra complessità di stato che lo giustifica. Nessun Redis, Kubernetes o database cloud necessario nella baseline proposta.

### 2. Accesso privato e autenticazione concreta

Candidato: Tailscale su Mac e iPhone, Serve per HTTPS verso il servizio in ascolto solo su localhost. L'accesso richiede il collegamento privato attivo sul telefono. Tailscale documenta rete privata, HTTPS e header di identità; il piano Personal gratuito è per uso personale non commerciale. Verificare che l'uso futuro resti idoneo.

L'app ammette soltanto l'identità di Alessandro: identificazione tramite proxy fidato e allowlist, sessione sicura e controllo Origin/CSRF sulle mutazioni. Non basta fidarsi di header ricevuti da porte accessibili direttamente. App e motori locali non vengono esposti pubblicamente. Spike futuro per confermare client macOS, iPhone, HTTPS e riconnessione reale.

Alternativa: un gateway pubblico con autenticazione, se l'uso della rete privata risultasse scomodo. Aggiunge esposizione, manutenzione e possibili costi: fuori dalla baseline finché non serve.

### 3. Separare persona, ruolo, motore e incarico

Un agente è una configurazione persistente con nome, responsabilità, fonti di contesto e permessi. Il motore è il processo che esegue un tentativo. Più avatar non equivalgono a più capacità o a processi sempre attivi.

| Oggetto | Informazioni minime |
|---|---|
| Agent | ID, nome, ruolo, riferimenti al contesto, permessi, adattatore scelto |
| Conversation | ID, tipo DM/canale, membri, progetto opzionale |
| Message | ID, conversazione, autore, testo, data, collegamento opzionale a task |
| Task | ID, richiesta, conversazione, responsabile, stato, chiave antiripetizione |
| Run | ID, task, tentativo, versione contesto, motore, tempi, esito osservato |
| Artifact | Task/run, riferimento a risultato o file, descrizione e prove |
| Approval | Azione precisa, task/run, decisione e validità |

Gli oggetti descrivono concetti; non impongono già una tabella per ogni riga. Nessun vettoriale obbligatorio: prima file di contesto espliciti e versionati. Ogni run registra i riferimenti/versioni effettivamente usati. Il contenuto di una pagina letta non può riscrivere automaticamente profilo e permessi. I file delle credenziali rimangono sotto il controllo del runtime locale e non entrano nei prompt o nei messaggi.

### 4. Messaggio e azione restano distinguibili

Si può parlare con un collega senza creare un task per ogni frase. Il primo flusso propone una richiesta di incarico riconoscibile nella conversazione; Alessandro ne vede destinatario e obiettivo. Il testo dell'app rimane semplice: invio, stato, eventuale richiesta d'intervento, risultato.

Contratto candidato dell'adattatore: avvio con task/contesto/permessi; eventi di progresso o approvazione; lettura stato; richiesta di arresto se supportata; esito con artefatti e prove. Il motore può non supportare una capacità: l'app lo dichiara e non la simula come reale.

### 5. Persistenza e recupero prima dei gruppi

Percorso principale: `queued → running → completed`. Deviazioni: `waiting_for_approval`, `failed`, `cancelled`, `needs_reconciliation`. Un arresto richiesto non è un arresto confermato. Task accettato e chiave antiripetizione si salvano prima dell'avvio; una ritrasmissione HTTP non crea un secondo task.

Dopo un riavvio: riprendere task ancora in coda; per lavori avviati interrogare l'esecutore e riconciliare. Se non si conosce l'esito di un'azione, non ripeterla automaticamente. Il telefono recupera lo stato da DB dopo la riconnessione. Una riga di log o un messaggio ottimistico non prova il completamento.

Primo limite proposto: una run operativa alla volta. La prima collaborazione potrà essere sequenziale: responsabile → implementatore → revisore → responsabile. Ogni gruppo ha un proprietario della consegna, limiti di passaggi/consumo e un esito finale. La concorrenza è un incremento successivo, non una fondazione obbligatoria.

### 6. REA come strumento d'indagine delimitata

Il progetto REA documenta analisi Electron/JavaScript e siti. Può aiutare a comprendere navigazione, interazioni o strutture del client; non fornisce da solo il server Slack o un motore di agenti.

Prima attività futura: scegliere una domanda, per esempio come si mantiene il contesto di navigazione tra canale e thread. Annotare osservazioni e limiti; produrre una specifica dell'interazione desiderata. Indagare solo la funzione necessaria all'app. Se basta osservazione diretta, quella è un'alternativa più semplice. Nessuna installazione in questa sessione.

### 7. Budget diviso per categorie

| Voce | Ipotesi baseline | Verifica prima di usarla |
|---|---|---|
| Server app/DB | Mac già disponibile; nessun canone cloud previsto | disponibilità, spazio e backup |
| Accesso remoto | candidato Personal gratuito | idoneità dell'uso e piano corrente |
| Dominio pubblico | non richiesto dalla baseline privata | URL HTTPS funzionante su iPhone |
| Frontend/native store | PWA; nessun account App Store previsto | installazione e flusso sul dispositivo |
| Backup/altre dipendenze | costo non ancora misurato | destinazione e canone reale |
| Elettricità incrementale | sconosciuta | misurare e riportare separatamente |
| Modelli AI | esclusi dai 10 €, per scelta dell'utente | costo/quote tracciati separatamente |

Il piano rende plausibile evitare nuovi canoni fissi; non certifica costo totale zero. Per ora le altre spese ricorrenti necessarie all'app rientrano prudenzialmente nei 10 €. Elettricità va quantificata e il trattamento nel tetto esplicitato prima dell'uso regolare. Nessun servizio a pagamento scelto senza specificarne costo e necessità.

### 8. Primo uso reale scelto dopo le fondamenta

La ricerca lavoro può essere un buon test verticale perché il risultato è verificabile con link e motivazioni. Lucio e il profilo esistente sono candidati da ispezionare successivamente. Non verranno copiati o configurati ora.

Per i fix DuoCodex: il repo è un progetto da modificare, non automaticamente il runtime dell'app. Il README corrente dichiara limitazioni sulle modalità batch/autonome. Un futuro adattatore va provato contro i contratti supportati; eventuali cambi a DuoCodex richiedono una change separata. Risultato previsto: patch isolata, diff e test; nessuna attivazione implicita.

## Risks / Trade-offs

- Mac sempre acceso ma sospeso o senza rete → prove con alimentazione, sospensione, riavvio e rete mobile; disponibilità dichiarata.
- Team che si risponde senza consegnare → un owner e passaggi limitati; gruppi dopo il primo flusso.
- Interfaccia piacevole ma stato inventato → simulazioni etichettate e risultati legati a run reali.
- App dipendente da un solo provider → adattatore minimo; prima una modalità supportata provata.
- Push privato iPhone non ancora verificato → notifiche interne e recupero risultato come baseline; push come spike indipendente.
- Perdita dati locale → backup SQLite coerente e ripristino dimostrato prima dell'uso regolare.
- Chiavi o dati di lavoro nei log → riferimenti opachi, log tecnici minimali e controllo degli artefatti.

## Migration Plan

Non ci sono dati da migrare ora. Implementazione futura isolata sotto `personal/tools/agent-workspace/`, senza modificare account o app attive. Fixture simulate prima dei dati personali. Versioni schema e backup prima delle migrazioni. Disattivare il nuovo servizio ripristina l'uso degli strumenti attuali; i dati restano esportabili.

## Open Questions

1. Runtime iniziale: quale modalità supportata offre esecuzione, stato e approvazioni senza bypass dei contratti?
2. Quanto dell'uso quotidiano richiede notifiche push? Le notifiche non sono condizione per iniziare lo sviluppo.
3. Destinazione backup e trattamento dei consumi elettrici nel tetto.
4. Quale interazione Slack è la prima domanda utile per REA?
5. Quali azioni il primo agente potrà eseguire senza una nuova decisione? Da fissare prima dell'integrazione reale.

Queste domande non bloccano il presente piano; ciascuna ha una fase dedicata nella roadmap.

## Sources

- [REA README](https://github.com/morluto/rea): capacità e limiti degli strumenti.
- [Tailscale Serve](https://tailscale.com/docs/features/tailscale-serve): rete privata e HTTPS.
- [Tailscale pricing](https://tailscale.com/pricing): piano Personal e idoneità.
- [WebKit: Web Push](https://webkit.org/blog/13878/): Home Screen e notifiche iOS con permesso.
- [DuoCodex README](../../../personal/tools/duocodex/README.md): stato locale letto il 2026-10-15.

Il grafo canonical è datato 2026-10-14; il wiki index riporta un corpus più piccolo. Per le limitazioni DuoCodex si usa il README corrente, non il wiki.


## Owner decision · 16 October 2026 · archival exception
Owner now explicitly requests «faccimao nuovo test, teniamola in archivio come storico fa niente», superseding the earlier keep-quarantine decision only for the known legacy text-only council result. Implement append-only abandonment in existing run_event; no schema or old-state rewrite. Bind to complete run/evidence fingerprint; require no-tools manifest, stopped local process, legacy submitted failed/provider_error without terminal_event and owner acknowledgment. Freeze archived council against all new work; permit unrelated new work only. Unknown remote outcome/cost remains visible and unreconciled. Other uncertain work remains blocking. This is an owner-approved application contract change, not a new Codex status/cancel capability.

Owner confirmed pressing Ferma during councilR2 and explicitly selected «Archivia anche questo e avvia un test nuovo». Add a separately confirmed exact-run-ID, fingerprint-bound abandonment for this locally stopped text-only result. Keep historical needs_reconciliation and remote unknown. All queue/council/task active and uncertain guards use runtime_dispatch_blocker, which retains all three states and exempts only that exact validated archive. No automatic archival, replay, generalized release or operational/tool unknown exception.
