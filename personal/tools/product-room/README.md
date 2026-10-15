# Product Room

Reparto prodotto e produzione con il tavolo live di Roast Room: sette ruoli
funzionali, confronto in tre round, sessioni salvate e report PDF.

```bash
bash personal/tools/product-room/setup.sh
bash personal/tools/product-room/start.sh
```

Apri http://localhost:4732. In Codex:

```text
$product-room <progetto, obiettivo e vincoli>
$product-room ask tech <domanda tecnica>
```

La skill è in `personal/skills/product-room/`; setup crea il link locale sotto
`.agents/skills/`. Potrebbe servire una nuova chat per aggiornare l'elenco skill.
In una chat già aperta puoi indicare direttamente il percorso di SKILL.md.

## Il reparto

Product Lead, UX Researcher, Tech Lead, Frontend Engineer, Backend Engineer,
QA Engineer, Delivery/Ops. Sono ruoli AI funzionali, senza impersonazioni di persone.

1. **Contesto:** fonti lette, fatti, ipotesi e informazioni mancanti.
2. **Confronto:** alternative, dipendenze, interfacce e prove richieste.
3. **Preparazione:** primo task delimitato con responsabile e acceptance.

Gli esiti sono READY, NEEDS_CONTEXT e REVISE. I punteggi confrontano alternative;
non eliminano blocker. READY vale per il primo task e non concede autorizzazioni:
il perimetro deriva dalla conversazione. Il lavoro già autorizzato può proseguire
senza una nuova conferma; una richiesta di solo piano rimane tale.

Il viewer legge file prodotti in Codex: **non esegue agenti o modifiche dal browser**.
Non richiede chiavi API, npm install, cloud o costi aggiuntivi. Node >=20.
Roast Room originale resta separato su 4731. Sessioni locali in `sessions/`,
gitignored; codice, protocollo e ruoli sono nel repo e sincronizzabili.

## Competenze applicate

Ogni ruolo carica un [playbook specialistico](knowledge/index.md) con metodi,
criteri di decisione, artefatti attesi, failure mode e riferimenti primari. Il metodo
comune integra Ponytail tramite una revisione fissata, senza installarne plugin o
hook. I registri conservano 25 riferimenti a 24 URL distinti, consultati il 2026-10-15.

Le fonti insegnano come ragionare; i fatti su un progetto richiedono ancora lettura
del progetto ed evidenze. Le competenze non cambiano scope, permessi o modalità
viewer. API, supporto device e costi vengono verificati quando servono. La selezione
privilegia SVPG/Product Talk, GOV.UK/NNGroup, Google/MADR, W3C/MDN, AWS/SQLite/OWASP,
Playwright/Testing Library e DORA/SRE, con limiti di applicazione espliciti.

## Contratti e verifiche

La specifica completa è in `personal/skills/product-room/references/protocol.md`.
Ogni sessione ha brief, contesto, sette schede per round, report e `handoff.json`
con scope, evidenze, blocker e grafo dei task. `verdict.json` si scrive per ultimo.
Il viewer impedisce READY se mancano ruoli, blocker-free readiness o un handoff valido.
La validazione strutturale non dimostra che le evidenze citate siano vere: i ruoli
devono controllarle. Il viewer carica nuove sessioni, non revisiona una sessione
già completata in memoria: per un nuovo contesto usare una nuova cartella/sessione.

```bash
cd personal/tools/product-room
npm test
```

Server limitato a localhost, API di sola lettura e asset locali; nessun runner remoto.
Per aggiornare il viewer riavvia `start.sh`; i file di sessione vengono riletti.
Non contiene ancora una sessione prodotto reale: si avvia quando invochi la skill.

## Provenienza

Fork locale del viewer MIT Roast Room, revision fissata in [NOTICE.md](NOTICE.md).
Mantiene tavolo, riproduzione, frecce, cronologia e PDF. Nuovi ruoli e illustrazioni
SVG locali; nessun corpus o ritratto degli advisor originali copiato.
Licenza upstream e licenze font/jsPDF mantenute.
