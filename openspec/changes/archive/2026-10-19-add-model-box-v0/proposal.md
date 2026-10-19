# La scatola v0 · un dispatcher locale per i modelli

## Why

La macchina ha già più «cervelli» (Ollama locale, 2 abbonamenti ChatGPT, Claude Pro) ma ogni pezzo li chiama a modo suo: Studio usa Codex e non sa quanta quota resta (problema aperto **P3**), il consiglio brucia 21–36 chiamate e ~430k token per volta (**U3**), e niente tiene traccia di cosa è costato cosa. Lo spike StarNet del 2026-10-19 ha deciso: niente adozione, porting selettivo; il primo pezzo da costruire è la scatola del routing. Serve adesso perché tutto il resto (ruoli C-suite, turno notturno, dossier) chiamerà modelli passando da qui.

## What Changes

- Nuovo strumento Python solo-stdlib in `machine/box/` con un solo comando: `box run [--class <tipo>] "<prompt>"`. Senza `--class` la classe la sceglie un piccolo **modello router locale**.
- **Livelli (tier)** in ordine di costo: T0 codice deterministico (niente LLM) → T1 Ollama locale (default `qwen3:8b`, da smoke test) → T3 Codex via `codex exec` sui 2 account ChatGPT → T4 Claude Pro via `claude -p` (raro: solo giudizio/decisioni, mai in loop). Niente cloud gratuito in v0 (T2 vuoto, numerazione tenuta) e niente Ollama cloud (abbonamento scaduto) [A 2026-10-19]: locale + ChatGPT + Claude.
- **Indipendente dal modello** [A 2026-10-19]: nessun nome di modello nel codice; ogni tier e il router puntano a un modello nel config, sostituibile senza toccare il codice.
- **I numeri li calcola il codice**: il modello estrae i valori, l'aritmetica e i confronti li fa T0 (regola del repo «i numeri non li decide un LLM»).
- **Classi di job** in un file di config: ogni classe dichiara tier di partenza, tier massimo, validatore, prompt di sistema corto, thinking on/off ed eventuale calcolo deterministico finale.
- **Escalation solo su rifiuto del validatore** (o tier non disponibile); cache su input identici; tetto di token per run sui tier cloud (il modello locale è illimitato); al massimo 1 chiamata T4 per run.
- **Sicurezza adapter**: Codex sempre con `--sandbox read-only` esplicito ed `--ephemeral` (la config locale è `danger-full-access` + `approval never`); niente device code. Claude con tool, MCP, slash command e impostazioni spenti, output `stream-json`, solo login abbonamento (mai API key a pagamento).
- **Ledger SQLite** (`jobs`: classe, tier, provider, account, stato, token in/out, durata, errore) che è anche il primo pezzo del DB condiviso che la visione non ha ancora; `box stats` per leggere consumo e cooldown.
- **Porting da StarNet (MIT)**: `credpool.js` (rotazione account + cooldown), `providers/errorClass.js` (classificazione errori → azione), `parseReset` di `providers/ratelimits.js` (formati del tempo di reset), i flag dell'adapter `claude-cli.js`, le idee di `ledger.js`/`budgetcaps.js`. Attribuzione in `machine/box/NOTICE`.
- Fuori scope v0: coda di concorrenza (bassa priorità per decisione owner), Telegram, turno notturno, dossier, integrazione con Studio.

## Capabilities

### New Capabilities

- `model-box-routing`: comando `box run`, classi di job, scala dei tier, validatori, escalation, cache, tetti di token e di chiamate T4.
- `model-box-providers`: adapter T1–T4, flag di sicurezza obbligatori, pool di account con cooldown, classificazione errori, quota osservata.
- `model-box-ledger`: tabella SQLite `jobs`, cache persistente, comando `box stats` con consumo per tier/account e quota «ignota» quando non è nota.

### Modified Capabilities

Nessuna.

## Impact

- Nuova cartella `machine/box/` (codice, test, config d'esempio, NOTICE); DB e cache fuori git.
- Nessuna dipendenza nuova: Python 3.11+ stdlib (`sqlite3`, `subprocess`, `urllib`, `tomllib`). Disco quasi pieno (~7 GB): niente Node, niente pacchetti grandi. Nessuna chiave API nuova: si usano solo i login già fatti di Codex e Claude.
- Nessuna modifica a Studio, clipping-harness, duocodex, credenziali o config globali di Codex/Claude. La scatola legge le home Codex esistenti, non le cambia.
- Le chiamate vere (T3–T4) consumano quota: la verifica live è un passo separato con ok dell'owner.
