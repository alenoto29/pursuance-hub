---
name: jarvis
description: "Avvia la giornata: esegue lo script jarvis/jarvis (dashboard + tab Chrome + radio + terminale + rassegna mattutina in background). Trigger: /jarvis, 'avvia la giornata', 'jarvis'."
---

# Jarvis — avvio giornata

Wrapper che lancia lo script `jarvis/jarvis` dalla root dell'hub.

## Cosa fa
Esegue il launcher: rigenera i dati della dashboard, apre dashboard + tab Chrome (GSC) + radio + terminale, e lancia la rassegna mattutina (`coffee`) in background (si apre da sola quando pronta).

## Azione
Eseguire con Bash, dalla root del repo:

```bash
~/pursuance-hub/jarvis/jarvis
```

Riportare l'output dello script. Non reimplementare la logica qui: la fonte è lo script. Config in `jarvis/startup.json`. Dettagli in `work/seo/operating-system/CLAUDE.md § Dashboard`.
