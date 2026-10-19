> Checkpoint corrente: **36/57**, task5.2–5.4 verificati, prossimo5.5. Vedi P5-SECRETARY-2026-10-16.md e NEXT-CHAT-PROMPT.md. Gate4.8 acquisito planning_only; remoti aperti, preview/Serve fermi. Le note precedenti restano storiche.

> **Checkpoint attuale: 33/57, 5.1 PASS; prossimo5.2.** [Condivisione esplicita ed evidenze](P5-SHARING-2026-10-16.md). Nessuna nuova chiamata provider; gate4.8 riusato, sempre planning_only. Note precedenti conservate sotto.

> Stato corrente: **P4 completata, 32/57**, gate 4.8 PASS con nuova sessione provider da 21 carte/21 chiamate. [Evidenze e checkpoint](P4-GATE-2026-10-16.md). Prossimo task 5.1, fase 5 non iniziata; preview/Serve fermi e gate remoti aperti. Le note precedenti sotto sono storiche.

> **Stato corrente: P3 completata** sul Mac definitivo: DM reali Codex opt-in, coda durevole e contesti isolati. Task 3.1–3.7 PASS, **23/57**. Prossimo task **4.1**. [Evidenze P3](P3-RUNTIME-2026-10-15.md) · [App e avvio](../../../personal/tools/agent-workspace/README.md). Gate remoti aperti; note precedenti storiche.

> **Stato corrente: P1 completata** sul Mac definitivo. Chat locale persistente, sole risposte simulate; task 2.1–2.8 PASS, 16/57 totali. Prossimo task **3.1**, senza ripetere gli spike P0. [Evidenze P1](P1-LOCAL-2026-10-15.md) · [App e avvio](../../../personal/tools/agent-workspace/README.md). Aggiornamenti sottostanti storici.

> **Stato corrente: P0 completata** su questo Mac definitivo. Gate 1.4/1.5/1.6 verificati; servizio di prova fermato e stop confermato dall’iPhone. Prossimo task 2.1, non ancora avviato. [Evidenze target](P0-TARGET-2026-10-15.md).

> Aggiornamento 15 ottobre, sessione P0: questo Mac è ora confermato host definitivo. 1.4 e 1.5 riconfermati PASS sul target; 1.6 aperto, installazione Tailscale autorizzata. Vedi [stato corrente](P0-TARGET-2026-10-15.md). Il testo sottostante conserva la storia del trasferimento.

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
