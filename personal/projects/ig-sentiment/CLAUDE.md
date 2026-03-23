# CLAUDE.md — IG Sentiment Analysis

## Cosa è questo progetto

Analisi sentiment su 4-5 profili Instagram di influencer real estate italiani.
Progetto personale di Alessandro — non è lavoro Papernest.
One-time: scraping una tantum + analisi + report finale.

## Pipeline

```
scraping → preprocessing → sentiment (Claude API) → aggregazione → report
```

Target: 98% accuratezza classificazione sentiment.

## Struttura

```
/personal/projects/ig-sentiment/
├── CLAUDE.md
├── SPEC.md
├── data/
│   ├── influencers.json
│   ├── raw/
│   └── processed/
├── skills/
│   ├── scraper/SKILL.md
│   ├── preprocessor/SKILL.md
│   ├── sentiment/SKILL.md
│   └── reporter/SKILL.md
├── tools/
│   ├── 01_scrape_profiles.py
│   ├── 02_scrape_comments.py
│   ├── 03_clean_data.py
│   ├── 04_sentiment_analysis.py
│   ├── 05_aggregate.py
│   └── 06_report_generator.py
└── output/
    ├── reports/
    └── dashboards/
```

## Regole operative

- Ogni tool è uno script Python standalone, eseguibile da CLI
- Skills definiscono il COSA, tools il COME
- Dati raw mai modificati, solo letti
- Output in `processed/` e `output/`
- Commit in inglese, formato: `type: description`
