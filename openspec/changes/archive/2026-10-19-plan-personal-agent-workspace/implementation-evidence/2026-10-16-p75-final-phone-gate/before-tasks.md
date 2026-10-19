# Tasks · baseline r3

Implementazione autorizzata dalla richiesta «vai fixa ste robe e continuiamo». Nessuna casella è completata senza evidenza. Roadmap e handoff.json locali sono il contratto corrente; il council r2 resta storico.

- [x] 1.1 Due varianti navigabili, otto colleghi e DM/gruppo (`frontend`; deps: none).
- [x] 1.2 Walkthrough delle tre azioni essenziali (`ux`; deps: 1.1).
- [x] 1.3 Fissare baseline di flussi e profili (`product`; deps: 1.2).
- [x] 1.4 Scegliere stack locale con prova minima (`tech`; deps: 1.3).
- [x] 1.5 Spike anticipato runtime (`tech`; deps: 1.3).
- [x] 1.6 Spike anticipato accesso iPhone (`delivery`; deps: 1.3).
- [x] 2.1 Creare progetto isolato e convenzioni dati (`delivery`; deps: 1.4, 1.5, 1.6).
- [x] 2.2 Schema v1 e migrazione iniziale (`backend`; deps: 2.1).
- [x] 2.3 Importare registry e istruzioni versionate (`backend`; deps: 2.2).
- [x] 2.4 API lettura conversazioni e invio deduplicato (`backend`; deps: 2.3).
- [x] 2.5 Collegare elenco, profili e otto DM (`frontend`; deps: 2.4).
- [x] 2.6 Gruppi e routing su fixture server (`frontend`; deps: 2.5).
- [x] 2.7 Reply/thread, bozze e recupero eventi (`frontend`; deps: 2.6).
- [x] 2.7a Implementare progetti e brief persistenti (`backend`; deps: 2.7).
- [x] 2.7b Implementare accesso locale e backup minimi (`backend`; deps: 2.7a).
- [x] 2.8 Gate chat locale persistente (`qa`; deps: 2.7b).
- [x] 3.1 Ispezionare candidati runtime e vincoli attuali (`tech`; deps: 2.8).
- [x] 3.2 Spike isolato di una risposta reale (`backend`; deps: 3.1).
- [x] 3.3 Fissare contratto adattatore e limiti (`tech`; deps: 3.2).
- [x] 3.4 Collegare coda persistente e run (`backend`; deps: 3.3).
- [x] 3.5 Assemblare contesto per identità e conversazione (`backend`; deps: 3.4).
- [x] 3.6 Risposte reali in tutti gli otto DM (`frontend`; deps: 3.5).
- [x] 3.7 Gate runtime e isolamento (`qa`; deps: 3.6).
- [x] 4.1 Persistenza gruppi e selezione destinatari reale (`backend`; deps: 3.7).
- [x] 4.2 Gruppo reale con consulti selettivi (`frontend`; deps: 4.1).
- [x] 4.3 Form brief e contratto council (`product`; deps: 4.2).
- [x] 4.3a Domande owner e revisioni del consiglio (`backend`; deps: 4.3).
- [x] 4.4 Orchestrare round 1 e barriera completa (`backend`; deps: 4.3a).
- [x] 4.5 Cruxes, round 2 e candidato handoff (`backend`; deps: 4.4).
- [x] 4.6 Round 3, blocker e calcolo verdetto (`backend`; deps: 4.5).
- [x] 4.7 Mostrare consiglio e riprendere sessione (`frontend`; deps: 4.6).
- [x] 4.8 Gate council completo e incompleto (`qa`; deps: 4.7).
- [x] 5.1 Condivisione esplicita DM→progetto/gruppo (`backend`; deps: 3.7).
- [x] 5.2 Memoria versionata e correzione/eliminazione (`backend`; deps: 5.1).
- [x] 5.3 Riepiloghi di conversazione e limiti (`backend`; deps: 5.2).
- [x] 5.4 Segretaria: scan/wrap/review su dati app (`product`; deps: 5.3).
- [x] 5.5 Inbox, decisioni e pendenze consultabili (`frontend`; deps: 5.4).
- [x] 5.6 Preparazione e verbale Product Room (`product`; deps: 5.5, 4.8).
- [x] 5.7 Gate segretaria e memoria (`qa`; deps: 5.6).
- [x] 6.1 Scegliere primo incarico utile e scope strumenti (`product`; deps: 5.7).
- [x] 6.2 Task operativo distinto da messaggio (`backend`; deps: 6.1).
- [x] 6.3 Policy server e approval specifica (`backend`; deps: 6.2).
- [x] 6.4 Tool read-only o artefatto interno iniziale (`backend`; deps: 6.3).
- [x] 6.5 Riconciliazione e interruzione operativa (`backend`; deps: 6.4).
- [x] 6.6 Gate prima consegna utile (`qa`; deps: 6.5).
- [x] 7.1 Riconfermare vincoli e scegliere rete privata (`delivery`; deps: 6.6).
- [x] 7.2 Autenticazione owner-only e confini rete (`backend`; deps: 7.1).
- [x] 7.3 PWA iPhone e layout reale (`frontend`; deps: 7.2).
- [x] 7.4 Riconnessione e richieste non accettate (`frontend`; deps: 7.3).
- [ ] 7.5 Gate remoto completo (`qa`; deps: 7.4).
- [ ] 8.1 Avvio/stop controllati e riavvio Mac (`delivery`; deps: 7.5).
- [ ] 8.2 Backup coerente, export e retention (`backend`; deps: 8.1).
- [ ] 8.3 Restore isolato e migrazione/rollback (`qa`; deps: 8.2).
- [ ] 8.4 Registro costi e limiti misurati (`delivery`; deps: 8.3).
- [ ] 8.5 Cinque scenari reali di accettazione V1 (`qa`; deps: 8.4).
- [ ] 8.6 Guida quotidiana e due laptop (`delivery`; deps: 8.5).
- [ ] 8.7 Retro e backlog successivo separato (`product`; deps: 8.6).

Stato corrente: **49/57**,7.5 aperto;7.1–7.4 PASS. Runtime outcome fix verificato,nessuna nuova checkbox completata. [Evidenze](P7-RUNTIME-OUTCOME-FIX-2026-10-16.md). Prova sospensione/riconnessione 7.5.2 PASS; council completo e download iPhone pendenti. Legacy provider_error incerto messo in quarantena read-only,nessun replay. [Cronologia completa precedente](handoff-history/2026-10-16-before-runtime-outcome-fix/tasks.md).

Audit ripresa16 ottobre: owner «Mantieni il blocco attuale»;49/57 invariato, nessun nuovo dispatch o modifica contratto. [Riscontri e decisione](P7-RECONCILIATION-AUDIT-2026-10-16.md).

Aggiornamento verificato: nuovo council completo21/21 e verbale/pacchettoMarkdown esportati, downloadHTTPSMacPASS; downloadfisicoiPhone ancora pendente, nessuna nuova checkbox7.5 completata. [Evidenze](P7-NEW-COUNCIL-2026-10-16.md).
