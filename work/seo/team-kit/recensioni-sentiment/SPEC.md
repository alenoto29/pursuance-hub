# SPEC.md — Pipeline Recensioni & Sentiment

## Intent

Pipeline deterministica: input = lista fornitori + keyword → output = recensioni QA-passed accumulate in **`MAIN SCRAPING RECENSIONI.xlsx`** (gold standard), poi cluster + sentiment + pagine WP SEO.

**Fase 1** (cleaning chiuso 2026-04-22, **QA + append in corso** 2026-04-29): Enel/Plenitude/Iren. cleaned.json prodotti (154/234/37). Sheet MAIN ENEL/ENI/IREN da creare post-QA umana (counts attualmente hardcoded 127/127/25 = numeri pre-pulizia).
**Fase 2** (CHIUSA — 2026-04-29): 9 fornitori nuovi (Sorgenia, Edison, Acea, A2A, Hera, Estra, Illumia, Dolomiti, Octopus) scraperati + QA-passed + appended a MAIN. Risultato post-QA: 33 nuove righe (su 257 candidate, ~13% pass rate).
**Fase 3** (futura): cluster H2 + sentiment per-fornitore + render WP.

## Gold standard — MAIN xlsx

Path: `work/seo/recensioni-sentiment/MAIN SCRAPING RECENSIONI.xlsx`. Vedi CLAUDE.md § "Gold standard" per struttura completa.

**Regole inviolabili**:
- Append-only. Mai sovrascrivere righe esistenti.
- Mai rompere formule (`OVERVIEW!B{n}` → `={SHEET}!F{n}`, `{SHEET}!F{n}` → `=SUM(E2:E...)`).
- Niente in MAIN senza QA umana (Gate QA dopo step 10).

## Decisioni chiave (2026-04-19 / aggiornate 2026-04-28)

| Decisione | Valore | Motivazione |
|---|---|---|
| Fornitori POC Fase 1 | Enel, Plenitude, Iren | Big 3 mercato italiano, volume commenti sufficiente atteso |
| Fornitori Fase 2 | Sorgenia, Edison, Acea, A2A, Hera, Estra, Illumia, Dolomiti, Octopus | Coverage tier-2 mercato libero italiano + Octopus emergente |
| Output canonico | `MAIN SCRAPING RECENSIONI.xlsx` (append-only, formule preservate) | Unico posto verificato; Alessandro condivide con team via file |
| Ingresso in MAIN | Solo via Gate QA umana (post-step 10) | Quality > volume; nessuno fidarsi di pipeline 100% |
| Piattaforme | Reddit + YouTube (primarie), Facebook parziale | X abbandonato (Cloudflare blocca twscrape anche da VPN). Facebook: solo Plenitude accessibile (10 commenti). |
| Lingua | IT only | Target pagina italiana |
| Finestra temporale | 2 anni (cutoff 2024-04-19) | Bilanciamento freschezza + volume |
| Stack Reddit | **PRAW** (API ufficiale, GRATIS) | 100 req/min OAuth, no Apify |
| Stack YouTube | **Google YouTube Data API v3** (GRATIS) | 10k unit/day, `commentThreads.list` = 1 unit → 10k commenti/day |
| Stack X | **twscrape** (guest API, gratis) — **ABBANDONATO** | Cloudflare blocca IP Apify, VPN datacenter, e VPN IT. No soluzione senza proxy residenziale a pagamento. |
| Stack Facebook | **Apify** `apify/facebook-comments-scraper` | EnelEnergia e irenmercato: "No public access". Solo eniplenitude funziona. |
| Min commenti/fornitore | 20 (soft floor) | Se irraggiungibile → integrazione manuale Alessandro |
| Clustering | Keyword-based (07_cluster.py) | Nessun costo token, deterministico, adeguato per Fase 1 |
| Update cadenza | One-shot Fase 1 | Semplifica scope iniziale |
| Render | WordPress Gutenberg ppn blocks | Stack standard Papernest |

## Stack per piattaforma (definitivo post-Fase-2)

| Piattaforma | Stack | Costo reale | Stato |
|---|---|---|---|
| Reddit (search) | Apify `trudax/reddit-scraper-lite` (search-based) | ~$0.40/1000 items | ✅ Operativo |
| Reddit (URL diretto) | Apify `trudax/reddit-scraper-lite` (startUrls) via `12_scrape_curated_urls.py` | ~$0.30/1000 | ✅ Operativo (skip search engine = ~30% risparmio) |
| YouTube (search) | YT Data API + `02_scrape_youtube.py` | $0 (quota 10k/day) | ✅ Operativo |
| YouTube (URL diretto) | `yt-dlp` via `12_scrape_curated_urls.py` | $0 | ✅ Operativo |
| X (Twitter) | — | — | ❌ ABBANDONATO (Cloudflare) |
| Instagram | Apify `apify/instagram-comment-scraper` | ~$2/1000 | ⏭ Non implementato |
| Facebook | Apify `apify/facebook-comments-scraper` | ~$2/1000 | ⚠️ Solo Plenitude accessibile |
| Curation URL via LLM | Kimi/DeepSeek WebSearch | $0 + tempo LLM | ⚠️ DeepSeek 200+ URL OK, Kimi flop |
| LLM scraping commenti diretto | — | — | ❌ ABBANDONATO (mislabel 67-96%) |

**Budget reale Apify Fase 2**: ~$3-4 spesi su 2 chiavi $5 ciascuna (consumo non cumulativo, monthly hard limit reach veloce).

**Risultati run Fase 1 (2026-04-20)**:

| Fornitore | Kept | Min 20? |
|---|---|---|
| Enel | 66 | ✅ |
| Plenitude | 19 | ⚠️ (1 sotto soglia) |
| Iren | 5 | ❌ |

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
| G11 | X scraping bloccato Cloudflare | twscrape fallisce su IP datacenter, VPN, e mobile hotspot. Unica soluzione: proxy residenziale (costo > beneficio Fase 1). X abbandonato. |
| G12 | FB pagine "No public access" | Enel e Iren non accessibili da Apify. Solo Plenitude restituisce dati. Potrebbe cambiare se privacy settings FB vengono aggiornate. |
| G13 | Filtro supplier solo testo (no ctx) | 06_clean.py step 7 ora controlla SOLO il testo del commento, non il titolo video/thread. Più preciso ma più restrittivo: molti commenti YouTube "sottintendono" il fornitore senza nominarlo. |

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
3. Cutoff date check
4. Length filter (20-2000 char)
5. Spam link filter
6. Lang detect + filter IT (confidence > 0.9)
7. Energy keyword relevance (≥1 keyword)
8. **Rimozione domande** (testo che finisce con `?` e ha più `?` che `.` + `!`)
9. **Supplier mention nel solo testo** (non nel titolo/contesto sorgente)
10. Dedup `(normalized_text[:120], author)`
11. Flag profanity (non rimuove)
12. Scrivi `processed_data/SUMMARY.md`

## Ordine esecuzione (definitivo 2026-04-29)

```
01_scrape_reddit.py        (Apify search)          → raw_data/{supplier}/reddit.json
02_scrape_youtube.py       (YT API + yt-dlp)       → raw_data/{supplier}/youtube.json
04_scrape_facebook.py      (Apify, parziale)       → raw_data/{supplier}/facebook.json
                                                      [verifica caso-per-caso pagine pubbliche]
─── 03_scrape_x.py: ABBANDONATO (Cloudflare block) ───
─── 05_scrape_instagram.py: skip default ───
12_scrape_curated_urls.py  (Apify startUrls + yt-dlp da CSV URL curation)
                          → raw_data/{supplier}/{reddit,youtube}_urls.json
06_clean.py                → processed_data/{supplier}/cleaned.json + SUMMARY.md
─── Gate 1: revisione SUMMARY.md (volume + distribuzione) ───
13_build_candidate_xlsx.py → processed_data/{supplier}/to_append.xlsx + processed_data/TO_APPEND_ALL.xlsx
─── Gate QA: Alessandro apre TO_APPEND_ALL.xlsx (Numbers/Excel), QA riga-per-riga, salva ───
14_append_to_master.py     → MAIN SCRAPING RECENSIONI.xlsx (backup auto, dedup vs MAIN, fix formule)
─── Gate 3 (post-MAIN, Fase 3): cluster + sentiment + render WP ───
07_cluster.py              → processed_data/{supplier}/clusters.json
08_sentiment.py            → processed_data/{supplier}/sentiment.json
09_render_wp.py            → pages/{supplier}.html
```

**Status Fase 1**: cleaning OK (2026-04-22), QA + append in corso (2026-04-29). cleaned.json: Enel 154, Plenitude 234, Iren 37. Sheet MAIN ENEL/ENI/IREN da creare post-QA.
**Status Fase 2**: COMPLETATA (2026-04-29). 33 nuove righe in MAIN su 257 candidate (~13% pass rate).
**MAIN snapshot 2026-04-29**: Enel 127*, Eni 127*, Iren 25*, Sorgenia 9, Edison 9, Acea 9, A2A 15, Hera 6, Estra 2, Illumia 3, Dolomiti 6, Octopus 15. Totale 353 (* = numeri hardcoded pre-pulizia, da sostituire post-QA Fase 1).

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
**Gate 1** (dopo step 06): Alessandro rivede `SUMMARY.md`, decide se procedere o ripetere scraping con keyword estese.
**Gate QA** (dopo step 10, **OBBLIGATORIO prima di MAIN**): Alessandro apre `to_append.xlsx`, controlla riga-per-riga (testo, autore, URL, rilevanza al fornitore). Marca righe non valide → script 11 le salta. Mai append senza pass umano.
**Gate 2** (Fase 3, prima di cluster + sentiment): conferma esplicita per Claude API call (costo token reale).
**Gate 3** (Fase 3, prima di render WP): review HTML generato (skill `ppn-design-system`).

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
Copia da `work/seo/sentiment-energia/.env` → stesso `APIFY_TOKEN` riusabile.

## Domande aperte / da decidere

- [ ] **Apify actor IG/FB** — scegliere attore specifico dopo smoke test (verificare costi reali post-run)
- [ ] **Sentiment granularity** — 3 livelli (pos/neg/neu) o 5 (incluso intensità)? Decisione Fase 2.
- [ ] **URL pagine WP** — slug: `/recensioni-enel/`, `/opinioni-enel/`, altro? Decisione con team SEO (Alessandro + colleghi).
- [ ] **Attribution commenti** — citare utente (username Reddit) o anonimizzare? Rischio privacy vs trasparenza SEO. Chiedere compliance.
- [ ] **Template pagina** — Alessandro lavora su carta con colleghi in parallelo. Deliverable wireframe prima di step 09 (render).

## Next action (Fase 2 — 2026-04-28)

1. Aggiornare `config.json` con i 9 nuovi fornitori (keyword positive/negative, FB page se pubblica).
2. Run `01_scrape_reddit.py` + `02_scrape_youtube.py` per ogni fornitore.
3. Gate A → check parziale; se gap → `04_scrape_facebook.py` (solo se pagina FB pubblica accessibile via Apify).
4. `06_clean.py` → SUMMARY per fornitore.
5. Gate 1 → Alessandro decide se serve retry con keyword estese.
6. `10_build_candidate.py` → `to_append.xlsx` per ogni fornitore.
7. Gate QA → Alessandro approva righe.
8. `11_append_to_master.py` → MAIN aggiornato.

**Output finale Fase 2**: MAIN xlsx con ≥20 recensioni QA-passed per ognuno dei 9 fornitori.
