# Health Insurance Sentiment Analysis — Mutuelle France

## Obiettivo

Analizzare i commenti di post Instagram nel settore dell'assicurazione sanitaria complementare francese (mutuelle) per estrarre pain point reali dei consumatori, producendo insight azionabili per la creazione di campagne ads Meta efficaci.

**Criteri di successo misurabili:**

- Classificazione sentiment con accuratezza >= 95% su campione di validazione manuale (~50 commenti)
- Estrazione di almeno 5 pain point distinti con volume sufficiente (>= 10 commenti ciascuno)
- Produzione di creative briefs direttamente utilizzabili dal team creativo
- Selezione di 50-100 verbatim rappresentativi e citabili

---

## Scope

- **Post:** Link specifici forniti dall'utente, già selezionati per rilevanza (molto commentati, tematicamente pertinenti)
- **Piattaforma:** Instagram (commenti da post specifici via Apify)
- **Volume stimato:** 10-50 post, fino a 500 commenti per post
- **Lingua:** francese e inglese (scarta tutto il resto)
- **Frequenza:** on-demand — l'utente fornisce link quando li trova, la pipeline processa
- **Modalità test:** prima run al 50% dei volumi per validare la pipeline, poi run completa

---

## Architettura Pipeline

### Fase 1 — Scraping commenti (Apify)

**Strumento:** Apify API — actor `apify/instagram-comment-scraper`

Questo actor è specializzato nell'estrazione di commenti da post Instagram specifici. Accetta direttamente URL di post/reel e restituisce tutti i commenti con risposte nested, username, timestamp e likes.

**Costo:** ~$2.30 per 1.000 commenti. Free tier: $5/mese di crediti (~2.100 commenti gratis).

**Input:** `posts.json` — lista di URL Instagram con metadati (account, topic hint)

**Logica:**
- Legge `posts.json`, itera su ogni URL
- Controlla se il post è già stato scrappato (file esistente in `raw_data/`)
- Lancia `apify/instagram-comment-scraper` con l'URL del post
- Salva il risultato in `raw_data/{postid}_{YYYYMMDD}.json`
- Max 500 commenti per post
- Se un post fallisce: logga errore, continua con il successivo

**Fallback:** Se Apify fallisce su un post specifico (rate limit, post rimosso), il post viene marcato come `failed` nel registro e l'utente viene notificato.

### Fase 2 — Cleaning

**Input:** tutti i JSON in `raw_data/`
**Output:** `processed_data/cleaned_comments.csv`

Pipeline di pulizia:

| Step | Operazione | Dettaglio |
|------|-----------|-----------|
| 1 | Language detection | `langdetect` — tieni solo `fr`,`en` |
| 2 | Filtro lunghezza | Scarta commenti < 5 parole |
| 3 | Filtro emoji-only | Scarta commenti composti solo da emoji |
| 4 | Filtro spam | Link esterni, pattern ripetuti, promo ("suivez-moi", "lien dans ma bio", "DM pour info") |
| 5 | Deduplicazione | Testo identico (case-insensitive, post-pulizia) |
| 6 | Enrichment | Aggiungi: `post_url`, `source_account`, `scraped_date` |

**Schema output CSV:**

| Colonna | Tipo | Descrizione |
|---------|------|-------------|
| `comment_id` | string | ID univoco generato |
| `post_url` | string | URL del post Instagram |
| `source_account` | string | Handle del profilo Instagram |
| `text_original` | string | Testo originale del commento |
| `text_clean` | string | Testo dopo pulizia |
| `word_count` | int | Numero parole del testo pulito |
| `scraped_date` | date | Data dello scraping |

### Fase 3 — Sentiment Analysis & Classificazione (Claude Code)

**Esecuzione:** direttamente in conversazione Claude Code (nessuna API key necessaria)

**Metodo:** Claude Code legge il CSV pulito e classifica i commenti in batch

**Per ogni commento, il modello produce:**

| Campo | Tipo | Valori |
|-------|------|--------|
| `sentiment` | string | `positivo` / `negativo` / `neutro` / `misto` |
| `tema` | string | Uno dei 10 temi codificati (vedi sotto) |
| `sottotema` | string | Descrizione libera più specifica |
| `pain_point` | string/null | Descrizione sintetica del problema (null se positivo/neutro senza lamentela) |
| `intensita_emotiva` | int | 1-5 (1=lieve, 5=rabbia forte) |
| `verbatim_notevole` | bool | true se rappresentativo e citabile |
| `usabile_in_ads` | bool | true se può ispirare direttamente un copy ads |

**Tassonomia temi:**

| Codice | Descrizione | Keyword/pattern tipici |
|--------|-------------|----------------------|
| `PRIX` | Costo premio, affordability, aumenti | cher, augmentation, prix, cotisation, trop cher |
| `REMBOURSEMENT` | Rimborsi lenti/rifiutati/parziali | remboursement, refusé, délai, reste à charge |
| `SERVICE_CLIENT` | Contatto, tempi, operatori | service client, attente, téléphone, réponse |
| `COUVERTURE` | Lacune copertura, esclusioni | couverture, non pris en charge, exclusion, plafond |
| `ADMINISTRATIVE` | Complessità pratiche, documenti | papiers, dossier, formulaire, compliqué |
| `DIGITAL` | App, portale, UX digitale | application, site, espace client, bug |
| `MEDECIN` | Accesso medici, rete, specialisti | médecin, spécialiste, conventionné, réseau |
| `RESILIATION` | Disdetta, rinnovo, vincoli | résiliation, résilier, engagement, renouvellement |
| `TRANSPARENCE` | Info poco chiare, condizioni nascoste | conditions, petites lignes, caché, surprise |
| `AUTRE` | Tutto ciò che non rientra sopra | — |

**Prompt strategy:**
- System prompt con contesto sul mercato mutuelle francese
- Istruzioni esplicite per ogni campo con criteri di classificazione
- Few-shot examples che coprono tutti i sentiment e i temi principali
- Output JSON strutturato

**Gestione casi particolari:**
- Commenti sarcastici: sentiment = opposto del letterale, intensità basata sul tono reale
- Commenti misti (lode + lamentela): sentiment = `misto`, pain_point = la parte negativa
- Commenti molto brevi ("nul", "scandaleux"): classificabili, intensità 3-4
- Commenti con esperienza personale dettagliata: `verbatim_notevole: true` quasi sempre

### Fase 4 — Report & Creative Briefs

**Input:** `processed_data/analyzed_comments.csv`
**Output:** 3 file in `insights/`

#### 4a. `pain_points_summary.md`

- Executive summary (max 5 righe)
- Top 10 pain point per frequenza × intensità media
- Per ognuno: volume, intensità media, 2-3 verbatim
- Trend notevoli per account
- Scritto in italiano, verbatim in francese

#### 4b. `verbatim_selection.csv`

- 50-100 verbatim con `verbatim_notevole: true`
- Colonne: testo originale (FR), tema, sentiment, intensità, post_url, usabile_in_ads
- Ordinati per intensità decrescente

#### 4c. `creative_briefs.md`

- Un brief per ognuno dei top 5 pain point
- Ogni brief contiene: volume, intensità, insight chiave, angolo creativo, 2-3 headline proposte, verbatim di riferimento, formato ad consigliato
- Scritto in italiano, headline in francese

---

## Struttura Dati

### `posts.json` — Input

```json
{
  "posts": [
    {
      "url": "https://www.instagram.com/p/ABC123/",
      "source_account": "macsf_officiel",
      "topic_hint": "post su rimborsi - molto commentato",
      "added_date": "2025-01-15"
    }
  ]
}
```

### Raw data — `raw_data/{postid}_{YYYYMMDD}.json`

```json
{
  "post_url": "https://www.instagram.com/p/ABC123/",
  "source_account": "macsf_officiel",
  "scraped_at": "2026-03-24T14:30:00Z",
  "comments_count": 156,
  "comments": [
    {
      "id": "comment_001",
      "text": "Franchement leur remboursement c'est une blague...",
      "username": "user123",
      "timestamp": "2025-01-10T09:30:00Z",
      "likes": 12
    }
  ]
}
```

### Cleaned — `processed_data/cleaned_comments.csv`

Vedi schema in Fase 2.

### Analyzed — `processed_data/analyzed_comments.csv`

Schema = cleaned + campi sentiment/tema/sottotema/pain_point/intensita_emotiva/verbatim_notevole/usabile_in_ads

### Registry — `processed_data/registry.json`

```json
{
  "processed_files": [
    {
      "filename": "ABC123_20260324.json",
      "post_url": "https://www.instagram.com/p/ABC123/",
      "comments_scraped": 156,
      "comments_after_cleaning": 98,
      "comments_analyzed": 98,
      "processed_date": "2026-03-24"
    }
  ]
}
```

---

## Dipendenze

| Dipendenza | Scopo | Costo |
|---|---|---|
| Python >= 3.10 | Runtime | Gratuito |
| `apify-client` | SDK per Apify API | Gratuito (SDK) |
| — | — | L'analisi sentiment gira in Claude Code, nessun SDK necessario |
| `langdetect` | Rilevamento lingua | Gratuito |
| `pandas` | Manipolazione dati | Gratuito |
| `python-dotenv` | Gestione .env | Gratuito |
| **Apify** (`apify/instagram-comment-scraper`) | Scraping commenti Instagram | ~$2.30/1K commenti, free tier $5/mese |
| **Claude Code Max** | Sentiment analysis (in conversazione) | Incluso nel piano |

---

## Stima Costi API (per run completa)

### Ipotesi: 30 post × 200 commenti medi = 6.000 commenti

**Dopo cleaning (~70% retention):** ~4.200 commenti da analizzare

**Claude Code Max:**
- L'analisi sentiment viene eseguita direttamente in conversazione da Claude Code
- Nessun costo API aggiuntivo — incluso nel piano Max

**Apify (`apify/instagram-comment-scraper`):**
- ~$2.30 per 1.000 commenti
- 6.000 commenti scrappati = ~$13.80
- Free tier: $5/mese = ~2.100 commenti gratis (sufficiente per test run)

**Costo totale stimato per run completa: ~$13.80 (solo Apify)**
**Costo test (50% volumi, ~3.000 commenti): ~$6.90 oppure gratis col free tier se < 2.100**

---

## Rischi e Mitigazioni

| Rischio | Probabilità | Impatto | Mitigazione |
|---|---|---|---|
| Post rimosso/privato | Media | Basso | Logga e salta, notifica utente |
| Rate limit Apify | Bassa | Medio | Sleep tra richieste, free tier per test |
| Commenti in altre lingue | Media | Basso | `langdetect` filtra automaticamente. Accettabile se < 5% passa |
| Sarcasmo/ironia francese | Media | Medio | Prompt con istruzioni esplicite per sarcasmo. Confidence bassa → review manuale |
| Distribuzione sentiment sbilanciata | Bassa | Medio | Sanity check dopo primi 5 batch. Se > 80% stesso sentiment → rivedere prompt |
| Commenti in argot/verlan | Bassa | Basso | Claude gestisce bene il francese colloquiale |

---

## Test Run (50% volumi)

### Obiettivo

Validare che la pipeline produce output coerenti e utili prima della run completa.

### Setup test

- Seleziona il 50% dei post da `posts.json` (distribuzione bilanciata per account)
- Esegui tutto il workflow: scraping → cleaning → analysis → report
- Il 50% è sufficiente per validare: i top pain point e la distribuzione sentiment non cambiano significativamente

### Checklist post-test

- [ ] I file raw si generano correttamente per ogni post
- [ ] Il tasso di retention dopo cleaning è 60-80%
- [ ] La distribuzione sentiment è plausibile (non > 80% su un solo valore)
- [ ] I temi assegnati sono coerenti con i testi
- [ ] I verbatim selezionati sono effettivamente rappresentativi
- [ ] I creative briefs sono azionabili (un copywriter li capisce senza contesto aggiuntivo)
- [ ] I costi API sono in linea con le stime

### Cosa aggiustare dopo il test

- Prompt: se il sentiment è sbilanciato o i temi sono imprecisi
- Tassonomia temi: se servono temi aggiuntivi o split di temi troppo ampi
- Filtri cleaning: se passa troppo spam o si perdono commenti validi
- Soglia verbatim: se ne seleziona troppi o troppo pochi
