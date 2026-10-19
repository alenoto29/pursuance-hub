# Studio · problemi aperti dopo V1

Registrati il 2026-10-19 su richiesta owner («ci lavoriamo poi, segna come problema aperto»). Origine: retro 8.7 (`openspec/changes/archive/2026-10-19-plan-personal-agent-workspace/P8-RETRO-2026-10-17.md`). Ognuno diventa una change OpenSpec separata, con scope, dati, permessi e acceptance propri. Nessuno è iniziato.

## Aperti · backlog prodotto

| # | Problema | Sintomo osservato | Direzione |
|---|---|---|---|
| P1 | **Colleghi senza contesto** | Risposte generiche: Segretaria «non ho aggiornamenti», Frontend «senza vedere la UI…». Attrito indicato dall'owner | Modo semplice per dare progetti e aggiornamenti reali (brief di progetto ed estratti condivisi più facili da usare) |
| P2 | **UI troppo tecnica, troppi passi** | Due revisioni del consiglio non partite; pulsanti nascosti nel menu che scorre di lato; form lunghi; l'owner ha chiesto istruzioni più semplici più volte | Consiglio che si aggiorna da solo; azioni principali sempre visibili; meno termini tecnici; limite chiamate proposto in automatico nelle revisioni |
| P3 | **Quota Codex invisibile** | Limiti esauriti a metà degli scenari 8.5; Studio mostra «quota residua: ignota» | Mostrare consumo/limiti e avvisare prima di un consiglio. Verificare con openai-docs cosa espone davvero la CLI |
| P4 | **Nuove integrazioni** | Fuori V1 | Calendario/email, notifiche push, git read-only, coding su repo: una change ciascuna, con autorizzazioni proprie |

## Aperti · uso quotidiano

| # | Problema | Nota |
|---|---|---|
| U1 | **Valore pratico limitato ai DM** | Utile per l'owner solo il DM con un esperto; gruppo, consiglio e segretaria funzionano ma senza valore percepito. Rivalutare dopo P1–P2 |
| U2 | **Domande da rendere autosufficienti** | Finché P1 non è risolto, ogni domanda deve contenere il contesto necessario |
| U3 | **Consiglio costoso e vicino al tetto** | 21–36 chiamate (circa 430k token in input); il round 2 arriva a circa 88 KB su 96 KB: brief lunghi possono fermarlo prima dell'invio |
| U4 | **Mac come unico host** | Mac spento o sospeso = Studio non disponibile. Il secondo laptop non è in tailnet |

## Chiusi

- Sorgente non in git: commit locale del 2026-10-19 (push/merge separati, su richiesta).
