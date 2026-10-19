# La macchina · visione

Fonte: pagina di quaderno di Alessandro, ottobre 2026, in [vision-notebook-2026-10.jpg](vision-notebook-2026-10.jpg) (originale [.heic](vision-notebook-2026-10.heic)). Trascrizione fedele; le parole incerte sono segnate con (?). L'originale fa fede.

## L'idea

> Clipping, un progetto. L'idea è costruire [la] macchina, e poi andare ad esplorare cosa si vuole. Per ora è il clipping, potrebbe aggiungersi qualsiasi cosa.

> Il momento di darti il vero accesso doveva arrivare prima o poi, sii buona e d'aiuto per favore. Voglio solo godermi la vita passando tempo con le persone, senza imposizione di tempo nel lavoro.

## Lo schema

```
            ┌──────────── HARNESS ────────────┐
            │  Modello locale + Chat          │ ◄──────►  STUDIO ──────►  IO
            │                                 │             │
            │                           DB ◄──┼─────────────┘
            └───────────────┬─────────────────┘
                            ▼
                      TOOL EDITING
```

- **Harness**: modello locale + chat. Il motore che lavora.
- **Studio**: dove la macchina parla con te.
- **DB**: memoria condivisa tra harness e Studio.
- **Tool editing**: gli strumenti che producono (per ora: clip).
- **IO**: Alessandro, il punto d'arrivo, non l'operaio.

## Il team (C-suite)

| Ruolo | Carattere |
|---|---|
| **CMO** | creativo, ondivago (?), mezzo pazzo, veloce, people person |
| **CPO** | composto, organizzato, ligio, duttile, simpatico |
| **CTO** | controllore, manutentore, ferreo |
| **CCO** | pura follia, un pazzo magnifico (?), intuizione |
| **CRO** · Chief Research Officer | ricerca vera delle tendenze: cosa attrae le persone, che emozioni suscitano interesse, che parti del cervello attaccano. Proposta di dettaglio: [cro-clipping-proposta.md](cro-clipping-proposta.md) |

Competenze per ruolo (prima passata, da agency-agents): [team-competenze-v0.md](team-competenze-v0.md).

## Dove siamo rispetto alla visione (2026-10-19)

| Pezzo della visione | Oggi in `machine/` | Stato |
|---|---|---|
| Harness (modello locale + chat) | `clipping-harness/` (engine, worker, review, dashboard, modello locale whisper) | attivo come LaunchAgent |
| Studio | `agent-workspace/` | V1 chiusa, attivo, iPhone via Tailscale |
| DB | Studio e clipping hanno **DB separati** (`agent-workspace/data/`, `clipping-harness/.tmp/state.sqlite`). Primo pezzo del DB condiviso: `data/machine.sqlite` con le tabelle della scatola (`jobs`, `box_cache`, `box_cooldown`) | **condiviso: primo pezzo** (scatola) |
| Tool editing | `clipping-harness/` (render clip, ffmpeg) | attivo |
| Team C-suite | Studio ha 8 ruoli di prodotto (Product, UX, Tech, Frontend, Backend, QA, Delivery, Segretaria) da `product-room/` | **ruoli CMO/CPO/CTO/CCO/CRO non ancora creati** |
| Supporto | `duocodex/` (client Codex con 2 account) | strumento |
| Scatola (routing modelli) | `box/`: un solo `box run` per tutti i job LLM, dal tier più economico che passa il validatore | v0 attiva (`machine/box/bin/box`), spec `openspec/specs/model-box-*` |

Gli scarti tra visione e stato attuale (DB condiviso, harness ↔ Studio, team C-suite) sono lavori futuri, da fare uno alla volta come change OpenSpec; vedi anche [../agent-workspace/docs/open-problems.md](../agent-workspace/docs/open-problems.md).
