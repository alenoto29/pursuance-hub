# recensioni-sentiment

Pipeline scraping commenti social → clustering → sentiment → pagine recensioni WP.

Fornitori Fase 1: Enel, Plenitude, Iren.

**Dove iniziare**: `CLAUDE.md` → `SPEC.md`.

## Quick start

```bash
# 1. Setup env
cp .env.example .env
# Incollare APIFY_TOKEN da work/seo/sentiment-energia/.env

# 2. Installa deps (già globali se sentiment-energia installato)
pip install apify-client python-dotenv langdetect pandas requests

# 3. Smoke test (quando gli script saranno scritti)
python3 scripts/01_scrape_reddit.py --supplier enel --limit 10 --dry-run
```

## Stato

Fase 1 — scaffolding creato 2026-04-19. Script scraping da scrivere (riuso da `work/seo/sentiment-energia/scripts/`).
