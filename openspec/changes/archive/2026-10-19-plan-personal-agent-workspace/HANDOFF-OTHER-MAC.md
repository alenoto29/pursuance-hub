> Checkpoint corrente: **36/57**, task5.2–5.4 verificati, prossimo5.5. Vedi P5-SECRETARY-2026-10-16.md e NEXT-CHAT-PROMPT.md. Gate4.8 acquisito planning_only; remoti aperti, preview/Serve fermi. Le note precedenti restano storiche.

> **Stato corrente: P0 completata** su questo Mac definitivo. Gate 1.4/1.5/1.6 verificati; servizio di prova fermato e stop confermato dall’iPhone. Prossimo task 2.1, non ancora avviato. [Evidenze target](P0-TARGET-2026-10-15.md).

> Aggiornamento 15 ottobre, sessione P0: questo Mac è ora confermato host definitivo. 1.4 e 1.5 riconfermati PASS sul target; 1.6 aperto, installazione Tailscale autorizzata. Vedi [stato corrente](P0-TARGET-2026-10-15.md). Il testo sottostante conserva la storia del trasferimento.

# Ripresa sull’altro Mac — 2026-10-15

Fonte: Alessandro chiarisce «tutto questo gira nell’altro Mac, non in questo». **Un solo host autoritativo: l’altro Mac.** Questo dispositivo è stato usato per progettazione, mock e prove isolate. Nessuna app persistente è stata creata; nessun client VPN è stato installato e nessun tunnel configurato qui.

## Cosa è pronto

- Prototipo Studio in `.tmp/workspace-prototype/`: A conversazioni come default, B inbox accessibile, otto DM/profili, gruppi, discussione aperta con fallback Head of Product · Ponytail; comando Chiedi a tutti, share selettivo, progetti e council simulato. 18 check browser PASS sul Mac di preparazione.
- Baseline owner: `baseline-r4.md` e `walkthrough-feedback.md`. Accettazione diretta, nessuna metrica di usabilità per azione inventata.
- Spike stack in `.tmp/workspace-stack-spike/`: HTML/CSS/JS senza build, Python/Flask/SQLite; save, reload e riavvio superati sul Mac di preparazione. Cinque check end-to-end PASS. Runtime e dipendenze dell’altro Mac ancora ignoti.
- Spike Codex account in `.tmp/workspace-runtime-spike/`: una risposta reale tramite login ChatGPT e CLI ufficiale, zero tool osservati. Sul Mac di preparazione CLI 0.162.1, modello richiesto gpt-6.1-sol. Costi monetari e stop remoto ignoti; non dichiarare cancellazione remota supportata.
- Fixture rete in `.tmp/workspace-mobile-spike/`: pagina read-only, codice fresco e controllo owner dietro Serve. Solo test locali simulati passati; Tailscale/HTTPS/iPhone **NOT RUN**.

Il grafo e altre modifiche del repo erano WIP preesistente. Alessandro ha poi richiesto esplicitamente di sincronizzare tutto su GitHub: change, dipendenze Product Room/Roast Room, sorgenti portabili e gli altri WIP non ignorati sono inclusi nella sincronizzazione. I file locali ignorati restano esclusi; per il workspace bastano pull e ripristino da artifacts/.

## Ripresa via GitHub (metodo corrente)

Alessandro ha richiesto commit e push di tutto il lavoro per riprendere dopo il pull.
I sorgenti prima ignorati in `.tmp` sono ora versionati in `artifacts/`: nessun ZIP o
AirDrop necessario. Le dipendenze Product Room/skills vengono sincronizzate con il repo.

Dopo il pull e dopo aver letto le istruzioni locali, dalla root del checkout:

```sh
python3 openspec/changes/plan-personal-agent-workspace/artifacts/restore_local.py
python3 openspec/changes/plan-personal-agent-workspace/artifacts/restore_local.py --apply
```

La prima riga controlla senza scrivere; la seconda copia i file mancanti nella `.tmp`
locale. File esistenti identici restano; differenze bloccano l'intera copia e vanno
riconciliate, senza `--force`. Nessuna dipendenza viene installata, nessuna richiesta
AI viene inviata, nessuna rete VPN configurata. Evidenze del sorgente separate in
`artifacts/source-host-evidence/`. Le prove target non sono state svolte.

Il manifest `artifacts/source-manifest.json` registra i checksum degli snapshot.
Gli spike si eseguono dalle copie `.tmp`, non dalle sorgenti versionate. Applicare
poi l'ordine di ripresa riportato sotto. Lo ZIP resta un'alternativa storica locale.

## Trasferimento ZIP (alternativa storica, non necessario dopo il pull)

Pacchetto creato in `.tmp/agent-workspace-other-mac-2026-10-15.zip` dalla root sorgente. Contiene una directory `repo/` con soli percorsi relativi da importare, un manifest SHA-256 e le istruzioni di importazione.

Include change corrente, mock, sorgenti degli spike, prove del Mac sorgente e dipendenze locali Product Room. Non include `.venv`, `node_modules`, database, auth/config Codex, `.env`, `.git`, credenziali o il grafo. Il runtime Codex deve usare il login già presente o effettuato dall’owner sul target; non trasferire auth.json dal primo Mac.

Gli esiti `result.json` del runtime sorgente sono conservati in `.tmp/workspace-runtime-spike/source-host-evidence/`, non nel percorso attivo del nuovo probe: un test sul target avrà il proprio risultato. Non rilanciare il probe sul sorgente. Il wrapper registra la versione CLI effettiva del target, ma i flag vanno verificati prima della richiesta reale.

Trasferire lo ZIP tramite AirDrop o altro mezzo scelto dall’owner. **Non estrarre direttamente sopra un repository con WIP.** Estrarre in una cartella temporanea sull’altro Mac, controllare il manifest e confrontare i file con il checkout effettivo. Importare solo dopo riconciliazione dei conflitti. Non sovrascrivere automaticamente file più nuovi, root CLAUDE/AGENTS o lavoro estraneo.

## Ordine di ripresa sul target

1. Individuare il repository reale e leggere AGENTS/CLAUDE locali, `handoff.json` e questo file. Controllare git status; non lanciare pull aggiuntivi se il SessionStart lo ha già fatto. Importare la snapshot riconciliando eventuali differenze.
2. **1.4, riconferma host**: verificare Python, sqlite3, CLI/versioni e percorsi. Creare una nuova venv locale, installare `requirements.txt` dello stack e verificare save/reload/restart. Non copiare la venv del sorgente. `verify_spike.py` richiede Python con Playwright e Chrome nel percorso locale: controllare entrambi, adattare il percorso se necessario, niente PASS inventati se manca un prerequisito.
3. **1.5, riconferma account Codex**: usare la CLI ufficiale del target, verificare `login status` senza stampare token e `exec --help`/feature flags. Autorizzazione owner: «codex con il mio account». Usare la sua sessione sull’altro Mac, non credenziali del sorgente. Una sola nuova domanda neutra a strumenti disabilitati; niente replay cieco di turni dall’esito ignoto. Il wrapper è una prova, non un adapter operativo. Se la CLI ha flag diversi, correggere la configurazione prima del dispatch.
4. **1.6, rete privata reale**: inventario Tailscale sul Mac target e iPhone. Il controllo “non installato” del sorgente non dice nulla sul target. Se serve un nuovo client VPN o account, proporre la configurazione concreta e ottenere scelta esplicita owner prima di installare. Nessun Funnel o port forwarding pubblico.
5. Prova fisica: host target acceso su Wi-Fi; iPhone con Wi-Fi spento e rete mobile attiva, rete privata attiva. Se il target non ha altra connettività si può valutare hotspot, ma documentare la topologia reale. Verificare HTTPS, owner, codice nel ledger, chiusura/riapertura, diniego fuori rete privata e stop del servizio. Registrarli come reali solo dopo osservazione/conferma di Alessandro.
6. Solo dopo prove target 1.4/1.5 e gate fisico 1.6: avviare fondazione 2.1 in `personal/tools/agent-workspace/`. Zero DB live sincronizzati via Git; non configurare questo Mac come secondo host.

## Stato dei task

1.1–1.3 pronti. Task 1.4/1.5 riaperti **solo per la verifica sull’host definitivo**; evidenza sorgente conservata. 1.6 preparato e aperto. 2.1 e successivi non avviati. Controllare `handoff.json`, che incorpora la correzione di host.

## Prompt per la chat sull’altro Mac

> Riprendi Agent Workspace sul Mac che sarà l’host definitivo. Leggi `openspec/changes/plan-personal-agent-workspace/HANDOFF-OTHER-MAC.md` e `handoff.json`; dopo il pull ripristina i sorgenti da `artifacts/` nella `.tmp` locale usando `restore_local.py` (prima dry run, poi `--apply`), riconciliando eventuali conflitti senza sovrascrivere WIP. La baseline è A conversazioni, gruppo aperto con fallback Head of Product/Ponytail e Chiedi a tutti. Mock e sorgenti sono pronti; le prove Flask/SQLite e Codex account sono state eseguite sull’altro dispositivo e vanno riconfermate qui. Non copiare credenziali o venv. Non ricominciare la progettazione. Verifica ambiente e account sul target, poi prepara/esegui il gate iPhone privato 1.6 con me. Nessuna VPN è stata installata sul dispositivo sorgente; controlla cosa esiste qui prima di proporre nuovi setup. Non dichiarare 1.6 passato senza prova fisica, né iniziare 2.1 prima dei gate.
