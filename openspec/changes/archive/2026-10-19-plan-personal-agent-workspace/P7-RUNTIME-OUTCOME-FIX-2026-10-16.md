# P7.5 · Correzione esito runtime · 16 ottobre 2026

49/57; 7.5 aperto. Il bug riprodotto è la perdita dell'incertezza nell'adattatore; la causa del precedente errore provider non è accertata.

- 16 test adapter: 11 fallimenti (subcase inclusi) sul sorgente precedente salvato, poi tutti PASS.
- 114 test backend PASS, inclusi blocco legacy senza riscrittura e rifiuto revisione. 14 scenari browser di regressione PASS con fixture, non iPhone.
- error conserva il tipo; solo fallimento terminale esplicito con uscita naturale e nessun guasto locale può essere failed. Error→success, timeout/stop/protocol/tool/callback, uscita senza terminale, terminali contraddittori coperti da regressione.
- Diagnostica limitata e sanificata, correlata alla run dal Worker: tipo/tempo/hash/dimensione del dettaglio. Nessun errore provider grezzo, stderr o segreto.
- Quarantena read-only per legacy provider_error submitted senza terminal_event: entrambe le code e revisioni correlate bloccate. Il council1883e76e-8542-4150-9207-223e0dc724b6 resta storico,4carte valide/6tentativi,max22; run c7100a72-e9fb-495b-9d6d-f59f24b867a7 non ha prova remota terminale. Nessun replay, nessuna causa inferita dalla VPN.
- Tre skill richieste installate solo in .agents/skills a commit aeac41d4d005999432bb7312f7ff06383a91d59d, checklist relativa inclusa. Markdown-only, nessuna dipendenza eseguibile. Il loro AGENTS.md non è stato importato. Disponibili per discovery dal prossimo turno; istruzioni lette/applicate in questo turno. OpenSpec resta unico piano.
- Tutta la precedente cronologia di handoff/prompt/checklist/roadmap è preservata separatamente in handoff-history/2026-10-16-before-runtime-outcome-fix/ con hash. Nessun commit/push; DuoCodex/viewer separati.

OpenAI Docs: https://learn.chatgpt.com/docs/non-interactive-mode cercata e aperta prima del codice. La pagina elenca tipi distinti; non certifica la causa storica. Nessuna capacità Codex aggiunta o auth letta.

Preview temporanea riavviata con stesso DB/token e protezione legacy, nessuna run attiva/in coda al riavvio. Tailscale Running/SelfOnline true/Health[], Serve privato443→loopback4736. Stato corrente in .tmp/agent-workspace-p7-phone/state.json. Zero nuove chiamate provider.

Prova fisica di sospensione preparata con marker nuovo P75-SLEEP-F5C0DF, solo simulation. Al momento di questo report non è ancora attestata. Council completo, task/export/download iPhone restano aperti e non vanno segnati PASS dalle fixture. Il blocco legacy impedisce di procedere sul vecchio esito remoto incerto; non esiste un metodo verificato per riconciliarlo automaticamente.

Verifica aggiuntiva:8scenari browser runtime con trasporto fixture PASS. Harness ora richiede --output e rifiuta una destinazione già esistente;entrambi i rifiuti verificati prima dei test/listener. OpenSpec validate PASS dalla root hub.

Incidente di preservazione:il browser runtime harness era stato lanciato con destinazione predefinita storica e ha sovrascritto4fileP3fixture. results.json,desktop-status-completed.png,mobile-reconciliation.png recuperati dai log originali e ripristinati SHA256-identici alla baseline. desktop-stale-cancel.png originale non recuperato:versione corrente NON è provaP3storica;avviso nella cartella e incidente con hash in evidence-preservation-incident.json. Nessuna evidenza provider,DB o fileDuoCodex modificato secondo baseline. Nuovi screenshot separati in browser-runtime-current/.
