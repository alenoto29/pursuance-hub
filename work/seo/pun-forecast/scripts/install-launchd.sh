#!/bin/bash
# One-time setup for the daily PUN refresh: a dedicated production worktree
# plus the launchd job that drives it.
#
# THIS LAPTOP ONLY — installing on both machines can push conflicting bytes
# for the same origin (snapshot immutability violation).
#
# Cutoff is 18:30 Europe/Rome, not 13:30. ENTSO-E guarantees the day-ahead
# generation (A71) and wind/solar (A69) documents for D+1 only by 18:00
# Brussels (MoP ref2 DDD). A 13:30 run trains on features the backtest replays
# from history but production never receives — the model was being scored on an
# information set it did not have. The pipeline now records that gap as
# `status: degraded` rather than pretending it away, but the schedule should
# not manufacture it every single day.
#
# The job runs from PROD_WORKTREE, pinned to PROD_BRANCH. It never touches the
# checkout you work in, and never commits to whatever branch you left open.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEV_PROJ="$(dirname "$HERE")"
REPO="$(git -C "$DEV_PROJ" rev-parse --show-toplevel)"
REL="$(git -C "$DEV_PROJ" rev-parse --show-prefix)"   # work/seo/pun-forecast/
REL="${REL%/}"

LABEL="com.pun-update"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
PROD_WORKTREE="${PUN_PROD_WORKTREE:-$HOME/pun-forecast-prod}"
PROD_BRANCH="${PUN_PROD_BRANCH:-pun-prod}"
PROD_PROJ="$PROD_WORKTREE/$REL"

# --- production worktree, pinned to PROD_BRANCH tracking origin/main ---
git -C "$REPO" fetch origin main
if [ -d "$PROD_WORKTREE" ]; then
  echo "OK: reusing worktree $PROD_WORKTREE"
elif git -C "$REPO" show-ref --verify --quiet "refs/heads/$PROD_BRANCH"; then
  git -C "$REPO" worktree add "$PROD_WORKTREE" "$PROD_BRANCH"
else
  git -C "$REPO" worktree add "$PROD_WORKTREE" -b "$PROD_BRANCH" origin/main
fi
actual="$(git -C "$PROD_PROJ" branch --show-current)"
[ "$actual" = "$PROD_BRANCH" ] || { echo "FAIL: worktree on '$actual', expected '$PROD_BRANCH'"; exit 1; }

# --- gitignored state the worktree cannot inherit from the branch ---
# ENTSO-E token: without it every run is degraded (entsoe features all NaN).
if [ ! -f "$PROD_PROJ/docs/superpowers/entsoe.env" ]; then
  if [ -f "$DEV_PROJ/docs/superpowers/entsoe.env" ]; then
    mkdir -p "$PROD_PROJ/docs/superpowers"
    cp "$DEV_PROJ/docs/superpowers/entsoe.env" "$PROD_PROJ/docs/superpowers/entsoe.env"
    chmod 600 "$PROD_PROJ/docs/superpowers/entsoe.env"
    echo "OK: ENTSO-E token copied into the production worktree"
  else
    echo "WARN: no docs/superpowers/entsoe.env — every forecast will be 'degraded'"
  fi
fi
# Raw caches (~77 MB): seeding beats re-downloading four years of meteo/ENTSO-E.
if [ ! -d "$PROD_PROJ/data/raw" ] && [ -d "$DEV_PROJ/data/raw" ]; then
  cp -R "$DEV_PROJ/data/raw" "$PROD_PROJ/data/raw"
  echo "OK: raw caches seeded from $DEV_PROJ"
fi
if [ ! -x "$PROD_PROJ/.venv/bin/python" ]; then
  echo "creating venv (LightGBM needs 'brew install libomp')..."
  python3 -m venv "$PROD_PROJ/.venv"
  "$PROD_PROJ/.venv/bin/pip" install -q -r "$PROD_PROJ/requirements.txt"
  echo "OK: venv ready"
fi

# --- launchd job, driving the production worktree's copy of the script ---
mkdir -p "$HOME/Library/LaunchAgents"
cat >"$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array>
    <string>/bin/bash</string>
    <string>$PROD_PROJ/scripts/daily_update.sh</string>
  </array>
  <key>EnvironmentVariables</key>
  <dict>
    <key>PUN_PROD_BRANCH</key><string>$PROD_BRANCH</string>
  </dict>
  <key>StartCalendarInterval</key>
  <dict>
    <key>Hour</key><integer>18</integer>
    <key>Minute</key><integer>30</integer>
  </dict>
  <key>StandardOutPath</key><string>/tmp/pun-update-launchd.log</string>
  <key>StandardErrorPath</key><string>/tmp/pun-update-launchd.log</string>
</dict>
</plist>
EOF

launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo "OK: $LABEL installed — daily 18:30 from $PROD_PROJ (branch $PROD_BRANCH)"
echo "    (a run missed while asleep fires at next wake; powered off = skipped)"
launchctl print "gui/$(id -u)/$LABEL" | grep -E "state|program" | head -5
