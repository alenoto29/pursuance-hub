# Entity Strada B — Rebuild v3 + Foundation Plan

**Data**: 2026-05-26 (decisione)
**Esecuzione prevista**: 5 sessioni distribuite (non in giornata singola)
**Audience executor**: Sonnet (Opus solo per gate review fra sessioni)
**Successore di**: `2026-05-26-entity-sf-integration-plan.md` (Fase 0+1+2 chiuse)
**Strada scelta**: B (rebuild v3 ora, enrichment Fase 4/5 dopo, Fase 3 snapshot-diff differita al prossimo crawl)

## Glossario (CONTEXT.md)

- **Grafo-sito CMS** = WP export, oggi in `_v2.json`
- **Grafo-sito crawl** = SF, `sf.db`
- **v3** = nuovo formato che usa **crawl come sorgente primaria**, CMS solo per body text (MENTION extraction)

## Vincoli globali

- Python 3.9+ stdlib + `sqlite3`, `csv`, `json`, `yaml`, `pathlib`
- Nuove deps SOLO in Sessione 4: `sentence-transformers`, `hdbscan`, `numpy`, `scikit-learn`. Documentare in `work/entity/requirements.txt` (creare se manca).
- Tutti gli output v3 in `entity/data/` con suffisso `_v3.json`. NON sovrascrivere `_v2.json` (servono come reference durante transizione).
- Script numerazione: `10_*.py` Sessione 1, `11_*.py` Sessione 2, ..., `14_*.py` Sessione 5.
- Snapshot SF di riferimento: `2026-05-26`. Path = `entity/export/sf/2026-05-26/sf.db`.
- Cadenza: 1 sessione per giorno consigliata. Bocciato "tutto in un giorno" (limit consumption rischioso).

## Cluster taxonomy v3 (decisa qui, deterministica)

Top-level cluster = primo segmento path dopo `https://www.papernest.it/`.

Per il TOP `luce-gas` MANTIENI sub-cluster esistenti (2-level):
- `luce-gas/bolletta`, `luce-gas/business`, `luce-gas/climatizzazione`, `luce-gas/compara`, `luce-gas/condominio`, `luce-gas/contatore`, `luce-gas/cucina-induzione`, `luce-gas/distributori`, `luce-gas/elettrodomestici`, `luce-gas/fornitori-energia-elettrica`, `luce-gas/gestori-luce-gas`, `luce-gas/guida`, `luce-gas/mercato-energetico`, `luce-gas/operazioni`, `luce-gas/riscaldamento`, `luce-gas/trasloco`
- `luce-gas/_root` = pagine direttamente sotto `/luce-gas/` senza sub-cluster

Per altri TOP (assicurazioni, telefonia, traslochi-non-luce, ecc.) UN solo livello:
- `assicurazioni`, `telefonia`, ecc. → cluster unico per top (no sub).
- `_root` = pagine fuori da qualsiasi top (homepage `/`, `/sitemap.xml`, ecc.)

Discovery: prima query Sessione 1 = `SELECT DISTINCT substr(url, length('https://www.papernest.it/')+1) FROM pages WHERE is_papernest=1 AND status_code=200` → estrai top + sub.

---

# Sessione 1 — Cluster map v3 (crawl-based, full domain)

## Step 1.1 — Discovery cluster

**Script**: `entity/scripts/10_discover_clusters.py`

**Input**: `sf.db`
**Output**: `entity/data/cluster_taxonomy_v3.json`

Logica:
1. Query: tutte le URL `is_papernest=1 AND status_code=200`.
2. Per ogni URL, compute `top_cluster`, `sub_cluster` (regola sopra).
3. Aggrega: per ogni (top, sub) count pagine.
4. Output:
```json
{
  "snapshot": "2026-05-26",
  "total_pages": N,
  "clusters": [
    {"id": "luce-gas/bolletta", "top": "luce-gas", "sub": "bolletta", "page_count": 27},
    {"id": "assicurazioni", "top": "assicurazioni", "sub": null, "page_count": 45},
    ...
  ]
}
```

**Acceptance**: `sum(page_count) == total_pages == SELECT COUNT(*) FROM pages WHERE is_papernest=1 AND status_code=200`.

## Step 1.2 — Cluster map v3 generator

**Script**: `entity/scripts/10b_cluster_map_v3.py`

**Input**: `sf.db`, `entity/data/cluster_taxonomy_v3.json`
**Output**: `entity/data/{cluster_id_safe}_map_v3.json` (uno per cluster; `/` in id sostituito da `__`)

**Schema output v3** (mantieni compatibilità campi chiave con v2 + aggiungi `_crawl_*`):
```json
{
  "snapshot": "2026-05-26",
  "cluster": "luce-gas/bolletta",
  "source": "sf_crawl",
  "page_count": 27,
  "hub_url": "https://www.papernest.it/luce-gas/bolletta/",
  "pages": [
    {
      "url": "https://www.papernest.it/luce-gas/bolletta/conguaglio/",
      "title": "...",
      "h1": "...",
      "crawl_depth": 4,
      "status_code": 200,
      "indexable": true,
      "inlinks_total": 47,
      "inlinks_internal": 45,
      "inlinks_same_cluster": 12,
      "inlinks_cross_cluster": 33,
      "outlinks_total": 38,
      "outlinks_internal": 32,
      "outlinks_external": 6,
      "is_orphan": false,
      "depth_violation": null
    }
  ],
  "issues": {
    "orphan_count": 0,
    "depth_violation_count": 0,
    "broken_outlinks_count": 0
  }
}
```

Regole:
- `hub_url` = URL più corto del cluster (minor `crawl_depth`, tiebreak: URL alphabetic).
- `depth_violation` = URL con `crawl_depth > 5` (soglia configurabile, default 5).
- `is_orphan` = 0 inlink interni follow=1.
- `inlinks_same_cluster` = inlink dove anche `source` ha stesso cluster.

**Acceptance**:
- Un file per cluster in `entity/data/cluster_taxonomy_v3.json`.
- Sum di `page_count` su tutti i file = total_pages della tassonomia.
- `_v2.json` NON modificati.

## Step 1.3 — Commit Sessione 1

```
add: cluster map v3 from SF crawl (full domain)

- 10_discover_clusters.py + cluster_taxonomy_v3.json
- 10b_cluster_map_v3.py + {cluster}_map_v3.json per ogni cluster
- Scope esteso a tutto papernest.it (era /luce-gas/ in v2)
- Schema v3 retro-compatibile con v2 + campi _crawl_* da SF
```

---

# Sessione 2 — KG entità v3 (crawl LINK + CMS MENTION)

## Step 2.1 — Catalogo entità

**Script**: `entity/scripts/11_entity_catalog.py`

**Input**:
- `entity/data/fornitori_aliases_overrides.yaml` (esistente, alias Fornitori)
- `entity/data/concetti_aliases.yaml` (esistente, alias Concetti)
- `sf.db`

**Output**: `entity/data/entity_catalog_v3.json`

Schema:
```json
{
  "fornitori": [
    {
      "id": "enel",
      "canonical_name": "Enel Energia",
      "aliases": ["Enel", "ENEL", "enel-energia", ...],
      "anchor_pages": [
        "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/",
        "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/offerte/"
      ]
    }
  ],
  "concetti": [...]
}
```

Logica:
1. Carica YAML alias.
2. Per ogni Fornitore: cerca in `sf.db` pagine sotto `/luce-gas/fornitori-energia-elettrica/<id>/` → `anchor_pages`.
3. Per Concetti: usa mapping in YAML (URL hub esistenti).

**Acceptance**: ogni entity ha >=1 anchor_page (warn se zero).

## Step 2.2 — KG entità v3

**Script**: `entity/scripts/11b_kg_entity_v3.py`

**Input**: `sf.db`, `entity_catalog_v3.json`, `nrj-0-export-*.csv` (per MENTION via body text — CMS)

**Output**: `entity/data/knowledge_graph_v3.json`

Schema:
```json
{
  "snapshot": "2026-05-26",
  "nodes": [
    {"id": "enel", "type": "fornitore", "anchor_pages": [...]}
  ],
  "edges": [
    {
      "source_url": "...",
      "target_entity": "enel",
      "edge_type": "LINK",
      "evidence_url": "...",
      "anchor": "...",
      "source": "sf_crawl"
    },
    {
      "source_url": "...",
      "target_entity": "iren",
      "edge_type": "MENTION",
      "evidence_text": "...snippet 100 char...",
      "source": "cms_body_text",
      "confidence": null
    }
  ]
}
```

Logica:
1. LINK: per ogni `target` in `inlinks` table = uno degli `anchor_pages` di un Fornitore → edge LINK dal `source` al Fornitore. Anchor reale = `anchor` field SF.
2. MENTION: per ogni pagina in WP export, fare text-match nome+alias entity. Se match E quella pagina non ha già LINK a quell'entity → MENTION. Estrai snippet ±50 char attorno al match.
3. `confidence: null` — sarà riempito da Sessione 5 dopo validation.

**Acceptance**:
- Almeno N LINK edges dove N = SELECT COUNT(*) FROM inlinks WHERE target IN (anchor_pages di tutti i Fornitori).
- Almeno 1 MENTION per Fornitore con anchor_pages valide.

## Step 2.3 — Commit Sessione 2

```
add: KG entity v3 (SF crawl LINK + CMS MENTION)

- 11_entity_catalog.py + entity_catalog_v3.json
- 11b_kg_entity_v3.py + knowledge_graph_v3.json
- LINK edges da crawl (ground truth), MENTION da CMS body text
- v2 conservato per audit
```

---

# Sessione 3 — Overview + viz aggiornati a v3

## Step 3.1 — Overview v3

**Script**: `entity/scripts/12_overview_v3.py` (riscrittura di `02b_overview.py`)

**Input**: tutti `{cluster}_map_v3.json` + `knowledge_graph_v3.json`
**Output**: `entity/data/overview_v3.json` + `entity/reports/overview_v3.md`

Aggregati:
- Per cluster: page_count, orphan_count, depth_violation_count, avg_inlinks, avg_outlinks
- Cross-cluster authority flow: matrice N×N (count inlink da cluster A a cluster B). Useful per scoprire es. "assicurazioni → luce-gas" links.
- Top 50 pagine più linkate del dominio.
- Top 50 pagine orfane del dominio (per crawl_depth desc).

**Acceptance**: report MD generato, sezioni complete.

## Step 3.2 — Viz v3

**Script**: `entity/scripts/12b_viz_v3.py` (riscrittura di `03_viz.py`)

**Input**: `overview_v3.json`, `cluster_taxonomy_v3.json`
**Output**: `entity/viz/entity_graph_v3.html`

Layout:
- Tab 1: Cluster overview (heatmap cross-cluster authority).
- Tab 2: Drill-down per cluster (riusare logica `entity_graph_v2.html`).
- Tab 3: KG entità (force-directed Fornitori + Concetti).

Self-contained HTML, no external deps (D3 inline ok).

**Acceptance**: file HTML apribile, 3 tab funzionanti, no console error.

## Step 3.3 — Commit Sessione 3

```
add: overview + viz v3 (full domain, crawl-based)

- 12_overview_v3.py + overview_v3.{json,md}
- 12b_viz_v3.py + entity_graph_v3.html
- Heatmap cross-cluster authority flow (nuovo)
- Drill-down + KG tab esistenti aggiornati
```

---

# Sessione 4 — Topic clusters (Fase 4 originale)

## Step 4.0 — Setup deps

Aggiungere a `work/entity/requirements.txt`:
```
sentence-transformers>=2.7
hdbscan>=0.8.33
scikit-learn>=1.3
numpy>=1.24
```

Install:
```bash
cd work/entity
python3 -m venv .venv  # se non esiste già
source .venv/bin/activate
pip install -r requirements.txt
```

**Modello**: `paraphrase-multilingual-MiniLM-L12-v2` (130 MB, italiano OK, no API cost).

## Step 4.1 — Embeddings

**Script**: `entity/scripts/13_topic_embeddings.py`

**Input**: `sf.db` (pages indexable)
**Output**: `entity/data/embeddings_v3.npy` + `entity/data/embeddings_index_v3.json` (mapping idx→url)

Logica:
1. Per ogni pagina `is_papernest=1 AND status_code=200`: concat `title + " " + h1 + " " + (eventuale h2)` (max 200 token).
2. Embed con `sentence-transformers` model.
3. Salva matrix `(N, 384)` come `.npy`.

**Acceptance**: shape matrix (N, 384), N == count pagine indexable.

## Step 4.2 — Topic clustering

**Script**: `entity/scripts/13b_topic_cluster.py`

**Input**: `embeddings_v3.npy` + `embeddings_index_v3.json`
**Output**: `entity/data/topic_clusters_v3.json`

Logica:
1. Carica embeddings.
2. HDBSCAN con `min_cluster_size=8, metric='cosine'`.
3. Per ogni cluster: top 10 keyword via TF-IDF su title+h1+h2 dei membri (sklearn TfidfVectorizer).
4. Cluster `-1` = noise (pagine non clusterizzate).

Schema:
```json
{
  "snapshot": "2026-05-26",
  "model": "paraphrase-multilingual-MiniLM-L12-v2",
  "n_clusters": K,
  "n_noise": M,
  "clusters": [
    {
      "topic_id": 0,
      "size": 23,
      "keywords": ["bolletta", "conguaglio", "lettura", ...],
      "exemplar_urls": ["...", "...", "..."]
    }
  ],
  "page_assignments": [
    {"url": "...", "topic_id": 0, "probability": 0.87}
  ]
}
```

**Acceptance**: N pagine clusterizzate, K + M == N. K ragionevole (>5, <100).

## Step 4.3 — Annotate cluster map v3 con topic_id

**Script**: `entity/scripts/13c_annotate_topic.py`

**Input**: `topic_clusters_v3.json`, tutti `{cluster}_map_v3.json`
**Output**: `{cluster}_map_v3.json` aggiornati con campo `topic_id` per pagina.

Logica: in-place add `topic_id` + `topic_keywords[:3]` su ogni page dict.

**Acceptance**: `jq '.pages[0].topic_id' luce-gas__bolletta_map_v3.json` non-null.

## Step 4.4 — Commit Sessione 4

```
add: topic clusters semantici (sentence-transformers + HDBSCAN)

- 13_topic_embeddings.py + embeddings_v3.npy
- 13b_topic_cluster.py + topic_clusters_v3.json
- 13c_annotate_topic.py annota cluster_map_v3 con topic_id
- Model: paraphrase-multilingual-MiniLM-L12-v2 (Italian, local, free)
- N_clusters discovered: <documenta nel commit>
```

---

# Sessione 5 — KG entity validation (C6 originale)

## Step 5.1 — Sample generator

**Script**: `entity/scripts/14_kg_validation_sample.py`

**Input**: `knowledge_graph_v3.json`
**Output**: `entity/data/kg_validation_sample.csv`

Logica:
1. Random sample 50 MENTION edges (seed=42 fissato per riproducibilità).
2. Per ogni: estrai `source_url`, `target_entity`, `evidence_text` (snippet body CMS), URL del target_entity (anchor_page principale).
3. CSV con colonne: `mention_id, source_url, target_entity, evidence_text, target_anchor_page, is_true_positive (vuoto), notes (vuoto)`.

**Acceptance**: 50 righe in CSV.

## Step 5.2 — REVIEW UMANO

**Alessandro apre CSV in Excel/Numbers**, per ogni riga:
- Apre `source_url` in browser, controlla che `evidence_text` realmente menzioni `target_entity` con significato pertinente (non disambiguazione casuale).
- Riempie `is_true_positive` = 1 (legit) o 0 (FP).
- `notes` opzionale per casi border.

**Salva CSV** indietro come `kg_validation_sample_reviewed.csv` in stessa cartella.

## Step 5.3 — Aggregate FP rate + confidence threshold

**Script**: `entity/scripts/14b_kg_validation_aggregate.py`

**Input**: `kg_validation_sample_reviewed.csv`
**Output**: `entity/reports/kg_validation_report_v3.md` + `entity/data/knowledge_graph_v3.json` aggiornato con `confidence` per ogni MENTION

Logica:
1. Leggi CSV review.
2. Compute FP rate = `count(is_true_positive==0) / 50`.
3. Compute confidence default = `1 - FP_rate`.
4. Aggiorna in-place tutte le MENTION edges in `knowledge_graph_v3.json` con `confidence: <default>`.
5. Report MD: FP rate, top tipologie FP (raggruppa per `target_entity` o per parola comune in `evidence_text`).

**Acceptance**: report generato, KG aggiornato con `confidence != null` su tutte le MENTION.

## Step 5.4 — Commit Sessione 5

```
add: KG entity v3 validation + confidence

- 14_kg_validation_sample.py + sample 50 MENTION (seed=42)
- Review manuale: kg_validation_sample_reviewed.csv
- 14b_kg_validation_aggregate.py + kg_validation_report_v3.md
- KG v3 aggiornato con campo confidence per ogni MENTION
- FP rate measured: <X>%
```

---

# Cleanup finale (dopo Sessione 5)

Quando v3 è stabile e usato downstream:
1. **NON cancellare** `_v2.json` ancora — periodo di osservazione 1 mese.
2. Aggiornare CLAUDE.md di `entity/` indicando v3 è current.
3. Aggiornare CONTEXT.md voci `Grafo-sito CMS` per riflettere che ora v3 = CMS+crawl hybrid (LINK da crawl, MENTION da CMS).
4. ADR nuova `vault/decisions/2026-XX-XX_entity-v3-default.md`.

---

# Checklist sessioni

- [ ] **Sessione 1** — Cluster map v3 (~2h)
  - [ ] 10_discover_clusters.py + cluster_taxonomy_v3.json
  - [ ] 10b_cluster_map_v3.py + N file `_map_v3.json`
  - [ ] commit
- [ ] **Sessione 2** — KG entity v3 (~2h)
  - [ ] 11_entity_catalog.py + entity_catalog_v3.json
  - [ ] 11b_kg_entity_v3.py + knowledge_graph_v3.json
  - [ ] commit
- [ ] **Sessione 3** — Overview + viz v3 (~2.5h)
  - [ ] 12_overview_v3.py + overview_v3.{json,md}
  - [ ] 12b_viz_v3.py + entity_graph_v3.html
  - [ ] commit
- [ ] **Sessione 4** — Topic clusters (~2.5h)
  - [ ] requirements.txt + venv setup
  - [ ] 13_topic_embeddings.py + embeddings_v3.npy
  - [ ] 13b_topic_cluster.py + topic_clusters_v3.json
  - [ ] 13c_annotate_topic.py (in-place update)
  - [ ] commit
- [ ] **Sessione 5** — KG validation (~1.5h script + 1h review umano)
  - [ ] 14_kg_validation_sample.py + CSV
  - [ ] **REVIEW UMANO** 50 righe in Excel
  - [ ] 14b_kg_validation_aggregate.py + report
  - [ ] commit

# Note per executor (Sonnet)

- Sessione 4 ha install di deps: SE pip install fallisce → stop e chiedi prima di proseguire.
- Sessione 5 ha gate UMANO: dopo Step 5.1, fermati e dimmi "CSV pronto in <path>, esegui review umano e ri-eseguimi quando hai salvato kg_validation_sample_reviewed.csv".
- Schema v3 deterministico sopra. Non inventare campi extra.
- Se contatori non quadrano (esempio: page_count somma diversa da total): STOP e indaga. Non force-write.
- Conservare sempre `_v2.json` esistenti. NO overwrite.
- Commit messages template incluso, copia-incolla.

# Quando tornare a Opus

- Sessione 4: se `n_clusters` <= 3 o >= 80 → segnale parametri HDBSCAN sbagliati, chiedi review.
- Sessione 5: se FP rate > 40% → segnale problema strutturale extraction MENTION, chiedi review.
- Conflitti schema v2/v3 inattesi (es. campo mancante) → chiedi review prima di force.
