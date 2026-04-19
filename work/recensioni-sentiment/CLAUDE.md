# CLAUDE.md — Recensioni & Sentiment (per-fornitore)

## Obiettivo

Produrre **pagine-recensione SEO** per fornitori luce/gas italiani, ognuna con:
- Minimo **20 commenti reali** scrapati da social/forum (hard goal: 20; soft floor quando irraggiungibile → discusso caso-per-caso)
- **H2 clusterizzati** per tema (es. "Assistenza clienti", "Tariffe", "App mobile") — cluster emergono dai dati, non predefiniti
- **Sentiment score per-fornitore** (globale) + **per-cluster** (granulare)
- Render finale su **WordPress Papernest** (blocchi Gutenberg standard)

## Scope Fase 1

**Fornitori target** (POC — 3):
1. **Enel** (Enel Energia, mercato libero)
2. **Plenitude** (Eni Plenitude)
3. **Iren** (Iren Mercato / Iren Luce Gas e Servizi)

**Lingua**: SOLO italiano (scarta altre lingue via `langdetect`).

**Cutoff temporale**: max **2 anni** (commenti < 2024-04).

**Output cadenza**: **one-shot** (no update ricorrente nella Fase 1).

## Stack definitivo (decisione 2026-04-19)

**Strategia due-tier per minimizzare costi**:

| Piattaforma | Stack | Costo | Perché |
|---|---|---|---|
| **Reddit** | `praw` (API ufficiale) | **$0** | 100 req/min OAuth gratis, no Apify. Più affidabile. |
| **YouTube** | `google-api-python-client` (YT Data API v3) | **$0** | 10k unit/day gratis, `commentThreads.list` = 1 unit → 10k commenti/day. |
| **X** (Twitter) | Apify actor (es. `apidojo/twitter-scraper-lite`) | ~$0.75 POC | API X costa $100/mese, Apify è più economica. |
| **Instagram** | Apify actor `apify/instagram-comment-scraper` | ~$0.60 POC | Login-walled, serve residential proxy (Apify ce l'ha built-in). |
| **Facebook** | Apify actor `apify/facebook-comments-scraper` | ~$0.60 POC | Stesso motivo IG. |

**Costo totale POC stimato**: ~$2 / $5 free tier Apify mensile. **Zero spesa reale Fase 1**.

**Clean + sentiment riuso da sentiment-energia**:
- Clean (`04_clean.py` → sarà `06_clean.py` qui): adattabile
- Sentiment (`05_analyze.py`): riuso Fase 2 con LLM zero-shot

**Stack NON usato** (scartato):
- **Firecrawl MCP** → NON attivo su questa macchina
- **Exa** → scope escluso (no tier-3 fonti extra-social per decisione Alessandro 2026-04-19)
- **Trustpilot / Google Reviews / forum** → scope escluso (pagina focalizzata su 5 social only)

## Pipeline

```
config.json (suppliers + keywords per piattaforma)
    ↓
scripts/01_scrape_reddit.py     (PRAW — gratis)   → raw_data/{supplier}/reddit.json
scripts/02_scrape_youtube.py    (YT API — gratis) → raw_data/{supplier}/youtube.json
    ↓
── Gate A: check SUMMARY parziale ──
Se già >20/fornitore da Reddit+YouTube → skip Apify, vai a 06_clean
Se gap → continua con Apify:
    ↓
scripts/03_scrape_x.py          (Apify) → raw_data/{supplier}/x.json
scripts/04_scrape_facebook.py   (Apify) → raw_data/{supplier}/facebook.json
scripts/05_scrape_instagram.py  (Apify) → raw_data/{supplier}/instagram.json
    ↓
scripts/06_clean.py             → processed_data/{supplier}/cleaned.json + SUMMARY.md
    ↓ (Fase 2 — dopo conferma Alessandro)
scripts/07_cluster.py           → processed_data/{supplier}/clusters.json
scripts/08_sentiment.py         → processed_data/{supplier}/sentiment.json
scripts/09_render_wp.py         → pages/{supplier}.html
```

**Checkpoint fine Fase 1**: dopo step 06, fornire report `processed_data/SUMMARY.md` con:
- N commenti totali raccolti per fornitore
- Distribuzione per piattaforma
- Gap verso soglia 20/fornitore (indica se mancano → Alessandro integra a mano o si cambia strategia)

## Output contract — commento normalizzato

Dopo `06_clean.py`, ogni commento ha schema:

```json
{
  "id": "reddit_abc123",
  "supplier": "enel|plenitude|iren",
  "platform": "reddit|youtube|x|facebook|instagram",
  "text": "commento pulito",
  "author": "username",
  "date": "2025-03-15T10:23:00Z",
  "url": "https://...",
  "lang": "it",
  "length_chars": 142,
  "has_external_link": false,
  "profanity_flag": false,
  "spam_flag": false,
  "source_context": "post_title | video_title | thread_title"
}
```

## Gotchas (aggiornare quando emergono)

1. **Apify actor cost**: ogni actor consuma compute unit. Sentiment-energia ha piano gratuito OK per ~1000 commenti/mese. Se supera, Alessandro riceve mail da Apify.
2. **IG/FB login-wall**: gli actor Apify usano proxy residential — funzionano, ma lenti e occasionalmente bloccati. Rate limit: max 100 commenti/richiesta.
3. **Lingua mista**: YouTube/X hanno commenti in inglese anche su video/post IT. Filtrare con `langdetect` E threshold confidence > 0.9.
4. **Dedup cross-platform**: stesso utente può postare stesso commento su Reddit + FB. Dedup per `(text_normalized, author)` — non solo `text`.
5. **Spam filter**: commenti con `http`/`bit.ly`/`t.me` + < 50 char = spam tipico. Flaggare, non eliminare (utile per audit).
6. **Profanità**: non eliminare preventivamente — flaggare. Decisione finale su censura in render WP.
7. **Entità ambigua**: "Enel" può riferirsi a Enel Energia (mercato libero), Servizio Elettrico (tutela), Enel X (ricarica auto), Enel Green Power (B2B). Query deve disambiguare (es. `"Enel Energia" OR "bolletta Enel" -"Enel X"`).
8. **Fornitori piccoli futuri** (es. Argos, NeN, Octopus): 20 commenti spesso irraggiungibili. Non in Fase 1 — riferirsi a SPEC.md § Gap strategy.

## Guardrails (validation)

Prima di pubblicare commento in pagina WP:
- [ ] `lang == "it"` con confidence > 0.9
- [ ] `length_chars` tra 20 e 2000
- [ ] `profanity_flag == false` (o censurato con `***`)
- [ ] `spam_flag == false`
- [ ] `has_external_link == false` (no link a siti terzi)
- [ ] `date >= 2024-04-19` (cutoff 2 anni)

Vedi `work/skills/input-sanitizer/sanitize.py` per baseline sanitization (riuso).

## Pubblicazione

**Dove**: WordPress Papernest, blocchi Gutenberg standard (`ppn-deal`, `ppn-cta`, `ppn-callout`).
**Design system**: vincolo — leggere `work/design-system/CLAUDE.md` prima di generare HTML pagina.
**Skill da invocare**: `ppn-design-system` (gate obbligatorio) per la parte HTML render (step 09).

## Entry point

- **Cosa devo fare oggi** → leggi `SPEC.md` in questa cartella
- **Config keyword/fornitori** → `config.json`
- **Domande aperte / decisioni da prendere** → sezione finale di `SPEC.md`

## File non committati

- `.env` (token Apify) → copiare da `work/sentiment-energia/.env`
- `raw_data/` → output scraper, grossi, non versionare
- `.tmp/` → checkpoint intermedi

Vedi `.gitignore` locale.
