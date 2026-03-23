---
name: ig-scraper
description: "Scraping profili Instagram di influencer immobiliari italiani con Instaloader. Raccoglie ultimi ~50 post + fino a 100 top comment per post da profili pubblici. Output JSON in data/raw/. Attivare quando Alessandro chiede 'scrapa Instagram', 'raccogli dati IG', 'avvia scraping influencer'."
---

# IG Scraper

Raccoglie post e commenti da profili Instagram pubblici di influencer immobiliari italiani usando Instaloader, producendo file JSON strutturati pronti per la fase di sentiment analysis.

## Intent
- Obiettivo: raccogliere dati completi (post + commenti) da 4-5 profili pubblici IG in un'unica esecuzione, con zero intervento manuale dopo l'avvio
- Ottimizza per: completezza dei dati raccolti > velocita di esecuzione
- Sacrifica: velocita — il rate limiting rallenta il processo, ma protegge da ban IP
- Successo: ogni profilo ha il suo JSON in `data/raw/`, con >= 90% dei post e commenti disponibili effettivamente raccolti
- Fallimento: file JSON mancanti, dati incompleti senza log che spieghino il perche, o ban IP di Instagram

## Runtime Rules
- Solo profili pubblici — se un profilo e privato, loggare e saltare. MAI tentare login o autenticazione
- Pausa obbligatoria tra profili: 30-60 secondi (random)
- Pausa obbligatoria tra post (per scraping commenti): 2-5 secondi (random)
- MAI hardcodare gli handle nel codice — leggere sempre da `influencers.json`
- Ogni errore viene loggato ma non interrompe l'esecuzione — si salta e si continua
- Output solo in `data/raw/` — mai sovrascrivere file esistenti senza suffisso timestamp
- Instaloader come unica dipendenza per lo scraping — niente API non ufficiali o tool a pagamento

## Test Prompt

### Test 1 — Esecuzione standard
Input: `influencers.json` con 2 handle di profili pubblici noti.
Comportamento atteso: produce 2 file JSON in `data/raw/`, ciascuno con ~50 post e commenti. Il log finale riporta post raccolti, commenti raccolti, errori, tempo totale.

### Test 2 — Profilo privato nel mix
Input: `influencers.json` con 3 handle, di cui 1 privato.
Comportamento atteso: il profilo privato viene skippato con log esplicito "Profilo @handle e privato, saltato". Gli altri 2 vengono scrappati normalmente.

### Test 3 — Post senza commenti
Input: profilo con post che hanno 0 commenti.
Comportamento atteso: il campo `comments` nel JSON e un array vuoto `[]`, non un errore. Il conteggio nel log riflette 0 commenti per quel post.

## Input

### File richiesto: `influencers.json`
Posizione: root del progetto (`personal/projects/ig-sentiment/influencers.json`)

```json
{
  "influencers": [
    {
      "handle": "nome_handle",
      "category": "real_estate",
      "note": "descrizione opzionale"
    }
  ]
}
```

Se il file non esiste o e malformato: stampare errore specifico e fermarsi.
Se un handle nel file e vuoto o nullo: saltarlo e loggare warning.

## Workflow

### Step 1 — Setup e validazione
1. Verificare che Instaloader sia installato (`pip install instaloader`)
2. Leggere e validare `influencers.json`
3. Creare la directory `data/raw/` se non esiste
4. Inizializzare il log con timestamp di avvio

### Step 2 — Per ogni profilo
1. Caricare il profilo con `instaloader.Profile.from_username()`
2. Verificare che `profile.is_private == False`
   - Se privato → loggare "Profilo @{handle} e privato — saltato" → passare al prossimo
3. Raccogliere gli ultimi ~50 post iterando su `profile.get_posts()`
4. Per ogni post, estrarre:
   - `shortcode`, `caption`, `likes`, `comments_count`, `date` (ISO 8601), `media_type` (image/video/carousel), `url`
5. Per ogni post con `comments_count > 0`: raccogliere fino a 100 top comment
   - Per ogni commento: `text`, `likes`, `date` (ISO 8601), `username`
   - Pausa 2-5 sec (random) tra un post e l'altro per lo scraping commenti
6. Salvare il JSON del profilo in `data/raw/{handle}.json`
7. Pausa 30-60 sec (random) prima del prossimo profilo

### Step 3 — Log finale
Stampare un riepilogo strutturato:

```
=== SCRAPING COMPLETATO ===
Tempo totale: X min Y sec
Profili processati: N/M
  - @handle1: 48 post, 2340 commenti
  - @handle2: 50 post, 4102 commenti
  - @handle3: PRIVATO — saltato
Errori: K (dettagli nel log)
Output: data/raw/
```

### Step 4 — Validazione output
Per ogni file JSON generato:
1. Verificare che il file sia un JSON valido (parsabile)
2. Contare i post: se < 10 e il profilo ne ha di piu, loggare warning
3. Verificare che ogni post abbia tutti i campi richiesti (no `null` su `shortcode`, `date`)
4. Contare il totale commenti vs `comments_count` dichiarato — segnalare discrepanze > 20%

## Output

### File: `data/raw/{handle}.json`

Un file per ogni profilo scrappato con successo.

```json
{
  "handle": "nome_handle",
  "scraped_at": "2026-03-23T14:30:00Z",
  "profile": {
    "followers": 125000,
    "following": 890,
    "posts_count": 340,
    "bio": "testo bio"
  },
  "posts_count": 50,
  "posts": [
    {
      "shortcode": "ABC123xyz",
      "caption": "testo del post...",
      "likes": 1234,
      "comments_count": 56,
      "date": "2026-03-15T10:30:00Z",
      "media_type": "image",
      "url": "https://www.instagram.com/p/ABC123xyz/",
      "comments": [
        {
          "text": "testo commento",
          "likes": 12,
          "date": "2026-03-15T11:00:00Z",
          "username": "utente123"
        }
      ]
    }
  ]
}
```

## Rate Limiting
- Tra profili: `time.sleep(random.uniform(30, 60))`
- Tra post (scraping commenti): `time.sleep(random.uniform(2, 5))`
- Se Instaloader solleva `ConnectionException` o `TooManyRequestsException`: pausa di 120 sec, poi retry 1 volta. Se fallisce ancora, loggare e saltare

## Error Handling
| Errore | Azione |
|--------|--------|
| Profilo non trovato (404) | Loggare warning, saltare al prossimo profilo |
| Profilo privato | Loggare "privato", saltare |
| Timeout su singolo post | Loggare, saltare il post, continuare |
| `TooManyRequestsException` | Pausa 120 sec → retry 1x → se fallisce, loggare e saltare |
| `ConnectionException` generica | Pausa 120 sec → retry 1x → se fallisce, loggare e saltare |
| JSON write fallisce | Errore critico — stampare e fermarsi |
| `influencers.json` non trovato | Errore critico — stampare e fermarsi |

## Failure Modes
1. **Ban IP temporaneo** — Instagram blocca richieste eccessive. Mitigazione: rate limiting aggressivo, nessun login, sessione anonima. Se succede: interrompere, aspettare 1-2 ore, riprovare con pause piu lunghe
2. **Cambio struttura Instaloader** — La libreria puo rompersi con aggiornamenti Instagram. Mitigazione: pinnare la versione in requirements.txt, testare prima su 1 profilo
3. **Profilo diventa privato durante lo scraping** — Mitigazione: gestito nel check Step 2.2, i dati parziali gia raccolti vengono comunque salvati
4. **Post con migliaia di commenti** — Il cap a 100 commenti per post evita tempi infiniti. Instaloader restituisce i commenti in ordine cronologico, non per like — il "top" e approssimato
5. **Caption vuote o emoji-only** — Non e un errore: salvare il campo cosi com'e. La fase di sentiment analysis gestira questi casi

## Dipendenze

```bash
pip install instaloader
```

## QA Gates
- Ogni file `data/raw/{handle}.json` e un JSON valido e parsabile
- Ogni post ha tutti i campi obbligatori (`shortcode`, `caption`, `likes`, `comments_count`, `date`, `media_type`)
- Il log finale riporta numeri coerenti (post scrappati = post nel JSON)
- Nessun file JSON vuoto o con 0 post (a meno che il profilo non abbia effettivamente 0 post)
- Discrepanza commenti raccolti vs `comments_count` dichiarato < 20% (loggare se superiore)

---

*v0.1 — Questa skill ha bisogno di 3-5 usi reali prima di stabilizzarsi. Dopo ogni uso: cosa ha funzionato, cosa si e rotto, cosa era ambiguo. Aggiornare solo con evidenze.*
