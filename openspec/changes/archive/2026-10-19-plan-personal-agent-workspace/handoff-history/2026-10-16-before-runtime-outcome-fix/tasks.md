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

Host correction: Alessandro selected the other Mac as authoritative host. Tasks 1.4/1.5 passed on the preparation Mac; unchecked again for target-host verification. Preserve source-host evidence. See HANDOFF-OTHER-MAC.md.

Aggiornamento target: questo Mac confermato definitivo; 1.4/1.5 riconfermati qui. 1.6 aperto, Tailscale autorizzato. Vedi [evidenze target](P0-TARGET-2026-10-15.md).

P0 completata: 1.4, 1.5 e 1.6 verificati sul target. Owner conferma stop da iPhone. Prossimo task 2.1, non ancora avviato.

P1 completata sul Mac definitivo: 2.1–2.8 PASS, 16/57 task totali. [Evidenze P1](P1-LOCAL-2026-10-15.md). Prossimo task 3.1; P0 acquisita senza ripetere spike.

P3 completata: task 3.1–3.7 PASS, **23/57**. [Evidenze P3](P3-RUNTIME-2026-10-15.md). Prossimo task **4.1**; gate remoti 7.1–7.5 aperti.

P4: 4.1–4.7 (incluso 4.3a) implementati/verificati, **31/57**. Gate **4.8 aperto**: percorso completo21 carte PASS con trasporto fixture; provider reale6 discovery valide poi failed/provider_error su Delivery, nessun marker né replay. Attesa prova completa provider, non equivalente alle fixture. Vedi [P4 evidenze](P4-COUNCIL-2026-10-16.md). Remoti7.1–7.5 aperti.

Continuazione 16 ottobre: **4.8 PASS, 32/57**. Nuova sessione indipendente: 21 carte provider valide, 7 per round, 21 chiamate senza retry/replay; report/handoff/marker READY concordi, solo planning_only. Hash prompt/fonti, isolamento, sequenzialità, DAG e aritmetica verificati. Evidenze precedenti riusate e immutate, inclusa la prova incompleta. [Verifica gate P4](P4-GATE-2026-10-16.md). Prossimo task 5.1; fase 5 non iniziata, remoti 7.1–7.5 aperti.

P5 · condivisione: **5.1 PASS, 33/57**. Anteprima fonte/ambito/destinatari, conferma e revoca, audience progetto fissata e contesti futuri isolati.65 test backend,14 browser regressione e4 browser sharing PASS; nessun provider o replay live. [Evidenze5.1](P5-SHARING-2026-10-16.md). Prossimo **5.2**, non iniziato. Remoti aperti, preview/Serve fermi.

P5 · memoria: **5.2 PASS, 34/57**. [Evidenze](P5-MEMORY-2026-10-16.md). Prossimo5.3; gate remoti aperti.

P5 · riepiloghi: **5.3 PASS,35/57**. [Evidenze](P5-SUMMARY-2026-10-16.md). Prossimo5.4.

P5 · segretaria: **5.4 PASS,36/57**,3 nuove risposte provider neutre senza replay. [Evidenze](P5-SECRETARY-2026-10-16.md). Prossimo5.5.

P5 · Inbox: **5.5 PASS,37/57**. [Evidenze](P5-INBOX-2026-10-16.md). Prossimo5.6.

P5 · preparazione/verbale: **5.6 PASS,38/57**. [Evidenze](P5-DOCUMENTS-2026-10-16.md). Prossimo5.7.

P5 completata: **5.7 PASS,39/57**. [Gate segretaria/memoria](P5-GATE-2026-10-16.md). Tre nuovi casi limite provider, senza replay. Prossimo6.1: scegliere con owner prima consegna interna; nessun task operativo attivato.

P6 · scope: **6.1 PASS,40/57**, scelta owner «1» acquisita. [Contratto primo incarico](P6-SCOPE-2026-10-16.md). Prossimo6.2.

P6: **6.2–6.5 PASS,44/57**. [Evidenze](P6-IMPLEMENTATION-2026-10-16.md). Prossimo6.6,gate integrato.

P6 completata: **6.6 PASS,45/57**. [Gate prima consegna](P6-GATE-2026-10-16.md).95 backend,28 browser;export/download locali reali su fonti fixture,0 provider/replay. Prossimo7.1: riconferma vincoli owner,nessuna rete attivata.

P7 · rete: **7.1 PASS,46/57**, quattro vincoli riconfermati in chat. Tailscale Personal/Serve privato selezionato, costi e incognite espliciti. [Evidenze](P7-NETWORK-2026-10-16.md). Prossimo7.2; Tailscale fermo, nessun gate remoto passato.

P7 accesso parziale:7.2.2 verificato localmente,gate7.2 ancora aperto.104 backend,14 regressione,3 browser proxy simulato PASS;nessun TLS/iPhone corrente,0 provider. [Evidenze](P7-ACCESS-2026-10-16.md). Totale46/57.

P7 · HTTPS: **7.2 PASS,47/57**,13 controlli sul percorso Serve/TLS reale,Chrome senza intercettazione;0 provider. [Evidenze](P7-HTTPS-GATE-2026-10-16.md). Prossimo7.3,PWA/iPhone ancora aperto. Preview/Serve fermati,Tailscale connesso.

P7 · PWA parziale:7.3.1 predisposto/verificato;gate7.3 aperto.106backend,14regressione e3PWA browser HTTPS reali PASS,non iPhone. Owner:iPhone15/iOS18.6.2. [Evidenze](P7-PWA-2026-10-16.md). Preview/Serve temporanei ATTIVI per prova owner;0provider. Totale47/57.

P7 · fisico: **7.3 PASS,48/57**. Owner iPhone15/iOS18.6.2 conferma esplicitamente iconaHome,tastiera/Invia,scroll,bozzaDM echiusura/riapertura. [Evidenze](P7-PWA-PHYSICAL-GATE-2026-10-16.md). Prossimo7.4,nessuna prova rete mobile/offline acquisita da questo riscontro. Preview fixture temporanea mantenuta per7.4.0provider.

P7 · riconnessione: **7.4 PASS,49/57**. Ownermobile offline/recupero+snapshotDB,6controlli Mac disconnesso daTailscale eUUIDrecuperatoesatto,ACKperso da regressione acquisita. [Evidenze](P7-RECONNECT-2026-10-16.md).0provider,nessunreplay. Prossimo7.5:gatecompleto eMacsospeso ancoraaperti.
