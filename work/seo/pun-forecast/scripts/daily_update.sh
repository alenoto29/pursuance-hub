#!/bin/bash
# Daily PUN forecast refresh — deterministic replica of the /pun-update
# runtime rules (skills/pun-update/SKILL.md). Registered as a launchd job
# by scripts/install-launchd.sh; manual runs are safe (idempotent same-day).
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"   # .../work/seo/pun-forecast/scripts
PROJ="$(dirname "$HERE")"                              # .../work/seo/pun-forecast
REPO="$(cd "$PROJ/../.." && pwd)"                      # repo root
LOG="$PROJ/.tmp/daily_update.log"

parse_origin() {
  grep -Eo 'weekly origin [0-9]{4}-[0-9]{2}-[0-9]{2}' <<<"$1" | tail -1 | awk '{print $3}'
}
parse_gate() {
  grep -Eo 'gate (PASS|FAIL)' <<<"$1" | tail -1 | awk '{print $2}'
}

notify() {
  /usr/bin/osascript -e "display notification \"$1\" with title \"pun-update\"" 2>/dev/null || true
}
log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" >>"$LOG"; }

main() {
  mkdir -p "$PROJ/.tmp"
  # rotate: keep the tail when the log passes 1 MB
  if [ -f "$LOG" ] && [ "$(wc -c <"$LOG")" -gt 1048576 ]; then
    tail -n 500 "$LOG" >"$LOG.tmp" && mv "$LOG.tmp" "$LOG"
  fi
  log "=== run start ==="

  cd "$REPO" || { notify "pun-update: repo missing"; exit 1; }
  if ! git pull --rebase --autostash origin main >>"$LOG" 2>&1; then
    git rebase --abort >>"$LOG" 2>&1 || true
    log "git pull failed — run skipped (rebase aborted, repo restored)"
    notify "pun-update: git pull failed — run skipped"
    exit 1
  fi

  out="$("$PROJ/.venv/bin/python" "$PROJ/run_all.py" 2>&1)"
  status=$?
  printf '%s\n' "$out" >>"$LOG"
  if [ $status -ne 0 ]; then
    log "pipeline FAILED (exit $status)"
    notify "pun-update: pipeline failed — see .tmp/daily_update.log"
    exit 1
  fi

  origin="$(parse_origin "$out")"
  verdict="$(parse_gate "$out")"
  if [ -z "$origin" ] || [ -z "$verdict" ]; then
    log "export line not found in pipeline output"
    notify "pun-update: export line missing — see log"
    exit 1
  fi
  log "origin=$origin gate=$verdict"

  if [ "$verdict" = "FAIL" ]; then
    log "gate FAIL — forecast NOT published (tree left dirty for inspection)"
    notify "pun-update: gate FAIL origin $origin — NOT published"
    exit 0
  fi

  # Immutability guard: a modified already-tracked snapshot must never be
  # committed (SKILL.md rule 5). New untracked files ('??') are the safe case.
  modified="$(git status --porcelain -- work/seo/pun-forecast/data/forecasts/ | grep -v '^??' || true)"
  if [ -n "$modified" ]; then
    printf '%s\n' "$modified" | awk '{print $2}' | while read -r f; do git restore -- "$f"; done
    log "immutability guard tripped: $modified"
    notify "pun-update: committed snapshot re-generated differently — restored, NOT pushed"
    exit 0
  fi

  if [ -z "$(git status --porcelain -- work/seo/pun-forecast/data/forecasts/ work/seo/pun-forecast/dashboard.json)" ]; then
    log "no changes to publish"
    exit 0
  fi

  git add work/seo/pun-forecast/data/forecasts/ work/seo/pun-forecast/dashboard.json
  new_snapshot="$(git diff --cached --name-only --diff-filter=A -- work/seo/pun-forecast/data/forecasts/)"
  if [ -n "$new_snapshot" ]; then
    msg="add: pun-forecast $origin snapshot"
  else
    msg="update: pun-forecast dashboard (origin $origin)"
  fi
  if ! git commit -m "$msg" >>"$LOG" 2>&1; then
    log "commit failed"
    notify "pun-update: commit failed — see log"
    exit 1
  fi
  if ! git pull --rebase --autostash origin main >>"$LOG" 2>&1; then
    git rebase --abort >>"$LOG" 2>&1 || true
    log "post-commit pull failed (rebase aborted, commit kept locally)"
    notify "pun-update: pull failed — commit local only"
    exit 1
  fi
  if ! git push origin main >>"$LOG" 2>&1; then
    log "push failed (commit kept locally)"
    notify "pun-update: push failed — commit local only"
    exit 1
  fi
  log "published: $msg"
  notify "pun-update: $origin published (gate $verdict)"
}

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  main "$@"
fi
