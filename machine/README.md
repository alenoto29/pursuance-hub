# machine/ · la macchina

Tutto ciò che compone la «macchina» in un posto solo. Visione: [vision/VISION.md](vision/VISION.md). Ultimo handoff e prossimi step: [vision/HANDOFF-2026-10-19.md](vision/HANDOFF-2026-10-19.md).

| Cartella | Cosa è | Come si gestisce |
|---|---|---|
| [vision/](vision/) | Visione (foto quaderno + trascrizione), proposta CRO | — |
| [agent-workspace/](agent-workspace/) | **Studio**: 8 colleghi AI, DM, gruppi, consiglio, segretaria; iPhone via Tailscale | `agent-workspace/studioctl` · guida [docs/daily-guide.md](agent-workspace/docs/daily-guide.md) · problemi aperti [docs/open-problems.md](agent-workspace/docs/open-problems.md) |
| [product-room/](product-room/) | Ruoli e knowledge del Product Room, usati come fonti dai profili Studio | viewer `bash machine/product-room/start.sh` |
| [clipping-harness/](clipping-harness/) | **Harness** di clipping: engine, worker, review/dashboard, modello locale | LaunchAgent `com.pursuance.clipping-worker` / `-review` · `install-services.sh` · [README](clipping-harness/README.md) |
| [duocodex/](duocodex/) | Client Codex con 2 account (auth fuori git) | `~/.local/bin/duocodex` → `native/launcher.py` |
| [box/](box/) | **La scatola**: dispatcher locale dei modelli (T0 codice → T1 Ollama → T3 Codex → T4 Claude), ledger `jobs` nel DB condiviso `data/machine.sqlite` | `machine/box/bin/box run\|stats\|doctor` · [README](box/README.md) |

## Servizi attivi (LaunchAgent utente)

| Label | Cosa |
|---|---|
| `com.pursuance.studio` | Studio, porta 4736, Tailscale Serve privato |
| `com.pursuance.studio.backup` | backup Studio giornaliero (Mac + iCloud, 14 copie) |
| `com.pursuance.clipping-worker` | worker clipping (allowlist locale) |
| `com.pursuance.clipping-review` | dashboard/review clipping |

Spostando di nuovo una cartella: fermare i servizi, aggiornare i percorsi, reinstallare i LaunchAgent (`studioctl install` / `backup-install`, `install-services.sh`). Studio vuole sempre `machine/agent-workspace` un livello sotto la root dell'hub (`store.HUB`) e, se cambiano i file dei profili o le fonti `product-room`, `profile_version` +1 in `agent-workspace/workers/registry.json`.

## Specifiche e storia (restano in `openspec/`, dove lo strumento le cerca)

- Studio: spec `openspec/specs/{personal-agent-workspace,durable-agent-tasks,private-mobile-access}`, storia `openspec/changes/archive/2026-10-19-plan-personal-agent-workspace/`.
- Clipping: `openspec/changes/add-local-clipping-harness`, `add-clipping-ops-desk`, `add-clipping-crm-board`.
- Product Room: `openspec/changes/add-product-room`.
- Scatola: spec `openspec/specs/model-box-{routing,providers,ledger}`, storia `openspec/changes/archive/2026-10-19-add-model-box-v0/`.
- DuoCodex: `openspec/changes/add-duocodex`, `duocodex-reliability-harness`, `archive/2026-10-13-upgrade-duocodex-native`.

Dati privati (DB, media, token, backup) restano ignorati da git dentro ciascuna cartella.
