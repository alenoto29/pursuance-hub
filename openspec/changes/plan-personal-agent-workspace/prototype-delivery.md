# Consegna prototipo 1.1 — 2026-10-15

Artefatto locale: `.tmp/workspace-prototype/index.html` dalla root repository.
Preview: http://127.0.0.1:4733 (server statico locale; comando e stop nel README del prototipo).

Implementati due ingressi sugli stessi dati: conversazioni e inbox segretaria. Otto profili/DM, gruppi con membri/coordinatore, destinatari espliciti, condivisione di estratti con anteprima annullabile, brief versionati e grant, consiglio simulato con domanda owner e revisioni selettive. Le risposte sono fixture dichiarate; tutto lo stato si azzera al reload.

Esito finale: **17/17 controlli browser PASS**, nessun errore JavaScript/console e nessuna richiesta a provider. Inclusa regressione revoca/ripristino del brief durante domanda owner.

## Evidenze locali

- `.tmp/workspace-prototype/qa/browser-results.md` e `.json`: risultati reali dell’ultima suite browser.
- `.tmp/workspace-prototype/qa/verify_browser.py`: riproduzione con Python Playwright e Chrome locale.
- `.tmp/workspace-prototype/qa/static-checks.md`: sintassi, riferimenti, validazione OpenSpec e grafo.
- Screenshot in `qa/`: `desktop-A.png`, `desktop-B.png`, `desktop-council-A.png`, `desktop-council-B.png`, `mobile-390-dm.png`, `mobile-320-dm.png`, `mobile-390-B.png`, `mobile-320-B.png`, `mobile-fresh-390.png`.
- `.tmp/workspace-prototype/README.md`: avvio/stop/reset/rimozione e limiti.
- `.tmp/workspace-prototype/implementation-notes.md`: checkpoint, difetti e scelte conservative.
- `.tmp/workspace-prototype/CHANGE-AND-QUIZ.md`: spiegazione breve e quiz facoltativo.

La cartella `.tmp` è ignorata da git e resta solo su questa macchina: su un altro laptop va trasferita esplicitamente. I percorsi sopra sono relativi alla root del repository.

## Prossimo passo: 1.2 con Alessandro

Le consegne neutrali sono in `.tmp/workspace-prototype/WALKTHROUGH.md`:

1. Ottenere un parere riservato e ritrovare una bozza tornando dal gruppo.
2. Portare nel gruppo soltanto l’estratto utile del parere, verificando destinazione e annullamento.
3. Recuperare una decisione e una pendenza, con le rispettive fonti.

Ripetere in A e B; osservare anche brief/grant e domanda/revisione del consiglio. Nessuna preferenza, successo d’uso o osservazione di Alessandro è stata inventata. Task 1.2 resta aperto; baseline 1.3 e spike successivi non avviati.

## Limiti

Il mock non prova competenza AI, persistenza, autorizzazioni server, runtime, accesso remoto o iPhone fisico. Il test mobile usa viewport Chrome. Il caso limitato di revisione è una fixture esplicita UX→Frontend→QA; requisito libero = tutte le carte da rivedere, senza analisi AI simulata come reale. Nessun account, provider o pubblicazione configurato. Nessun commit/push o stage di WIP estranei.

## Aggiornamento da feedback owner

A · Conversazioni scelta come default. Discussione aperta al gruppo con fallback Head of Product · Ponytail e “Chiedi a tutti” implementati. Suite aggiornata **18/18 PASS**. Il [feedback diretto](walkthrough-feedback.md) registra l’accettazione generale e la preferenza senza attribuire osservazioni per singola azione.
