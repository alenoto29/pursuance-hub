# New-Transcript Call Center Analysis — Design Spec

**Date**: 2026-05-27
**Project**: `work/new-transcript/`
**Owner**: Alessandro
**Goal**: Estrarre pain point granulari dai transcript del centralino Papernest per migliorare contenuto pagine + conversione.

---

## 1. Intent

### Cosa
Analisi profonda di 1936 transcript di chiamate al numero verde Papernest (e siti sibling: energia-luce.it, prontobolletta.it). Output = dashboard HTML standalone che mostra:
- Topic frequenza con overlay convert / no_convert
- Pain point granulari (anche singleton) per topic
- Heatmap topic × fornitore
- Failure reason funnel con breakdown fornitore

### Perché
Due obiettivi business:
1. **Migliorare contenuto pagine** numero verde fornitore (es. `/poste-energia/numero-verde/`): se mancano info che cliente cerca, aggiungiamo.
2. **Aumentare conversione**: capire perché 1643 chiamate non convertono (vs 293 che convertono) → fix pagine + script call.

### Success criteria
- Dashboard apre in browser, 4 viste navigabili
- Almeno 95% dei 1936 transcript processati end-to-end
- Pain point singleton visibili (non filtrati per frequenza)
- Topic taxonomy verificata manualmente da Alessandro (gate QA)

---

## 2. Input

**File**: `work/new-transcript/INPUT/Copy of results-20260527-150601 - results-20260527-150601.csv`

**Schema CSV** (6 colonne):

| Colonna | Valori distribuzione |
|---|---|
| `client_need_llm` | Technical support (1160), Switch (229), Other (213), Information (142), New contract (111), Cancellation (81) |
| `mover_switcher_llm` | Other (1094), Switcher (619), Mover (223) |
| `sale_failure_reason_llm` | Lack of Information (491), Unclear (393), None (sale) (283), Other (243), Offer not relevant (164), Need Time (158), Service Rejection (66), Not Available (47), More attractive competition (34), Already Has Services (28), Not Eligible (16), No Authority (8), Lack of perceived value (3), Price too high (2) |
| `url` | Top: papernest.it/.../{fornitore}/numero-verde/ (Semplice 324, Poste 167, A2A 100, Edison 87, Enel 86, E-distribuzione 80, NEN 53, Engie 50, Italgas 47, ...) |
| `client_e` | Float. **Soglia conversione: > 0.75 = converti**. Distribuzione: 1363 a 0, 284 a 1, 9 a 0.8125 (convert), 23 a 0.6533 (no_convert), 62 a 0.2577 (no_convert), 71 a 0.0625 (no_convert), 21-52 valori intermedi (tutti no_convert) |
| `transcript` | Testo IT sporco da ASR. min 78 char, max 34823, mediana 3117, mean 4940 |

**Totale**: 1936 righe → **293 convert** (`client_e > 0.75`) + **1643 no_convert**.

---

## 3. Architettura

### Layout repo

```
work/new-transcript/
├── CLAUDE.md                          (entry point, modificare con stato pipeline)
├── INPUT/
│   └── Copy of results-20260527-150601 - results-20260527-150601.csv
├── scripts/
│   ├── _lib.py                        (parser URL, fornitore map, common utils)
│   ├── 00_load_split.py
│   ├── 01_prep_for_deepseek.py
│   ├── 02_extract_painpoints.py
│   ├── 03_cluster_topics.py
│   ├── 04_aggregate.py
│   ├── 05_dashboard.py
│   ├── 99_check_errors.py
│   └── run_smoke.py                   (golden path end-to-end su 30 sample)
├── data/
│   ├── 00_split.json                  (manifest: row_id → metadata)
│   ├── 00_raw_transcripts/            (1936 file .txt input per DeepSeek V4 Flash)
│   ├── 01_cleaned/                    (output DeepSeek V4 Flash, file-per-row_id)
│   ├── 02_painpoints/                 (output Sonnet, JSON file-per-row_id)
│   ├── 03_topics.json
│   ├── 04_pivot.json
│   └── errors.jsonl                   (failure log accumulator)
├── output/
│   └── dashboard.html                 (deliverable finale)
├── INSTRUCTIONS_FOR_DEEPSEEK.md          (prompt + loop spec per DeepSeek V4 Flash step 01)
└── .tmp/                              (checkpoint generic, gitignored)
```

### Gitignore additions

```
work/new-transcript/data/00_raw_transcripts/
work/new-transcript/data/01_cleaned/
work/new-transcript/data/02_painpoints/
work/new-transcript/.tmp/
```

---

## 4. Pipeline step-by-step

### Step 00 — `00_load_split.py`

**Input**: CSV in `INPUT/`.
**Output**: `data/00_split.json` + `data/00_raw_transcripts/{row_id}.txt`.

```python
# Pseudocode
for row in csv:
    row_id = hashlib.sha1((row['transcript'][:200] + row['url']).encode()).hexdigest()[:12]
    fornitore = parse_fornitore_from_url(row['url'])  # da _lib.py
    esito = "convert" if float(row['client_e']) > 0.75 else "no_convert"

    manifest.append({
        "row_id": row_id, "esito": esito, "url": row['url'],
        "fornitore": fornitore, "client_need_llm": row['client_need_llm'],
        "mover_switcher_llm": row['mover_switcher_llm'],
        "sale_failure_reason_llm": row['sale_failure_reason_llm'],
        "client_e": float(row['client_e']),
        "transcript_len": len(row['transcript']),
    })

    Path(f"data/00_raw_transcripts/{row_id}.txt").write_text(row['transcript'])

write_json("data/00_split.json", manifest)
```

**Assertions**:
- `len(manifest) == 1936`
- `sum(1 for r in manifest if r['esito']=='convert') == 293`
- `sum(1 for r in manifest if r['esito']=='no_convert') == 1643`
- Nessun row_id duplicato.

### Step 01 — `01_prep_for_deepseek.py` + handoff DeepSeek V4 Flash

**Input**: `data/00_split.json`, `data/00_raw_transcripts/`.
**Output**: `INSTRUCTIONS_FOR_DEEPSEEK.md` + (dopo run bash loop) `data/01_cleaned/{row_id}.txt`.

`INSTRUCTIONS_FOR_DEEPSEEK.md` contiene:

```
# Task per DeepSeek V4 Flash

Working dir: /Users/alessandro.noto/pursuance-hub/work/new-transcript/

Per ogni file in `data/00_raw_transcripts/` che NON esiste ancora come
`data/01_cleaned/{stesso_basename}`:

1. Leggi transcript
2. Riscrivi in italiano corretto:
   - Fix typo ASR (errori sistematici riconoscimento vocale)
   - Fix ortografia e accenti (è/é, à, ò, ù, perché, sé, ...)
   - Fix punteggiatura (split frasi a parole, capitalize inizio frase)
   - Normalizza turni speaker (es. "Operatore:" / "Cliente:" o "—" se non distinguibile)
3. NON aggiungere informazioni, NON parafrasare, NON riassumere
4. Scrivi output in `data/01_cleaned/{row_id}.txt`
5. Loop fino a completare tutti i file. Skip quelli già esistenti.

Esito atteso: 1936 file in data/01_cleaned/ (>= 95% accettabile).
```

**Resumability**: skip file già esistenti = bash loop può crashare/essere fermato e riprendere.

**Gate**: Alessandro verifica `ls data/01_cleaned/ | wc -l` >= 1840 prima di step 02. Esegue `99_check_errors.py` per identificare mancanti.

### Step 02 — `02_extract_painpoints.py`

**Input**: `data/01_cleaned/`, `data/00_split.json`.
**Output**: `data/02_painpoints/{row_id}.json`.

**Modello**: Anthropic Sonnet 4.6 via SDK, structured output via `tool_use`.

**Schema output** (pydantic):

```python
class PainpointExtraction(BaseModel):
    main_topic: str                   # 1 frase, IT
    painpoints: list[Painpoint]       # lista pain point, può essere vuota
    questions_asked: list[str]        # domande esplicite cliente
    blockers: list[str]               # cosa ha impedito conversione (se no_convert)
    info_missing: list[str]           # info che cliente cercava ma non ha trovato sul sito

class Painpoint(BaseModel):
    text: str                         # descrizione pain point
    category: str                     # "billing" | "technical" | "contract" | "info" | "service" | "other"
    evidence_span: str                # citazione testuale dal transcript pulito
```

**Granularità**: NON filtrare per frequenza. Anche painpoint con count=1 ok.

**Subagent parallel split**:
- Spawn 2 `Agent` con `subagent_type=general-purpose`
- Agent A: processa `esito=convert` (293 file)
- Agent B: processa `esito=no_convert` (1643 file)
- Ognuno gestisce sua sub-coda, scrive in stesso `data/02_painpoints/`
- Resumable: skip JSON già esistenti

**Concurrency**: `asyncio.Semaphore(10)` per agent.

**Retry**: 3 tentativi exponential backoff (1s, 4s, 16s). 429 → sleep 60s.

**Gate QA umana** (post-step): Alessandro legge 10 painpoint random + verifica `evidence_span ∈ transcript pulito`.

### Step 03 — `03_cluster_topics.py`

**Input**: `data/02_painpoints/`.
**Output**: `data/03_topics.json`.

**Embedding**: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (locale, gratis, IT-supporta).

**Cluster**: HDBSCAN con `min_cluster_size=3`. Punti non assegnati → cluster `-1` (outlier/singleton — visibili nella dashboard come "Pain point unici").

**Label cluster**: per ogni cluster con size >= 3, prompt Sonnet con top 5 painpoint esempi → genera label umano IT.

**Output schema**:

```json
{
  "clusters": [
    {"cluster_id": 0, "label": "Disdetta contratto morosità",
     "size": 47, "category": "contract",
     "members": ["row_id1", "row_id2", ...]},
    {"cluster_id": -1, "label": "Pain point unici (singleton)",
     "size": 87, "members": [...]}
  ],
  "embedding_model": "paraphrase-multilingual-MiniLM-L12-v2",
  "clustering_params": {"min_cluster_size": 3, "metric": "cosine"}
}
```

**Sanity check**: `sum(cluster.size for cluster in clusters) == total_painpoints`. Cluster -1 size deve essere < 30% del totale (se più alto = embedding o clustering broken → ritrain).

**Gate QA umana**: Alessandro legge top 20 cluster + label, conferma o segna label da rivedere.

### Step 04 — `04_aggregate.py`

**Input**: `data/00_split.json`, `data/02_painpoints/`, `data/03_topics.json`.
**Output**: `data/04_pivot.json`.

**Pivot prodotti**:

```json
{
  "pivot_topic_x_esito": {                       // bar chart overlay
    "Disdetta contratto morosità": {"convert": 3, "no_convert": 44},
    ...
  },
  "pivot_topic_x_fornitore": {                   // heatmap
    "Disdetta contratto morosità": {"enel": 12, "a2a": 8, ...},
    ...
  },
  "drill_down_painpoints": {                     // per click su topic
    "Disdetta contratto morosità": [
      {"text": "Cliente moroso non può disdire", "row_id": "abc", "esito": "no_convert",
       "evidence": "...", "url": "https://..."},
      ...
    ]
  },
  "pivot_failure_reason_x_fornitore": {          // funnel + breakdown
    "Lack of Information": {"enel": 67, "a2a": 41, ...},
    ...
  },
  "meta": {"total_transcripts": 1936, "total_convert": 293, "total_no_convert": 1643,
           "total_painpoints": N, "total_topics": M}
}
```

**Validation**: row sums × col sums == grand total. Nessun NaN.

### Step 05 — `05_dashboard.py`

**Input**: `data/04_pivot.json`.
**Output**: `output/dashboard.html`.

**Tech**: HTML standalone, no build. Chart.js 4.x (CDN) + vanilla JS + CSS embed.

**4 viste**:

1. **Bar chart topic × esito** (stacked vertical bars): asse X = topic ordinati per frequenza, Y = count, due colori (verde=convert, grigio=no_convert).
2. **Pain point drill-down**: click su barra topic → pannello laterale lista painpoint testuali con evidence, link al transcript completo (modale).
3. **Heatmap topic × fornitore**: matrice color-coded, hover = count esatto.
4. **Failure reason donut + breakdown**: donut grande con failure reasons, click su slice = sub-bar per fornitore.

**Filtri globali**:
- Toggle convert/no_convert/both
- Multi-select fornitore
- Search box keyword painpoint (filtra tutti i pivot)

**Stile**: minimal, ispirazione entity dashboard v1 esistente in `work/entity/`.

### Script ausiliari

**`99_check_errors.py`**: legge `data/errors.jsonl`, raggruppa per step, stampa row_id da rieseguire. Stampa coverage `(file_in_01_cleaned / total) * 100`.

**`run_smoke.py`**: end-to-end test su 30 sample (15 convert + 15 no_convert). Runtime target < 5 min. Genera `output/dashboard_smoke.html`. Da lanciare PRIMA del full run.

---

## 5. Error handling

### Resumability
File-per-transcript in step 01/02. Pattern:
```python
if Path(out_path).exists(): continue
try: result = llm(input); atomic_write(out_path, result)
except Exception as e: log_error(row_id, e); continue
```
Atomic write = `tempfile` + `os.rename`.

### Retry
3 tentativi, exponential backoff. 429 = sleep 60s.

### Failure log
`data/errors.jsonl` append-only:
```json
{"step": "02_extract", "row_id": "abc123", "error_class": "rate_limit", "msg": "...", "ts": "2026-05-27T22:14:00Z"}
```

### Cost guard
Step 02 obbliga `--dry-run` (10 sample) e `--sample-only=50` come gate prima del full run.

### Schema validation
- 00: assert 1936 righe, 293/1643 split, no dup row_id
- 02: pydantic validate ogni JSON, evidence_span ⊆ transcript (warning se no)
- 03: cluster_size sum == total_painpoints
- 04: pivot row × col == total

---

## 6. Testing

Vedi sezione 4 per gate per-step. Aggiunte:

**`run_smoke.py`**: end-to-end su 30 sample. Verifica dashboard generato + JS console clean.

**Manual gate**:
- Post-02: 10 painpoint random eyeball
- Post-03: top 20 cluster label eyeball
- Post-05: 4 viste rendering + filtri funzionanti

---

## 7. Risk list

| Rischio | Impatto | Mitigazione |
|---|---|---|
| DeepSeek V4 Flash non completa tutti i 1936 file | Step 02 parte con dati parziali | Gate >=95% prima di 02; `99_check_errors.py` identifica missing; ri-run bash loop su residui |
| DeepSeek V4 Flash riscrive cambiando significato | Painpoint corrotti | Evidence_span check in step 02 (warning se non ⊆ transcript pulito); QA gate manuale post-02 |
| Rate limit Anthropic durante step 02 | Pipeline stalla | Semaphore=10, retry 60s su 429, resumable |
| Costo step 02 > stima | Budget overrun | Dry-run + sample-only gate prima full |
| Cluster taxonomy noisy (cluster -1 > 30%) | Dashboard inutile | Ritrain embedding/HDBSCAN o aumenta min_cluster_size; gate sanity check |
| Singleton painpoint sommersi | User wants them visible | Cluster `-1` esplicito in dashboard come "Pain point unici" |
| Transcript >34k char overflow context Sonnet | Truncation silenzioso | Pre-check len in step 02; chunked se >20k |
| URL parser fallisce su edge case | Fornitore = "unknown" | Default "unknown" + log, no crash |

---

## 8. Scope

### In scope
- 1936 transcript dataset corrente
- Dashboard HTML standalone
- Pipeline numerata + resumable
- Convert vs no_convert insight
- Topic × fornitore × pain point

### Out of scope
- Refresh automatico dataset
- Integrazione WP per applicare fix pagine (output = insight, action = manuale)
- Real-time dashboard / API backend
- Multi-lingua (solo IT)
- A/B test conversion lift post-fix

---

## 9. Decisioni chiave

| Decisione | Valore | Note |
|---|---|---|
| Soglia conversione | `client_e > 0.75` | Confermato da Alessandro |
| Modello step 01 (cleaning) | DeepSeek V4 Flash via bash loop deterministico | Local, overnight, no API cost |
| Modello step 02 (extraction) | Anthropic Sonnet 4.6 | Struct output, IT strong |
| Embedding step 03 | paraphrase-multilingual-MiniLM-L12-v2 | Locale, gratis |
| Cluster algo | HDBSCAN min_cluster_size=3 | Singleton preserved in -1 |
| Dashboard tech | HTML + Chart.js + vanilla JS | Pattern entity v1 |
| Subagent split step 02 | 2 paralleli (convert / no_convert) | Dimezza wall-time |

---

## 10. Cronologia esecuzione

Ordine esecuzione + chi fa cosa:

1. **Claude esegue** `scripts/00_load_split.py` → genera manifest + raw transcripts
2. **Claude esegue** `scripts/01_prep_for_deepseek.py` → genera `INSTRUCTIONS_FOR_DEEPSEEK.md`
3. **→ Alessandro** apre bash loop DeepSeek, incolla istruzioni, fa partire DeepSeek V4 Flash (bash loop). **Lascia girare overnight**.
4. **Mattina dopo**: Alessandro lancia `python3 scripts/99_check_errors.py` per verificare coverage `data/01_cleaned/`. Se <95% → ri-run bash loop sui mancanti.
5. **Claude esegue** `scripts/02_extract_painpoints.py --dry-run` → cost extrapolation
6. **Claude esegue** `scripts/02_extract_painpoints.py --sample-only=50` → QA gate Alessandro
7. **Claude esegue** `scripts/02_extract_painpoints.py` (full, spawn 2 subagent paralleli)
8. **Alessandro QA gate**: legge 10 painpoint random, conferma
9. **Claude esegue** `scripts/03_cluster_topics.py`
10. **Alessandro QA gate**: legge top 20 cluster label, conferma
11. **Claude esegue** `scripts/04_aggregate.py`
12. **Claude esegue** `scripts/05_dashboard.py` → `output/dashboard.html`
13. **Alessandro apre** dashboard, validation visiva

Smoke test (consigliato prima di tutto): `python3 scripts/run_smoke.py` su 30 sample.
