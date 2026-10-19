# Design · la scatola v0

## Context

- Risorse: Mac M4 16 GB con Ollama `qwen3:8b` (prompt corto: 651 in / 227 out, ~60 s); Claude Pro $20 via CLI `claude` (prompt senza tool 6,8 s, $0 a chiamata ma quota limitata); 2 account ChatGPT con Codex (`codex exec` 7,9 s, 3759 token). Disco ~7 GB liberi.
- Lo spike StarNet ([starnet-spike-2026-10-19.md](../../../machine/vision/starnet-spike-2026-10-19.md)) ha misurato 23k token di input per turno con tool sull'abbonamento Claude: il nostro prompt deve restare corto.
- Il device code OAuth è disattivato di proposito sull'account ChatGPT: Codex passa solo da `codex exec` con il login già fatto via browser (home per account, come duocodex).
- `codex exec` locale gira con `sandbox: danger-full-access` + `approval: never`: senza flag esplicito un job potrebbe scrivere ovunque.
- Il sidecar lanciato dalla sandbox di Claude Code non vede il portachiavi: la scatola va lanciata da un terminale normale (o, più avanti, da un LaunchAgent).
- Sorgente StarNet riletto al commit `d540d50` (2026-10-16), MIT © 2026 Andrew Sims.

## Goals / Non-Goals

**Goals**
- Un solo punto d'ingresso per tutti i job LLM della macchina, che sceglie il livello più economico che passa il validatore.
- Ogni tentativo registrato nel ledger con token e durata, così P3 (quota invisibile) e U3 (consiglio costoso) diventano misurabili.
- Rotazione automatica tra i 2 account ChatGPT su 429/quota esaurita, con cooldown.
- Zero dipendenze nuove, codice piccolo e testabile offline (adapter con `subprocess`/`urllib` iniettabili).

**Non-Goals**
- Coda di concorrenza tra job (StarNet `concurrency.js`): bassa priorità per decisione owner.
- Telegram, turno notturno, dossier «chi è Alessandro», integrazione con Studio.
- Agenti con tool: la scatola restituisce testo; nessun adapter può eseguire comandi o scrivere file.
- Stima in dollari: gli abbonamenti costano $0 a chiamata, si contano solo i token.

## Decisions

### D1 · Python stdlib in `machine/box/`, porting riscritto (non copiato)
Il repo è Python (duocodex, clipping-harness, Studio); Node aggiungerebbe runtime e `node_modules` su un disco pieno. I moduli StarNet sono puri e piccoli (credpool 84 righe, errorClass 436, più la funzione `parseReset` di ratelimits): si riscrivono in Python mantenendo nomi, tabelle e test equivalenti, con copyright e licenza MIT in `machine/box/NOTICE` e un commento d'origine in testa a ogni file portato.
*Alternativa scartata:* eseguire i `.js` originali con Node → runtime extra e due linguaggi per un solo strumento.

### D2 · Struttura
```
machine/box/
  box                  # launcher (python3 -m box)
  box/cli.py           # argparse: run, stats
  box/decide.py        # modello router locale: prompt → classe
  box/router.py        # classe → scala dei tier, escalation, tetti
  box/classes.py       # carica config, validatori
  box/t0.py            # registro handler deterministici
  box/providers/{ollama,codex_exec,claude_cli}.py
  box/credpool.py      # porting credpool.js
  box/errorclass.py    # porting errorClass.js (sottoinsieme)
  box/ledger.py        # SQLite jobs + cache
  config.example.toml  # modelli per tier, router, classi, provider, account (senza segreti)
  tests/
  NOTICE
```
Config reale in `machine/box/config.toml` (gitignored perché contiene percorsi locali delle home Codex). Nessuna chiave API: solo i login esistenti di Codex e Claude.

### D3 · Classi di job
Ogni classe nel config dichiara: `start_tier`, `max_tier`, `validator`, `system` (≤ 120 parole), `max_input_tokens`, `think` (bool) e, se serve, `compute` (handler T0 che calcola dopo l'estrazione, vedi D11). Set iniziale proposto:

| Classe | Start | Max | Validatore | Think |
|---|---|---|---|---|
| `classify` | T1 | T3 | etichetta in lista ammessa | off |
| `extract` | T0 | T3 | JSON valido con chiavi richieste | off |
| `summarize` | T1 | T3 | non vuoto, lunghezza ≤ limite | off |
| `draft` | T1 | T3 | non vuoto, lunghezza ≤ limite | off |
| `code` | T3 | T3 | non vuoto | on |
| `judge` | T3 | T4 | JSON `{verdict, why}` | on |
| `personal` | T1 | T3 | non vuoto | on |

`think` vale per T1 (parametro `think` di Ollama); su T3/T4 decide la CLI. Smoke test 2026-10-19: con thinking spento qwen3:8b estrae bene (8,5 tok/s) ma sbaglia i calcoli (0/3); acceso li azzecca (2/2) ma impiega 45–78 s. Da qui la regola di D11.

T2 (cloud gratuito) non esiste in v0 [A 2026-10-19]: la scala salta da T1 a T3. Il flag `private` non serve finché non c'è un tier gratuito; si aggiunge con T2. T4 è raggiungibile solo dalle classi con `max_tier = "T4"`.

### D4 · Scala ed escalation
Per un job: si parte da `start_tier`. Dentro un tier si provano i provider/account in ordine (account in cooldown in fondo, da `credpool`). Si passa al tier successivo **solo** se (a) il validatore rifiuta l'output, oppure (b) nessun provider del tier è utilizzabile (non installato, tutti gli account in cooldown, errore con `should_fallback`). Errori `retryable` (timeout, 5xx) → 1 retry sullo stesso provider; `rate_limit`/`quota_exhausted` → penalizza l'account e prova il successivo; `auth`, `format_error`, `content_policy_blocked`, `local_error` → stop con errore leggibile, nessuna escalation (rifare con un modello più caro non risolve). Il job si ferma a `max_tier`; superato, esce con stato `rejected` e l'ultimo output in chiaro marcato come non valido.

### D5 · Tetti
- **Per run**: somma token (in+out) dei tentativi su T3–T4 ≤ `run_token_cap` (default **40k**, era 20k) [A 2026-10-19]. T0 e T1 (locale) non contano: il modello locale è illimitato, i suoi token si registrano solo nel ledger. Prima di ogni chiamata si stima l'input (caratteri/4) **più l'overhead del tier**: il massimo tra `overhead_tokens` del config (prompt fisso della CLI: T3 14000, T4 900, misurati con la 5.3) e il minimo `tokens_in` delle ultime 5 chiamate di quel tier nel ledger (si corregge da solo se la CLI cresce); se il tentativo sforerebbe, stop con stato `budget`. Motivo: `codex exec` costa ~14,3k token di input anche per un prompt di 5 parole, invisibili alla stima a caratteri.
- **Input**: un prompt oltre `max_input_tokens` della classe viene rifiutato prima di chiamare qualunque modello (niente troncamento silenzioso).
- **T4**: max 1 chiamata per run, max `t4_daily_cap` al giorno (default proposto 10) contate dal ledger. `box run` non accetta mai T4 dentro un loop: niente flag di ripetizione, e un job T4 fallito non ritenta T4.

### D6 · Cache
Chiave = sha256 di (classe, versione del system prompt, prompt normalizzato su spazi). Si salvano solo output **validati**, con tier/provider che li ha prodotti. Hit → risposta immediata, riga nel ledger con `status = cached` e 0 token. TTL di default 7 giorni, `--no-cache` per saltarla. La chiave non include il provider: la stessa domanda non va ripagata su un tier più caro.

### D7 · Adapter
- **T0**: funzione Python registrata per classe (v0: `extract` con regex/JSON già presente nel testo, solo se la classe dichiara le `keys` richieste: senza, T0 non distingue «il JSON c'è già» da «trasforma questo JSON»). Se l'handler restituisce `None`, si passa a T1.
- **T1 Ollama**: modello, ripiego e `num_ctx` dal config (vedi D10). HTTP `POST /api/chat` su `localhost:11434`, `stream: false`, `think` dalla classe, `options.num_ctx` **sempre esplicito**, `format: "json"` per le classi con validatore JSON, timeout 180 s (300 s con thinking); token da `prompt_eval_count`/`eval_count`. OOM → `local_memory`.
- **T2**: vuoto in v0 [A 2026-10-19]. Nessun provider cloud gratuito (OpenRouter, Groq, Gemini CLI): niente chiavi nuove, niente dati verso piani gratuiti. Si aggiunge con una change piccola se il ledger mostra che la quota Codex finisce sui job semplici.
- **T3 Codex**: `codex exec --sandbox read-only --skip-git-repo-check --ephemeral --json -o <file temporaneo> -` con `CODEX_HOME=<home dell'account>`, prompt da stdin, cwd in una cartella temporanea vuota. Variabile `OPENAI_API_KEY` rimossa dall'ambiente figlio (niente fatturazione API). L'adapter **rifiuta di partire** se gli argomenti non contengono `--sandbox read-only` (test dedicato). Token letti dagli eventi JSON; testo finale dal file `-o`.
- **T4 Claude**: `claude -p --output-format stream-json --verbose --tools "" --strict-mcp-config --mcp-config '{"mcpServers":{}}' --disable-slash-commands --setting-sources "" --no-session-persistence --model <dal config, default opus>` [A 2026-10-19] (flag dall'adapter StarNet `claude-cli.js`), prompt su stdin, system prompt via `--system-prompt-file`. `ANTHROPIC_API_KEY` rimossa dall'ambiente; se la riga `init` riporta `apiKeySource` diverso da `none` (cioè non abbonamento) il job si ferma con errore `billing`. «You've hit your limit» → `quota_exhausted`.

### D8 · Ledger come primo pezzo del DB condiviso
File SQLite unico, `machine/data/machine.sqlite` (gitignored), WAL. La scatola possiede solo le tabelle `jobs` e `box_cache`; altri pezzi (Studio, clipping) potranno aggiungere tabelle loro in change separate. Schema `jobs`, una riga per tentativo:

```
id INTEGER PK, run_id TEXT, attempt INT, created_at TEXT (UTC ISO),
class TEXT, tier TEXT, provider TEXT, account TEXT, model TEXT,
status TEXT  -- ok | rejected | error | cached | budget | skipped
tokens_in INT, tokens_out INT, duration_ms INT,
error_reason TEXT, error TEXT (≤ 500 caratteri),
prompt_hash TEXT
```
Niente testo del prompt né delle risposte nel ledger (solo hash): i contenuti stanno al massimo in `box_cache`, che si può svuotare. `box stats` legge da qui: token per tier/account oggi e negli ultimi 7 giorni, chiamate T4 del giorno, account in cooldown, ultima quota osservata o **«ignota»** se nessun evento o errore l'ha detta (mai «ok» per default, come in `ratelimits.advise` di StarNet). Fonti: eventi JSON di `codex exec` che riportano limiti e reset, quando ci sono, e il tempo di reset negli errori di limite.

### D9 · Cooldown persistente
`credpool` StarNet tiene i cooldown in memoria; ma `box run` è un processo breve. I cooldown si salvano in una tabella `box_cooldown(account, until)` nello stesso DB, così un 429 visto da un run vale anche per il run dopo. Default 5 min, tetto 1 h, oppure il tempo di reset letto dall'errore se c'è.

### D10 · Indipendente dal modello + router locale [A 2026-10-19]
Decisione owner: «l'importante è avere un sistema che funziona a prescindere dal modello». Quindi:
- **Nessun nome di modello nel codice.** Il config ha una sezione `[models]` con il modello di ogni tier (più un ripiego opzionale) e del router; cambiare modello = cambiare il config. Formato TOML (letto con `tomllib` della stdlib, niente PyYAML).
- **Router**: piccolo modello locale di classificazione, default `tev1:0.8b-q8_0` (Together AI, 834 MB). Riceve il prompt troncato (primi ~500 caratteri) e la lista delle classi con una riga di descrizione ciascuna, risponde con un solo nome di classe. Scelto da 0,8B e non 4B (4,6 GB) perché deve stare in RAM insieme al modello T1. Risposta non nella lista o router non disponibile → classe di default dal config (`summarize`), registrata nel ledger. Il router sceglie solo la **classe**; i tier restano decisi in modo deterministico dalla classe (start/max), così un modello da 0,8B non può mandare un job su Claude.
- **Router via `/v1/systemone`** (Ollama 0.40.6): risponde con `choice`, `probabilities` e `confidence`. Smoke test 2026-10-19: 4/4 job instradati giusti in 1,1 s totali; sul caso ambiguo confidence 0,36. Quindi **soglia di confidence** nel config (`router.min_confidence`, default 0,5): sotto soglia la classificazione si ripete col modello T1 (stessa lista di classi, think off); se anche quella non è valida → classe di default.
- **T1 default `qwen3:8b`** (5,1 GB in GPU, 8,5 tok/s in estrazione). `bonsai-2:27b-q2_0` scartato dallo smoke test: 4,2 tok/s e 8 GB, e senza `num_ctx` Ollama lo ha caricato con 131k di contesto → 17 GB, 50% CPU, 6 GB di swap, timeout oltre 10 minuti.
- **`num_ctx` obbligatorio per ogni modello Ollama** nel config (default 8192). Il config viene rifiutato se manca, o se `max_input_tokens` di una classe che parte da T1 lo supera.
- La chiamata al router è un tentativo con tier `router` nel ledger (token contati, fuori dal tetto come T1).

### D11 · I numeri li calcola il codice
Regola del repo: «i numeri non li decide un LLM». Le classi che devono produrre numeri (somme, confronti di offerte, percentuali) dichiarano `compute = "<handler>"`: il modello estrae i valori in JSON (think off, `format: "json"`, validato), poi un handler T0 deterministico fa i conti e produce l'output finale. Nessun validatore accetta un numero calcolato dal modello come risultato. In v0 si fornisce il meccanismo con un handler d'esempio (`sum_fields`); gli handler veri (es. confronto offerte luce/gas, che può riusare `work/seo/costanti/lib`) arrivano con le classi che li usano.

## Risks / Trade-offs

- **Endpoint e flag CLI cambiano** (Codex usa un backend non ufficiale; flag Claude provati il 2026-09-29 da StarNet) → ogni adapter ha un test sul formato degli argomenti e un `box doctor` minimale che stampa versioni e stato login senza fare inferenza.
- **Validatori deboli** (es. «non vuoto») non fermano risposte sbagliate ma ben formate → la scatola garantisce il formato, non la verità; i validatori più forti si aggiungono per classe col tempo.
- **RAM**: router (834 MB) + T1 `qwen3:8b` (5,1 GB con `num_ctx` 8192) ≈ 6 GB su 16; un modello più grosso o un `num_ctx` più alto cambiano il conto (vedi incidente bonsai in D10); con whisper/ffmpeg del clipping si può saturare la RAM. Accettato in v0 (niente coda); da rivedere con la change sulla concorrenza. Se lo smoke test boccia bonsai, T1 torna a `qwen3:8b` (lento, ~60 s) cambiando solo il config.
- **Router che sbaglia classe** (modello da 0,8B) → il danno è limitato: la classe decide solo i limiti della scala, il validatore e l'escalation restano; `--class` esplicito scavalca sempre il router.
- **Quota Codex resta parzialmente invisibile**: `codex exec` non garantisce di esporre i limiti residui → si mostra quello che si osserva, il resto è «ignota». Non risolve P3 del tutto, lo rende misurabile.
- **DB condiviso unico** = punto di contesa futuro → WAL + tabelle con prefisso per proprietario.

## Migration Plan

Nessuna migrazione: strumento nuovo, nessun consumer esistente. Rollback = cancellare `machine/box/` e le tabelle `jobs`, `box_cache`, `box_cooldown`.

## Decisioni owner [A 2026-10-19]

1–2. **Niente T2 in v0**: niente Gemini CLI, Groq, OpenRouter. Scala = locale + ChatGPT (Codex) + Claude.
3. DB **condiviso**: `machine/data/machine.sqlite`.
4. Tetti: 20k token per run sui tier cloud, **locale illimitato**, 10 chiamate T4 al giorno, cache 7 giorni. Aggiornato dopo la 5.3 [A 2026-10-19]: tetto **40k** e `overhead_tokens` per tier (T3 14000, T4 900) sommato alla stima.
5. Modello T4: **opus**.
6. Le 7 classi iniziali vanno bene.
7. Modelli [A 2026-10-19, via sessione principale]: indipendenza dal modello, router `tev1:0.8b-q8_0` con soglia di confidence, T1 `qwen3:8b` (bonsai scartato dallo smoke test), `num_ctx` esplicito, thinking per classe, numeri calcolati dal codice.
