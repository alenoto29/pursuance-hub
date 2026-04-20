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

## Stack definitivo (aggiornato 2026-04-20)

| Piattaforma | Stack | Costo | Stato |
|---|---|---|---|
| **Reddit** | `praw` (API ufficiale) | **$0** | ✅ Operativo |
| **YouTube** | `google-api-python-client` (YT Data API v3) | **$0** | ✅ Operativo |
| **X** (Twitter) | `twscrape` (guest API) | **$0** | ❌ **Abbandonato** — Cloudflare blocca IP datacenter/VPN/IT. Serve proxy residenziale a pagamento. |
| **Facebook** | Apify `apify/facebook-comments-scraper` | ~$0.60 POC | ⚠️ **Parziale** — solo Plenitude (eniplenitude) accessibile. Enel/Iren pagine private. |
| **Instagram** | Apify `apify/instagram-comment-scraper` | ~$0.60 POC | ⏭ Non implementato Fase 1 |

**Risultati run Fase 1 (2026-04-20)**: Enel 66 ✅ | Plenitude 19 ⚠️ | Iren 5 ❌

**Stack NON usato** (scartato):
- **Firecrawl MCP** → NON attivo su questa macchina
- **Exa** → scope escluso (no tier-3 fonti extra-social per decisione Alessandro 2026-04-19)
- **Trustpilot / Google Reviews / forum** → scope escluso (pagina focalizzata su social only)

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

1. **Apify actor cost**: ogni actor consuma compute unit. Piano gratuito OK per ~1000 commenti/mese. Se supera, Alessandro riceve mail da Apify.
2. **FB pagine private**: `EnelEnergia` e `irenmercato` → "No public access" da Apify. Solo `eniplenitude` funziona (10 commenti). Non dipende dall'account Apify ma dalla privacy FB della pagina.
3. **X Cloudflare block**: `twscrape` bloccato su qualsiasi IP non-residenziale (datacenter, VPN IT, VPN qualsiasi). `login_all()` fallisce con account `active=False`. Unica soluzione: proxy residenziale a pagamento — fuori scope Fase 1.
4. **Lingua mista**: YouTube ha commenti in inglese anche su video IT. Filtrare con `langdetect` confidence > 0.9.
5. **Dedup cross-platform**: stesso utente può postare su Reddit + FB. Dedup su `(text_normalized[:120], author)`.
6. **Spam filter**: commenti con `http`/`bit.ly`/`t.me` = spam tipico. Scartare.
7. **Profanità**: non eliminare — flaggare. Decisione censura in render WP.
8. **Entità ambigua**: "Enel" = Energia / Servizio Elettrico / Enel X / Green Power. Query esclude `-"Enel X" -"Enel Green Power"`.
9. **Filtro supplier solo testo**: `06_clean.py` controlla menzione fornitore SOLO nel testo commento, non nel titolo video/thread. Più preciso ma restrittivo: abbassa yield su YouTube (utenti commentano su video Enel senza scrivere "Enel" nel testo).
10. **Iren volume bassissimo**: 5 commenti kept. Iren ha minor presenza social. Per Fase 2 valutare: rilassare filtro supplier, estendere finestra, o escludere dal POC.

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
