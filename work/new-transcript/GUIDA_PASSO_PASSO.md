# Guida passo passo — Analisi Transcript Centralino

Spiegazione semplice di come lanciare tutta la pipeline da zero al dashboard finale. Segui gli step in ordine. Se uno step crasha → rilancia lo stesso comando (tutto è resumable, salta i file già fatti).

---

## Cosa fa questa pipeline

Prende 1936 chiamate al centralino Papernest (file CSV) e produce una dashboard HTML che mostra cosa chiedono le persone, cosa li blocca, e dove si converte / dove non si converte.

**Tempo totale**: ~1.5–2 ore (la maggior parte è attesa LLM, puoi fare altro).
**Costo totale stimato**: ~$30–60 (solo step 3 e step 5 costano, gli altri sono gratis).

---

## Modelli usati (per capire i costi)

| Step | Modello | Dove gira | Costo |
|---|---|---|---|
| 1 cleaning transcript | `deepseek-v4-flash:cloud` | Ollama cloud (Claude Code CLI lo lancia) | **GRATIS** |
| 3 estrazione pain point | `claude-sonnet-4-6` | API Anthropic | ~$30–58 (1936 chiamate × ~$0.03 ciascuna) |
| 5 etichetta cluster | `claude-sonnet-4-6` | API Anthropic | ~$1–2 (~80 cluster) |
| 4 embedding cluster | `paraphrase-multilingual-MiniLM` | locale Mac | **GRATIS** |
| 6 aggregate + dashboard | nessun LLM | Python puro | **GRATIS** |

**Trick per pagare meno** (opzionale, alla fine in sezione "Tips risparmio").

---

## Setup (una volta sola)

### 0.1 — Apri il terminale

Apri il terminale che usi normalmente. Tutti i comandi qui sotto vanno dentro questo terminale. (Se usi Claude Code CLI come terminale, va benissimo: anzi è l'unico che ha già configurato Ollama cloud con DeepSeek).

### 0.2 — Vai nella cartella del progetto

```bash
cd /Users/alessandro.noto/pursuance-hub/work/new-transcript
```

Devi essere in questa cartella per **tutti** i comandi sotto.

### 0.3 — Installa le librerie Python (una volta)

```bash
pip3 install --break-system-packages ollama anthropic pydantic tqdm sentence-transformers hdbscan
```

Tempo: ~2 min. Output atteso: tante righe + `Successfully installed ...` alla fine.

### 0.4 — Imposta chiave API Anthropic

Solo per step 3 e step 5. La chiave è la tua, te la fornisce Anthropic.

```bash
export ANTHROPIC_API_KEY=sk-ant-...
```

Per renderla permanente, aggiungila a `~/.zshrc` (così non devi rifarla ogni volta).

### 0.5 — Verifica Ollama cloud funziona

```bash
ollama list | grep deepseek
```

Output atteso: `deepseek-v4-flash:cloud` presente. Se manca → `ollama pull deepseek-v4-flash:cloud`.

---

## Step 1 — Pulizia transcript (DeepSeek, ~30 min, GRATIS)

### Cosa fa

I 1936 transcript del CSV sono sporchi (errori di trascrizione vocale, niente punteggiatura, accenti mancanti). Questo step li riscrive in italiano corretto, **mantenendo identico il contenuto** (nessuna invenzione grazie a `temperature=0` e prompt deterministico).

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

Ogni 10 file processati stampa una riga. Stima ~32 min totali. Lascialo girare e fai altro.

### Se vedi qualcosa di strano

- **Fallimenti > 5%**: Ctrl-C, controlla `cat data/cleaning_errors.log | head`. Probabilmente Ollama cloud temporaneamente saturo. Aspetta 5 min e rilancia (salta i fatti).
- **Tutto fail immediato**: verifica che `ollama list` mostri `deepseek-v4-flash:cloud`. Se manca → `ollama pull deepseek-v4-flash:cloud`.
- **Lento (>20s per call)**: normale all'inizio. Diventa più veloce dopo i primi minuti.

### Se crasha o chiudi il terminale

Rilancia lo stesso comando. Salta automaticamente i file già fatti in `data/01_cleaned/`.

---

## Step 2 — Verifica step 1 finito bene

```bash
python3 scripts/99_check_errors.py
```

### Cosa vedrai

```
============================================================
STEP 01 — Cleaning (Cline+Qwen)
============================================================
  raw:      1936
  done:     1934
  missing:  2
  coverage: 99.9%
```

### Cosa fai

- **Coverage ≥ 95%** (cioè 1840+ file fatti): ✓ Vai a step 3.
- **Coverage < 95%**: rilancia step 1. Riparte solo dai mancanti.

---

## Step 3 — Estrazione pain point (Sonnet, ~30–60 min, ~$30–58)

### Cosa fa

Per ogni transcript pulito, Sonnet legge la conversazione ed estrae:
- Topic principale (1 frase)
- Lista pain point (problemi del cliente)
- Domande esplicite del cliente
- Cosa l'ha bloccato (se non ha convertito)
- Info che cercava ma non ha trovato sul sito

### Comando 1 — Dry-run (gratis, stima costo)

Prima di spendere, controlla quanto costerà:

```bash
python3 scripts/02_extract_painpoints.py --dry-run
```

Output atteso: stampa stima `~$X full dataset`.

### Comando 2 — Sample 50 per QA (~$1.50)

Prima di lanciare full, fai un test su 50 transcript per vedere se l'output ha senso:

```bash
python3 scripts/02_extract_painpoints.py --sample-only 50 --workers 10
```

Poi controlla 5 random:

```bash
ls data/02_painpoints/ | shuf -n 5 | while read f; do
  echo "=== $f ==="
  cat data/02_painpoints/$f | python3 -m json.tool | head -40
done
```

**Cosa controlli a occhio**:
- I pain point sono sensati? (parlano del problema reale del cliente)
- `evidence_span` è una citazione presente nel transcript? (non inventata)
- Categoria fa senso? (billing / technical / contract / info / service / other)

Se OK → vai a comando 3. Se sembra spazzatura → fermati e chiama Claude.

### Comando 3 — Full run paralleli (2 terminal)

Per dimezzare il tempo, **apri 2 terminal** e lancia entrambi i comandi (uno per ciascuno).

**Terminal A** (convertiti, 293 chiamate):
```bash
cd /Users/alessandro.noto/pursuance-hub/work/new-transcript
python3 scripts/02_extract_painpoints.py --filter convert --workers 10
```

**Terminal B** (non convertiti, 1643 chiamate):
```bash
cd /Users/alessandro.noto/pursuance-hub/work/new-transcript
python3 scripts/02_extract_painpoints.py --filter no_convert --workers 10
```

Lasciali girare in parallelo. ~30–60 min totali.

### Se crasha

Rilancia. Salta i file già fatti.

---

## Step 4 — Verifica step 3 finito bene

```bash
python3 scripts/99_check_errors.py
```

Devi vedere `done (02_painpoints): 1840+` (≥95%).

### QA finale a campione

```bash
ls data/02_painpoints/ | shuf -n 10 | while read f; do
  echo "=== $f ==="
  cat data/02_painpoints/$f | python3 -m json.tool | head -30
done
```

Leggi i 10. Se ti sembrano sensati → vai a step 5.

---

## Step 5 — Clustering topic (~5–10 min, ~$1–2)

### Cosa fa

1. Prende tutti i pain point estratti (probabilmente migliaia)
2. Li trasforma in vettori numerici (embedding, gratis, gira sul tuo Mac)
3. Li raggruppa con HDBSCAN (algoritmo di clustering)
4. Per ogni gruppo chiede a Sonnet di dargli un nome umano (es. "Disdetta contratto morosità")

### Comando

```bash
python3 scripts/03_cluster_topics.py
```

### Cosa vedrai

```
Loading painpoints from data/02_painpoints
  1936 extraction files loaded
  ~5000 text units totali (painpoint + question + info_missing)
Embedding (...)...
Clustering (HDBSCAN min_cluster_size=3)...
  ~80 cluster (incluso -1 outlier)
Labeling clusters via Sonnet...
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

Leggi i top 20 cluster. Sensati? Vai a step 6.

### Se outlier > 30%

I cluster sono troppo dispersi. Rilancia con cluster più grandi:
```bash
python3 scripts/03_cluster_topics.py --min-cluster-size 5
```

---

## Step 6 — Aggregate + dashboard (<1 min, GRATIS)

### Comando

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
3. **Donut Failure Reason**: distribuzione dei motivi di non-conversione (Lack of Information, Unclear, ...).
4. **Bar Failure Reason × Fornitore**: stesso dato, scomposto per top 6 fornitori.

**Filtri in alto**: esito (convert / no_convert / tutti), fornitore (singolo o tutti), search keyword.

### Cosa cerchi nella dashboard

- Topic con molto rosso (no_convert) e poco verde → opportunità di migliorare la pagina/script
- Heatmap riga con un fornitore "caldo" → loro hanno un problema specifico
- "Lack of Information" alto su fornitore X → manca info sulla loro pagina

---

## Commit finale (salva tutto su Git)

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

### Errore `ANTHROPIC_API_KEY non impostato`
Hai dimenticato di esportare la chiave. Step 0.4.

### Errore `ModuleNotFoundError`
Hai saltato step 0.3. Rifallo.

### Errore `ollama: command not found`
Ollama non installato. Scarica da [ollama.com](https://ollama.com) e poi `ollama pull deepseek-v4-flash:cloud`.

### Step 02 troppo lento / costoso
Riduci concorrenza: `--workers 5` invece di 10. Ma non cambia il costo totale, solo la velocità.

### Voglio fermare tutto a metà
Ctrl-C in tutti i terminal. Tutto è salvato fino al file precedente. Rilancia quando vuoi.

### Cluster label scarsa qualità
Rilancia `python3 scripts/03_cluster_topics.py --min-cluster-size 5` (cluster più grossi e netti).

---

## Tips per risparmiare (opzionali)

### 1. Ridurre output token step 3 (-50% costo step 3)

Modifica `scripts/02_extract_painpoints.py` riga `max_tokens=4096` → `max_tokens=2048`. Painpoint complessi possono troncarsi (raro, ~1-2% dei casi). Risparmio: ~$15–30.

### 2. Usa Haiku per cluster labeling (-80% costo step 5)

Modifica `scripts/03_cluster_topics.py` riga `LABEL_MODEL_ID = "claude-sonnet-4-6"` → `LABEL_MODEL_ID = "claude-haiku-4-5"`. Le label sono frasi corte, Haiku basta. Risparmio: ~$1.50.

### 3. Batch API Anthropic (50% sconto ma 24h delay)

L'attuale script non usa batches. Per usarlo serve rewrite (~30 min lavoro). Solo se ricorrenza.

### 4. Ridurre num workers step 3

`--workers 5` invece di 10 = stesso costo, meno rate limit issue, più lento. Inutile a meno di problemi.

### Costo totale con tutti i tip applicati

~$15–30 invece di $30–60.

---

## Checklist finale

- [ ] Step 0 setup completato (deps + API key + Ollama)
- [ ] Step 1 cleaning OK (≥95% coverage)
- [ ] Step 2 verifica OK
- [ ] Step 3 sample QA OK
- [ ] Step 3 full run OK (parallel 2 terminal)
- [ ] Step 4 verifica OK
- [ ] Step 5 cluster + QA label
- [ ] Step 6 aggregate + dashboard
- [ ] Step 7 dashboard aperta in browser
- [ ] Commit finale

Fatto. Buon divertimento con i dati.
