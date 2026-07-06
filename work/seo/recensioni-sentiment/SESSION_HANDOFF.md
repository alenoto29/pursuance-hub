# Session handoff — recensioni-sentiment

> File ponte tra sessioni Claude. Letto a inizio nuova sessione per recuperare stato.

## Stato 2026-04-29 (post-Fase-2)

**MAIN xlsx**: 353 commenti totali in 9 sheet + OVERVIEW.

| Sheet MAIN | Commenti | Note |
|---|---|---|
| OCTOPUS | 15 | full (skip append Fase 2) |
| A2A | 15 | post-Fase-2 ✅ |
| OVERVIEW B2 (Enel) | 127 | **hardcoded** pre-pulizia |
| OVERVIEW B3 (Eni) | 127 | **hardcoded** pre-pulizia |
| OVERVIEW B4 (Iren) | 25 | **hardcoded** pre-pulizia |
| SORGENIA | 9 | post-Fase-2 ✅ |
| EDISON | 9 | post-Fase-2 ✅ |
| ACEA | 9 | post-Fase-2 ✅ |
| HERA | 6 | post-Fase-2 ✅ |
| DOLOMITI | 6 | post-Fase-2 ✅ |
| ILLUMIA | 3 | post-Fase-2 ✅ |
| ESTRA | 2 | post-Fase-2 (0 nuove sopravvissute QA) |

Backup pre-append Fase 2: `MAIN SCRAPING RECENSIONI.backup_20260429_095352.xlsx` (rollback safe).

## Pendenze quando ritorni su recensioni-sentiment

### 1. Gate QA Fase 1 (priorità)

**File da QA**: `processed_data/TO_APPEND_ALL.xlsx` (11 sheet, 3 da fare).

Sheet target QA:
- **ENEL**: 154 candidate (cleaned.json)
- **ENI**: 234 candidate (cleaned.json plenitude)
- **IREN**: 37 candidate (cleaned.json iren)

Sheet Fase 2 nello stesso file marcate "✅ in MAIN" in OVERVIEW colonna C → **ignorare** durante QA.

**Workflow QA atteso** (replicare metodo Fase 2):
1. Aprire `TO_APPEND_ALL.xlsx` in Numbers (preferred) o Excel/LibreOffice
2. QA aggressivo riga-per-riga sulle 3 sheet ENEL/ENI/IREN
3. Cancellare righe non valide (testo non sull'argomento, mislabel, debole, autore sospetto)
4. Salvare (anche come `.numbers` ok — script numbers-parser installato in venv)
5. Ping Claude: "fai append Fase 1"

**Pass rate atteso** (basato su Fase 2): ~13% → ~55 sopravvissute totali.

### 2. Append Fase 1 a MAIN (post-QA)

Steps che Claude eseguirà:
```bash
cd work/seo/recensioni-sentiment
.venv/bin/python scripts/14_append_to_master.py --supplier enel
.venv/bin/python scripts/14_append_to_master.py --supplier plenitude
.venv/bin/python scripts/14_append_to_master.py --supplier iren
# poi fix formule + sostituisci hardcoded 127/127/25 in OVERVIEW con =ENEL!F.../=ENI!F.../=IREN!F...
```

NB: 14_append_to_master.py default skippa Fase 1 (in `phase1_done` config). Usare `--supplier` per forzare.

### 3. Compaction visiva MAIN (opzionale)

`14_append` con `insert_rows()` lascia gap visivi tra righe pre-esistenti e nuove. Funzionalmente OK (SUM ignora celle vuote in colonna E) ma sparpagliato. Compaction = manuale o nuovo script.

### 4. Fase 3 (futura, non pianificata)

- `07_cluster.py` → cluster H2 per fornitore
- `08_sentiment.py` → sentiment per cluster
- `09_render_wp.py` → HTML pagine WP (skill `ppn-design-system` gate)

## Script numerati (tutti in `scripts/`)

| Script | Funzione | Stato |
|---|---|---|
| 01_scrape_reddit.py | Apify trudax/reddit-scraper-lite (search) | ✅ usato |
| 02_scrape_youtube.py | YT Data API + yt-dlp | ✅ usato |
| 04_scrape_facebook.py | Apify FB | ⚠️ parziale (solo Plenitude pubblica) |
| 06_clean.py | Filtra cleaned.json + SUMMARY.md | ✅ usato |
| 10_clean_external.py | Pulisce CSV LLM esterni (Kimi/DeepSeek) | ⏭ tool standby |
| 12_scrape_curated_urls.py | Apify startUrls + yt-dlp da CSV URL curation | ✅ usato Fase 2 |
| 13_build_candidate_xlsx.py | cleaned.json → to_append.xlsx | ✅ usato |
| 14_append_to_master.py | to_append.xlsx → MAIN (backup auto) | ✅ usato Fase 2 |

## File operativi correnti

- `MAIN SCRAPING RECENSIONI.xlsx` ← gold standard (intoccabile, append-only)
- `MAIN SCRAPING RECENSIONI.backup_20260429_095352.xlsx` ← backup pre-Fase-2
- `processed_data/TO_APPEND_ALL.xlsx` ← QA pending (11 sheet, 3 da fare)
- `processed_data/{supplier}/cleaned.json` ← cleaning output (gitignored, da rigenerare con 06_clean.py)
- `processed_data/{supplier}/to_append.xlsx` ← candidate per supplier (gitignored)
- `processed_data/SUMMARY.md` ← report ultimo cleaning
- `processed_data/SUMMARY_external.md` ← report cleaning CSV esterni LLM
- `external_scraping/url_curation_deepseek.csv` ← 203 URL DeepSeek (high+mid)
- `external_scraping/url_curation_kimi.csv` ← 6 URL Kimi (flop, ignorabile)
- `TO_APPEND_ALL.numbers` ← QA Fase 2 sopravvissute (33 righe, già appended)

## Gotchas critiche da ricordare

1. **Apify trudax/reddit-scraper-lite NON popola `score`** → in normalize() filtrare solo se `score is not None`.
2. **Apify run paralleli > 4 superano memory limit 8GB** → run sequenziali.
3. **Apify monthly hard limit veloce** ($5 = ~12k items) → nuovo token quando colpito.
4. **LLM scraping diretto = mislabel 67-96%** → solo URL curation (DeepSeek OK, Kimi flop).
5. **LLM violano append-only rule** → backup CSV PRIMA di chiedere.
6. **`insert_rows` openpyxl lascia gap visivi** → fix formule SUM con scan colonna A post-append.
7. **Hardcoded 127/127/25 in OVERVIEW** sono numeri pre-pulizia → sostituire con formule post-QA Fase 1.

## Comandi utili veloci

```bash
cd work/seo/recensioni-sentiment

# Verifica stato MAIN
.venv/bin/python -c "import openpyxl; wb=openpyxl.load_workbook('MAIN SCRAPING RECENSIONI.xlsx'); print(wb.sheetnames)"

# Re-cleaning post-scrape
.venv/bin/python scripts/06_clean.py

# Build candidate xlsx (single supplier)
.venv/bin/python scripts/13_build_candidate_xlsx.py --supplier enel

# Dry-run append
.venv/bin/python scripts/14_append_to_master.py --dry-run

# Apify token check
.venv/bin/python -c "from dotenv import load_dotenv; import os; load_dotenv(); print(os.getenv('APIFY_TOKEN')[:15] if os.getenv('APIFY_TOKEN') else 'MISSING')"
```

## Decision log

- 2026-04-22: Fase 1 cleaning completata (Enel 154, Plenitude 234, Iren 37 cleaned.json).
- 2026-04-28: Fase 2 scraping. Tentativo Kimi/DeepSeek scraping diretto FALLITO (mislabel + append violation).
- 2026-04-28: pivot a Apify Reddit + YT URL curation DeepSeek. ~$3 spesi su 2 token Apify.
- 2026-04-29: QA Fase 2 + append a MAIN. 33 righe / 257 candidate. Fase 1 QA rimandata (focus shift Octopus).
- 2026-04-29: focus shift → Octopus (vedi sezione sotto).

## Focus next session: OCTOPUS

Alessandro indicato che il prossimo focus è Octopus, non concludere Fase 1 QA.
Cosa fare con Octopus = da chiarire all'inizio sessione:
- Generare pagina recensioni Octopus (Fase 3 anticipata per Octopus solo)?
- Audit pagina Octopus esistente?
- Più scraping per Octopus (ha 15 commenti in MAIN, target ≥20-30)?
- Altro task non-recensioni su Octopus (es. scheda offerta, x-or-y)?

Chiedere ad Alessandro all'inizio sessione: "Cosa devo fare su Octopus?"
