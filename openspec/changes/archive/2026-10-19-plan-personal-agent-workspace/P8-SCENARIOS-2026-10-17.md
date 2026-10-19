# P8.5 · Cinque scenari reali V1 · 2026-10-17

Esecutore: Claude Code (Opus 5.5) con owner su iPhone 15, rete mobile 5G, Tailscale `active; direct` da IP pubblico (non LAN). Studio LaunchAgent `com.pursuance.studio`, runtime codex, DB ufficiale. Baseline prima degli scenari: 44 request, 95 messaggi, 3 consigli, 0 inbox, 1 task, 1 verbale.

**Stato: 5/5 PASS. 8.5 PASS.** Notte 16–17: scenari 1–2 e prime revisioni del consiglio su 5G; pausa per limiti Codex esauriti. Pomeriggio 17 (quota ricaricata): completamento del consiglio e scenari 4–5 con iPhone su Wi-Fi di casa via Tailscale (`direct 192.168.1.17`). Evidenze: [implementation-evidence/2026-10-17-p85-scenarios/](implementation-evidence/2026-10-17-p85-scenarios/).

| # | Scenario | Esito | Evidenza |
|---|---|---|---|
| 1 | DM esperto | **PASS** | `s1-dm-runs.json` |
| 2 | Gruppo selettivo | **PASS** | `s2-group-runs.json` |
| 3 | Consiglio sette ruoli | **PASS** · 21/21, READY, 36/50 chiamate | `s3-council-final.json`, `s3-revisions-final.json`, `s3-cards-final.json` (storico pausa: `s3-council.json`, `s3-revisions.json`, `s3-cards.json`) |
| 4 | Recap segretaria con decisione | **PASS** | `s4-wrap-run.json`, `s4-inbox.json`, `s4-minutes.json` |
| 5 | Task remoto con riapertura | **PASS** | `s5-task.json`, `s5-task-events.json` |

## Scenario 1 · DM esperto · PASS

- Primo tentativo nel DM **Segretaria** (request `7dbd6ced…`, 1 run completed in 6 s): risposta corretta, non inventa e chiede il progetto. Non vale come scenario perché la segretaria non è uno dei sette esperti. Resta come evidenza in più.
- Ripetuto su richiesta owner: DM **Frontend** (request `b20d8ad8…`), 1 run reale completed in 8 s, risposta attribuita, dichiara il limite («senza vedere la UI attuale posso proporti priorità»). 11181 token in input, 197 in output.
- Utilità non dichiarata dall'owner (i pulsanti hanno inviato testo segnaposto): da raccogliere in 8.7.

## Scenario 2 · Gruppo selettivo · PASS

Product Room, destinatari scelti dall'owner: **Product + Delivery** (request `4eb6450c…`). 2 run reali completed (10 s ciascuno), nessun altro membro avviato, ordine di membership (Product pos. 9 → Delivery pos. 15), sequenziale. Prompt senza i testi dei DM Frontend/Segretaria (`leaks_dm_* = 0`).

## Scenario 3 · Consiglio · in pausa

Consiglio `28e485fb-7cae-4c01-a5e9-9aa9f59c51d9` creato dall'iPhone alle 22:11:09 UTC. Segretaria inclusa, limite 35 (default del form).

| Rev | Ruoli | Esito |
|---|---|---|
| 1 | tutti | R1: 5 valide; **QA invalid** («Invalid confidence or ruin risk»: frase libera in `ruin_risk`); Delivery mai inviato → incomplete 6/35 |
| 2 (motivo owner «Test») | QA | QA di nuovo frase in `ruin_risk` → incomplete 7/35 |
| — | — | **Fix prompt 1** (approvato owner): istruzione con i valori ammessi `none/possible/likely`; test `test_prompt_states_ruin_risk_values` |
| 3 | QA | R1 7/7 valide; R2 Product valida; **UX R2 invalid** («Missing or cyclic dependency»: `ux-T2` dipendeva da `product-T2` senza copiarlo) → incomplete 11/35 |
| — | — | **Fix prompt 2** (approvato owner): «ogni ID in depends_on deve essere nella tua lista; per dipendere da un altro ruolo copia il task»; test `test_dependency_outside_own_tasks_is_rejected` |
| 4 | UX | UX R1 rifatta valida; **Product R2 failed/provider_error** dopo 2 s, `turn.failed`, nessun token in usage → incomplete 13/35 |

Errore provider: esito **certo** (terminal `turn.failed`, processo locale fermo, run `failed`, non `needs_reconciliation`); nessun replay. Testo non disponibile: Studio conserva solo l'hash del dettaglio e le run `--ephemeral` non lasciano log Codex. L'owner ha poi controllato l'utilizzo Codex: **limiti esauriti**. Causa probabile quindi quota, non dimostrata dal dettaglio.

Attrito UX osservato (per 8.7): la scheda del consiglio non si aggiorna da sola. Ferma su `running`, nasconde «Cambia requisiti» finché non si tocca «Aggiorna consiglio». Il primo tentativo di revisione dell'owner non è mai partito; riprodotto su copia isolata `.tmp/agent-workspace-p85-revise-probe` (nessun worker): il server accetta la revisione (200).

Codice modificato (servizio fermato e riavviato ogni volta): `council.py` (+2 frasi nell'istruzione), `tests/test_council.py` (+2 test). Suite 126/126 PASS. Nessuna modifica a validatore, schema, profili o runtime.

## Scenario 3 · ripresa e chiusura · PASS

| Rev | Ruoli | Esito |
|---|---|---|
| 5 (17 ott 12:40 UTC) | Product | R1 7/7, R2 7/7 valide; **R3 Product failed prima del dispatch**: contesto 101.591 byte > cap 96000 (nessuna chiamata) → incomplete 21/35 |
| — | — | **Fix contesto R3** (scelta owner «Contesto R3 più compatto»): in R3 ogni ruolo vede le 7 carte R2, la propria R1 (per risolvere i propri blocker per testo esatto) e il candidato; non le R3 altrui (voto readiness indipendente). Misura su copia isolata `.tmp/agent-workspace-p85-r3-size`: 81.990–84.138 byte per ruolo. Test `test_round_three_sees_round_two_and_own_round_one_only`; suite 127/127 |
| 6 (13:02 UTC, limite 50) | Product | R1 7/7, R2 7/7, R3 7/7 valide → **completed**, report **READY** (solo pianificazione), 7× Endorse/READY, marker presente, 36/50 chiamate |

Prompt massimi della revisione 6: R1 27.957, R2 **87.931**, R3 85.660 byte. Token carte valide: 427.708 input, 23.282 output. Una revisione dall'iPhone non era partita (scheda non aggiornata): rifatta dopo screenshot. Nessun replay, nessun esito ignoto nuovo.

## Scenario 4 · Recap segretaria con decisione · PASS

- Verbale segretaria `a0b5f9d2…` creato dall'owner sul consiglio completato (74.525 byte, locale, nessuna AI). Un verbale precedente `f7f3b57f…` (consiglio incompleto, 16 ott) resta come storico superato.
- Owner nel DM Segretaria: «Decisione: io do mansioni e prendo decisioni, ognuno esegue sua parte» (modalità simulata per non consumare quota).
- **Richiedi wrap**: 1 run reale `8032cdaf…` completed, 10.185 token input, 351 output. Fonti = i 4 record del DM (`secretary_recap.source_ids`); cita la decisione con l'ID esatto, separa cosa resta aperto, dichiara che la risposta simulata non prova esecuzioni, non inventa assegnazioni, prossimo passo «proposto, non assegnato».
- **Aggiungi a Inbox** sul messaggio della segretaria (autore `secretary`, mode `real`) → Decisione `9d04fe6e…`: proposed → confirmed → completed (versione 3), confermata dall'owner (screenshot Home).

## Scenario 5 · Task remoto con riapertura · PASS

- Dal verbale `a0b5f9d2…`: **Prepara incarico Markdown** → **Assegna e autorizza esportazione**. Incarico `e60faa57…`: accepted → running → artifact_receipt → completed in 36 ms; artefatto `e60faa57-….md` 162.671 byte, SHA256 `54fe4579…fdf6b5` verificato contro il contenuto. Nessuna chiamata AI.
- Owner: chiusura completa dell'app, riapertura, stato completed e download/apertura del Markdown: «ok tutto funziona». Conferma owner, nessuno screenshot o hash sul dispositivo.
- Un incarico identico `a5f9bd27…` (13:19 UTC, stesso verbale) creato dall'owner durante lo scenario 4: completed, stesso contenuto/hash; nessun duplicato di esecuzione per la stessa richiesta.

## Limiti residui non bloccanti

- Rete: scenari 1–2 su 5G; 3 (chiusura), 4, 5 su Wi-Fi di casa via Tailscale. Accesso da rete mobile già provato in 7.5.
- R2 del consiglio arriva a 87,9 KB su 96 KB: con brief/fonti più lunghi R2 può superare il cap e fermarsi prima del dispatch (nessuna perdita, revisione necessaria).
- La scheda del consiglio non si aggiorna da sola: «Cambia requisiti» resta nascosto finché non si tocca «Aggiorna consiglio»; due revisioni owner non sono partite per questo.
- Il form rimane al limite 35 di default; una revisione che rifà R2/R3 richiede di alzarlo a mano.
- Utilità soggettiva delle risposte non raccolta per scenario: in 8.7.
- Costo/quota ChatGPT: limiti esauriti una volta durante gli scenari; quota residua non visibile da Studio.

## Totali

Codice modificato in 8.5 (servizio fermato e riavviato ogni volta): `council.py` (+2 frasi istruzione, contesto R3), `tests/test_council.py` (+3 test). Suite 127/127. Run nel DB dopo 8.5: 92 completed, 2 failed, 1 cancelled, 1 needs_reconciliation (storico archiviato); nessun run attivo; task_run 3 completed.

**8.5 PASS.**
