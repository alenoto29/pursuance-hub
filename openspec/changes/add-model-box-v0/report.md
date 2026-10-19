# Report · scatola v0

## 5.1 · Suite offline (2026-10-19)

`python3 -m unittest discover -s machine/box/tests` → **115 test verdi** in ~0,2 s. Rieseguita anche con `socket.connect` e `subprocess.Popen` sostituiti da una funzione che solleva errore: verde, quindi niente rete, niente CLI vere, nessuna quota usata. Copre ogni scenario delle 3 spec (provider finti e stream registrati di `codex exec --json` e `claude -p --output-format stream-json`).

## 5.2 · Smoke locale (2026-10-19, Ollama 0.40.6)

Config di smoke **senza `[models.T3]` e `[models.T4]`**, così una chiamata cloud non era nemmeno possibile. DB temporaneo in scratchpad. Router `tev1:0.8b-q8_0`, T1 `qwen3:8b`, `num_ctx` 8192.

| Job | Percorso nel ledger | Esito | Tempo |
|---|---|---|---|
| `box run "estrai il JSON da questo testo: {...}"` | router → `extract` (ok, 325 token in) → T0 (0 token) | JSON identico all'input | 1 s |
| `--class classify` recensione negativa | T1 | `negative` | 7 s |
| `box run "Riassumi: ..."` | router `summarize` con confidence bassa → `rejected/low_confidence` → riclassificato da T1 (`summarize`, ok) → T1 | riassunto di 4 frasi | 37 s (23 s carico del router dopo il cambio modello) |
| `--class extract` offerta luce in prosa | T0 `skipped` (nessun JSON nel testo) → T1 | JSON con fornitore, prezzo, quota fissa | 6 s |
| `--class sum` due bollette | T1 estrae, `sum_fields` calcola | vedi sotto | 3 s |
| `--class personal` (think on) | T1 | una riga sensata | 84 s (thinking) |
| `--class classify` ripetuto | `cached`, 0 token | `negative` | 0 s |

`box stats`: token per tier (T0, T1, router), T4 oggi 0/10, nessun cooldown. `box doctor`: Ollama 0.40.6 con entrambi i modelli installati, `codex-cli 0.163.0` account A loggato, account B senza home (`~/.codex-b` da creare con `CODEX_HOME=~/.codex-b codex login`), `claude 2.1.303` loggato Pro. Il ledger non contiene testo dei prompt (`.dump` del DB senza nessuna parola dei prompt); i testi stanno solo in `box_cache` come output.

**Difetto trovato e corretto.** Prima versione del prompt `sum` («numbers only»): qwen3 con `format: json` ha letto `61,40` e `58,25` come `61` e `58` → totale 119 invece di 119,65. L'handler aveva sommato bene, ma su dati estratti male. Fix: il system prompt chiede di **copiare i numeri come stringhe esattamente come scritti** (`"61,40"`), e `sum_fields` interpreta virgola decimale e migliaia italiane (`1.234,50`). Rieseguito: 119,65 ✓, 2221,55 ✓, 0,2075 ✓. Formati ambigui (`1.23,4`) vengono rifiutati, mai indovinati.

Limite noto: una stringa `"1.234"` viene letta come 1,234 (punto decimale), non come milleduecentotrentaquattro. Per i calcoli veri (offerte luce/gas) l'handler dedicato dovrà conoscere l'unità del campo.

## 5.3 · Chiamate live T3/T4

Prerequisiti verificati (2026-10-19, `box doctor`): account A e B già loggati nelle home di duocodex (`~/.local/share/duocodex/accounts/A|B`, credenziali su file; A è lo stesso account di `~/.codex`), Claude loggato Pro. `config.toml` locale punta a quelle home.

Fatte il 2026-10-19 con ok di Alessandro, tramite `box run --no-cache` (config sonda: solo account A, solo account B, una classe `probe4` T4→T4), prompt «Rispondi solo con: ok». Tutte e tre hanno risposto `ok`, exit 0, righe nel ledger condiviso `machine/data/machine.sqlite`.

| Chiamata | Token in | Token out | Durata (ledger) | Wall clock |
|---|---|---|---|---|
| T3 Codex account A | 14.297 | 5 | 6,7 s | 7 s |
| T3 Codex account B | 14.775 | 5 | 5,3 s | 6 s |
| T4 Claude (opus, Pro) | 879 | 4 | 6,7 s | 7 s |

Lanciate dalla sandbox di Claude Code: hanno funzionato perché le home duocodex usano credenziali su file e la CLI `claude` vedeva il login.

**Quota.** Claude la comunica davvero (`rate_limit_event`): finestra 5 h al 13 %, 7 giorni al 18 %; `box stats` ora la mostra leggibile. Codex in `exec --json` non emette limiti → quota «ignota» per A e B, come previsto dalla spec.

**Da decidere: overhead fisso di Codex.** Un prompt di 5 parole costa ~14,3k token di input su Codex (`codex exec` aggiunge il suo prompt d'agente; lo spike ne misurava 3759 con una CLI più vecchia). Conseguenze col tetto attuale di 20k per run:
- la stima prima della chiamata (caratteri/4) vede ~30 token e non può prevedere i 14k reali;
- di fatto ci sta **una sola** chiamata T3 per run: dopo un T3 rifiutato, T4 passa solo se il prompt stimato resta sotto ~5,7k token, e un retry T3 sfora sempre.
Opzioni: un `overhead_tokens` per tier nel config sommato alla stima (es. T3 14000, T4 900), e/o alzare `run_token_cap`. **Deciso [A 2026-10-19]**: `overhead_tokens` per tier (T3 14000, T4 900) sommato alla stima e `run_token_cap` 40k. Con questi valori un T3 rifiutato (~14,3k) seguito da T4 (~0,9k + prompt) sta nel tetto; un tetto sotto ~14k blocca Codex prima della chiamata (test dedicati).
