# Studio — prototipo locale 1.1

Due varianti dello stesso workspace personale: A conversazioni, B inbox segretaria. Otto identità derivate dai profili proposti r3. Solo fixture, risposte deterministiche simulate e stato in memoria; nessun agente reale, server dati, credenziale, AI o chiamata provider.

## Avvio

Dalla root del repository:

```sh
python3 -m http.server 4733 --bind 127.0.0.1 --directory .tmp/workspace-prototype
```

Apri http://127.0.0.1:4733. Lascia il terminale aperto. Per fermarlo: Ctrl+C nel terminale del server. Il bind è esclusivamente locale; questo indirizzo non abilita l’accesso da iPhone.

Puoi anche aprire `index.html` direttamente: script e stili sono locali, senza build o dipendenze da scaricare.

## Reset e rimozione

Ricarica la pagina per azzerare la sessione alle fixture iniziali; anche il comando Reset nell’app ripristina la demo. Non inserire dati da conservare. Per rimuovere il prototipo, ferma il suo server e sposta nel Cestino solo `.tmp/workspace-prototype/`. Non serve disinstallare nulla.

Questa cartella è gitignored: non viene trasferita sull’altro laptop con git. Gli appunti della change rimangono in `openspec/changes/plan-personal-agent-workspace/`.

## Prova

Vedi [WALKTHROUGH.md](WALKTHROUGH.md) per le tre consegne neutrali del task 1.2. La guida nell’app spiega controlli e stati. Le varianti condividono dati e conversazioni nella stessa sessione.

- Parere privato: profilo → DM → bozza → gruppo → ritorno.
- Condivisione: estratto modificabile, anteprima, destinazione, annulla/conferma. Il DM Tech contiene una sentinella privata fittizia.
- Continuità: inbox, decisione/pendenza e fonti.
- Progetti: brief, revisioni e conversazioni autorizzate.
- Consiglio: avvio esplicito, domanda owner, ripresa, tre round, cambio requisito e carte da rivedere.
- Guasti: errore/retry, risposta parziale/interruzione/recupero.

## Confini delle prove

Le prove browser verificano esclusivamente UI e stato delle fixture. Non certificano privacy server, persistenza, deduplica runtime, qualità dei ruoli AI, costi, accesso remoto o iPhone fisico. Le revisioni e i grant sono simulati nel browser; ricaricare azzera anche la loro storia. I competence pack non sono caricati in alcun runtime.

Provenienza profili: `workers.js` conserva il percorso del profilo per ciascun ID; estrazione da `workers/registry.json` e otto file della change r3, 2026-10-15. Le risposte di esempio non sono esiti del council storico.

Evidenze e risultati: `qa/` (da consultare per gli esiti realmente eseguiti). Osservazioni di Alessandro: ancora da raccogliere.

## Stati e recupero

| Stato / trigger | Azione disponibile | Testo e focus |
|---|---|---|
| Vuoto / apertura | Scrivi o apri profilo | Editor disponibile, nessun invio vuoto |
| Bozza / digitazione | Invia | Bozza e scroll conservati per conversazione |
| Invio / submit | Attendi | Messaggio nella storia; focus editor, doppio invio disabilitato |
| Attesa / timer fixture | Interrompi | Nuova bozza conservata |
| Errore / selettore Prova | Riprendi / riprova | Stessa run, recupera solo destinatari mancanti |
| Parziale / interruzione | Riprendi | Sostituisce il parziale, senza duplicarlo |
| Share / estratto | Anteprima, annulla, conferma | Annulla restituisce focus all’origine |
| Domanda consiglio | Rispondi e riprendi | Bozza owner conservata, round fermo |
| Brief revocato nel consiglio | Ripristina accesso e riprendi | Conserva la domanda pendente |
| Requisito aggiornato | Riesamina carte | Storico conservato; niente READY su carte stale |
| Dialogo / apertura | Tab, Shift+Tab, Escape | Focus contenuto e restituito all’origine |

Risultati finali: [QA browser](qa/browser-results.md). Consegna e prossimo task: `openspec/changes/plan-personal-agent-workspace/prototype-delivery.md` dalla root del repository.

Aggiornamento da feedback owner: A · Conversazioni predefinita. Il messaggio normale è rivolto a tutto il gruppo; nel Product Room risponde Head of Product · Ponytail quando non scegli destinatari. Nel selettore, “Chiedi a tutti” seleziona tutti e soli i membri attuali per una risposta ciascuno.
