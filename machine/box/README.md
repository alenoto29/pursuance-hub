# La scatola · `machine/box/`

Dispatcher locale dei modelli: un solo comando per tutti i job LLM della macchina. Sceglie il livello più economico che produce un output valido e registra ogni tentativo nel ledger.

```
T0 codice deterministico → T1 Ollama locale → T3 Codex (2 account ChatGPT) → T4 Claude Pro
```

Niente T2 in v0 (nessun cloud gratuito). Spec: [`openspec/specs/model-box-*`](../../openspec/specs/); decisioni, design e report (smoke + chiamate live): [`openspec/changes/archive/2026-10-19-add-model-box-v0/`](../../openspec/changes/archive/2026-10-19-add-model-box-v0/).

## Uso

```bash
machine/box/bin/box run "estrai il JSON da questo testo: {\"a\": 1}"   # la classe la sceglie il router locale
machine/box/bin/box run --class summarize "testo lungo..."             # classe esplicita, router saltato
echo "testo" | machine/box/bin/box run --class draft                   # prompt da stdin
machine/box/bin/box run --no-cache --class classify "..."              # ignora la cache
machine/box/bin/box stats                                              # token per tier/account, T4 di oggi, cooldown, quota
machine/box/bin/box doctor                                             # versioni e login, nessuna inferenza
```

Stdout = solo la risposta validata. Codici di uscita: `0` ok/cache · `1` rifiutato fino al tier massimo (stderr mostra l'ultimo output marcato NON VALIDO) · `2` uso/config · `3` tetto (token del run, input troppo lungo, tetto T4) · `4` errore che ferma il job (auth, billing, formato, policy, locale) · `5` nessun tier disponibile.

**Lanciarla da un terminale normale**: dalla sandbox di Claude Code le CLI `codex`/`claude` non vedono il portachiavi macOS e risultano non loggate.

## Config

`config.toml` (gitignored, percorsi locali) — se manca si usa `config.example.toml`. Per partire:

```bash
cp machine/box/config.example.toml machine/box/config.toml
```

- **Nomi dei modelli solo nel config** (`[models.router]`, `[models.T1]`, `[models.T3]`, `[models.T4]`): cambiare modello = cambiare il config.
- Ogni modello Ollama ha `num_ctx` obbligatorio (senza, Ollama può caricare 131k di contesto e saturare la RAM).
- Classi in `[classes.*]`: `start_tier`, `max_tier`, `validator` (`nonempty`, `maxlen`, `label_in`, `json_keys`), `system` (≤ 120 parole), `max_input_tokens`, `think`, opzionale `compute` (i numeri li calcola il codice, es. `sum_fields`).
- Account ChatGPT: con duocodex le home esistono già (`~/.local/share/duocodex/accounts/A|B`, credenziali su file). Senza: `CODEX_HOME=<home> codex login` (login via browser, mai device code).

## Regole che il codice garantisce

- Escalation solo se il validatore rifiuta o il tier non è utilizzabile; auth/billing/formato/policy → stop.
- 429 / quota esaurita → cooldown dell'account (tempo di reset letto dall'errore, default 5 min, max 1 h), salvato nel DB e valido anche per i run dopo.
- Tetto di 40k token per run sui tier cloud; locale illimitato. Prima di ogni chiamata cloud la stima (caratteri/4) somma l'overhead del tier: il massimo tra `overhead_tokens` del config (Codex ~14k, Claude ~900) e il minimo `tokens_in` delle ultime 5 chiamate del tier nel ledger, così si adegua da solo se la CLI cresce. Max 1 chiamata T4 per run, 10 al giorno.
- Codex sempre `--sandbox read-only --ephemeral`, senza `OPENAI_API_KEY`; Claude senza tool/MCP/slash/impostazioni, senza `ANTHROPIC_API_KEY`, e stop se il login non è l'abbonamento.
- Nel ledger `jobs` solo hash, etichette e numeri: mai il testo di prompt o risposte.

## Dati

DB condiviso della macchina `machine/data/machine.sqlite` (gitignored, WAL). La scatola possiede solo `jobs`, `box_cache`, `box_cooldown`. Rollback = cancellare `machine/box/` e queste tre tabelle.

## Test

```bash
python3 -m unittest discover -s machine/box/tests
```

Offline: provider finti e stream registrati, nessuna rete, nessuna quota.

## Origine

`credpool`, `errorclass` (+ `parseReset`) e i flag dell'adapter Claude sono riscritti da [StarNet](https://github.com/androoAGI/starnet) (MIT © 2026 Andrew Sims), vedi [NOTICE](NOTICE).
