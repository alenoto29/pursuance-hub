# Preparazione spike privato iPhone 1.6

Pagina fittizia read-only con codice fresco; niente chat/AI/file personali. Non avviare senza owner configurato e senza rotta privata verificata.

Preparazione e sequenza completa: `openspec/changes/plan-personal-agent-workspace/mobile-spike.md` dalla root. Tailscale non installato o configurato da questa preparazione; pagina iPhone non ancora provata.

Check locale:

```sh
.tmp/workspace-stack-spike/.venv/bin/python .tmp/workspace-mobile-spike/check_local.py
```

Avvio dopo login e configurazione owner: impostare `STUDIO_OWNER_LOGIN` solo nell’ambiente del processo, poi usare il medesimo Python per `app.py`. Il servizio ascolta esclusivamente 127.0.0.1:4735. Non cambiare bind in 0.0.0.0. Esporre solo tramite Tailscale Serve verificato; non Funnel.

Ctrl+C ferma fixture e Serve nei rispettivi terminali. Nessun server avviato durante la preparazione. `requests.jsonl` registra solo codici e orari; la directory è gitignored.
