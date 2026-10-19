# Design · la scatola v0

## Context

- Risorse: Mac M4 16 GB con Ollama `qwen3:8b` (prompt corto: 651 in / 227 out, ~60 s); Claude Pro $20 via CLI `claude` (prompt senza tool 6,8 s, $0 a chiamata ma quota limitata); 2 account ChatGPT con Codex (`codex exec` 7,9 s, 3759 token); tier gratuiti cloud. Disco ~7 GB liberi.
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
Il repo è Python (duocodex, clipping-harness, Studio); Node aggiungerebbe runtime e `node_modules` su un disco pieno. I moduli StarNet sono puri e piccoli (credpool 84 righe, ratelimits 215, errorClass 436): si riscrivono in Python mantenendo nomi, tabelle e test equivalenti, con copyright e licenza MIT in `machine/box/NOTICE` e un commento d'origine in testa a ogni file portato.
*Alternativa scartata:* eseguire i `.js` originali con Node → runtime extra e due linguaggi per un solo strumento.

### D2 · Struttura
```
machine/box/
  box                  # launcher (python3 -m box)
  box/cli.py           # argparse: run, stats
  box/router.py        # classe → scala dei tier, escalation, tetti
  box/classes.py       # carica config, validatori
  box/t0.py            # registro handler deterministici
  box/providers/{ollama,openrouter,codex_exec,claude_cli}.py
  box/credpool.py      # porting credpool.js
  box/errorclass.py    # porting errorClass.js (sottoinsieme)
  box/ratelimits.py    # porting ratelimits.js
  box/ledger.py        # SQLite jobs + cache
  config.example.toml  # classi, provider, account (senza segreti)
  tests/
  NOTICE
```
Config reale in `machine/box/config.toml` (gitignored perché contiene percorsi locali delle home Codex), chiave API OpenRouter letta da `openrouter.env` nella root (già ignorato da `*.env`).

### D3 · Classi di job
Ogni classe nel config dichiara: `start_tier`, `max_tier`, `validator`, `system` (≤ 120 parole), `private` (bool), `max_input_tokens`. Set iniziale proposto:

| Classe | Start | Max | Validatore | Private |
|---|---|---|---|---|
| `classify` | T1 | T2 | etichetta in lista ammessa | no |
| `extract` | T0 | T3 | JSON valido con chiavi richieste | no |
| `summarize` | T1 | T3 | non vuoto, lunghezza ≤ limite | no |
| `draft` | T2 | T3 | non vuoto, lunghezza ≤ limite | no |
| `code` | T3 | T3 | non vuoto | no |
| `judge` | T3 | T4 | JSON `{verdict, why}` | sì |
| `personal` | T1 | T3 | non vuoto | **sì** |

`private: true` salta sempre T2: i tier gratuiti possono usare i prompt per addestramento. T4 è raggiungibile solo dalle classi con `max_tier = "T4"`.

### D4 · Scala ed escalation
Per un job: si parte da `start_tier`. Dentro un tier si provano i provider/account in ordine (account in cooldown in fondo, da `credpool`). Si passa al tier successivo **solo** se (a) il validatore rifiuta l'output, oppure (b) nessun provider del tier è utilizzabile (non installato, tutti gli account in cooldown, errore con `should_fallback`). Errori `retryable` (timeout, 5xx) → 1 retry sullo stesso provider; `rate_limit`/`quota_exhausted` → penalizza l'account e prova il successivo; `auth`, `format_error`, `content_policy_blocked`, `local_error` → stop con errore leggibile, nessuna escalation (rifare con un modello più caro non risolve). Il job si ferma a `max_tier`; superato, esce con stato `rejected` e l'ultimo output in chiaro marcato come non valido.

### D5 · Tetti
- **Per run**: somma token (in+out) dei tentativi su T2–T4 ≤ `run_token_cap` (default 20k) [A 2026-10-19]. T0 e T1 (locale) non contano: il modello locale è illimitato, i suoi token si registrano solo nel ledger. Prima di ogni chiamata si stima l'input (caratteri/4); se il tentativo sforerebbe, stop con stato `budget`.
- **Input**: un prompt oltre `max_input_tokens` della classe viene rifiutato prima di chiamare qualunque modello (niente troncamento silenzioso).
- **T4**: max 1 chiamata per run, max `t4_daily_cap` al giorno (default proposto 10) contate dal ledger. `box run` non accetta mai T4 dentro un loop: niente flag di ripetizione, e un job T4 fallito non ritenta T4.

### D6 · Cache
Chiave = sha256 di (classe, versione del system prompt, prompt normalizzato su spazi). Si salvano solo output **validati**, con tier/provider che li ha prodotti. Hit → risposta immediata, riga nel ledger con `status = cached` e 0 token. TTL di default 7 giorni, `--no-cache` per saltarla. La chiave non include il provider: la stessa domanda non va ripagata su un tier più caro.

### D7 · Adapter
- **T0**: funzione Python registrata per classe (v0: `extract` con regex/JSON già presente nel testo). Se l'handler restituisce `None`, si passa a T1.
- **T1 Ollama**: HTTP `POST /api/chat` su `localhost:11434`, `stream: false`, `think: false`, timeout 180 s; token da `prompt_eval_count`/`eval_count`. OOM → `local_memory`.
- **T2**: OpenRouter via `urllib` (API OpenAI-compatibile, modelli `:free`); header di quota passati a `ratelimits`. Senza chiave in `openrouter.env` il tier è non disponibile. Saltato per classi `private`. Gemini CLI (non si installa, disco pieno) e Groq (serve un account e una chiave nuovi) rinviati a una change successiva [A 2026-10-19].
- **T3 Codex**: `codex exec --sandbox read-only --skip-git-repo-check --ephemeral --json -o <file temporaneo> -` con `CODEX_HOME=<home dell'account>`, prompt da stdin, cwd in una cartella temporanea vuota. Variabile `OPENAI_API_KEY` rimossa dall'ambiente figlio (niente fatturazione API). L'adapter **rifiuta di partire** se gli argomenti non contengono `--sandbox read-only` (test dedicato). Token letti dagli eventi JSON; testo finale dal file `-o`.
- **T4 Claude**: `claude -p --output-format stream-json --verbose --tools "" --strict-mcp-config --mcp-config '{"mcpServers":{}}' --disable-slash-commands --setting-sources "" --no-session-persistence --model opus` [A 2026-10-19] (flag dall'adapter StarNet `claude-cli.js`), prompt su stdin, system prompt via `--system-prompt-file`. `ANTHROPIC_API_KEY` rimossa dall'ambiente; se la riga `init` riporta `apiKeySource` diverso da `none` (cioè non abbonamento) il job si ferma con errore `billing`. «You've hit your limit» → `quota_exhausted`.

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
Niente testo del prompt né delle risposte nel ledger (solo hash): i contenuti stanno al massimo in `box_cache`, che si può svuotare. `box stats` legge da qui: token per tier/account oggi e negli ultimi 7 giorni, chiamate T4 del giorno, account in cooldown, ultima quota osservata o **«ignota»** se nessun header/evento l'ha detta (mai «ok» per default, come in `ratelimits.advise`).

### D9 · Cooldown persistente
`credpool` StarNet tiene i cooldown in memoria; ma `box run` è un processo breve. I cooldown si salvano in una tabella `box_cooldown(account, until)` nello stesso DB, così un 429 visto da un run vale anche per il run dopo. Default 5 min, tetto 1 h, oppure il tempo di reset letto dall'errore se c'è.

## Risks / Trade-offs

- **Endpoint e flag CLI cambiano** (Codex usa un backend non ufficiale; flag Claude provati il 2026-09-29 da StarNet) → ogni adapter ha un test sul formato degli argomenti e un `box doctor` minimale che stampa versioni e stato login senza fare inferenza.
- **Validatori deboli** (es. «non vuoto») non fermano risposte sbagliate ma ben formate → la scatola garantisce il formato, non la verità; i validatori più forti si aggiungono per classe col tempo.
- **Tier gratuiti instabili** (limiti, modelli `:free` che spariscono) → errori classificati, cooldown, e si sale di tier; nessun job dipende da T2.
- **qwen3:8b lento** (~60 s) su 16 GB, e insieme a whisper/ffmpeg del clipping può saturare la RAM → accettato in v0 (niente coda); da rivedere con la change sulla concorrenza.
- **Quota Codex resta parzialmente invisibile**: `codex exec` non garantisce di esporre i limiti residui → si mostra quello che si osserva, il resto è «ignota». Non risolve P3 del tutto, lo rende misurabile.
- **DB condiviso unico** = punto di contesa futuro → WAL + tabelle con prefisso per proprietario.

## Migration Plan

Nessuna migrazione: strumento nuovo, nessun consumer esistente. Rollback = cancellare `machine/box/` e le tabelle `jobs`, `box_cache`, `box_cooldown`.

## Decisioni owner [A 2026-10-19]

1. Gemini CLI: **non si installa** in v0.
2. Groq: nessuna chiave → rinviato; T2 v0 = solo OpenRouter (chiave gratuita da creare).
3. DB **condiviso**: `machine/data/machine.sqlite`.
4. Tetti: 20k token per run sui tier cloud, **locale illimitato**, 10 chiamate T4 al giorno, cache 7 giorni.
5. Modello T4: **opus**.
6. Le 7 classi iniziali vanno bene.
