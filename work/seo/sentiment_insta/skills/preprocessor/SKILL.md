---
name: preprocessor
description: "Pulizia e filtraggio commenti Instagram scrappati. Filtra lingua (solo francese), rimuove spam/duplicati/commenti troppo corti, arricchisce con metadati. Input: raw_data/*.json. Output: processed_data/cleaned_comments.csv. Attivare dopo lo scraping o quando l'utente dice 'pulisci i dati', 'cleaning', 'prepara i commenti'."
---

# Comment Cleaner

Trasforma i JSON grezzi dallo scraping in un CSV pulito e strutturato, filtrando per lingua francese, rimuovendo spam e duplicati, pronto per l'analisi sentiment.

## Intent

- **Obiettivo:** produrre `processed_data/cleaned_comments.csv` con tasso di ritenzione commenti rilevanti >= 60% e zero record con campi vuoti o malformati
- **Ottimizza per:** qualità dei commenti mantenuti > quantità
- **Sacrifica:** volume — meglio perdere qualche commento valido che tenere spam
- **Successo:** il CSV contiene solo commenti in francese, significativi, senza duplicati, pronti per l'analisi
- **Fallimento:** spam che passa i filtri, commenti validi scartati in massa, campi vuoti nel CSV

## Gotchas
- **Commenti code-switching**: molti utenti francesi mischiano francese e arabo/inglese. Il filtro lingua puo scartare commenti validi con qualche parola straniera. Tenere se >60% del testo e francese.
- **Duplicati non identici**: utenti che riscrivono lo stesso commento con piccole variazioni. Usare similarita >90% come soglia, non solo match esatto.
- **Emoji come contenuto**: un commento "😤😤😤 franchement" ha contenuto emotivo valido. Scartare SOLO commenti che sono unicamente emoji senza testo.

## Runtime Rules

1. Leggere solo da `raw_data/` — mai modificare i file raw
2. Controllare `processed_data/registry.json` per evitare ri-processing
3. Solo commenti in francese — tutto il resto viene scartato
4. Commenti < 5 parole → scartati
5. Commenti solo emoji → scartati
6. Encoding UTF-8 obbligatorio (caratteri francesi: é, è, ê, ç, à, ù, ô, î, û, ë, ï, ü, æ, œ)
7. Report di cleaning stampato a console + salvato in `processed_data/cleaning_report.json`
8. Creare `processed_data/` se non esiste

## Test Prompt

### Test 1 — Cleaning standard
Input: 3 file JSON in `raw_data/` con ~200 commenti ciascuno.
Comportamento atteso: produce `cleaned_comments.csv` con ~360-480 commenti (60-80% retention). Report mostra breakdown per filtro applicato.

### Test 2 — Commenti multilingua
Input: file JSON con 50% commenti in francese, 30% inglese, 20% altro.
Comportamento atteso: mantiene solo il 50% francese. Report mostra distribuzione linguistica.

### Test 3 — File già processato
Input: `raw_data/` con 2 file, di cui 1 già in `registry.json`.
Comportamento atteso: processa solo il nuovo, aggiunge i commenti al CSV esistente.

## Input

- **Sorgente:** `raw_data/{postid}_{YYYYMMDD}.json`
- **Formato:** JSON prodotto dallo scraper
- **Struttura attesa:** ogni file contiene `comments[]` con `id`, `text`, `username`, `timestamp`, `likes`

## Workflow

### Step 1 — Caricamento e inventario

1. Listare tutti i `*.json` in `raw_data/`
2. Caricare `processed_data/registry.json` (se esiste)
3. Escludere file già processati
4. Se non ci sono file nuovi → log "Nessun file nuovo da processare" → stop

### Step 2 — Estrazione commenti in struttura piatta

Per ogni file JSON:
1. Parsare il JSON
2. Estrarre ogni commento come record individuale
3. Aggiungere metadati dal file: `post_url`, `source_account`, `scraped_date`
4. Generare `comment_id` univoco se non presente

### Step 3 — Pulizia testo

Applicare in sequenza:

| Operazione | Dettaglio |
|---|---|
| Rimozione URL | Eliminare link (`http://`, `https://`, `www.`) |
| Rimozione menzioni | Rimuovere `@mention` dal testo, conservare in campo `mentions` |
| Rimozione spazi eccessivi | Collassare spazi multipli, newline, tab in singolo spazio |
| Normalizzazione unicode | NFC normalization per caratteri accentati francesi |
| Trim | Rimuovere spazi iniziali e finali |

**NOTA:** Le emoji NON vengono rimosse né convertite in label. Vengono mantenute nel testo originale ma non contano ai fini del word count per il filtro lunghezza.

### Step 4 — Language detection

Usare `langdetect` per identificare la lingua di ogni commento:
- **Mantenere:** solo commenti con lingua rilevata = `fr`
- **Scartare:** tutto il resto
- **Edge case:** commenti troppo corti per language detection affidabile (< 10 caratteri) → mantenerli se contengono parole francesi comuni

### Step 5 — Filtri di qualità

| Filtro | Criterio | Azione |
|--------|----------|--------|
| Lunghezza | < 5 parole (escluse emoji) | Scartare |
| Solo emoji | Nessun testo dopo rimozione emoji | Scartare |
| Spam FR | "suivez-moi", "lien dans ma bio", "DM pour", "abonnez-vous", "code promo" | Scartare |
| Spam EN | "follow me", "check my page", "DM for collab", "link in bio" | Scartare |
| Hashtag eccessivi | > 3 hashtag | Scartare |
| Menzioni eccessive | > 3 menzioni | Scartare |
| Pattern ripetuti | Stesso testo identico dallo stesso utente su post diversi | Scartare |

### Step 6 — Deduplicazione

Rimuovere commenti con testo identico (case-insensitive, dopo pulizia). Mantenere la prima occorrenza.

### Step 7 — Enrichment

Aggiungere campi calcolati:

| Campo | Tipo | Descrizione |
|---|---|---|
| `word_count` | int | Parole nel testo pulito |
| `has_question` | bool | Contiene `?` |
| `has_exclamation` | bool | Contiene `!` |

### Step 8 — Salvataggio

1. Se `cleaned_comments.csv` esiste già → appendere i nuovi commenti (no duplicati)
2. Se non esiste → creare da zero
3. Encoding UTF-8, separatore virgola
4. Aggiornare `registry.json` con i file appena processati

### Step 9 — Report di cleaning

Stampare e salvare in `processed_data/cleaning_report.json`:

```json
{
  "files_processed": 3,
  "total_comments_raw": 600,
  "removed_by_language": 120,
  "removed_by_length": 45,
  "removed_by_spam": 18,
  "removed_by_dedup": 12,
  "removed_emoji_only": 5,
  "comments_retained": 400,
  "retention_rate": 0.667,
  "language_breakdown": {"fr": 480, "en": 80, "ar": 25, "other": 15},
  "per_file_stats": [
    {"file": "ABC123_20260324.json", "raw": 200, "clean": 135, "retention": 0.675}
  ]
}
```

## Output

### Schema CSV: `processed_data/cleaned_comments.csv`

| Colonna | Tipo | Nullable | Descrizione |
|---------|------|----------|-------------|
| `comment_id` | string | No | ID univoco |
| `post_url` | string | No | URL del post Instagram |
| `source_account` | string | No | Handle Instagram |
| `username` | string | No | Autore del commento |
| `text_original` | string | No | Testo originale |
| `text_clean` | string | No | Testo dopo pulizia |
| `mentions` | string | Sì | Menzioni estratte, separate da virgola |
| `word_count` | int | No | Parole nel testo pulito |
| `has_question` | bool | No | Contiene `?` |
| `has_exclamation` | bool | No | Contiene `!` |
| `scraped_date` | date | No | Data dello scraping |

## Validation

Prima del salvataggio:
1. Nessun `text_clean` vuoto
2. Tutti i campi non-nullable presenti
3. `word_count` coerente con `len(text_clean.split())`
4. Nessun duplicato residuo
5. Encoding UTF-8 corretto

## Failure Modes

| Scenario | Comportamento |
|----------|--------------|
| File JSON malformato | Log errore, saltare, continuare |
| File JSON vuoto / 0 commenti | Log warning, nessun contributo al CSV |
| `langdetect` non disponibile | Fallback: mantenere tutti i commenti, flag nel report |
| Tutti i commenti di un post scartati | Log warning, annotare nel report |
| Disco pieno | Log errore critico, stop, segnalare file salvati con successo |
| `raw_data/` vuota | Messaggio: "Nessun file raw trovato. Eseguire prima lo scraping." — stop |
