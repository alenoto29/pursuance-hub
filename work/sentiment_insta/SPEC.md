# Instagram Sentiment Analysis — Real Estate Italia

## Obiettivo

Analizzare i commenti Instagram di 4-5 influencer italiani del settore immobiliare per comprendere cosa pensa la community riguardo al mercato real estate: sentiment generale, temi ricorrenti, punti di frustrazione e preoccupazioni.

**Criteri di successo misurabili:**

- Classificazione del sentiment (positivo / neutro / negativo) con accuratezza >= 98% su un campione di validazione manuale di ~100 commenti
- Estrazione dei topic principali per ciascun profilo e in aggregato
- Identificazione dei pain point ricorrenti nei commenti
- Report finale leggibile e azionabile

**Cosa significa 98% di accuratezza in pratica:**

Su un campione di 100 commenti etichettati manualmente, il modello deve concordare con l'etichetta umana in almeno 98 casi. I casi ambigui (sarcasmo, ironia, commenti misti) vengono esclusi dal calcolo o trattati come "neutro". Il confidence score di ogni classificazione viene salvato per permettere review manuale dei casi a bassa confidenza (< 0.85).

---

## Scope

- **Profili:** 4-5 account Instagram pubblici, settore immobiliare italiano
- **Frequenza:** one-time run (scraping singolo, non ricorrente)
- **Volume:** ultimi ~50 post per profilo + tutti i commenti associati
- **Lingua:** italiano (commenti prevalentemente in italiano, con possibile presenza di inglese)
- **Flessibilita:** la pipeline e progettata per supportare angoli di analisi diversi — sentiment della community, estrazione topic, pain point, efficacia dei contenuti — l'obiettivo esatto verra raffinato in corso d'opera

---

## Architettura Pipeline

### Fase 1 — Scraping

**Strumento primario:** [Instaloader](https://instaloader.github.io/) (gratuito, open source)

- Download post (caption, data, like, numero commenti)
- Download commenti per ciascun post
- Salvataggio in formato JSON strutturato

**Fallback:** [Apify Instagram Scraper](https://apify.com/apify/instagram-scraper) in caso di problemi con Instaloader (rate limiting, cambi API). Apify ha un free tier sufficiente per questo volume.

### Fase 2 — Preprocessing

- Pulizia testo: rimozione emoji decorative (mantenendo quelle con valore semantico), menzioni, hashtag non informativi
- Normalizzazione: lowercase, rimozione spazi multipli, gestione caratteri speciali
- Language detection: filtrare commenti non in italiano (usando `langdetect` o simile)
- Deduplicazione: rimozione commenti duplicati o spam
- Filtraggio: esclusione commenti troppo corti (< 3 parole) o che sono solo tag di altri utenti

### Fase 3 — Sentiment Analysis

**Strumento primario:** Claude API (Anthropic)

- Claude gestisce l'italiano in modo eccellente, molto meglio dei modelli sentiment tradizionali
- Output strutturato tramite prompt engineering con schema JSON definito
- Classificazione a 3 livelli: positivo / neutro / negativo
- Confidence score per ogni classificazione (0.0 - 1.0)
- Estrazione topic per ogni commento (lista di keyword/temi)
- Batch processing: invio commenti in gruppi per ottimizzare i costi API

**Prompt strategy:**

- System prompt con contesto sul dominio (real estate italiano)
- Few-shot examples per calibrare il modello
- Output in JSON strutturato per parsing automatico

### Fase 4 — Aggregazione

- Aggregazione per profilo: distribuzione sentiment, topic frequency, engagement medio
- Aggregazione cross-profile: confronto tra influencer, temi comuni, divergenze
- Topic clustering: raggruppamento dei topic estratti in macro-categorie (es. "mutui", "prezzi", "zone", "investimenti")
- Trend analysis: correlazione tra tipo di contenuto e sentiment dei commenti
- Pain point extraction: isolamento dei commenti negativi e clustering dei temi di frustrazione

### Fase 5 — Report

- **HTML dashboard:** pagina statica interattiva con grafici (Chart.js o simile)
  - Distribuzione sentiment per profilo (pie/bar chart)
  - Topic map (word cloud o bar chart)
  - Timeline sentiment (se i dati lo permettono)
  - Tabella commenti notevoli
- **Markdown summary:** report testuale sintetico con finding principali, adatto a condivisione rapida

---

## Struttura Dati

### `influencers.json`

```json
[
  {
    "handle": "nome_profilo",
    "name": "Nome Cognome",
    "followers": 150000,
    "niche": "investimenti immobiliari",
    "profile_url": "https://instagram.com/nome_profilo",
    "is_public": true
  }
]
```

### Raw post data — `data/raw/{handle}/posts.json`

```json
[
  {
    "post_id": "ABC123",
    "shortcode": "CxYz...",
    "caption": "Testo del post...",
    "likes": 1200,
    "comments_count": 85,
    "date": "2025-12-15T10:30:00",
    "media_type": "image",
    "comments": [
      {
        "comment_id": "cm_001",
        "username": "utente1",
        "text": "Testo del commento...",
        "date": "2025-12-15T11:00:00",
        "likes": 3
      }
    ]
  }
]
```

### Processed comment — `data/processed/{handle}/comments.json`

```json
[
  {
    "comment_id": "cm_001",
    "post_id": "ABC123",
    "username": "utente1",
    "text_original": "Testo originale del commento",
    "text_clean": "testo pulito del commento",
    "language": "it",
    "sentiment": "negativo",
    "confidence": 0.94,
    "topics": ["mutui", "tassi di interesse"],
    "is_pain_point": true,
    "pain_point_category": "accessibilita economica"
  }
]
```

### Aggregated results — `data/aggregated/`

```
aggregated/
  per_profile/{handle}_summary.json    # statistiche per profilo
  cross_profile_summary.json           # confronto tra profili
  topic_map.json                       # mappa topic globale
  pain_points.json                     # pain point aggregati
```

---

## Output Atteso

### Report per influencer

- Distribuzione sentiment (% positivo, neutro, negativo)
- Top 10 topic piu discussi nei commenti
- Commenti notevoli: i piu rappresentativi per categoria di sentiment
- Correlazione engagement-sentiment: i post con piu commenti negativi/positivi hanno piu o meno like?

### Report comparativo

- Confronto sentiment tra tutti i profili analizzati
- Topic comuni vs topic specifici per profilo
- Quale influencer genera piu discussione critica? Quale piu consenso?

### Topic map

- Mappa dei temi piu discussi dalla community real estate italiana
- Raggruppamento in macro-categorie: mutui/finanziamenti, prezzi/mercato, zone/citta, investimenti, affitti, burocrazia
- Frequenza e distribuzione per profilo

### Pain point extraction

- Lista dei principali punti di frustrazione/preoccupazione espressi dalla community
- Classificazione per gravita percepita (basata su frequenza e intensita del sentiment)
- Esempi concreti di commenti per ogni pain point

---

## Dipendenze

| Dipendenza | Versione | Scopo | Costo |
|---|---|---|---|
| Python | >= 3.10 | Runtime | Gratuito |
| instaloader | latest | Scraping Instagram | Gratuito |
| anthropic | latest | SDK per Claude API | Gratuito (SDK) |
| langdetect | latest | Rilevamento lingua | Gratuito |
| jinja2 | latest | Template HTML report | Gratuito |
| **Claude API** | claude-3-5-sonnet | Sentiment analysis | ~$0.50-2.00 totali* |

*Stima costi Claude API: ~250 post x ~20 commenti medi = ~5000 commenti. Con batching efficiente, circa 50-100 chiamate API. Costo stimato < $2.00 totali con Sonnet.

**Non servono altri servizi esterni.** Per 4-5 profili il volume e sufficientemente basso da non richiedere database, hosting o infrastruttura aggiuntiva.

---

## Rischi e Mitigazioni

| Rischio | Probabilita | Impatto | Mitigazione |
|---|---|---|---|
| Rate limiting Instagram | Bassa | Medio | Volume molto basso (~250 post). Usare delay tra richieste. Fallback su Apify |
| Accuratezza italiano | Bassa | Alto | Claude gestisce l'italiano molto bene. Validazione manuale su campione di 100 commenti. 98% realistico |
| Profili privati | Bassa | Alto | Verificare che tutti i profili siano pubblici prima di iniziare lo scraping |
| Cambio API Instagram | Bassa | Medio | Instaloader viene aggiornato frequentemente. Apify come alternativa |
| Costi API imprevisti | Molto bassa | Basso | Volume piccolo, costi stimati < $2. Impostare budget cap sull'account Anthropic |
| Commenti in dialetto/slang | Media | Basso | Claude gestisce bene le variazioni linguistiche. I casi ambigui vengono flaggati con bassa confidenza |

---

## Decisioni Aperte

- [ ] Obiettivo esatto dell'analisi (da definire con Alessandro)
- [ ] Lista definitiva dei profili da analizzare
- [ ] Budget massimo accettabile per le chiamate Claude API
- [ ] Livello di dettaglio desiderato nel report finale
- [ ] Formato preferito per la consegna (HTML, PDF, markdown, combinazione)
