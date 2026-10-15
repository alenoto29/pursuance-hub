# Personal agent workspace · baseline r3

2026-10-15 · Revisione dei cinque gap e prosecuzione autorizzate: «vai fixa ste robe e continuiamo». Primo incremento: prototipo isolato 1.1; stato di avanzamento nella checklist, nessun agente reale dichiarato installato.

La richiesta più recente di Alessandro rende **Product Room completo + segretaria, con DM e gruppi**, il primo prodotto. Questa baseline sostituisce la precedente sequenza un ruolo → gruppi tardi.

- [Blueprint V1](v1-blueprint.md): comportamento, confini e decisioni proposte.
- [Roadmap dettagliata](roadmap.md): 57 attività e 177 micro-passaggi, owner, dipendenze e acceptance.
- [Checklist](tasks.md): stessi ID della roadmap e del handoff corrente.
- [Profili proposti degli otto worker](workers/registry.json) e [istruzioni comuni](workers/shared-instructions.md): profili individuali nella stessa cartella.
- [Council Product Room](../../../personal/tools/product-room/sessions/2026-10-15-workspace-eight-workers/verdict.md): sessione storica r2, tre round; immutata, non attesta approvazione delle modifiche r3.
- [Handoff corrente r3](handoff.json): implementation_authorized, primo task delimitato 1.1. Revisione executor dopo feedback utente, non nuovo verdetto council. Il [handoff storico r2](../../../personal/tools/product-room/sessions/2026-10-15-workspace-eight-workers/handoff.json) conserva planning_only per il suo perimetro.
- [Design precedente](design.md) e [Roast Room precedente](council-verdict.md): storia e vincoli ereditati; per priorità e flussi prevale r3.

READY nel handoff corrente riguarda esclusivamente il task 1.1 autorizzato. I gate successivi restano da verificare; non attesta che runtime, accesso remoto o app siano operativi.

## Aggiornamento consegna · 2026-10-15

Task **1.1 completato**: [prototipo e prove](prototype-delivery.md), 17/17 verifiche browser PASS. Prossimo task **1.2**, walkthrough reale di Alessandro; scelta A/B non raccolta. Il READY originario resta limitato al prototipo, non certifica integrazioni reali.

Riscontro successivo: [feedback di Alessandro](walkthrough-feedback.md), preferenza **A · Conversazioni**, discussione aperta al gruppo e Head of Product · Ponytail come fallback. Nessuna metrica di usabilità per singola consegna osservata.

## Baseline e stack · r4

Task 1.2–1.4 conclusi: [baseline owner](baseline-r4.md) e [spike stack](stack-spike.md), cinque check end-to-end PASS. Frontend senza build, Python/Flask e SQLite; nota conservata dopo riavvio. Prossimi gate 1.5 runtime e 1.6 iPhone: l’app persistente non è ancora iniziata. Il walkthrough si chiude su revisione/accettazione diretta, senza dati per azione inventati.

## Runtime account verificato · 1.5

[Codex con account ChatGPT](runtime-spike.md): una risposta neutra reale completata, thread ID ed eventi salvati, nessun tool osservato. Stop remoto e costo monetario restano non verificati. Prossimo gate **1.6**, accesso privato da iPhone fisico; fondazione app ancora subordinata a quel gate.

Preparazione **1.6**: [prova privata iPhone](mobile-spike.md), fixture e dinieghi locali verificati; device disponibile, installazione/client e HTTPS reale ancora da svolgere. Gate non superato.

## Host definitivo: altro Mac

Alessandro ha chiarito che tutto deve girare **sull’altro Mac**. [Handoff portabile](HANDOFF-OTHER-MAC.md). Lo stato host-specifico in `handoff.json` prevale sugli aggiornamenti storici sopra: stack/Codex verificati qui, da riconfermare sul target. Nessuna VPN installata sul Mac di preparazione.

## Ripresa dopo pull GitHub

I sorgenti prima in `.tmp` sono versionati in [artifacts/](artifacts/README.md). Leggere [HANDOFF-OTHER-MAC.md](HANDOFF-OTHER-MAC.md), poi eseguire il dry run di `artifacts/restore_local.py` e `--apply` per creare solo le copie locali mancanti. Nessun account, DB o venv viene trasferito. L’altro Mac resta l’host definitivo.
