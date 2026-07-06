# Prompt esterno — RUN 2 (Apify deep) — Kimi 2.6 / DeepSeek 4 Pro

> Run di approfondimento dopo RUN 1. Usa **Apify** (paid) per coprire FB pagine ufficiali, gruppi privati pubblici, IG, e dove possibile X.
> Budget totale: **€5** (≈ $5.30 USD), già caricato sulla nuova API key.
> Da incollare in terminale dentro `pursuance-hub/`.

---

## Budget — split per run

| Run | Modello | Budget Apify | Per fornitore (9) |
|---|---|---|---|
| 2A | Kimi 2.6 | **$2.50** | ~$0.27 |
| 2B | DeepSeek 4 Pro | **$2.50** | ~$0.27 |

**Hard cap**: ogni run ferma a $2.50 spesi. Se Apify consuma più del previsto, abort e scrivere quanto raccolto fino al cap.

---

## Prompt (copia-incolla integrale)

```
Sei un agente di scraping APPROFONDITO via Apify. Lavori dentro questo repo:

  PATH: ~/Desktop/pursuance-hub/work/seo/recensioni-sentiment/

Questa è la SECONDA RUN (deep pass via Apify). La prima run (web/manual via
ricerche libere) ha già prodotto CSV in `external_scraping/{supplier}.csv`.
Tu DEVI integrare e NON duplicare.

PRIMA DI INIZIARE leggi (in ordine):
  1. work/seo/recensioni-sentiment/CLAUDE.md          → obiettivo + gold standard
  2. work/seo/recensioni-sentiment/SPEC.md            → pipeline + decisioni
  3. work/seo/recensioni-sentiment/config.json        → fornitori + keywords + facebook_page_url
  4. work/seo/recensioni-sentiment/PROMPT_EXTERNAL_SCRAPING.md → prompt RUN 1 (qualità target)
  5. work/seo/recensioni-sentiment/MAIN SCRAPING RECENSIONI.xlsx (sheet OCTOPUS)
     → ESEMPIO QUALITÀ TARGET (Reddit-style, esperienza personale, dettagli concreti)
  6. work/seo/recensioni-sentiment/external_scraping/{supplier}.csv (se esiste)
     → cosa già raccolto da RUN 1, NON duplicare

═══════════════════════════════════════════════════════
BUDGET — VINCOLO HARD
═══════════════════════════════════════════════════════

Budget totale di QUESTA run: $2.50 USD su Apify.

  Kimi run = $2.50
  DeepSeek run = $2.50 (separato — non sommare)

Monitora consumo Apify dopo OGNI actor call. Se ti avvicini a $2.20:
  - chiudi gracefully
  - scrivi quanto raccolto
  - segnala "BUDGET CAP REACHED" in REPORT.md

Apify token: leggi da env var `APIFY_TOKEN` (file `.env` già configurato).

Allocazione suggerita per fornitore (~$0.27 cad):
  - $0.15 → FB comments su pagine ufficiali (se pubbliche)
  - $0.10 → IG comments su pagine ufficiali (se pubbliche)
  - $0.02 → margine errori/retry

NON usare actor X/Twitter Apify — Cloudflare li blocca + costi alti. SKIP X.
NON usare actor di scraping web generici — costo non prevedibile. SKIP.

═══════════════════════════════════════════════════════
ATTORI APIFY DA USARE
═══════════════════════════════════════════════════════

1. **Facebook Comments Scraper**
   Actor: `apify/facebook-comments-scraper`
   Input:
     - `startUrls`: [array di URL pagine FB] (vedi config.json `facebook_page_url`)
     - `resultsLimit`: 50 commenti/post (limite, evita escalation costo)
   Costo stimato: ~$0.60 per 1000 commenti.
   Test PRIMA con 1 pagina e `resultsLimit=10` per validare prezzo reale.

2. **Instagram Comments Scraper**
   Actor: `apify/instagram-comment-scraper`
   Input:
     - `directUrls`: [array di URL post o profili IG]
     - `resultsLimit`: 30 commenti/post
   Profili IG ufficiali (da scoprire — non in config.json):
     sorgenia, edisonenergia, aceaenergia, a2aenergia, heracomm, estraenergia,
     illumia, dolomitienergia, octopusenergyitalia
   Verificare slug effettivi prima di chiamare actor (test manuale veloce).

3. **Facebook Posts Scraper** (solo se serve trovare i post da cui pescare commenti)
   Actor: `apify/facebook-posts-scraper`
   Limita a `maxPosts: 5` per pagina (ultimi 5 post pubblici).
   Poi passa gli URL post a `facebook-comments-scraper`.

PIATTAFORME COPERTE DA RUN 1 (skip in RUN 2):
  - Reddit  → già fatto (gratis)
  - YouTube → già fatto (gratis)
  - Web scraping libero → già fatto

PIATTAFORME COPERTE DA RUN 2 (questa):
  - Facebook (commenti pagine ufficiali + post)
  - Instagram (commenti pagine ufficiali + post)
  - Eventuali gruppi FB pubblici energia/bollette (se Apify li accetta)

═══════════════════════════════════════════════════════
DEDUP CONTRO RUN 1
═══════════════════════════════════════════════════════

Prima di scrivere una riga in CSV:
  1. Carica `external_scraping/{supplier}.csv` se esiste
  2. Costruisci set di chiavi: `(text_normalized[:120], author)`
  3. Skip ogni nuova recensione che matcha una chiave già presente

Output CSV: appendi a `external_scraping/{supplier}.csv` esistente
(NON sovrascrivere — apri in modalità append, mantieni header solo se file vuoto).

Se file non esiste → crea con header standard.

═══════════════════════════════════════════════════════
SCHEMA CSV (identico a RUN 1)
═══════════════════════════════════════════════════════

UTF-8, virgola, escape doppia "":

  supplier,text,author,platform,source_url,date,notes

ESEMPIO RIGA FB:
  sorgenia,"Bolletta gas raddoppiata da quando sono passato a Sorgenia. Assistenza inutile, mi rimbalzano da un operatore all'altro.",Marco P.,facebook,https://www.facebook.com/Sorgenia/posts/123456789,2025-09-14,commento sotto post promozionale Sorgenia

═══════════════════════════════════════════════════════
QUALITÀ — STESSI CRITERI RUN 1
═══════════════════════════════════════════════════════

Riferimento: sheet `OCTOPUS` in MAIN xlsx.

VALIDI:
  - Esperienza personale ("ho [fornitore] da X mesi")
  - Dettagli concreti (prezzo, app, assistenza, voltura)
  - Sia positivi che negativi
  - 30-2000 caratteri, italiano nativo
  - Username + URL diretto

SCARTA:
  - Domande generiche ("qualcuno conosce?")
  - Ad-copy fornitore
  - Spam con link (bit.ly, t.me, onlyfans, whatsapp/channel)
  - Brand confusion (vedi `keywords_negative` in config.json)
  - Lingua diversa da IT (langdetect confidence < 0.9)
  - Date < 2024-04-28
  - Trustpilot/Google Reviews/comparatori

═══════════════════════════════════════════════════════
WORKFLOW
═══════════════════════════════════════════════════════

1. Verifica `APIFY_TOKEN` in env. Se vuoto → ABORT, segnala mancata config.
2. Per ogni fornitore (in ordine: octopus → sorgenia → edison → acea → a2a →
   hera → estra → illumia → dolomiti):

   a. Leggi `external_scraping/{supplier}.csv` (se esiste) → costruisci set dedup.
   b. Se `facebook_page_url` in config.json: chiama `facebook-posts-scraper` per
      ottenere i 5 ultimi post pubblici.
   c. Per ogni post → chiama `facebook-comments-scraper` con `resultsLimit=50`.
   d. Filtra (lingua, lunghezza, dedup, brand) e scrivi righe valide in CSV
      (append).
   e. Se IG slug ipotizzato esiste pubblico: chiama `instagram-comment-scraper`
      sui 3 post recenti.
   f. Filtra+dedup+append CSV.
   g. Aggiorna budget usato. Se cumulativo > $2.20 → STOP, abort gracefully.

3. Quando finisci tutti i fornitori (o budget esaurito) scrivi:
   work/seo/recensioni-sentiment/external_scraping/REPORT_RUN2_{kimi|deepseek}.md

   Contenuto:
     # RUN 2 Apify — {data} — {modello}
     ## Budget consumato: $X.XX / $2.50
     ## Volume aggiunto per fornitore (oltre RUN 1)
     | Supplier | FB nuovi | IG nuovi | Dedup skip | Totale aggiunto |
     ## Pagine non accessibili
     - {fornitore}: {motivo} (es. "FB pagina privata", "IG slug 404")
     ## Errori actor
     - {actor}: {errore}

═══════════════════════════════════════════════════════
REGOLE INVIOLABILI
═══════════════════════════════════════════════════════

1. NON superare $2.50 di budget.
2. NON modificare `MAIN SCRAPING RECENSIONI.xlsx`.
3. NON committare niente (`external_scraping/` è gitignored).
4. NON chiamare actor X/Twitter Apify (Cloudflare + costo).
5. NON inventare dati. Se Apify ritorna empty → "no public access" in REPORT.
6. SEMPRE dedup contro RUN 1.
7. Anonimizza cognomi PII ("Mario R." invece di "Mario Rossi").

═══════════════════════════════════════════════════════
INIZIA
═══════════════════════════════════════════════════════

1. Verifica APIFY_TOKEN.
2. Smoke test: facebook-comments-scraper su 1 URL noto, resultsLimit=10. 
   Verifica che risposta arrivi e costo reale.
3. Procedi col workflow sopra, fornitore per fornitore, budget tracker attivo.
```

---

## Setup nuova chiave Apify (Alessandro)

**Dove**: `work/seo/recensioni-sentiment/.env`

**Operazione**:
```bash
# apri il file
code "work/seo/recensioni-sentiment/.env"

# trova la riga
APIFY_TOKEN=<vecchio_token>

# sostituisci con la nuova
APIFY_TOKEN=apify_api_<la_tua_nuova_chiave>
```

**Variabile esatta**: `APIFY_TOKEN` (gli script `04*_scrape_facebook*.py` la leggono via `os.getenv("APIFY_TOKEN")` con fallback a `FACEBOOK_API_KEY`).

**Verifica funzioni**:
```bash
cd work/seo/recensioni-sentiment/
python3 -c "
import os
from dotenv import load_dotenv
load_dotenv()
token = os.getenv('APIFY_TOKEN')
print('Token caricato:', token[:15] + '...' if token else 'MANCANTE')
"
```

**Mai**:
- Committare `.env` (è in `.gitignore`)
- Incollare la chiave nel prompt dei modelli (loro la leggono da env, non dal prompt)
- Condividere su Slack/email/chat pubbliche

---

## Workflow combinato — RUN 1 + RUN 2

```
Step 1 (in corso)
  Kimi RUN 1   → external_scraping/{supplier}.csv (web/manual scraping, gratis)
  DeepSeek RUN 1 → external_scraping/{supplier}.csv (append)
        ↓
  Aspetta REPORT.md di entrambi
        ↓
Step 2 (questa preparazione)
  Setup APIFY_TOKEN nuovo (.env)
  Kimi RUN 2     → append CSV (FB + IG via Apify, $2.50)
  DeepSeek RUN 2 → append CSV (FB + IG via Apify, $2.50)
        ↓
  Aspetta REPORT_RUN2_*.md
        ↓
Step 3 (Claude)
  Validazione CSV (schema, lingua, cutoff, dedup vs MAIN, dedup cross-run)
  Genera to_append.xlsx per Gate QA
  Append a MAIN dopo conferma riga-per-riga
```
