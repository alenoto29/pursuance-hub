# Runbook — Strada B Rebuild v3 + Foundation

**Compagno di**: `2026-05-26-entity-strada-b-rebuild-plan.md`
**Audience**: Alessandro. 5 sessioni distinte, 1 per giorno consigliato.

---

## Sessione 1 — Cluster map v3 (~2h)

**Sessione fresca, `/model sonnet`**

### Prompt S1

```
Leggi docs/superpowers/specs/2026-05-26-entity-strada-b-rebuild-plan.md sezione "Sessione 1 — Cluster map v3".

Esegui Step 1.1 + 1.2:
1. Crea entity/scripts/10_discover_clusters.py
2. Run: cd work/entity && python3 scripts/10_discover_clusters.py
3. Mostrami entity/data/cluster_taxonomy_v3.json (tabella clusters + page_count per ognuno)
4. Crea entity/scripts/10b_cluster_map_v3.py
5. Run e produci N file {cluster}_map_v3.json
6. Mostrami:
   - Lista file _v3.json generati
   - Output di: jq '.cluster, .page_count, .issues' entity/data/luce-gas__bolletta_map_v3.json
   - Sum page_count su tutti i file v3

Acceptance: sum == total_pages della taxonomy.

Ferma. NON committare ancora.
```

### Check S1
- File taxonomy esiste
- Lista cluster: deve includere top NON-luce-gas (es. assicurazioni, telefonia, ecc. — varia per sito attuale)
- Sum page_count == total_pages
- `_v2.json` intatti: `ls -la entity/data/*_v2.json | wc -l` invariato

### Prompt S1-commit

```
Commit Sessione 1.

git add work/entity/scripts/10_discover_clusters.py work/entity/scripts/10b_cluster_map_v3.py work/entity/data/cluster_taxonomy_v3.json work/entity/data/*_map_v3.json

Commit message:
add: cluster map v3 from SF crawl (full domain)

- 10_discover_clusters.py + cluster_taxonomy_v3.json
- 10b_cluster_map_v3.py + {cluster}_map_v3.json per cluster
- Scope esteso a tutto papernest.it (era /luce-gas/ in v2)
- Schema retro-compatibile + campi _crawl_* da SF

Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>

Push.
```

---

## Sessione 2 — KG entity v3 (~2h)

**Sessione fresca, `/model sonnet`**

### Prompt S2

```
Leggi docs/superpowers/specs/2026-05-26-entity-strada-b-rebuild-plan.md sezione "Sessione 2 — KG entità v3".

Esegui Step 2.1 + 2.2:
1. Crea entity/scripts/11_entity_catalog.py
2. Run e produci entity_catalog_v3.json
3. Mostrami counts: fornitori_count, concetti_count, fornitori senza anchor_pages (warning)
4. Crea entity/scripts/11b_kg_entity_v3.py
5. Run e produci knowledge_graph_v3.json
6. Mostrami:
   - count LINK edges, count MENTION edges
   - top 5 entity per LINK count
   - top 5 entity per MENTION count

Ferma. NON committare.
```

### Check S2
- LINK count > 0 (se zero = bug join inlinks-anchor_pages)
- MENTION count > LINK count tipicamente (mention sono più liberali)
- Fornitori senza anchor_pages: dovrebbe essere zero, se >0 = alias YAML incompleti

### Prompt S2-commit

```
Commit Sessione 2 (vedi plan per messaggio).

git add work/entity/scripts/11_entity_catalog.py work/entity/scripts/11b_kg_entity_v3.py work/entity/data/entity_catalog_v3.json work/entity/data/knowledge_graph_v3.json

[copia commit message dal plan]

Push.
```

---

## Sessione 3 — Overview + viz v3 (~2.5h)

**Sessione fresca, `/model sonnet`**

### Prompt S3

```
Leggi docs/superpowers/specs/2026-05-26-entity-strada-b-rebuild-plan.md sezione "Sessione 3 — Overview + viz v3".

Esegui Step 3.1 + 3.2:
1. Crea entity/scripts/12_overview_v3.py
2. Run e produci overview_v3.json + overview_v3.md
3. Mostrami prime 80 righe di overview_v3.md
4. Crea entity/scripts/12b_viz_v3.py
5. Run e produci entity_graph_v3.html
6. Verifica che HTML apra (cerca <html> tag, count <div>, no `Error` o `undefined` testuale)

Ferma per mio review browser.
```

### Check S3
- Apri `entity/viz/entity_graph_v3.html` nel browser: `open work/entity/viz/entity_graph_v3.html`
- 3 tab funzionanti
- Heatmap cross-cluster: cerca cluster non-luce-gas in matrice
- Top pagine linkate: hub credibili (homepage, hub fornitori)

### Prompt S3-commit

```
Commit Sessione 3 (vedi plan per messaggio). git add + commit + push.
```

---

## Sessione 4 — Topic clusters (~2.5h)

**Sessione fresca, `/model sonnet`**

### Prompt S4-setup

```
Step 4.0 dal plan strada-b: setup deps.

1. Crea o aggiorna work/entity/requirements.txt con: sentence-transformers>=2.7, hdbscan>=0.8.33, scikit-learn>=1.3, numpy>=1.24
2. Se entity/.venv non esiste: crea con python3 -m venv work/entity/.venv
3. Activate venv + pip install -r requirements.txt
4. Verifica: source work/entity/.venv/bin/activate && python3 -c "import sentence_transformers, hdbscan, numpy, sklearn; print('OK')"

Riporta output install (errori se ci sono). Ferma.
```

### Check S4-setup
- `python3 -c "import sentence_transformers, hdbscan"` → OK senza errori
- Se errore install (es. compilazione hdbscan fallisce su Mac arm64): possibile `pip install --pre hdbscan` o `conda install`. Stop e indagare con Opus.

### Prompt S4-exec

```
Step 4.1 + 4.2 + 4.3 dal plan strada-b.

1. Crea entity/scripts/13_topic_embeddings.py (usa venv: shebang #!/usr/bin/env python3 + assumi venv attivo)
2. Run dentro venv: source work/entity/.venv/bin/activate && cd work/entity && python3 scripts/13_topic_embeddings.py
3. Mostrami shape della matrix (devi loggarla nello script)
4. Crea entity/scripts/13b_topic_cluster.py
5. Run e mostrami: n_clusters discovered, n_noise, top 5 cluster per size con keywords
6. Crea entity/scripts/13c_annotate_topic.py
7. Run (in-place update *_map_v3.json)
8. Verifica: jq '.pages[0].topic_id, .pages[0].topic_keywords' entity/data/luce-gas__bolletta_map_v3.json → non-null

Ferma. Acceptance gates:
- shape (N, 384)
- n_clusters BETWEEN 5 AND 100 (se fuori range, STOP e chiedi)
```

### Check S4-exec
- N_clusters sensato (8-40 tipico per sito di queste dimensioni)
- Top cluster keywords leggibili in italiano e tematici
- Embeddings .npy file < 5 MB

### Prompt S4-commit

```
Commit Sessione 4 (vedi plan per messaggio).

git add work/entity/scripts/13*.py work/entity/requirements.txt work/entity/data/embeddings_v3.npy work/entity/data/embeddings_index_v3.json work/entity/data/topic_clusters_v3.json work/entity/data/*_map_v3.json

NB: embeddings_v3.npy può essere grande. Verifica con git status che size sia accettabile (<5MB). Se >5MB considera Git LFS o aggiungere a .gitignore.

[commit message dal plan, includere n_clusters effettivo]

Push.
```

---

## Sessione 5 — KG validation (~1.5h script + 1h review umano)

**Sessione fresca, `/model sonnet`**

### Prompt S5-sample

```
Step 5.1 dal plan strada-b.

1. Crea entity/scripts/14_kg_validation_sample.py (seed=42 fissato)
2. Run e produci entity/data/kg_validation_sample.csv
3. Mostrami: 5 righe random per anteprima formato

Acceptance: 50 righe + header. Colonne: mention_id, source_url, target_entity, evidence_text, target_anchor_page, is_true_positive (empty), notes (empty)

Ferma. Output al utente: 'CSV pronto in work/entity/data/kg_validation_sample.csv. Apri in Excel/Numbers, riempi is_true_positive con 0 o 1 per ogni riga, salva come kg_validation_sample_reviewed.csv (stesso path).'
```

### Review umano (Alessandro, ~1h)
1. `open work/entity/data/kg_validation_sample.csv` in Numbers/Excel
2. Per ogni riga: apri `source_url` in browser, cerca `evidence_text`, verifica che mention sia reale e pertinente
3. Riempi `is_true_positive` = 1 (legit) o 0 (FP)
4. Salva come `kg_validation_sample_reviewed.csv` stessa cartella

### Prompt S5-aggregate

```
Step 5.3 dal plan strada-b. Review CSV salvato.

1. Crea entity/scripts/14b_kg_validation_aggregate.py
2. Run: legge kg_validation_sample_reviewed.csv, aggrega FP rate, aggiorna knowledge_graph_v3.json con confidence
3. Mostrami:
   - FP rate
   - Confidence default applicata
   - Prime 30 righe di kg_validation_report_v3.md
   - Sample 3 MENTION edges di knowledge_graph_v3.json con confidence aggiunta

Ferma.
```

### Check S5-aggregate
- FP rate < 30% = OK
- FP rate 30-50% = sopra soglia ma usabile con confidence threshold
- FP rate > 50% = problema strutturale, stop + Opus review

### Prompt S5-commit

```
Commit Sessione 5 (vedi plan per messaggio, includi FP rate effettivo).

git add work/entity/scripts/14*.py work/entity/data/kg_validation_sample.csv work/entity/data/kg_validation_sample_reviewed.csv work/entity/data/knowledge_graph_v3.json work/entity/reports/kg_validation_report_v3.md

[commit message]

Push.
```

---

## Cleanup finale (Sessione opzionale 6, ~30 min)

Quando v3 è stabile e tu vuoi promuoverlo a current:

**Prompt S6 — Opus** (per ADR + decision-making)

```
Plan strada-b sezione "Cleanup finale (dopo Sessione 5)".

Esegui:
1. Crea vault/decisions/2026-XX-XX_entity-v3-default.md (XX = data oggi quando esegui)
2. Edit work/entity/CLAUDE.md sezione Stato: aggiorna a "v3 current, v2 mantenuto per audit"
3. Edit CONTEXT.md voce "Grafo-sito CMS" e "KG entità": indica che v3 ibrida (LINK da crawl + MENTION da CMS)
4. NON cancellare *_v2.json

git add + commit "docs: promote entity v3 to current". Push.
```

---

## Pacing consigliato

| Giorno | Sessione | Tempo |
|---|---|---|
| Giorno 2 | S1 + S2 | ~4h |
| Giorno 3 | S3 + S4 | ~5h |
| Giorno 4 | S5 + cleanup S6 | ~3h |

Oppure 1 sessione/giorno se vuoi margine. Limite Pro raccomanda quest'ultimo.

## Critical-stop conditions

Ferma e torna a Opus se:
- S1: page_count sum != total_pages
- S2: LINK count == 0 (join bug)
- S3: HTML viz non apre / errori JS
- S4: n_clusters < 5 o > 100, oppure pip install fallisce su arm64
- S5: FP rate > 50%

Per casi normali nei range definiti: prosegui senza interrompere.
