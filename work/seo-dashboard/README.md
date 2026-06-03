# SEO Team Dashboard — papernest.it

Dashboard locale (HTML, zero backend). Mix:
- **Grafana-like** → KPI tiles, bar chart, tabelle virtualizzate, viz.
- **Strapi-like** → script `ingest/` trasformano gli export in JSON strutturato (`data/`). Ogni fonte = un "content model".

I dati **non** sono inline nell'HTML → caricamento lazy per tab → niente lentezza anche con export grossi.

## Avvio

```bash
./serve.sh            # -> http://localhost:8080/work/seo-dashboard/
```

Serve un server (non `file://`) perché i tab Knowledge Graph e Transcript sono iframe verso altri file del repo.

## Tab

| Tab | Fonte | Come aggiornare |
|-----|-------|-----------------|
| Overview | aggregati | automatico |
| Internal Linking | `internal-linking-database.md` | `python3 ingest/ingest_internal_linking.py` |
| Screaming Frog | export CSV | `python3 ingest/ingest_sf.py <export.csv>` |
| GSC | export CSV | `python3 ingest/ingest_gsc.py <export.csv>` |
| Knowledge Graph | `graphify-out/graph.html` | rigenera con /graphify |
| Transcript | `new-transcript/output/dashboard.html` | pipeline transcript |

## Aggiornare i dati (workflow tipo)

1. Esporta da Screaming Frog / GSC in CSV.
2. Lancia lo script ingest → scrive `data/*.json`.
3. Ricarica la pagina. Fatto.

Niente CSV nel browser, niente parsing client: tutto pre-digerito in JSON.

## Performance

- Fetch lazy per tab (solo quando lo apri), cache dopo il primo load.
- Tabella internal linking **virtualizzata**: rende solo le righe visibili → 787 (o 50k) righe scorrono lisce.
- KPI/grafici pre-calcolati negli script ingest, non a runtime.

## Andare live (un domani)

Gli script `ingest/` diventano i seed/import del backend. Lo schema JSON
(`kpi` / `charts` / `table`) mappa 1:1 su modelli Strapi o tabelle SQL → la UI
non cambia, cambia solo da dove fa `fetch`.
