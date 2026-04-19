# SPEC.md — Pipeline Recensioni & Sentiment

## Intent

Pipeline deterministica: input = lista fornitori + keyword → output = pagine WP SEO con 20+ commenti reali + cluster H2 + sentiment.

Fase 1 (attuale): **solo scraping + cleaning**. Fermata prima di clustering/sentiment.
Fase 2: cluster + sentiment + render.

## Decisioni chiave (2026-04-19)

| Decisione | Valore | Motivazione |
|---|---|---|
| Fornitori POC | Enel, Plenitude, Iren | Big 3 mercato italiano, volume commenti sufficiente atteso |
| Piattaforme | **Solo 5 social**: Reddit, YouTube, X, Facebook, Instagram | Pagina focalizzata su recensioni social. NO Trustpilot/Google Reviews/forum (scelta Alessandro 2026-04-19) |
| Lingua | IT only | Target pagina italiana |
| Finestra temporale | 2 anni (cutoff 2024-04-19) | Bilanciamento freschezza + volume |
| Stack Reddit | **PRAW** (API ufficiale, GRATIS) | 100 req/min OAuth, no Apify |
| Stack YouTube | **Google YouTube Data API v3** (GRATIS) | 10k unit/day, `commentThreads.list` = 1 unit → 10k commenti/day |
| Stack X/IG/FB | **Apify free tier** ($5/mese, ~$2 stimati POC) | Attori dedicati, no API ufficiali accessibili gratis |
| Min commenti/fornitore | 20 (soft floor) | Se irraggiungibile → integrazione manuale Alessandro |
| Clustering | LLM zero-shot (Claude) dopo scraping completo | Decisione confermata 2026-04-19, affinamento post-POC |
| Update cadenza | One-shot Fase 1 | Semplifica scope iniziale |
| Render | WordPress Gutenberg ppn blocks | Stack standard Papernest |

## Stack per piattaforma (definitivo)

| Piattaforma | Stack | Costo | Credentials env |
|---|---|---|---|
| Reddit | `praw` Python lib + OAuth app | $0 | `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, `REDDIT_USER_AGENT` |
| YouTube | `google-api-python-client` + API key | $0 (10k unit/day) | `YOUTUBE_API_KEY` |
| X (Twitter) | Apify actor `apidojo/twitter-scraper-lite` o simile | ~$0.25/1000 tweet | `APIFY_TOKEN` |
| Instagram | Apify actor `apify/instagram-comment-scraper` | ~$2/1000 commenti | `APIFY_TOKEN` |
| Facebook | Apify actor `apify/facebook-comments-scraper` | ~$2/1000 commenti | `APIFY_TOKEN` |

Costo totale stimato POC (3 fornitori × ~500 commenti social totali): **< $2**. Dentro free tier Apify $5/mese.

## Gotchas

| # | Problema | Mitigazione |
|---|---|---|
| G1 | Apify IG/FB actor lento (minuti/richiesta) | Run notturni, timeout generoso (300s+) |
| G2 | Entità "Enel" ambigua | Query esclude `-"Enel X" -"Enel Green Power"` |
| G3 | Commenti inglesi contaminano | `langdetect` con confidence > 0.9, scarta dubbi |
| G4 | Dedup debole | Normalize text (lowercase, strip punct) + dedup su `(normalized_text, author)` |
| G5 | Spam con link | Flag `has_external_link` + pattern regex noti (bit.ly, t.me, onlyfans) |
| G6 | Date mancanti | Se `date == null` → scarta commento (non valutabile vs cutoff) |
| G7 | Testi cortissimi ("+1", "sì") | Min length 20 char dopo strip |
| G8 | Fornitori piccoli con <20 commenti | Fase 1 solo big 3, strategia fornitori piccoli in Fase futura |
| G9 | Reddit OAuth rate limit 100/min | PRAW gestisce auto sleep, ma batch di 20 thread max per keyword |
| G10 | YouTube quota reset UTC midnight | Se exhaust quota, wait 24h. Batch 1000 commenti/keyword max |
| G11 | X scraper Apify blocca `#` hashtag | Usare query testuali senza `#`, parsing post-scrape |
| G12 | IG/FB commenti nested (reply a reply) | Scrapare solo top-level commenti Fase 1, reply in Fase 2 |

## Input per-step

### Step 01-05 (scraper per piattaforma)

**Input**: `config.json`
**Output**: `raw_data/{supplier}/{platform}.json` (array oggetti grezzi)

Schema raw (platform-specific, normalizzato in step 06):
```json
[
  {
    "raw_id": "...",
    "raw_text": "...",
    "raw_author": "...",
    "raw_date": "...",
    "raw_url": "...",
    "raw_context": {...}
  }
]
```

### Step 06 (clean)

**Input**: tutti i `raw_data/{supplier}/*.json`
**Output**: `processed_data/{supplier}/cleaned.json` (schema normalizzato — vedi CLAUDE.md)
**Actions**:
1. Merge piattaforme per supplier
2. Normalize schema
3. Lang detect + filter IT
4. Cutoff date check
5. Length filter (20-2000 char)
6. Dedup
7. Flag profanity/spam
8. Scrivi `processed_data/SUMMARY.md`

## Ordine esecuzione Fase 1

```
01_scrape_reddit.py      (PRAW, gratis)          → raw_data/{supplier}/reddit.json
02_scrape_youtube.py     (YT API, gratis)        → raw_data/{supplier}/youtube.json
─── Gate A: check SUMMARY parziale ───
Se già >20 commenti/fornitore → skip Apify, procedi a 06_clean
Se gap → continua con Apify:
03_scrape_x.py           (Apify)                 → raw_data/{supplier}/x.json
04_scrape_facebook.py    (Apify)                 → raw_data/{supplier}/facebook.json
05_scrape_instagram.py   (Apify)                 → raw_data/{supplier}/instagram.json
─── Gate B: check SUMMARY finale ───
06_clean.py              → processed_data/{supplier}/cleaned.json + SUMMARY.md
```

**Gate A** (opzionale, risparmia $ Apify): dopo Reddit+YouTube, se tutti i fornitori hanno già >20 commenti, fermati. Apify come backup se gap.

## Gap strategy (quando <20 commenti)

Soglia in `config.json` (campo `min_comments_per_supplier`, default 20).

Se dopo step 06 un fornitore ha `N < min`:
1. **Retry** con keyword estese (sinonimi, colloquiali, nome+regione)
2. **Estendi finestra** a 3 anni (solo per quel fornitore)
3. **Alessandro integra a mano** i commenti mancanti (editor JSON manuale)

Tracciare in `processed_data/SUMMARY.md` il path scelto.

## Test Prompt (sanity check pipeline)

Prima di eseguire pipeline completa, smoke test:
```bash
# Solo 1 fornitore, 1 piattaforma, limit 10 commenti
python3 scripts/01_scrape_reddit.py --supplier enel --limit 10
```
Verifica:
- OAuth/API key funziona
- Output JSON ben formato
- Date parsable
- No crash su edge case (commento vuoto, autore `[deleted]`)

## Output Contract — SUMMARY.md

Formato markdown, generato da step 06:

```markdown
# Pipeline summary — YYYY-MM-DD HH:MM

## Per fornitore

| Fornitore | Reddit | YouTube | X | Facebook | Instagram | Totale | Min? |
|---|---|---|---|---|---|---|---|
| Enel | 45 | 32 | 12 | 28 | 18 | 135 | ✅ |
| Plenitude | ... | ... | ... | ... | ... | ... | ✅ |
| Iren | 8 | 5 | 2 | 3 | 1 | 19 | ❌ |

## Gap

- **Iren**: 19/20 (manca 1). Azione: retry con keyword estese.

## Flag

- 3 commenti con profanity (flaggati, non eliminati)
- 7 commenti con external link (scartati)
- 12 commenti non-IT (scartati)
- 5 commenti fuori cutoff data (scartati)

## Costo run

- Reddit: $0 (PRAW)
- YouTube: $0 (10k quota)
- X: $0.XX (N tweet × $0.25/1000)
- IG: $0.XX
- FB: $0.XX
- **Totale**: $X.XX / $5 free tier Apify
```

## QA Gates

**Gate A** (dopo 01+02): se già >20/fornitore, skip Apify. Risparmia budget.
**Gate 1** (dopo step 06): Alessandro rivede `SUMMARY.md`, decide se procedere con Fase 2 o ripetere scraping.
**Gate 2** (prima di Fase 2): conferma esplicita per cluster + sentiment (tocca API Claude, costo token reale).
**Gate 3** (prima di render WP): review HTML generato (skill `ppn-design-system`).

## Credentials setup (prima volta)

### Reddit (PRAW)
1. Vai su https://www.reddit.com/prefs/apps
2. "Create another app" → tipo "script"
3. Nome: `papernest-recensioni`, redirect: `http://localhost:8080`
4. Copia `client_id` (sotto il nome app) e `client_secret`
5. In `.env`:
   ```
   REDDIT_CLIENT_ID=xxxxx
   REDDIT_CLIENT_SECRET=xxxxx
   REDDIT_USER_AGENT=papernest-recensioni/1.0 by /u/{username}
   ```

### YouTube Data API
1. Vai su https://console.cloud.google.com/
2. Crea progetto o usa esistente
3. "APIs & Services" → "Enable APIs" → cerca "YouTube Data API v3" → Enable
4. "Credentials" → "Create credentials" → "API key"
5. Restringi key a YouTube Data API v3
6. In `.env`: `YOUTUBE_API_KEY=AIzaXXX`

### Apify (già esistente)
Copia da `work/sentiment-energia/.env` → stesso `APIFY_TOKEN` riusabile.

## Domande aperte / da decidere

- [ ] **Apify actor IG/FB** — scegliere attore specifico dopo smoke test (verificare costi reali post-run)
- [ ] **Sentiment granularity** — 3 livelli (pos/neg/neu) o 5 (incluso intensità)? Decisione Fase 2.
- [ ] **URL pagine WP** — slug: `/recensioni-enel/`, `/opinioni-enel/`, altro? Decisione con team SEO (Alessandro + colleghi).
- [ ] **Attribution commenti** — citare utente (username Reddit) o anonimizzare? Rischio privacy vs trasparenza SEO. Chiedere compliance.
- [ ] **Template pagina** — Alessandro lavora su carta con colleghi in parallelo. Deliverable wireframe prima di step 09 (render).

## Next action (quando Alessandro riprende)

1. Setup credentials Reddit + YouTube (sezione sopra)
2. Scrivere `scripts/01_scrape_reddit.py` (PRAW, ~80 righe — adattare pattern da `sentiment-energia` MA usando PRAW non Apify)
3. Smoke test: `python3 scripts/01_scrape_reddit.py --supplier enel --limit 10`
4. Se OK, scalare a 3 fornitori × keyword config
5. Replicare per YouTube
6. Gate A check → decidi se Apify serve
