---
name: scraper
description: "Scraping commenti da post Instagram via Apify (apify/instagram-comment-scraper). Input: posts.json con URL specifici. Output: JSON per post in raw_data/. Attivare quando l'utente fornisce link a post Instagram o dice 'scrapa', 'raccogli commenti', 'aggiungi questi link'."
---

# Instagram Comment Scraper

Raccoglie commenti da post Instagram specifici usando `apify/instagram-comment-scraper`, producendo file JSON strutturati pronti per la fase di cleaning.

## Intent

- **Obiettivo:** scrapare tutti i commenti (max 500 per post) da URL specifici forniti dall'utente, salvandoli come JSON strutturati in `raw_data/`
- **Ottimizza per:** completezza dei commenti raccolti > velocità
- **Sacrifica:** velocità — meglio rispettare i rate limit che perdere dati
- **Successo:** ogni post in `posts.json` ha il suo JSON in `raw_data/`, con >= 90% dei commenti disponibili effettivamente raccolti
- **Fallimento:** file JSON mancanti senza log che spieghi il perché, o dati incompleti senza notifica

## Gotchas
- **Free tier Apify esaurito a meta scraping**: non c'e warning preventivo. Il job fallisce silenziosamente. Controllare i crediti residui PRIMA di lanciare batch grandi.
- **Post con commenti disabilitati**: Apify restituisce lista vuota, non errore. Il file JSON avra `comments: []` — distinguerlo da un vero fallimento nel log.
- **Shortcode ambigui**: URL con `/reel/` vs `/p/` hanno shortcode nello stesso formato ma sono contenuti diversi. Accettare entrambi ma loggare il tipo.
- **Rate limit silenzioso**: Apify puo rallentare senza restituire 429. Se i risultati per post scendono improvvisamente sotto il 50% della media, probabilmente e throttling.

## Runtime Rules

1. Leggere SEMPRE da `posts.json` — mai hardcodare URL
2. Controllare `raw_data/` prima di scrapare: se il file esiste già, saltare (no duplicati)
3. Ogni errore viene loggato ma non interrompe l'esecuzione — si salta e si continua
4. Output solo in `raw_data/` — naming: `{postid}_{YYYYMMDD}.json`
5. Max 500 commenti per post — se ce ne sono di più, tronca
6. API keys caricate da `.env` via `python-dotenv` — mai hardcoded
7. Sleep tra richieste Apify per rispettare rate limit
8. Log di sessione in `logs/session_{YYYYMMDD}.log`

## Test Prompt

### Test 1 — Esecuzione standard
Input: `posts.json` con 3 URL Instagram.
Comportamento atteso: produce 3 file JSON in `raw_data/`. Il log finale riporta commenti raccolti per post, errori, tempo totale.

### Test 2 — Post già scrappato
Input: `posts.json` con 2 URL, di cui 1 già presente in `raw_data/`.
Comportamento atteso: scrapa solo il post mancante. Log: "Post {url} già scrappato — saltato".

### Test 3 — Post non raggiungibile
Input: `posts.json` con 1 URL valido e 1 URL di post rimosso/privato.
Comportamento atteso: il post non raggiungibile viene loggato come errore, l'altro viene scrappato normalmente.

## Input

### File richiesto: `posts.json`

```json
{
  "posts": [
    {
      "url": "https://www.instagram.com/p/ABC123/",
      "source_account": "macsf_officiel",
      "topic_hint": "post su rimborsi",
      "added_date": "2025-01-15"
    }
  ]
}
```

Se il file non esiste o è malformato: errore specifico e stop.
Se un URL è vuoto o nullo: saltare e loggare warning.
L'URL deve essere un link Instagram valido (`instagram.com/p/` o `instagram.com/reel/`).

## Workflow

### Step 1 — Setup e validazione

1. Caricare API keys da `.env` (`APIFY_TOKEN`)
2. Leggere e validare `posts.json`
3. Creare `raw_data/` e `logs/` se non esistono
4. Caricare la lista dei file già presenti in `raw_data/` per evitare duplicati
5. Inizializzare il log con timestamp di avvio

### Step 2 — Per ogni post

1. Estrarre `postid` (shortcode) dall'URL Instagram
2. Costruire il nome file atteso: `{postid}_{YYYYMMDD}.json`
3. Se il file esiste già in `raw_data/` → log "già scrappato" → prossimo post
4. Lanciare `apify/instagram-comment-scraper` con parametri:
   - URL del post
   - Max risultati: 500
   - Solo commenti (no metadata pesanti)
5. Attendere il completamento dell'actor
6. Salvare il risultato in `raw_data/{postid}_{YYYYMMDD}.json`
8. Sleep 2-5 secondi prima del prossimo post

### Step 3 — Log finale

```
=== SCRAPING COMPLETATO ===
Tempo totale: X min Y sec
Post processati: N/M
  - ABC123: 234 commenti
  - DEF456: 89 commenti
  - GHI789: GIÀ SCRAPPATO — saltato
  - JKL012: ERRORE — post non raggiungibile
Errori: K (dettagli nel log)
Output: raw_data/
```

### Step 4 — Validazione output

Per ogni file JSON generato:
1. Verificare che sia un JSON valido
2. Verificare che contenga il campo `comments` con almeno 1 elemento
3. Verificare che ogni commento abbia `text` e `id`
4. Se un file ha 0 commenti: loggare warning

## Output

### File: `raw_data/{postid}_{YYYYMMDD}.json`

```json
{
  "post_url": "https://www.instagram.com/p/ABC123/",
  "source_account": "macsf_officiel",
  "scraped_at": "2026-03-24T14:30:00Z",
  "comments_count": 234,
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

## Error Handling

| Errore | Azione |
|--------|--------|
| `posts.json` non trovato | Errore critico — stop |
| `APIFY_TOKEN` mancante in `.env` | Errore critico — stop |
| Post non raggiungibile (rimosso/privato) | Log warning, saltare, continuare |
| Timeout Apify | Retry 1x dopo 30 sec, poi saltare |
| Rate limit Apify | Pausa 60 sec, retry 1x |
| JSON write fallisce | Errore critico — stop |
| URL malformato in `posts.json` | Log warning, saltare |

## Failure Modes

1. **Free tier Apify esaurito** — Notificare l'utente con messaggio chiaro. Suggerire di aspettare il reset mensile o passare a piano a pagamento
2. **Post con migliaia di commenti** — Il cap a 500 limita il volume. I commenti più recenti hanno priorità
3. **Cambio API Apify** — Pinnare la versione dell'actor in `requirements.txt`
4. **Post Instagram con commenti disabilitati** — Apify restituisce lista vuota, non errore. Il file JSON avrà `comments: []`

## Dipendenze

```bash
pip install apify-client python-dotenv
```

## QA Gates

- Ogni file `raw_data/*.json` è un JSON valido e parsabile
- Ogni commento ha almeno `id` e `text`
- Il log finale riporta numeri coerenti
- Nessun file con 0 commenti senza warning nel log
- Nessun post duplicato in `raw_data/`
