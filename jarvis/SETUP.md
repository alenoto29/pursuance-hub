# Jarvis — setup nuovo laptop

Gli script (`jarvis`, `radio`, `coffee`) sono nel repo e si sincronizzano via `git pull`.
Manca solo 1 cosa **machine-specific**: registrare gli slash command `/jarvis /radio /coffee`,
che vivono in `~/.claude/skills/` (fuori repo, va rifatto per ogni laptop).

## Finalizzare su questo PC (1 volta)

```bash
cd ~/pursuance-hub        # o dove sta il repo su questo laptop
bash jarvis/install-commands.sh
```

Symlinka `personal/skills/{jarvis,radio,coffee}` → `~/.claude/skills/`.
Poi **riavvia la sessione Claude Code**: `/jarvis /radio /coffee` diventano disponibili.

## Verifica

```bash
ls -l ~/.claude/skills/jarvis ~/.claude/skills/radio ~/.claude/skills/coffee   # 3 symlink → repo
~/pursuance-hub/jarvis/jarvis                                                  # smoke test launcher
```

## Note portabilità

- `startup.json` è committato e **condiviso tra i laptop**. `terminal.path` è vuoto apposta:
  il launcher fa fallback alla root del repo, quindi funziona ovunque sia clonato.
  Non hardcodare path assoluti lì.
- Config per-macchina (browser diverso, tab/radio diversi) → modifica `startup.json`,
  ma ricorda che si propaga all'altro PC al prossimo pull. Per override locale non condiviso, non c'è
  meccanismo: tieni `startup.json` neutro.
- Lo script `jarvis` risolve i propri path da `BASH_SOURCE`, quindi non dipende dal CWD.
