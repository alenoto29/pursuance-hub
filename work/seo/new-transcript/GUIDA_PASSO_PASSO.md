# Guida passo passo — Analisi Transcript Centralino

Spiegazione semplice di come lanciare tutta la pipeline da zero al dashboard finale. Segui gli step in ordine. Se uno step crasha → rilancia lo stesso comando (tutto è resumable, salta i file già fatti).

---

## Cosa fa questa pipeline

Prende 1936 chiamate al centralino Papernest (file CSV) e produce una dashboard HTML che mostra cosa chiedono le persone, cosa li blocca, e dove si converte / dove non si converte.

**Tempo totale**: ~1.5–2 ore (quasi tutto attesa LLM, puoi fare altro).
**Costo totale**: **0€**. Tutto gira via Ollama cloud (DeepSeek V4 Flash) col tuo account. Nessuna API key richiesta.

---

## Modelli usati

| Step | Modello | Dove gira | Costo |
|---|---|---|---|
| 1 cleaning transcript | `deepseek-v4-flash:cloud` | Ollama cloud (tuo account) | **GRATIS** |
| 3 estrazione pain point | `deepseek-v4-flash:cloud` | Ollama cloud (tuo account) | **GRATIS** |
| 5 etichetta cluster | `deepseek-v4-flash:cloud` | Ollama cloud (tuo account) | **GRATIS** |
| 4 embedding cluster | `paraphrase-multilingual-MiniLM` | locale Mac | **GRATIS** |
| 6 aggregate + dashboard | nessun LLM | Python puro | **GRATIS** |

Niente Anthropic API. Niente fatturazione. Tutto via account Ollama tramite Claude Code CLI.

---

## Setup (una volta sola)

### 0.1 — Apri Claude Code CLI in terminale

```bash
claude
```

Da dentro Claude Code (o da qualsiasi terminal su questo Mac) lancia i comandi sotto. Ollama cloud è già configurato per il tuo account.

### 0.2 — Vai nella cartella del progetto

```bash
cd /Users/alessandro.noto/pursuance-hub/work/new-transcript
```

Devi essere in questa cartella per **tutti** i comandi sotto.

### 0.3 — Installa le librerie Python (una volta sola)

```bash
pip3 install --break-system-packages ollama pydantic tqdm sentence-transformers hdbscan
```

Tempo: ~2 min. Output atteso: `Successfully installed ...` alla fine.

### 0.4 — Verifica Ollama cloud funziona

```bash
ollama list | grep deepseek
```

Output atteso: `deepseek-v4-flash:cloud` presente. Se manca → `ollama pull deepseek-v4-flash:cloud`.

---

## Step 1 — Pulizia transcript (~30–40 min, GRATIS)

### Cosa fa

I 1936 transcript del CSV sono sporchi (errori di trascrizione vocale, niente punteggiatura, accenti mancanti). Questo step li riscrive in italiano corretto, **mantenendo identico il contenuto** (nessuna invenzione: `temperature=0`, prompt deterministico, `think=False` critico).

### Comando

```bash
python3 scripts/01b_run_deepseek.py --workers 6
```

### Cosa vedrai

```
Target: 1936 transcript (workers=6, model=deepseek-v4-flash:cloud)
Already done: 0. TODO: 1936
[2026-05-28T08:23:14] processed=10/1936 ok=10 skip=0 fail=0
[2026-05-28T08:24:30] processed=20/1936 ok=20 skip=0 fail=0
...
```

Stima ~30–40 min totali. Lascialo girare e fai altro.

### Se vedi qualcosa di strano

- **Fallimenti > 5%**: Ctrl-C, `cat data/cleaning_errors.log | head`. Probabilmente Ollama cloud temporaneamente saturo. Aspetta 5 min e rilancia (salta i fatti).
- **Tutto fail immediato**: verifica `ollama list` mostri `deepseek-v4-flash:cloud`. Se manca → `ollama pull deepseek-v4-flash:cloud`.

### Se crasha o chiudi il terminale

Rilancia lo stesso comando. Salta automaticamente i file in `data/01_cleaned/`.

---

## Step 2 — Verifica step 1

```bash
python3 scripts/99_check_errors.py
```

### Cosa vedrai

```
============================================================
STEP 01 — Cleaning (DeepSeek V4 Flash)
============================================================
  raw:      1936
  done:     1934
  missing:  2
  coverage: 99.9%
```

- **Coverage ≥ 95%** (1840+ file): ✓ Vai a step 3.
- **Coverage < 95%**: rilancia step 1. Riparte solo dai mancanti.

---

## Step 3 — Estrazione pain point (~30–40 min, GRATIS)

### Cosa fa

Per ogni transcript pulito, DeepSeek legge la conversazione ed estrae in JSON strutturato:
- `main_topic`: 1 frase che riassume la chiamata
- `painpoints`: lista pain point (text + categoria + citazione testuale dal transcript come evidence)
- `questions_asked`: domande esplicite del cliente
- `blockers`: cosa l'ha bloccato (se non ha convertito)
- `info_missing`: info che cercava ma non ha trovato sul sito

Output JSON garantito via `format=JSON_SCHEMA` Ollama (model constrained).

### Comando 1 — Sample 50 per QA

Prima di full run, controlla la qualità su 50:

```bash
python3 scripts/02_extract_painpoints.py --sample-only 50 --workers 6
```

Poi controlla 5 random:

```bash
ls data/02_painpoints/ | shuf -n 5 | while read f; do
  echo "=== $f ==="
  cat data/02_painpoints/$f | python3 -m json.tool | head -40
done
```

**Cosa controlli a occhio**:
- Pain point sensati (parlano del problema reale)
- `evidence_span` è una citazione presente nel transcript pulito (non inventata)
- Categoria sensata (billing / technical / contract / info / service / other)

Se OK → vai a comando 2.

### Comando 2 — Full run paralleli (2 terminal)

Per dimezzare il tempo, apri **2 terminal** e lancia entrambi:

**Terminal A** (convertiti, 293 chiamate):
```bash
cd /Users/alessandro.noto/pursuance-hub/work/new-transcript
python3 scripts/02_extract_painpoints.py --filter convert --workers 6
```

**Terminal B** (non convertiti, 1643 chiamate):
```bash
cd /Users/alessandro.noto/pursuance-hub/work/new-transcript
python3 scripts/02_extract_painpoints.py --filter no_convert --workers 6
```

Lascia girare in parallelo. ~25–40 min totali.

### Se crasha

Rilancia. Salta i fatti.

---

## Step 4 — Verifica step 3

```bash
python3 scripts/99_check_errors.py
```

Cerchi `done (02_painpoints): 1840+` (≥95%).

### QA finale a campione

```bash
ls data/02_painpoints/ | shuf -n 10 | while read f; do
  echo "=== $f ==="
  cat data/02_painpoints/$f | python3 -m json.tool | head -30
done
```

Sensati? Vai a step 5.

---

## Step 5 — Clustering topic (~10–15 min, GRATIS)

### Cosa fa

1. Prende tutti i pain point estratti (probabilmente migliaia)
2. Li trasforma in vettori numerici (embedding locale, gratis)
3. Li raggruppa con HDBSCAN
4. Per ogni gruppo chiede a DeepSeek di dargli un nome umano (es. "Disdetta contratto morosità")

### Comando

```bash
python3 scripts/03_cluster_topics.py
```

### Cosa vedrai

```
Loading painpoints from data/02_painpoints
  1936 extraction files loaded
  ~5000 text units totali
Embedding (paraphrase-multilingual-MiniLM-L12-v2)...
Clustering (HDBSCAN min_cluster_size=3)...
  ~80 cluster (incluso -1 outlier)
Labeling clusters via deepseek-v4-flash:cloud...
  cluster   0 (n=  47): Disdetta contratto morosità
  cluster   1 (n=  38): Allaccio nuovo contratto
  ...
```

### QA cluster

```bash
python3 -c "
import json
d = json.load(open('data/03_topics.json'))
print(f\"Total cluster: {d['n_clusters']}, outlier %: {d['outlier_pct']}\")
for c in d['clusters'][:20]:
    print(f\"  [{c['size']:>4}] {c['label']}\")
"
```

Leggi i top 20. Sensati? Vai a step 6.

### Se outlier > 30%

Cluster troppo dispersi. Rilancia con cluster più grandi:
```bash
python3 scripts/03_cluster_topics.py --min-cluster-size 5
```

---

## Step 6 — Aggregate + dashboard (<1 min, GRATIS)

```bash
python3 scripts/04_aggregate.py && python3 scripts/05_dashboard.py
```

### Cosa vedrai

```
Meta: { total_transcripts: 1936, total_convert: 293, ... }
Saved data/04_pivot.json
Dashboard saved: output/dashboard.html
  size: ~500 KB
```

---

## Step 7 — Apri la dashboard

```bash
open output/dashboard.html
```

Si apre nel browser. Hai 4 viste:

1. **Bar chart Topic × Esito**: ogni barra è un topic, colorata verde (convert) + rosso (no_convert). Cliccala → drill-down sotto con la lista dei pain point reali.
2. **Heatmap Topic × Fornitore**: quale fornitore ha quale problema dominante. Verde scuro = molti casi.
3. **Donut Failure Reason**: distribuzione dei motivi di non-conversione.
4. **Bar Failure Reason × Fornitore**: stesso dato, scomposto per top 6 fornitori.

**Filtri in alto**: esito (convert / no_convert / tutti), fornitore, search keyword.

### Cosa cerchi

- Topic con molto rosso (no_convert) e poco verde → opportunità di migliorare pagina/script
- Riga heatmap con un fornitore "caldo" → loro hanno un problema specifico
- "Lack of Information" alto su fornitore X → manca info sulla loro pagina

---

## Commit finale (salva su Git)

```bash
cd /Users/alessandro.noto/pursuance-hub
git add work/new-transcript/data/00_split.json \
        work/new-transcript/data/03_topics.json \
        work/new-transcript/data/04_pivot.json \
        work/new-transcript/output/dashboard.html
git commit -m "add: new-transcript dashboard finale"
git push
```

---

## SOS — Se qualcosa va male

### Errore `ModuleNotFoundError`
Hai saltato step 0.3. Rifallo.

### Errore `ollama: command not found`
Ollama non installato. Scarica da [ollama.com](https://ollama.com) e poi `ollama pull deepseek-v4-flash:cloud`.

### Errore `model 'deepseek-v4-flash:cloud' not found`
Account Ollama cloud non logged-in o modello non disponibile. Verifica `ollama whoami` e `ollama list`.

### Step lento / freeze
Ollama cloud temporaneamente saturo. Aspetta 2 min, Ctrl-C, rilancia. Skip dei fatti automatico.

### Voglio fermare tutto a metà
Ctrl-C in tutti i terminal. Tutto salvato fino al file precedente. Rilancia quando vuoi.

### Cluster label scarsa qualità
`python3 scripts/03_cluster_topics.py --min-cluster-size 5` (cluster più grossi, label più nette).

### Pain point sembrano inventati
`evidence_span` deve essere citazione testuale. Se non lo è, DeepSeek sta hallucinando. Mitigazioni:
- Verifica `think=False` settato (default nello script)
- Riduci `--workers` (overload può causare output sloppy)

---

## Checklist finale

- [ ] Step 0 setup completato (deps + Ollama)
- [ ] Step 1 cleaning OK (≥95% coverage)
- [ ] Step 2 verifica OK
- [ ] Step 3 sample QA OK
- [ ] Step 3 full run OK (parallel 2 terminal)
- [ ] Step 4 verifica OK
- [ ] Step 5 cluster + QA label
- [ ] Step 6 aggregate + dashboard
- [ ] Step 7 dashboard aperta in browser
- [ ] Commit finale

Fatto. Tempo totale ~1.5h. Costo 0€.
