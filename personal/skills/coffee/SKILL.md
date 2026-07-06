---
name: coffee
description: "Genera/apre la rassegna mattutina HTML (skill morning-coffee headless), cached 1×/giorno. Trigger: /coffee, 'rassegna', 'briefing del giorno'. NB: distinta da morning-coffee interattiva (route 5)."
---

# Coffee — rassegna mattutina

Wrapper che lancia lo script `jarvis/coffee`: rassegna del giorno in HTML via la skill `morning-coffee` headless. Cached 1×/giorno (se quella di oggi esiste, la apre).

## Azione
Eseguire con Bash:

```bash
~/pursuance-hub/jarvis/coffee          # cached
~/pursuance-hub/jarvis/coffee --force  # rigenera comunque
```

Genera `jarvis/rassegna/<data>.html` e lo apre. Richiede `claude` CLI. Sicurezza: gira con tool whitelist (no Bash, no bypass). Dettagli in `work/seo/operating-system/CLAUDE.md § Dashboard` e `personal/skills/morning-coffee/SKILL.md § Modalità HTML headless`.
