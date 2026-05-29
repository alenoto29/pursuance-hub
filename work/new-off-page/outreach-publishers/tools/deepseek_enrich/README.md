# deepseek_enrich — overnight journalist enrichment ($0)

Re-enriches journalists (stale since April) using **free** web scraping for source
data + **DeepSeek V4 Flash via Ollama** (`deepseek-v4-flash:cloud`, $0) for deep
structured profiling. Writes nothing to prod until you run step 04 by hand.

## Why this shape
DeepSeek (Ollama) can't browse the web. So we **scrape** author pages for article
titles + bio (free), then DeepSeek **synthesizes** a grounded profile + outreach
pitch angle. No source text → no invented bio (`grounded=false`), so nothing
hallucinated ever lands in a pitch email.

## Pipeline
```
01_targets.py   data.json -> .tmp/dse/targets.json   (911 journalists, DR desc)
02_scrape.py    author page + articles -> .tmp/dse/scraped/{id}.json   (free, resumable)
03_profile.py   DeepSeek deep profile  -> .tmp/dse/profiles/{id}.json  ($0, resumable)
04_writeback.py profiles -> PROD via API   (MANUAL, dry-run default, needs ACCESS_TOKEN)
```
All steps resumable per-file: re-run after a crash, done files are skipped.

## Run overnight
```bash
nohup bash tools/deepseek_enrich/run_overnight.sh >/dev/null 2>&1 &
tail -f .tmp/dse/run_*.log          # watch progress
```
Laptop plugged in; `caffeinate` keeps macOS awake.

## Tomorrow: review + writeback
```bash
# eyeball a few profiles
python3 -c "import json,glob,random; [print(json.dumps(json.load(open(f))['profile'],ensure_ascii=False,indent=2)) for f in random.sample(glob.glob('.tmp/dse/profiles/*.json'),5)]"

# get token from fly (run in your terminal), then:
export ACCESS_TOKEN=<token>
python3 tools/deepseek_enrich/04_writeback.py                 # DRY-RUN plan
python3 tools/deepseek_enrich/04_writeback.py --commit        # write empty fields only
python3 tools/deepseek_enrich/04_writeback.py --commit --overwrite   # also replace existing
```

## Profile fields (per journalist)
`summary` (grounded bio), `beat`, `topics`, `expertise_tags`, `energy_relevance` 0-3,
`seniority`, `pitch_angle`, `confidence`, `grounded`.

## Writeback mapping → prod columns
`enrichment_bio`←summary (grounded only) · `expertise_tags` · `enrichment_source=deepseek`
· `enrichment_status=enriched` · `last_article_date` · `articles_count_6m` ·
`notes`←idempotent `[DeepSeek <date>] beat/energy/pitch` block. Matches prod by email.
Audited as `X-User-Name=deepseek-enrichment` → reversible via audit_log.

## Cost
$0. Scraping is free; DeepSeek runs on the Ollama cloud account.
```

bash tools/deepseek_enrich/run_overnight.sh   # foreground
```
