# Sorgenti portabili del workspace

Questi file versionati rendono sufficiente un pull del repository sull'altro Mac.
Sono snapshot del prototipo e degli spike, non la fondazione dell'app 2.1.

Dalla root del checkout, controlla prima il dry run:

```sh
python3 openspec/changes/plan-personal-agent-workspace/artifacts/restore_local.py
```

Se non ci sono conflitti, copia i file mancanti nella `.tmp` locale:

```sh
python3 openspec/changes/plan-personal-agent-workspace/artifacts/restore_local.py --apply
```

Il comando non sovrascrive file diversi e non installa né avvia nulla. Ambienti
virtuali, database, log di lavoro e nuovi esiti dei test restano in `.tmp`. Nessuna
credenziale è presente. Gli esiti del Mac sorgente sono separati in
`source-host-evidence/`; il risultato runtime precedente non viene copiato nel
percorso attivo del nuovo probe, quindi non viene confuso con una prova del target.

Gli snapshot non includono i quiz o le note throwaway. Le evidenze sorgente
conservano i percorsi e la configurazione effettivi del Mac di preparazione: vanno
letti come storia, non eseguiti alla cieca. I flag Codex e il modello richiesto vanno
verificati sulla CLI dell'altro Mac prima di una singola nuova richiesta.

Leggere prima `../HANDOFF-OTHER-MAC.md`, `../handoff.json` e le istruzioni repo.
L'altro Mac è l'unico host definitivo. Stack e account Codex vanno riconfermati lì;
poi serve la prova privata reale da iPhone. Nessun Tailscale è stato installato sul
Mac di preparazione e il gate 1.6 non è passato.
