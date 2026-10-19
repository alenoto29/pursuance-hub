# Spike StarNet · 2026-10-19

Obiettivo: far girare StarNet da sorgente e decidere quali moduli portare nella nostra «città». Codice usa e getta in scratchpad, niente installato nel repo. **Stato: chiuso**, StarNet fermato e clone cancellato (si riclona da GitHub per il porting).

Sorgente: [androoAGI/starnet](https://github.com/androoAGI/starnet), MIT (© 2026 Andrew Sims), backend in parte derivato da Hermes (Nous Research, MIT). Versione sito v0.13.5.

## Cosa è successo

| Prova | Esito | Dati |
|---|---|---|
| Avvio da sorgente | ✅ dopo un fix | Il README dice «solo moduli core», ma servono deps (`ajv` ecc.). `npm ci --ignore-scripts --omit=dev` → 81 pacchetti, 860 MB (`kokoro-js`/`onnxruntime` per la voce) |
| Ollama `qwen3:8b` | ✅ | Rilevato da solo, onboarding completato. Prompt senza tool: 651 in / 227 out, ~60 s compresa la coda |
| Claude CLI (Pro) | ✅ | Prompt senza tool: 6,8 s, $0, 1592 in / 250 out. Task con tool: **23k token in input per turno** (22k in cache) |
| Gate di consenso | ✅ e onesto | `fs_write` → `permission.prompt` → scaduto → l'agente scrive «il file non è stato creato». Non finge |
| Codex in StarNet (device code) | ❌ bloccato lato account | ChatGPT ha l'accesso con codice dispositivo disattivato (impostazioni di sicurezza). Lasciato spento: è un vettore di phishing noto. L'adapter supporta fino a **8 account** con cooldown |
| Codex via `codex exec` | ✅ | `codex login` normale via browser, poi `codex exec` → risposta corretta in 7,9 s, 3759 token, modello `gpt-6-astra`. **Attenzione:** la config locale gira con `sandbox: danger-full-access`, `approval: never` → nella scatola passare sempre `--sandbox` esplicito |
| Concurrency | ✅ | Run in parallelo messi in coda (`agent.waiting`) |

## Problemi trovati (non di StarNet)

- **Disco pieno**: 334 MB liberi su 228 GB. Ha rotto l'auto-update della CLI `claude`, poi riparata con `npm install -g`. Oggi ~3,7 GB liberi. Grandi: `~/.ollama` 27 GB (di cui `qwen3.6` 23 GB, che non entra nei 16 GB di RAM), `~/Library/Application Support/Claude` 13 GB, `~/Library/Caches` 12 GB, `~/.npm-cache-user` 9 GB, `~/Downloads` 9,7 GB.
- Se il sidecar parte dalla sandbox di Claude Code non vede il portachiavi: va avviato da un terminale normale (o LaunchAgent).

## Moduli da portare (in ordine di valore)

| # | Modulo StarNet | Risolve da noi | Note |
|---|---|---|---|
| 1 | `sidecar/providers/claude-cli.js` + `ollama-native.js` (+ pattern di `codex.js`) | **Scatola**: un'interfaccia sola per abbonamento Claude, abbonamenti ChatGPT, locale | Chiave del routing. CLI Claude con tool spenti e stream-json. Per Codex: adapter su `codex exec`/duocodex invece del device code [A 2026-10-19] |
| 2 | `credpool.js` + `providers/ratelimits.js` + `providers/errorClass.js` | **2 account ChatGPT**: rotazione su 429/quota, cooldown 5 min–1 h | Puro e deterministico, facile da portare e testare |
| 3 | `ledger.js`, `cost.js`, `budgetcaps.js` (+ tetto token per gli abbonamenti) | **P3 quota invisibile** | Ogni chiamata nel ledger, $0 sugli abbonamenti ma token contati |
| 4 | `concurrency.js` | Coda: modello locale + whisper + ffmpeg senza saturare i 16 GB | Bassa priorità per decisione [A] |
| 5 | `permissions.js` + `completion-evidence.js` | Consenso prima delle azioni + «la UI non dice cose che il sistema non può provare» | Verificato dal vivo |
| 6 | Dossier del Commander (`commander-context.js`, `frontend/app/dossier.js`) | **«L'AI sa chi sono»**: file modificabile di ciò che il sistema sa di te, iniettato nei task | Portare il concetto e il formato, non il codice UI |
| 7 | `cron-*.js` + `away-briefing.js` (Night Shift) | Lavoro notturno con guinzaglio + resoconto al mattino | Dopo i punti 1–3 |
| 8 | `channels/telegram*` | P4 notifiche, iPhone | Abbiamo già il plugin Telegram: confrontare |

**Da non portare:** mondo pixel-art (`frontend/`, ~50k righe), shell Tauri, voce (kokoro/onnx, 600 MB), marketplace skill e MCP, `index.js` monolitico (6,5k righe, conflitti continui).

## Rischi per la nostra versione

- **Prompt di sistema pesante**: 23k token per turno con tool. Sull'abbonamento Claude Pro brucia quota → il nostro prompt va tenuto corto (ruoli da 200–400 parole, vedi [team-competenze-v0.md](team-competenze-v0.md)).
- Codex OAuth usa l'endpoint `chatgpt.com/backend-api/codex`, non ufficiale come API: può cambiare senza preavviso.
- Attribuzione MIT: ogni file portato tiene copyright e licenza in un `NOTICE`.

## Prossimo passo proposto

Change OpenSpec «scatola v0»: porting dei punti 1–3 (provider + credpool + ledger) in `machine/`, con test, più un comando unico `box run --class <tipo> "<prompt>"` che sceglie il livello (locale → abbonamenti → Claude).
