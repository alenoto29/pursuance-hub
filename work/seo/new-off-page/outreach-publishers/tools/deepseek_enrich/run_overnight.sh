#!/usr/bin/env bash
# Overnight DeepSeek enrichment: scrape author pages (free) then deep-profile
# every target with DeepSeek V4 Flash (Ollama, $0). Fully resumable — safe to
# re-run if it dies. Writes nothing to prod (that's 04_writeback.py, tomorrow).
#
#   bash tools/deepseek_enrich/run_overnight.sh            # full run
#   nohup bash tools/deepseek_enrich/run_overnight.sh >/dev/null 2>&1 &   # detached
#
# Laptop: plug in power, disable sleep (caffeinate is used below on macOS).
set -uo pipefail
cd "$(dirname "$0")/../.." || exit 1                 # -> outreach-publishers/

TS=$(date +%Y%m%d_%H%M%S)
LOG=".tmp/dse/run_${TS}.log"
mkdir -p .tmp/dse
SCRAPE_WORKERS="${SCRAPE_WORKERS:-6}"
PROFILE_WORKERS="${PROFILE_WORKERS:-4}"

# keep macOS awake for the duration (no-op if caffeinate missing)
CAFFEINATE=""
command -v caffeinate >/dev/null 2>&1 && CAFFEINATE="caffeinate -i"

{
  echo "=== DeepSeek overnight enrichment $(date) ==="
  echo "[1/3] targets"
  python3 tools/deepseek_enrich/01_targets.py

  echo; echo "[2/3] scrape (workers=$SCRAPE_WORKERS) $(date)"
  $CAFFEINATE python3 tools/deepseek_enrich/02_scrape.py --workers "$SCRAPE_WORKERS"

  echo; echo "[3/3] profile (workers=$PROFILE_WORKERS) $(date)"
  $CAFFEINATE python3 tools/deepseek_enrich/03_profile.py --workers "$PROFILE_WORKERS"

  echo; echo "=== DONE $(date) ==="
  echo "scraped: $(ls .tmp/dse/scraped 2>/dev/null | wc -l | tr -d ' ')  profiles: $(ls .tmp/dse/profiles 2>/dev/null | wc -l | tr -d ' ')"
  echo "errors: $(wc -l < .tmp/dse/errors.log 2>/dev/null || echo 0)"
  echo "Next: review sample, then 'export ACCESS_TOKEN=... && python3 tools/deepseek_enrich/04_writeback.py' (dry-run)"
} 2>&1 | tee "$LOG"
