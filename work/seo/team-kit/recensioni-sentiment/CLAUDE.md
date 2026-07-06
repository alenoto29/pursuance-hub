# CLAUDE.md — Recensioni & Sentiment (per-fornitore)

## Obiettivo

Produrre **pagine-recensione SEO** per fornitori luce/gas italiani, ognuna con:
- Minimo **20 commenti reali** scrapati da social/forum (hard goal: 20; soft floor quando irraggiungibile → discusso caso-per-caso)
- **H2 clusterizzati** per tema (es. "Assistenza clienti", "Tariffe", "App mobile") — cluster emergono dai dati, non predefiniti
- **Sentiment score per-fornitore** (globale) + **per-cluster** (granulare)
- Render finale su **WordPress Papernest** (blocchi Gutenberg standard)

## Gold standard — `MAIN SCRAPING RECENSIONI.xlsx`

Output canonico finale del progetto. Tutte le recensioni QA-passed finiscono qui. Mai sostituire il file: **append-only** (preserva formule + righe esistenti).

**Path**: `work/seo/recensioni-sentiment/MAIN SCRAPING RECENSIONI.xlsx`

**Struttura**:
- Sheet `OVERVIEW` (A=FORNITORE, B=N° RECENSIONI). Righe = formule `={SHEET}!F{n}` (eccetto Enel/Eni/Iren ancora hardcoded fino a QA Fase 1 → da convertire a formula post-append).
- Sheet per fornitore (header riga 1: `TEXT | AUTHOR | PLATFORM | SOURCE_URL | N`). Cella `F{lastrow+1}` contiene `=SUM(E2:E{lastrow})` — non toccare.
- Riga commento: `N=1` sempre.

**Sheet attualmente in MAIN** (post-append 2026-04-29): `OCTOPUS (15), DOLOMITI (6), ILLUMIA (3), ESTRA (2), HERA (6), A2A (15), ACEA (9), SORGENIA (9), EDISON (9)`. Sheet ENEL/ENI/IREN da creare dopo QA Fase 1.

**Backup automatico**: ogni `14_append_to_master.py` crea `MAIN SCRAPING RECENSIONI.backup_YYYYMMDD_HHMMSS.xlsx` — rollback safe. Backup non gitignored, committed per sync multi-PC.

**Regola d'oro**: nulla entra in MAIN finché non passa QA umana (Gate). Pipeline produce `to_append.xlsx` candidato → review → append manuale o script con conferma.

## Scope Fase 1 (cleaning chiuso, QA aperto)

**Fornitori POC** (cleaned.json prodotti, candidate xlsx pronto, QA da fare):
1. **Enel** (Enel Energia) — 154 cleaned, count hardcoded MAIN 127 (pre-pulizia 2026-04-22)
2. **Plenitude** (Eni Plenitude) — 234 cleaned, count hardcoded MAIN 127
3. **Iren** (Iren Mercato) — 37 cleaned, count hardcoded MAIN 25

**Status 2026-04-29**: candidates in `processed_data/TO_APPEND_ALL.xlsx` (sheet ENEL/ENI/IREN) + `processed_data/{enel|plenitude|iren}/to_append.xlsx`. Gate QA umana pendente. Post-QA → append + sostituire hardcoded con formule.

## Scope Fase 2 (cleaning + QA + append fatti — 2026-04-28/29)

**Fornitori target** (9 nuovi):
4. **Sorgenia** — 9 in MAIN ✅
5. **Edison** — 9 in MAIN ✅
6. **Acea** (Acea Energia) — 9 in MAIN ✅
7. **A2A** (A2A Energia) — 15 in MAIN ✅
8. **Hera** (Hera Comm) — 6 in MAIN ✅
9. **Estra** — 2 in MAIN (QA aggressivo, 0 nuove sopravvissute)
10. **Illumia** — 3 in MAIN ✅
11. **Dolomiti** (Dolomiti Energia) — 6 in MAIN ✅
12. **Octopus** (Octopus Energy Italia) — 15 in MAIN (skip append, già coperto)

**Risultato QA Fase 2**: 33 righe sopravvissute su 257 candidate (~13% pass rate, QA aggressivo Alessandro 2026-04-29 via Numbers).

**Goal per-fornitore**: ≥20 recensioni QA-passed in MAIN. Sotto soglia → integrazione manuale o decisione caso-per-caso.

**Lingua**: SOLO italiano (scarta altre lingue via `langdetect`).

**Cutoff temporale**: max **2 anni** (commenti < 2024-04).

**Output cadenza**: **one-shot** per fornitore (no update ricorrente).

## Stack definitivo (aggiornato 2026-04-29)

| Piattaforma | Stack | Costo | Stato |
|---|---|---|---|
| **Reddit** | Apify `trudax/reddit-scraper-lite` (search OR startUrls) | ~$0.40/1000 | ✅ Operativo (NB: campo `score` sempre None — non filtrare su score) |
| **YouTube** | YT Data API + `yt-dlp` per commenti su URL singoli | **$0** quota 10k unit/day | ✅ Operativo |
| **X** (Twitter) | — | — | ❌ **Abbandonato** — Cloudflare. Serve proxy residenziale. |
| **Facebook** | Apify `apify/facebook-comments-scraper` | ~$0.60 POC | ⚠️ **Parziale** — solo Plenitude (eniplenitude) accessibile. Altre pagine private. |
| **Instagram** | Apify `apify/instagram-comment-scraper` | ~$0.60 POC | ⏭ Non implementato |
| **Curation URL via LLM** (Kimi/DeepSeek) | WebSearch + WebFetch | $0 | ⚠️ **DeepSeek OK (~200 URL high+mid), Kimi flop (6 URL)** — saltare per fornitori a bassa visibilità organica |

**Risultati Fase 2 (2026-04-29)**: Sorgenia 20 → 9 post-QA | Edison 20 → 9 | Acea 17 → 9 | A2A 108 → 15 | Hera 46 → 6 | Estra 12 → 2 | Illumia 16 → 3 | Dolomiti 18 → 6 (post QA aggressivo Alessandro)

**Stack NON usato** (scartato):
- **Firecrawl MCP** → NON attivo su questa macchina
- **Exa** → scope escluso (no tier-3 fonti extra-social per decisione Alessandro 2026-04-19)
- **Trustpilot / Google Reviews / forum** → scope escluso (pagina focalizzata su social only)

## Pipeline (aggiornata 2026-04-29)

```
config.json (suppliers + keywords)
    ↓
scripts/01_scrape_reddit.py        (Apify, search) → raw_data/{supplier}/reddit.json
scripts/02_scrape_youtube.py       (YT API)        → raw_data/{supplier}/youtube.json
    ↓ (opzionale, post-search Apify)
scripts/04_scrape_facebook.py      (Apify) → raw_data/{supplier}/facebook.json
scripts/12_scrape_curated_urls.py  (Apify startUrls + yt-dlp da CSV URL curation)
                                  → raw_data/{supplier}/{reddit,youtube}_urls.json
    ↓
── Gate A: check SUMMARY parziale ──
    ↓
scripts/06_clean.py                → processed_data/{supplier}/cleaned.json + SUMMARY.md
    ↓
scripts/10_clean_external.py       (opzionale — pulisce CSV esterni LLM, mai usato in produzione)
    ↓
── Gate QA (umana, OBBLIGATORIO) ──
scripts/13_build_candidate_xlsx.py → processed_data/{supplier}/to_append.xlsx
                                    + processed_data/TO_APPEND_ALL.xlsx (unified, 1 sheet/fornitore + OVERVIEW)
Alessandro apre TO_APPEND_ALL (Numbers/Excel) → QA riga-per-riga → save
    ↓
scripts/14_append_to_master.py     → MAIN SCRAPING RECENSIONI.xlsx
                                    (backup auto, dedup vs MAIN, append, fix formule SUM)
    ↓ (Fase 3 cluster/sentiment — non ancora pianificata)
scripts/07_cluster.py              → processed_data/{supplier}/clusters.json
scripts/08_sentiment.py            → processed_data/{supplier}/sentiment.json
scripts/09_render_wp.py            → pages/{supplier}.html
```

**Numerazione script**:
- 01-05: scrapers per piattaforma (search-based)
- 06: cleaning unificato (legge tutti i `*.json` in `raw_data/{supplier}/`)
- 07-09: Fase 3 (cluster, sentiment, render WP) — non eseguiti
- 10: cleaning CSV esterni (LLM scraping) — non in pipeline base, esiste come tool
- 12: scrape via URL curation (post-DeepSeek/Kimi URL CSV)
- 13: build candidate xlsx + unified TO_APPEND_ALL
- 14: append candidate post-QA a MAIN xlsx (con backup auto)

**Checkpoint dopo step 06**: report `processed_data/SUMMARY.md` con:
- N commenti totali raccolti per fornitore
- Distribuzione per piattaforma
- Gap verso soglia 20/fornitore (indica se mancano → Alessandro integra a mano o si cambia strategia)

**Checkpoint dopo step 10**: `to_append.xlsx` candidato — Alessandro rivede manualmente. Solo righe approvate passano a step 11.

**Checkpoint dopo step 11**: verifica MAIN aperto con LibreOffice/Excel — formule `=SUM(...)` ricalcolate, OVERVIEW aggiornato.

## Output contract — commento normalizzato (cleaned.json)

Dopo `06_clean.py`, ogni commento ha schema:

```json
{
  "id": "reddit_abc123",
  "supplier": "enel|plenitude|iren|sorgenia|edison|acea|a2a|hera|estra|illumia|dolomiti|octopus",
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

## Output contract — riga MAIN xlsx (append target)

Dopo Gate QA, ogni recensione approvata diventa riga in `MAIN SCRAPING RECENSIONI.xlsx`, sheet del fornitore:

| Col | Header | Valore |
|---|---|---|
| A | TEXT | `text` (no troncamento, raw italiano) |
| B | AUTHOR | `author` (username originale, niente anonimizzazione qui) |
| C | PLATFORM | `reddit | youtube | x | facebook | instagram` (lowercase) |
| D | SOURCE_URL | `url` (URL diretto al commento/post — vuoto solo se non disponibile) |
| E | N | `1` (sempre — usato per la `SUM` in F) |

**Vincoli append**:
- Mai sovrascrivere righe esistenti
- Mai toccare cella `F{maxrow}` (formula SUM)
- Inserire nuove righe sopra la riga della formula (o estendere il range della SUM se necessario)
- Mantenere ordine cronologico decrescente per data quando possibile (best-effort)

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
11. **MAIN xlsx formule**: cella `F{n}` di ogni sheet contiene `=SUM(E2:E{n-1})`. Append script DEVE espandere il range o inserire righe sopra la formula. Sostituire il file con `wb.save()` rigenerato cancella le formule → SEMPRE caricare con `openpyxl.load_workbook(keep_vba=False)` e modificare in-place.
12. **Append-only contract**: pipeline non riscrive righe esistenti in MAIN. Se serve correzione retroattiva → operazione manuale con backup. Hash di dedup `(text_normalized[:120], author, platform)` confronta nuovi candidati contro MAIN PRIMA di append.
13. **Fornitori ambigui in keyword**: "Acea" può apparire come "Acea Ato" (servizio idrico Roma) — escludere. "A2A" come "A2A Ambiente" — escludere. "Hera" come "Hera Bologna ambiente" — escludere. Vedi `keywords_negative` per ogni fornitore in config.json.
14. **openpyxl `insert_rows()` lascia gap visivi**: 14_append usa `insert_rows(sum_row, amount=N)` per shiftare la formula SUM e fare spazio; ma le righe inserite finiscono spesso adiacenti alla formula con gap vuoti tra dati pre-esistenti e nuovi. Funzionalmente OK (SUM ignora celle vuote), esteticamente sparpagliato. Post-append script auto-corregge la formula a `=SUM(E2:E{ultima_riga_dato})` con scan colonna A. Compaction visiva non implementata — manuale se serve.
15. **Apify trudax/reddit-scraper-lite NON popola `score`**: campo `score` sempre `None` in output. Filter `min_score >= 3` in `01_scrape_reddit.py` deve essere skippato se score è None (`if MIN_SCORE and score is not None and score < MIN_SCORE`). Altrimenti TUTTO viene scartato.
16. **LLM esterni (Kimi/DeepSeek) per scraping commenti**: NON funziona. WebFetch/WebSearch non penetrano Reddit thread + 67-96% mislabeling (Kimi RUN 1+2). DeepSeek meglio (132 commenti totale post-cleaning Fase 2 = 32 utili) ma sotto target. **Strategia LLM consigliata**: solo URL curation (DeepSeek 200+ URL high+mid → passabili a `12_scrape_curated_urls.py` per Apify startUrls). Non chiedere mai estrazione commenti diretta.
17. **Append rule violation by LLM**: Kimi e DeepSeek hanno sovrascritto `external_scraping/{supplier}.csv` invece di append (regola "append-only" violata 2 volte). Backup automatico SEMPRE prima di chiedere a LLM di scrivere su CSV esistenti — `cp -r external_scraping/ external_scraping_backup_$(date +%s)/`.
18. **QA umana aggressiva attesa**: Fase 2 QA Alessandro sopravvissute ~13% (33/257) — quality bar alto. Programmare per ratio simile su Fase 1 (425 candidates → ~55 sopravvissute attese).

## Guardrails (validation)

Prima di pubblicare commento in pagina WP:
- [ ] `lang == "it"` con confidence > 0.9
- [ ] `length_chars` tra 20 e 2000
- [ ] `profanity_flag == false` (o censurato con `***`)
- [ ] `spam_flag == false`
- [ ] `has_external_link == false` (no link a siti terzi)
- [ ] `date >= 2024-04-19` (cutoff 2 anni)

Vedi `work/seo/skills/input-sanitizer/sanitize.py` per baseline sanitization (riuso).

## Pubblicazione

**Dove**: WordPress Papernest, blocchi Gutenberg standard (`ppn-deal`, `ppn-cta`, `ppn-callout`).
**Design system**: vincolo — leggere `work/seo/design-system/CLAUDE.md` prima di generare HTML pagina.
**Skill da invocare**: `ppn-design-system` (gate obbligatorio) per la parte HTML render (step 09).

## Entry point

- **Cosa devo fare oggi** → leggi `SPEC.md` in questa cartella
- **Config keyword/fornitori** → `config.json`
- **Domande aperte / decisioni da prendere** → sezione finale di `SPEC.md`

## File non committati

- `.env` (token Apify) → copiare da `work/seo/sentiment-energia/.env`
- `raw_data/` → output scraper, grossi, non versionare
- `.tmp/` → checkpoint intermedi

Vedi `.gitignore` locale.
