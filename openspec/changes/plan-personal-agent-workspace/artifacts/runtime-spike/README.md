# Spike 1.5 — una risposta Codex con account ChatGPT

Completato. Leggere `result.json` ed `events.jsonl`; non rilanciare la prova per recuperare un risultato già noto.

`run_once.py` usa la CLI ufficiale e l’auth già salvata, senza leggere credenziali. Ambiente API key escluso, directory vuota fuori repo, strumenti disabilitati, risposta JSON neutra e limite locale 120s. Il wrapper salva il tentativo e non ripete turni avviati. SIGTERM locale non è cancellazione remota: questa capacità resta non verificata.

Risultato: 4, «Due più due fa quattro.», nonce verificato, thread nativo e token registrati, exit 0. Nessun evento tool. Non è integrazione degli otto profili né prova di sicurezza completa.

I due bootstrap falliti restano archiviati: chiave config non supportata, poi avviso erroneamente classificato e attesa stdin. I retry speciali sono storici, non un workflow operativo da riusare. Non usarli per aggirare il blocco su un risultato già presente.

Consegna: `openspec/changes/plan-personal-agent-workspace/runtime-spike.md` dalla root. Costi monetari e quota residua ignoti. Nessun processo attivo. Per rimuovere la prova sposta nel Cestino solo questa cartella; l’account Codex non deve essere scollegato.

Quiz: perché `turn.completed` dimostra una risposta, mentre la sola `thread.started` non basta? Perché il thread può esistere anche se il turno non è partito o non ha un esito. E perché terminare il processo non prova la cancellazione del lavoro sul server?
