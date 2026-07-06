# CLAUDE.md — Sentiment Analysis: Fisso vs Variabile (Energia Elettrica)

## Obiettivo

Analizzare la percezione degli utenti italiani su Reddit, YouTube e X riguardo alle offerte luce a **prezzo fisso** vs **prezzo variabile**, per produrre insight azionabili per Papernest.

## Contesto

- **Mercato:** Energia elettrica in Italia (mercato libero)
- **Piattaforme:** Reddit (r/italy, r/finanzapersonale), YouTube (commenti video energia), X (tweet italiani)
- **Lingua target:** Solo italiano (scarta commenti in altre lingue)
- **Output destinato a:** Team SEO/Content Papernest — insight su framing delle offerte
- **Domanda chiave:** Gli utenti preferiscono il prezzo fisso o variabile? Perché?

## Stack

- **Apify** (token in `.env`): scraping Reddit + YouTube + X (tutto gratuito con il piano esistente)
- **Claude Code in conversazione**: analisi sentiment + classificazione (nessuna API key Anthropic)

## Scope target

| Piattaforma | Target dati | Note |
|---|---|---|
| Reddit | ~300 commenti | 20-30 thread rilevanti |
| YouTube | ~400 commenti | 10-15 video italiani |
| X | ~300 tweet/reply | keyword search italiano |
| **Totale** | **~1000 data point** | soglia minima attendibilità |

## Workflow

```
01_scrape_reddit.py   → raw_data/reddit/
02_scrape_youtube.py  → raw_data/youtube/
03_scrape_x.py        → raw_data/x/
04_clean.py           → processed_data/cleaned_comments.csv
05_analyze.py         → processed_data/analyzed_comments.csv  (Claude in conversazione)
06_report.py          → insights/
```

## Schema di analisi

Per ogni commento/tweet produrre:

| Campo | Valori |
|---|---|
| `source` | reddit / youtube / x |
| `sentiment` | positivo / negativo / neutro / misto |
| `preferenza_espressa` | fisso / variabile / indifferente / non_espressa |
| `tema` | vedi lista sotto |
| `contesto` | testo libero sintetico |
| `verbatim_notevole` | true/false |
| `intensita_emotiva` | 1–5 |

**Temi:**

| Codice | Descrizione |
|---|---|
| `PREZZO` | Confronto costi, convenienza economica |
| `CERTEZZA` | Prevedibilità bolletta, no sorprese |
| `RISPARMIO` | Risparmio atteso/effettivo |
| `VOLATILITA` | Paura oscillazioni PUN, mercato imprevedibile |
| `FORNITORE` | Commenti su fornitori specifici (Enel, A2A, Iren…) |
| `MERCATO_LIBERO` | Opinioni sul passaggio mercato libero / tutelato |
| `TRUFFE` | Esperienze negative, contratti capestro |
| `BUROCRAZIA` | Cambio fornitore, disdette, pratiche |
| `ALTRO` | Tutto il resto |

## Keyword di ricerca

```json
{
  "reddit": [
    "prezzo fisso luce",
    "prezzo variabile energia elettrica",
    "offerta luce fisso variabile",
    "bolletta elettrica prezzo fisso",
    "tariffe energia 2024 2025"
  ],
  "youtube": [
    "offerta luce prezzo fisso variabile",
    "energia elettrica prezzo fisso 2025",
    "bolletta luce risparmio fornitore"
  ],
  "x": [
    "prezzo fisso energia",
    "prezzo variabile luce",
    "offerta luce fisso",
    "bolletta energia fisso variabile"
  ]
}
```

## API Keys (da `.env`)

```
APIFY_TOKEN=apify_api_...
```

## Setup

```bash
pip3 install -r requirements.txt
# .env con APIFY_TOKEN già presente
# Eseguire gli script in ordine: 01 → 06
```

## Regole operative

- Raw data mai modificati, solo letti
- Log tutto in `logs/session_{YYYYMMDD}.log`
- Non ri-scrapare dati già presenti in `raw_data/` (controlla per file esistente)
- Commenti < 10 parole: scartare
- Commenti solo emoji o link: scartare
- Encoding sempre UTF-8
