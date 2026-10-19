## 0. Decisioni owner (prima di implementare)

- [x] 0.1 Rispondere alle domande aperte in `design.md` (decise il 2026-10-19, vedi «Decisioni owner»)

## 1. Scheletro e porting puro

- [x] 1.1 Creare `machine/box/` (launcher `box`, pacchetto `box/`, `tests/`, `config.example.toml`) e aggiungere a `.gitignore` `machine/box/config.toml` e `machine/data/` → verify: `git status` non mostra DB né config reale
- [x] 1.2 Scrivere `machine/box/NOTICE` con copyright e licenza MIT di androoAGI/starnet (commit `d540d50`), riclonando StarNet in `.tmp/` per leggerlo
- [x] 1.3 Portare `credpool.js` → `box/credpool.py` (ordine, cooldown con TTL e tetto 1 h, massimo 8 account, clock iniettato) con i casi di test equivalenti → verify: `python3 -m unittest discover -s machine/box/tests`
- [x] 1.4 Portare `providers/errorClass.js` → `box/errorclass.py` (sottoinsieme di motivi della spec, tabella azioni identica, più i pattern Codex `usage_limit_reached` e Claude «hit your limit») con test per ogni motivo
- [x] 1.5 Portare `parseReset` di `providers/ratelimits.js` (quattro formati di reset) dentro `box/errorclass.py`, con test sui formati

## 2. Ledger e config

- [x] 2.1 `box/ledger.py`: apertura DB in WAL, creazione tabelle `jobs`, `box_cache`, `box_cooldown`, scrittura righe senza contenuti → verify: test che il prompt non compare in `jobs`
- [x] 2.2 Cooldown persistente: `credpool` legge/scrive `box_cooldown` → verify: test con due istanze in sequenza
- [x] 2.3 `box/classes.py`: caricamento `config.toml` con `tomllib` (sezione `[models]` per tier/ripiego/router, nessun nome di modello nel codice), controllo campi obbligatori (incluso `num_ctx` per modelli Ollama ≤ e coerente con `max_input_tokens`, `think` per classe) e system prompt ≤ 120 parole, validatori (`nonempty`, `maxlen`, `label_in`, `json_keys`) → verify: test su config incompleta e prompt troppo lungo

## 3. Adapter

- [x] 3.1 T0: registro handler, handler `extract` (JSON già presente nel testo) e meccanismo `compute` con handler d'esempio `sum_fields` → verify: test con e senza JSON, test che il risultato numerico viene dall'handler
- [x] 3.2 T1 Ollama via `urllib` con modello, ripiego e `num_ctx` dal config (`/api/chat`, `stream:false`, `think` dalla classe, `options.num_ctx` sempre presente, `format:"json"` per validatori JSON, timeout) con trasporto iniettabile → verify: test con risposta finta, timeout e OOM
- [x] 3.4 T3 Codex: costruzione argomenti con `--sandbox read-only --ephemeral --skip-git-repo-check --json -o`, `CODEX_HOME` per account, ambiente senza `OPENAI_API_KEY`, cwd temporanea, guardia che rifiuta argomenti senza sandbox → verify: test su argomenti, ambiente e parsing eventi JSON registrati
- [x] 3.5 T4 Claude: flag senza tool da `claude-cli.js`, `--system-prompt-file`, ambiente senza `ANTHROPIC_API_KEY`, stop su `apiKeySource` diverso da `none`, parsing `stream-json` (testo + usage dalla riga `result`) → verify: test su stream registrati (successo, limite, API key)

## 4. Router e CLI

- [x] 4.0 `box/decide.py`: router locale via `/v1/systemone` (prompt troncato + lista classi → `choice` + `confidence`), sotto `router.min_confidence` ripete con T1, ripiego alla classe di default, `--class` lo scavalca → verify: test con risposte finte valide/non valide/router assente; test che il codice non contiene nomi di modelli (grep nel sorgente)

- [x] 4.1 `box/router.py`: scala dei tier da start a max, scala senza T2, rotazione account, 1 retry su motivi transitori, escalation solo su rifiuto/indisponibilità → verify: test con provider finti per ogni scenario della spec routing
- [x] 4.2 Tetti: stima token, tetto per run solo su T3–T4 (T0/T1 illimitati), limite input per classe, 1 T4 per run e tetto giornaliero dal ledger → verify: test `budget`
- [x] 4.3 Cache: chiave (classe, versione system, prompt normalizzato), solo output validati, TTL, `--no-cache` → verify: test hit/miss/rifiutato
- [x] 4.4 `box/cli.py`: `box run [--class <tipo>] [prompt|stdin] [--no-cache]`, `box stats`, `box doctor` (versioni e login senza inferenza), codici di uscita → verify: test end-to-end con provider finti

## 5. Verifica e consegna

- [ ] 5.1 Suite offline completa verde senza rete né quota consumata
- [ ] 5.2 Smoke locale router + T0 + T1 (T1 `qwen3:8b`, router `tev1:0.8b-q8_0`) (Ollama, nessuna quota) da terminale normale, controllare righe nel ledger e `box stats`
- [ ] 5.3 Con ok esplicito dell'owner: 1 chiamata live per T3 (account A e B) e T4; annotare token e durata nel report della change
- [ ] 5.4 README breve in `machine/box/` (italiano) e riga in `machine/README.md`; aggiornare la tabella «Dove siamo» in `machine/vision/VISION.md` (DB condiviso: primo pezzo)
