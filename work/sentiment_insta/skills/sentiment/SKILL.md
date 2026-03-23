# Skill: Sentiment Analysis — Commenti Instagram Immobiliare

## Intent

Obiettivo misurabile: classificare ogni commento Instagram con sentiment, topic, emozione e confidence score, raggiungendo una precisione del 98% sulla classificazione del sentiment. Ogni commento processato produce una riga strutturata con tutti i campi richiesti.

## Input

File CSV processati dalla fase di pulizia dati:

```
data/processed/{handle}_comments.csv
```

Schema atteso in input:

| Campo | Tipo | Descrizione |
|---|---|---|
| `comment_id` | string | ID univoco del commento |
| `handle` | string | Profilo Instagram di riferimento |
| `post_id` | string | ID del post associato |
| `username` | string | Autore del commento |
| `text` | string | Testo del commento pulito |
| `timestamp` | datetime | Data e ora del commento |
| `likes` | int | Numero di like al commento |

Volume previsto: ~5.000-10.000 commenti totali, distribuiti su 4-5 profili.

## Process

### Step 1 — Lettura commenti processati

Caricare i CSV da `data/processed/` e validare che i campi obbligatori (`comment_id`, `text`) siano presenti. Scartare righe con `text` vuoto o nullo, loggando il numero di righe scartate.

```python
import pandas as pd
from pathlib import Path

processed_dir = Path("data/processed")
handles = [f.stem.replace("_comments", "") for f in processed_dir.glob("*_comments.csv")]

for handle in handles:
    df = pd.read_csv(processed_dir / f"{handle}_comments.csv")
    assert "comment_id" in df.columns and "text" in df.columns
    df = df.dropna(subset=["text"])
    df = df[df["text"].str.strip() != ""]
```

### Step 2 — Batching dei commenti

Raggruppare i commenti in batch da 25 (compromesso tra efficienza e qualità della risposta). Ogni batch viene inviato come singola chiamata API.

```python
BATCH_SIZE = 25

def create_batches(df, batch_size=BATCH_SIZE):
    comments = df[["comment_id", "text"]].to_dict("records")
    return [comments[i:i + batch_size] for i in range(0, len(comments), batch_size)]
```

Motivazione del batch size:
- < 20: troppe chiamate API, costo overhead su token di sistema/prompt
- 25: buon equilibrio — il prompt + 25 commenti sta entro ~3.000 token input
- \> 30: rischio di degradazione qualità su commenti in coda

### Step 3 — Chiamata Claude API con prompt strutturato

Utilizzare `claude-3-5-haiku-20241022` come modello primario per costo-efficienza. Per commenti ambigui (confidence < 0.7), escalation a `claude-3-5-sonnet-20241022`.

```python
import anthropic

client = anthropic.Anthropic()

def analyze_batch(batch, model="claude-3-5-haiku-20241022"):
    comments_text = "\n".join(
        f'[{c["comment_id"]}]: "{c["text"]}"' for c in batch
    )
    response = client.messages.create(
        model=model,
        max_tokens=4096,
        messages=[{"role": "user", "content": SENTIMENT_PROMPT.format(comments=comments_text)}],
    )
    return parse_response(response.content[0].text)
```

#### Tassonomia dei topic

Topic predefiniti (scegliere 1-3 per commento):

| Topic | Descrizione |
|---|---|
| `prezzi` | Discussione sui prezzi degli immobili |
| `mutui` | Mutui, finanziamenti, tassi di interesse |
| `investimento` | Immobili come investimento, rendite |
| `affitto` | Mercato degli affitti, rapporto affitto/acquisto |
| `mercato` | Andamento generale del mercato immobiliare |
| `zona_location` | Riferimenti a zone, città, quartieri specifici |
| `ristrutturazione` | Lavori di ristrutturazione, bonus edilizi |
| `burocrazia` | Aspetti burocratici, notaio, agenzie |
| `tasse` | IMU, tasse sulla casa, fiscalità |
| `qualita_vita` | Qualità della vita, vivibilità |
| `consiglio` | Richiesta o offerta di consigli |
| `esperienza_personale` | Racconto di esperienze dirette |
| `critica_influencer` | Critiche o commenti sull'influencer/creator |
| `spam` | Contenuto promozionale o irrilevante |

Topic liberi (`free_tags`): ammessi se nessun topic predefinito è adeguato. Massimo 1 free tag per commento.

#### Emozioni

Classificazione emotiva (una per commento):

`entusiasmo` | `preoccupazione` | `frustrazione` | `curiosita` | `scetticismo` | `fiducia` | `rabbia` | `neutralita`

### Step 4 — Parsing della risposta JSON

```python
import json

def parse_response(raw_text):
    # Estrarre il blocco JSON dalla risposta
    json_start = raw_text.find("[")
    json_end = raw_text.rfind("]") + 1
    data = json.loads(raw_text[json_start:json_end])

    for item in data:
        assert item["sentiment"] in ["positivo", "negativo", "neutro", "misto"]
        assert 0.0 <= item["confidence"] <= 1.0
        assert len(item["topics"]) >= 1
        assert item["emotion"] in VALID_EMOTIONS

    return data
```

### Step 5 — Re-analisi con Sonnet per commenti ambigui

Tutti i commenti con `confidence < 0.7` vengono ri-processati con Sonnet per maggiore accuratezza. Il risultato Sonnet sovrascrive quello Haiku.

```python
LOW_CONFIDENCE_THRESHOLD = 0.7

def reanalyze_low_confidence(results_df):
    low_conf = results_df[results_df["confidence"] < LOW_CONFIDENCE_THRESHOLD]
    print(f"Re-analisi con Sonnet: {len(low_conf)} commenti (confidence < {LOW_CONFIDENCE_THRESHOLD})")

    if len(low_conf) == 0:
        return results_df

    batches = create_batches(low_conf)
    sonnet_results = []
    for batch in batches:
        sonnet_results.extend(analyze_batch(batch, model="claude-3-5-sonnet-20241022"))

    # Sovrascrivere i risultati Haiku con quelli Sonnet
    for result in sonnet_results:
        idx = results_df[results_df["comment_id"] == result["comment_id"]].index
        results_df.loc[idx, "sentiment"] = result["sentiment"]
        results_df.loc[idx, "confidence"] = result["confidence"]
        results_df.loc[idx, "model_used"] = "sonnet"
        # ... aggiornare tutti i campi

    return results_df
```

Stima: circa il 10-15% dei commenti necessiterà re-analisi (~500-1.500 commenti).

### Step 6 — Salvataggio risultati

```python
def save_results(results_df, handle):
    output_path = f"data/processed/{handle}_sentiment.csv"
    results_df.to_csv(output_path, index=False)
    print(f"Salvato: {output_path} ({len(results_df)} commenti)")
```

### Step 7 — Quality check

Campionare 50 commenti casuali e verificare manualmente (o con un secondo passaggio Claude con prompt diverso).

```python
def quality_check(results_df, sample_size=50):
    sample = results_df.sample(n=min(sample_size, len(results_df)), random_state=42)

    # Seconda analisi con prompt di verifica
    verification_results = analyze_batch(
        sample[["comment_id", "text"]].to_dict("records"),
        model="claude-3-5-sonnet-20241022"
    )

    # Calcolare agreement rate
    agreements = sum(
        1 for orig, verif in zip(sample.itertuples(), verification_results)
        if orig.sentiment == verif["sentiment"]
    )
    agreement_rate = agreements / len(sample)
    print(f"Agreement rate: {agreement_rate:.1%} ({agreements}/{len(sample)})")

    if agreement_rate < 0.95:
        print("ATTENZIONE: agreement rate sotto il 95%. Rivedere il prompt.")

    return agreement_rate, sample, verification_results
```

### Step 8 — Report di sentiment per profilo

Generare un riepilogo per ogni handle con:
- Distribuzione sentiment (% positivo/negativo/neutro/misto)
- Top 5 topic per frequenza
- Distribuzione emozioni
- Confidence media
- Commenti più rappresentativi per ogni sentiment (top 3 per confidence)

```python
def generate_report(results_df, handle):
    report = {
        "handle": handle,
        "total_comments": len(results_df),
        "sentiment_distribution": results_df["sentiment"].value_counts(normalize=True).to_dict(),
        "top_topics": results_df["topics"].explode().value_counts().head(5).to_dict(),
        "emotion_distribution": results_df["emotion"].value_counts(normalize=True).to_dict(),
        "avg_confidence": results_df["confidence"].mean(),
        "low_confidence_pct": (results_df["confidence"] < 0.7).mean(),
        "model_usage": results_df["model_used"].value_counts().to_dict(),
    }
    return report
```

## Output

File CSV per ogni profilo:

```
data/processed/{handle}_sentiment.csv
```

Schema output:

| Campo | Tipo | Descrizione |
|---|---|---|
| `comment_id` | string | ID univoco del commento |
| `handle` | string | Profilo Instagram |
| `post_id` | string | ID del post |
| `username` | string | Autore del commento |
| `text` | string | Testo originale del commento |
| `timestamp` | datetime | Data e ora del commento |
| `likes` | int | Like al commento |
| `sentiment` | string | `positivo` / `negativo` / `neutro` / `misto` |
| `confidence` | float | Score di confidenza (0.0-1.0) |
| `topics` | string | Topic separati da pipe: `prezzi\|mutui` |
| `free_tags` | string | Tag liberi (se presenti) |
| `emotion` | string | Emozione prevalente |
| `key_phrase` | string | Frase più rilevante estratta dal commento |
| `model_used` | string | `haiku` o `sonnet` |
| `batch_id` | string | ID del batch di analisi |

## Prompt Engineering

### Prompt template principale

```
Sei un analista di sentiment specializzato in commenti Instagram italiani sul mercato immobiliare.

Analizza i seguenti commenti e per ciascuno fornisci una classificazione strutturata in formato JSON.

### Istruzioni:
1. **sentiment**: classifica come "positivo", "negativo", "neutro" o "misto"
   - "misto" = il commento contiene sia elementi positivi che negativi
   - Per commenti molto brevi (< 5 parole), basa la classificazione sul tono generale
   - Emoji: 🔥❤️👏 = tendenzialmente positivo; 😡💩👎 = tendenzialmente negativo; 😂🤔 = dipende dal contesto
2. **confidence**: quanto sei sicuro della classificazione (0.0-1.0)
   - > 0.9: classificazione chiara e inequivocabile
   - 0.7-0.9: classificazione ragionevolmente sicura
   - < 0.7: commento ambiguo, sarcastico o difficile da interpretare
3. **topics**: 1-3 topic dalla tassonomia: prezzi, mutui, investimento, affitto, mercato, zona_location, ristrutturazione, burocrazia, tasse, qualita_vita, consiglio, esperienza_personale, critica_influencer, spam
   - Se nessun topic è adatto, usa un free_tag descrittivo
4. **emotion**: una tra: entusiasmo, preoccupazione, frustrazione, curiosita, scetticismo, fiducia, rabbia, neutralita
5. **key_phrase**: la frase o espressione più significativa del commento (massimo 15 parole, copiata dal testo originale)

### Gestione casi particolari:
- **Solo emoji**: classifica basandoti sul significato delle emoji, confidence 0.5-0.7
- **Commenti molto brevi** (1-3 parole): "Bello!", "Top" = positivo; "Bah", "Mah" = scetticismo/neutro
- **Sarcasmo**: se rilevi sarcasmo, il sentiment è l'opposto del significato letterale, confidence più bassa
- **Spam/promozioni**: sentiment = neutro, topic = spam, confidence = 0.9

### Esempi:

Input: "Finalmente qualcuno che spiega bene i mutui! Ho comprato casa a Milano seguendo i tuoi consigli e sono contentissimo 🏠❤️"
Output:
{
  "sentiment": "positivo",
  "confidence": 0.95,
  "topics": ["mutui", "consiglio", "esperienza_personale"],
  "free_tags": [],
  "emotion": "entusiasmo",
  "key_phrase": "sono contentissimo"
}

Input: "Ma con questi prezzi chi può comprare? A Roma ormai servono 400k per un bilocale, è assurdo. Lo stato non fa niente"
Output:
{
  "sentiment": "negativo",
  "confidence": 0.92,
  "topics": ["prezzi", "zona_location", "burocrazia"],
  "free_tags": [],
  "emotion": "frustrazione",
  "key_phrase": "con questi prezzi chi può comprare"
}

Input: "Interessante il discorso sull'affitto vs acquisto. Però dipende molto dalla zona e dalla situazione personale, non è così semplice"
Output:
{
  "sentiment": "neutro",
  "confidence": 0.80,
  "topics": ["affitto", "investimento"],
  "free_tags": [],
  "emotion": "scetticismo",
  "key_phrase": "dipende molto dalla zona e dalla situazione personale"
}

Input: "Il video è fatto bene e i dati sono giusti 👍 però mi sembra che spingi troppo verso l'acquisto senza considerare chi non ha il capitale iniziale"
Output:
{
  "sentiment": "misto",
  "confidence": 0.88,
  "topics": ["investimento", "critica_influencer"],
  "free_tags": [],
  "emotion": "scetticismo",
  "key_phrase": "spingi troppo verso l'acquisto"
}

### Commenti da analizzare:

{comments}

### Rispondi SOLO con un array JSON valido. Ogni elemento deve avere: comment_id, sentiment, confidence, topics, free_tags, emotion, key_phrase.
```

### Note sul prompt

- Il contesto immobiliare italiano è fondamentale: termini come "rogito", "caparra", "IMU", "cedolare secca" devono essere riconosciuti correttamente.
- Il prompt include few-shot examples che coprono tutti e 4 i sentiment per guidare la classificazione.
- La gestione esplicita di emoji, commenti brevi e sarcasmo riduce i casi ambigui.

## Cost Estimation

### Calcolo basato su volume previsto

| Parametro | Valore |
|---|---|
| Commenti totali | ~7.500 (stima media) |
| Batch size | 25 |
| Numero batch Haiku | ~300 |
| Token input per batch (prompt + commenti) | ~1.500 |
| Token output per batch | ~1.200 |
| Token input totali Haiku | ~450.000 |
| Token output totali Haiku | ~360.000 |

**Costo Haiku (prima passata):**
- Input: 450K token x $0.80/1M = $0.36
- Output: 360K token x $4.00/1M = $1.44
- Subtotale Haiku: ~$1.80

**Costo Sonnet (re-analisi ~12% commenti = ~900 commenti, ~36 batch):**
- Input: 54K token x $3.00/1M = $0.16
- Output: 43K token x $15.00/1M = $0.65
- Subtotale Sonnet: ~$0.81

**Costo quality check (50 commenti, 2 batch Sonnet):**
- ~$0.05

**Costo totale stimato: ~$2.66**

### Ottimizzazioni per restare nel budget $1-2

1. Ridurre il prompt: eliminare 1-2 few-shot examples dopo la prima iterazione se i risultati sono buoni (risparmio ~20% token input)
2. Alzare la soglia di re-analisi a `confidence < 0.6` (meno escalation a Sonnet)
3. Usare batch size 30 (meno overhead di prompt ripetuto)
4. Con queste ottimizzazioni il costo scende a ~$1.50-1.80

## Validation

### Controlli sulla distribuzione di confidence

```python
def validate_confidence_distribution(results_df):
    dist = results_df["confidence"].describe()
    print(f"Confidence media: {dist['mean']:.2f}")
    print(f"Confidence mediana: {dist['50%']:.2f}")

    # Segnali di allarme
    if dist["mean"] > 0.95:
        print("WARNING: confidence troppo alta — il modello potrebbe essere overconfident")
    if dist["mean"] < 0.70:
        print("WARNING: confidence troppo bassa — rivedere il prompt")
    if (results_df["confidence"] < 0.5).mean() > 0.15:
        print("WARNING: >15% commenti con confidence < 0.5")
```

### Controlli sulla distribuzione di sentiment

```python
def validate_sentiment_distribution(results_df):
    dist = results_df["sentiment"].value_counts(normalize=True)
    print("Distribuzione sentiment:")
    for sent, pct in dist.items():
        print(f"  {sent}: {pct:.1%}")

    # Sanity check: distribuzioni anomale
    if dist.get("positivo", 0) > 0.80:
        print("WARNING: >80% positivo — possibile bias nel prompt")
    if dist.get("negativo", 0) > 0.70:
        print("WARNING: >70% negativo — verificare campione")
    if dist.get("spam", 0) > 0.20:
        print("WARNING: >20% spam — rivedere fase di pulizia dati")
```

### Distribuzione attesa (commenti immobiliari Instagram Italia)

Basata su osservazioni qualitative del settore:

| Sentiment | Range atteso |
|---|---|
| Positivo | 25-40% |
| Negativo | 20-35% |
| Neutro | 20-35% |
| Misto | 10-20% |

## Test Prompt

Per verificare che il prompt funzioni prima di processare tutti i dati, testare con questo batch minimo:

```python
test_comments = [
    {"comment_id": "TEST_001", "text": "Ottimo video, finalmente qualcuno che parla chiaro sui mutui!"},
    {"comment_id": "TEST_002", "text": "Ma che dici? I prezzi non scenderanno mai, è solo propaganda"},
    {"comment_id": "TEST_003", "text": "Qualcuno sa come funziona il bonus ristrutturazione per la prima casa?"},
    {"comment_id": "TEST_004", "text": "🔥🔥🔥"},
    {"comment_id": "TEST_005", "text": "Bel video ma non hai considerato chi vive in affitto per scelta, non tutti vogliono comprare"},
    {"comment_id": "TEST_006", "text": "Segui @investicasa per guadagnare 5000€ al mese col real estate 💰💰"},
    {"comment_id": "TEST_007", "text": "Sì certo, compra casa adesso col mutuo al 5%... geniale"},
    {"comment_id": "TEST_008", "text": "Ho venduto il mio trilocale a Bologna a 280k e mi sono trasferito in campagna. Miglior decisione della mia vita"},
]
```

Risultati attesi:

| ID | Sentiment | Confidence | Emotion | Note verifica |
|---|---|---|---|---|
| TEST_001 | positivo | > 0.85 | entusiasmo | Chiaro positivo |
| TEST_002 | negativo | > 0.85 | frustrazione / rabbia | Chiaro negativo |
| TEST_003 | neutro | > 0.80 | curiosita | Domanda neutra |
| TEST_004 | positivo | 0.5-0.7 | entusiasmo | Solo emoji, confidence bassa |
| TEST_005 | misto | > 0.75 | scetticismo | Complimento + critica |
| TEST_006 | neutro | > 0.85 | neutralita | Spam evidente |
| TEST_007 | negativo | > 0.70 | scetticismo | Sarcasmo — deve essere rilevato |
| TEST_008 | positivo | > 0.90 | entusiasmo / fiducia | Esperienza personale positiva |

Se il test prompt non produce risultati allineati a questa tabella, rivedere il prompt prima di procedere con il dataset completo.

## Failure Modes

### 1. Rate limiting API

**Problema:** Troppe chiamate in rapida successione causano errori 429.
**Mitigazione:** Implementare retry con exponential backoff e un delay di 0.5s tra batch.

```python
import time
from tenacity import retry, wait_exponential, stop_after_attempt

@retry(wait=wait_exponential(min=1, max=30), stop=stop_after_attempt(5))
def analyze_batch_with_retry(batch, model="claude-3-5-haiku-20241022"):
    return analyze_batch(batch, model)
```

### 2. Risposta JSON malformata

**Problema:** Il modello restituisce JSON non valido o con campi mancanti.
**Mitigazione:** Validazione rigorosa + re-tentativo con temperatura 0 per il batch fallito. Se fallisce 3 volte, loggare e saltare il batch, processandolo singolarmente.

### 3. Confidence sistematicamente bassa

**Problema:** > 30% dei commenti con confidence < 0.7, causando escalation massiva a Sonnet e costi elevati.
**Mitigazione:** Se dopo i primi 5 batch la percentuale di low-confidence supera il 25%, fermarsi e rivedere il prompt. Possibili cause: prompt troppo vago, commenti troppo brevi, testo non sufficientemente pulito nella fase precedente.

### 4. Distribuzione sentiment anomala

**Problema:** > 80% dei commenti classificati con lo stesso sentiment.
**Mitigazione:** Fermarsi dopo 10 batch, controllare la distribuzione. Se anomala, verificare:
- Il prompt non introduce bias (es. troppi esempi positivi)
- I dati di input non sono filtrati in modo sbilanciato
- Il modello non sta "collassando" su una risposta default

### 5. Costi fuori budget

**Problema:** Il costo supera i $2 previsti.
**Mitigazione:** Monitorare i costi cumulativi dopo ogni batch. Implementare un hard cap:

```python
MAX_BUDGET_USD = 2.50
cumulative_cost = 0.0

def check_budget(input_tokens, output_tokens, model):
    global cumulative_cost
    if model == "claude-3-5-haiku-20241022":
        cost = (input_tokens * 0.80 + output_tokens * 4.00) / 1_000_000
    else:
        cost = (input_tokens * 3.00 + output_tokens * 15.00) / 1_000_000
    cumulative_cost += cost
    if cumulative_cost > MAX_BUDGET_USD:
        raise RuntimeError(f"Budget superato: ${cumulative_cost:.2f} > ${MAX_BUDGET_USD}")
```

### 6. Commenti in lingua diversa dall'italiano

**Problema:** Commenti in inglese, spagnolo o altre lingue confondono il modello.
**Mitigazione:** Pre-filtrare nella fase di pulizia. Se arrivano comunque, il modello li gestisce ma con confidence tipicamente più bassa. Accettabile se < 5% del totale.

### 7. Perdita di dati durante il processing

**Problema:** Crash a metà elaborazione, perdita dei risultati parziali.
**Mitigazione:** Salvare i risultati in modo incrementale ogni 10 batch. Implementare un meccanismo di resume che rilevi batch già processati.

```python
def get_processed_ids(handle):
    path = f"data/processed/{handle}_sentiment.csv"
    if Path(path).exists():
        return set(pd.read_csv(path)["comment_id"])
    return set()
```
