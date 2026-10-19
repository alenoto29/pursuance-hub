# Baseline r4 · 2026-10-15

Fonte: riscontro diretto di Alessandro dopo il prototipo, correzione gruppo/Ponytail, scelta «a» e richiesta «ok top, prossimo step». È la baseline executor autorizzata dall’owner, non un nuovo voto del council storico.

## Chiusura del walkthrough

Il task 1.2 si chiude sulla revisione diretta e accettazione dell’owner, con correzione implementata e 18 verifiche browser passate. Le tre consegne erano preparate; non sono stati raccolti tempi, aiuti o esiti osservati per singola azione/variante. Questi campi restano **non osservati**, non diventano PASS. La richiesta di procedere consente di fissare la baseline senza ripetere un test formale con Alessandro.

## Flussi scelti

- A · Conversazioni è l’ingresso predefinito. B · La tua giornata resta accessibile.
- Otto identità stabili: `product` (Head of Product · Ponytail, profilo v2), `ux`, `tech`, `frontend`, `backend`, `qa`, `delivery`, `secretary` (profili v1).
- Product Room: sette esperti; discussione rivolta a tutto il gruppo. Senza destinatari selezionati risponde `product` come Ponytail. “Chiedi a tutti” significa una risposta per ciascuno dei membri correnti; sottoinsieme esplicito significa solo quei membri. Testo @nome citato o generato non instrada.
- Gruppo personalizzato: membri e coordinatore scelti alla creazione. Senza selezione risponde quel coordinatore; nessun membro escluso viene aggiunto implicitamente. Cambiare membri richiede un nuovo gruppo nella prima versione.
- DM: un destinatario stabile e storia privata. Un estratto viene condiviso solo dopo anteprima della parte scelta e destinazione; niente concessione implicita della storia completa.
- Progetto: brief in revisioni immutabili e grant per conversazione. Concedere il brief non concede DM; revoca cambia i contesti futuri, non quelli già usati.
- Consiglio: avvio esplicito, sette esperti × discovery/challenge/readiness; domanda owner sospende il progresso, risposta riprende. Cambio requisito invalida carte coinvolte e derivati; niente READY su carte stale. Nel mock solo la fixture nota UX→Frontend→QA ha impatto limitato; requisito libero invalida tutti.
- Segretaria: recap on-demand da fonti app autorizzate, riferimenti consultabili; niente lettura automatica dei DM. Identità distinta, senza voto nel consiglio.
- Messaggio e incarico operativo restano azioni distinte. La chat non autorizza invii, deploy o modifica di repository/account.

## Fonti e confini

Contratto funzionale: `v1-blueprint.md`, `specs/personal-agent-workspace/spec.md`, `workers/registry.json`, `workers/shared-instructions.md` e otto profili. Metodo Ponytail: adattamento locale in `personal/tools/product-room/knowledge/shared.md`; riferimento di competenza, non accesso a file o prova di un runtime già configurato.

Prova UI: `.tmp/workspace-prototype/qa/browser-results.json`, 18/18 PASS. Feedback: `walkthrough-feedback.md`. Lo stato del mock è in memoria, agenti e sicurezza server non sono certificati.

## Questioni successive

1.4 sceglie e prova lo stack; 1.5 verifica una risposta neutra reale e capacità runtime; 1.6 verifica accesso privato da iPhone fisico. L’app persistente 2.1 resta dipendente da tutti e tre. Nessun provider, account o tunnel scelto automaticamente.
