# Runs

Questa cartella conserva gli output generati dalla pipeline per ogni fornitore.

## Struttura Per Fornitore

```text
runs/{fornitore}/
  clustering/   # export commenti clusterizzati, audit cluster, file readable
  sentiment/    # score sentiment per commento, motivazioni, file Excel/MD
  scoring/      # score cluster, overall, raw score, report calcolo
  page/         # HTML completo generato per quel fornitore
    intro.html
    body.html
    screenshots/
```

## Regola Operativa

- `data/` contiene input o backup.
- `runs/{fornitore}/` contiene gli output validati della pipeline.
- `output/latest/` contiene solo l'ultima pagina generata, comoda da prendere al volo.
- Quando generi una pagina completa, salva sempre una copia anche in `runs/{fornitore}/page/`.
- Quando aggiorni `output/latest/`, non cancellare lo storico in `runs/{fornitore}/page/`.

## Nomi File Consigliati

```text
runs/{fornitore}/clustering/{fornitore}_clustering_export_v1_readable.xlsx
runs/{fornitore}/clustering/{fornitore}_clustering_export_v1.md
runs/{fornitore}/sentiment/{fornitore}_sentiment_scores_v1_readable.xlsx
runs/{fornitore}/sentiment/analisi_sentiment_{fornitore}_v1.md
runs/{fornitore}/scoring/{fornitore}_score_cluster_overall_v1.json
runs/{fornitore}/scoring/{fornitore}_score_cluster_overall_v1.md
runs/{fornitore}/page/intro.html
runs/{fornitore}/page/body.html
```
