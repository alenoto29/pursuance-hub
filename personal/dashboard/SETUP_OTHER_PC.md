# Setup altro PC — graphify + dashboard

Comandi da eseguire **sull'altro laptop** dopo `git pull`.

## 1. git pull (auto via SessionStart, ma puoi forzare)

```bash
cd ~/Desktop/pursuance-hub   # o il path del repo sul tuo altro PC
git pull --rebase origin main
```

## 2. Upgrade graphify a v0.7.8

```bash
python3 -m pip install --upgrade graphifyy --break-system-packages
graphify install
```

## 3. Registra hook PreToolUse Claude (per leggere graph automaticamente)

```bash
graphify claude install
```

> Nota: `.claude/settings.json` è gitignored (per-machine), quindi va eseguito su ogni PC.

## 4. NON installare il git post-commit hook

Era stato installato qui poi rimosso perché ignora `.graphifyignore` e ricostruiva su tutto il repo (10K nodi, sforava limite HTML viz).

Rebuild manuale invece:

```bash
/graphify .   # in chat Claude Code
```

## 5. Aprire la dashboard

```bash
open personal/dashboard/dashboard.html
```

Oppure trascina il file nel browser.

## Cosa è cambiato sull'altro PC

- `personal/dashboard/dashboard.html` — kanban + memory status + calendar placeholder
- `graphify-out/` — grafo aggiornato (1904 nodi, 2907 edges, 155 communities)
- `.graphifyignore` — esclude binari/cache/scratch da future build
- `CLAUDE.md` — sezione `## graphify` aggiunta da `graphify claude install`

## Workflow tipo

- Tu dici a Claude: "aggiungi task X in Doing" → Claude edita HTML
- Tu fai refresh browser → vedi update
- Drag-drop nel browser è solo visivo (refresh = perde)
- Per cambi persistenti: chiedi a Claude

## Calendar (opzionale)

Per attivare embed Google Calendar:
1. Google Calendar → Settings → "Integrate calendar" → copia `<iframe src="...">`
2. Dimmi: `collega calendar <url>` e aggiorno HTML
