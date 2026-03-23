# Skill: Preprocessore Dati — Instagram Sentiment Analysis

## Intent

Obiettivo misurabile: trasformare i file JSON grezzi provenienti dallo scraping Instagram in dataset CSV puliti, strutturati e pronti per l'analisi del sentimento. Il risultato atteso e' un tasso di ritenzione dei commenti rilevanti >= 70% e zero record con campi vuoti o malformati nel file di output.

---

## Input

- **Sorgente:** `data/raw/{handle}.json`
- **Formato:** JSON grezzo prodotto dallo scraper Instagram
- **Struttura attesa:** ogni file contiene i post di un profilo, ciascuno con una lista di commenti annidati
- **Lingua prevalente dei commenti:** italiano

---

## Process

### 1. Lettura dei file JSON grezzi

Caricare ogni file `data/raw/{handle}.json` e parsare la struttura JSON. Gestire eventuali errori di parsing (file corrotti, JSON malformato) con logging esplicito e skip del file problematico.

### 2. Estrazione commenti in struttura piatta (flat structure)

Estrarre tutti i commenti da ogni post e appiattirli in una lista di record individuali. Ogni record deve contenere il testo del commento e i metadati di riferimento al post originale.

### 3. Pulizia del testo (text cleaning)

Applicare in sequenza le seguenti trasformazioni:

| Operazione | Dettaglio |
|---|---|
| **Rimozione URL** | Eliminare qualsiasi link (`http://`, `https://`, `www.`) dal testo |
| **Rimozione @mention** | Rimuovere le menzioni dal testo di analisi, ma conservarle in un campo separato `mentions` per riferimento |
| **Conversione emoji in etichette descrittive** | Le emoji portano segnale sentimentale e vanno preservate come label testuali. Esempi: `🔥` → `[fuoco]`, `❤️` → `[cuore]`, `😂` → `[risata]`, `😍` → `[occhi_cuore]`, `👏` → `[applauso]`, `💪` → `[forza]`, `😢` → `[pianto]`, `🙏` → `[preghiera]`, `😡` → `[rabbia]`, `👍` → `[pollice_su]` |
| **Rimozione spazi bianchi eccessivi** | Collassare spazi multipli, newline e tab in un singolo spazio |
| **Normalizzazione unicode** | Applicare NFC normalization per uniformare caratteri accentati e simboli |

### 4. Language detection

Identificare la lingua di ogni commento tramite libreria di language detection (es. `langdetect`, `fasttext`). Conservare solo i commenti in:

- **Italiano** (priorita' principale)
- **Inglese** (se pertinente al contesto)

Scartare commenti in altre lingue. Registrare nel report la distribuzione linguistica.

### 5. Spam detection

Rimuovere commenti identificati come spam/bot in base ai seguenti pattern:

- Testo contenente frasi tipiche: `"DM for collab"`, `"check my page"`, `"follow me"`, `"link in bio"`, `"guarda il mio profilo"`, `"scrivimi in DM"`
- Commenti composti esclusivamente da emoji ripetute (es. `🔥🔥🔥🔥🔥`)
- Commenti con piu' di 3 hashtag
- Commenti con piu' di 3 menzioni
- Commenti identici postati dallo stesso utente su post diversi

### 6. Deduplication

Rimuovere commenti duplicati esatti (stesso testo, case-insensitive, dopo la pulizia). Mantenere la prima occorrenza.

### 7. Arricchimento metadati (enrichment)

Aggiungere i seguenti campi calcolati a ogni record:

| Campo | Tipo | Descrizione |
|---|---|---|
| `post_id` | `string` | Identificativo univoco del post di appartenenza |
| `post_date` | `datetime` | Data di pubblicazione del post |
| `influencer_handle` | `string` | Handle Instagram del profilo analizzato |
| `comment_length` | `int` | Lunghezza del commento pulito in caratteri |
| `has_emoji` | `bool` | `true` se il commento originale conteneva almeno una emoji |
| `has_question_mark` | `bool` | `true` se il commento contiene un punto interrogativo |

### 8. Salvataggio output

Scrivere il dataset finale in `data/processed/{handle}_comments.csv` con encoding UTF-8 e separatore virgola.

### 9. Generazione report di preprocessing

Produrre un report riepilogativo (stampato a console e salvato in `data/processed/preprocessing_report.json`) contenente:

- Totale commenti letti dai file grezzi
- Commenti rimossi per lingua non supportata (con breakdown per lingua)
- Commenti rimossi come spam
- Commenti rimossi come duplicati
- Commenti mantenuti (totale e percentuale)
- Statistiche per profilo: commenti grezzi, commenti finali, tasso di ritenzione

---

## Output

### Schema CSV

```
comment_id,post_id,post_date,influencer_handle,username,comment_text,comment_text_clean,mentions,comment_length,has_emoji,has_question_mark,detected_language
```

| Colonna | Tipo | Nullable | Descrizione |
|---|---|---|---|
| `comment_id` | `string` | No | Identificativo univoco del commento |
| `post_id` | `string` | No | Identificativo del post |
| `post_date` | `datetime` | No | Data del post (formato ISO 8601) |
| `influencer_handle` | `string` | No | Handle del profilo |
| `username` | `string` | No | Autore del commento |
| `comment_text` | `string` | No | Testo originale del commento |
| `comment_text_clean` | `string` | No | Testo pulito e pronto per l'analisi |
| `mentions` | `string` | Si | Menzioni estratte, separate da virgola |
| `comment_length` | `int` | No | Lunghezza di `comment_text_clean` |
| `has_emoji` | `bool` | No | Presenza emoji nel testo originale |
| `has_question_mark` | `bool` | No | Presenza punto interrogativo |
| `detected_language` | `string` | No | Codice lingua ISO 639-1 (`it`, `en`) |

---

## Validation

Prima del salvataggio finale, verificare che:

1. **Nessun campo `comment_text_clean` vuoto** — scartare eventuali record con testo vuoto dopo la pulizia
2. **Tutti i campi obbligatori (non-nullable) sono presenti** — nessun valore `null` o stringa vuota nei campi marcati come non-nullable
3. **`post_date` in formato ISO 8601 valido** — parsabile senza errori
4. **`comment_length` coerente** — corrisponde effettivamente a `len(comment_text_clean)`
5. **Nessun duplicato residuo** — verifica finale di unicita' su `comment_text_clean` (case-insensitive)
6. **Encoding corretto** — il file CSV si apre senza errori con encoding UTF-8

Se la validazione fallisce, loggare gli errori specifici e non salvare il file finche' i problemi non sono risolti.

---

## Test Prompt

```
Esegui il preprocessing dei dati Instagram grezzi. Leggi tutti i file JSON
in data/raw/, pulisci i commenti, rimuovi spam e duplicati, e salva i CSV
risultanti in data/processed/. Al termine, mostrami il report di
preprocessing con le statistiche per ogni profilo.
```

---

## Failure Modes

| Scenario | Comportamento atteso |
|---|---|
| **File JSON malformato o corrotto** | Loggare errore con nome file, saltare il file, continuare con gli altri |
| **File JSON vuoto o senza commenti** | Loggare warning, nessun CSV prodotto per quel profilo, annotare nel report |
| **Libreria language detection non disponibile** | Fallback: mantenere tutti i commenti, aggiungere flag `language_detected=false` nel report |
| **Tutti i commenti di un profilo rimossi (spam/lingua/duplicati)** | Loggare warning, non produrre CSV vuoto, annotare nel report con tasso di ritenzione 0% |
| **Commento con solo emoji (nessun testo dopo la conversione)** | Mantenere il commento — le label emoji (`[cuore]`, `[fuoco]`) sono testo valido per l'analisi |
| **Caratteri speciali o encoding non standard** | La normalizzazione unicode (NFC) deve gestirli; se il parsing fallisce, loggare e scartare il singolo commento |
| **Directory `data/processed/` inesistente** | Crearla automaticamente prima del salvataggio |
| **Disco pieno o errore di scrittura** | Loggare errore critico, interrompere l'esecuzione, segnalare quali file sono stati salvati con successo |
