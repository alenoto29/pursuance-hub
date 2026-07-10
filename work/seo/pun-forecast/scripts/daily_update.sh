#!/bin/bash
# Daily PUN forecast refresh — deterministic replica of the /pun-update
# runtime rules (skills/pun-update/SKILL.md). Registered as a launchd job
# by scripts/install-launchd.sh; manual runs are safe (idempotent same-day).
#
# Runs in a DEDICATED PRODUCTION WORKTREE pinned to PROD_BRANCH, never in the
# checkout a human is working in. Three properties this buys, each of which
# broke in production before:
#
#   1. Paths. The repo root is asked of git, never counted in `../..` — the
#      old script hardcoded the depth and silently addressed work/work/seo/...
#      after work/ moved under work/seo/, so every publish became a no-op.
#   2. Branch. A scheduled job must not commit onto whatever branch a human
#      left checked out, nor rebase that branch onto main behind their back.
#   3. Reachability. The forecast is a function of the 18:30 cutoff, not of
#      GitHub being up. Generate and commit locally; push is best-effort and
#      retried by the next run.
#
# The forecast is ALWAYS archived and published. `drift` is monitoring, not a
# publication gate: withholding the days the model finds hard is how a public
# track record becomes a highlight reel.
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"   # <worktree>/work/seo/pun-forecast/scripts
PROJ="$(dirname "$HERE")"                              # <worktree>/work/seo/pun-forecast
LOG="$PROJ/.tmp/daily_update.log"
PROD_BRANCH="${PUN_PROD_BRANCH:-pun-prod}"
PUBLISH_REF="${PUN_PUBLISH_REF:-main}"
# Hour (Europe/Rome) from which the D+1 ENTSO-E documents are guaranteed to
# exist. launchd fires at 18:30; a run missed while the laptop slept fires at
# the next wake, which can be the following morning.
CUTOFF_HOUR="${PUN_CUTOFF_HOUR:-18}"
# overridable so the integration tests can drive the git logic without LightGBM
if [ -n "${PUN_PIPELINE_CMD:-}" ]; then
  read -r -a PIPELINE <<<"$PUN_PIPELINE_CMD"
else
  PIPELINE=("$PROJ/.venv/bin/python" "$PROJ/run_all.py")   # array: PROJ may contain spaces
fi

parse_origin() {
  grep -Eo 'forecast origin=[0-9]{4}-[0-9]{2}-[0-9]{2}' <<<"$1" | tail -1 | cut -d= -f2
}
parse_status() {
  grep -Eo 'status=(champion|degraded|fallback)' <<<"$1" | tail -1 | cut -d= -f2
}
parse_drift() {
  grep -Eo 'drift=(PASS|FAIL)' <<<"$1" | tail -1 | cut -d= -f2
}

notify() {
  /usr/bin/osascript -e "display notification \"$1\" with title \"pun-update\"" 2>/dev/null || true
}
log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" >>"$LOG"; }

# git, always rooted at the project dir: the pathspecs below are relative to it
# and cannot drift when the repo is reorganised.
g() { git -C "$PROJ" "$@"; }

main() {
  mkdir -p "$PROJ/.tmp"
  # rotate: keep the tail when the log passes 1 MB
  if [ -f "$LOG" ] && [ "$(wc -c <"$LOG")" -gt 1048576 ]; then
    tail -n 500 "$LOG" >"$LOG.tmp" && mv "$LOG.tmp" "$LOG"
  fi
  log "=== run start ==="

  if ! g rev-parse --git-dir >/dev/null 2>&1; then
    log "not a git worktree: $PROJ"
    notify "pun-update: worktree missing"
    exit 1
  fi
  branch="$(g branch --show-current)"
  if [ "$branch" != "$PROD_BRANCH" ]; then
    log "refusing to run on branch '$branch' (expected '$PROD_BRANCH') — see scripts/install-launchd.sh"
    notify "pun-update: wrong branch '$branch' — not run"
    exit 1
  fi

  # Best effort: pick up approved code and the other laptop's snapshots. A
  # failure here (GitHub down, no network) must NOT cost us the forecast.
  if g pull --rebase --autostash origin "$PUBLISH_REF" >>"$LOG" 2>&1; then
    log "synced with origin/$PUBLISH_REF"
  else
    g rebase --abort >>"$LOG" 2>&1 || true
    log "WARN: pull failed — running on local code, push retried later"
  fi

  out="$("${PIPELINE[@]}" 2>&1)"
  pipeline_status=$?
  printf '%s\n' "$out" >>"$LOG"
  if [ $pipeline_status -ne 0 ]; then
    log "pipeline FAILED (exit $pipeline_status) — no forecast produced"
    notify "pun-update: pipeline failed — see .tmp/daily_update.log"
    exit 1
  fi

  origin="$(parse_origin "$out")"
  status="$(parse_status "$out")"
  drift="$(parse_drift "$out")"
  if [ -z "$origin" ] || [ -z "$status" ] || [ -z "$drift" ]; then
    log "forecast line not found (origin='$origin' status='$status' drift='$drift')"
    notify "pun-update: forecast line missing — see log"
    exit 1
  fi
  log "origin=$origin status=$status drift=$drift"
  if [ "$drift" = "FAIL" ]; then
    log "drift FAIL — model losing to seasonal-naive on >=1 horizon; publishing anyway, investigate the backtest"
  fi
  if [ "$status" != "champion" ]; then
    log "status $status — archived with its data-quality holes recorded, not withheld"
  fi

  # Every run rewrites data/forecasts/<origin>.json, and created_utc alone makes
  # the bytes differ. Restore any already-committed snapshot the pipeline just
  # touched BEFORE deciding anything else: leaving it dirty would hand the
  # evening run a modified tracked file and cost it its publish.
  modified="$(g status --porcelain -- data/forecasts/ | grep -v '^??' || true)"
  if [ -n "$modified" ]; then
    # --porcelain prints paths relative to the repo ROOT, not to -C's cwd, so
    # the restore has to be issued from the root or it silently no-ops.
    root="$(g rev-parse --show-toplevel)"
    printf '%s\n' "$modified" | awk '{print $2}' | while read -r f; do
      git -C "$root" restore -- "$f"
    done
    log "restored already-committed snapshot(s) the run re-generated: $modified"
  fi

  # One snapshot per origin, immutable once committed — so the run that commits
  # an origin must be the one that had the full information set. A wake-up run
  # the morning after a missed 18:30 would otherwise lock the day as `degraded`
  # and get its own evening champion forecast rejected by the guard below.
  # The uncommitted snapshot on disk is simply overwritten by the 18:30 run.
  hour=$((10#$(date +%H)))
  if [ "$hour" -lt "$CUTOFF_HOUR" ]; then
    log "pre-cutoff run (${hour}h < ${CUTOFF_HOUR}h) — $origin generated ($status), NOT published; the ${CUTOFF_HOUR}:30 run owns this origin"
    notify "pun-update: pre-cutoff run — $origin generated, not published"
    exit 0
  fi

  # Past the cutoff, a re-generated committed origin is a real violation: the
  # published bytes are the product and something upstream of them changed.
  if [ -n "$modified" ]; then
    log "immutability guard tripped: $modified"
    notify "pun-update: committed snapshot re-generated differently — restored, NOT pushed"
    exit 1
  fi

  # dashboard.json is gitignored and rebuilt every run — staging it aborts
  # `git add` with "paths are ignored". The snapshots alone are the product.
  if [ -n "$(g status --porcelain -- data/forecasts/)" ]; then
    if ! g add -- data/forecasts/ >>"$LOG" 2>&1; then
      log "staging failed"
      notify "pun-update: staging failed — see log"
      exit 1
    fi
    if ! g commit -m "add: pun-forecast $origin snapshot ($status)" >>"$LOG" 2>&1; then
      log "commit failed"
      notify "pun-update: commit failed — see log"
      exit 1
    fi
    log "committed $origin ($status)"
  else
    log "snapshot for $origin already committed — nothing new to stage"
  fi

  # Anything unpushed: today's commit, or a backlog from the days GitHub was
  # unreachable (2026-07-04, -05, -09).
  if [ -z "$(g log --oneline "origin/$PUBLISH_REF..HEAD" 2>/dev/null)" ]; then
    log "nothing to push"
    notify "pun-update: $origin up to date (status $status, drift $drift)"
    exit 0
  fi

  if ! g pull --rebase --autostash origin "$PUBLISH_REF" >>"$LOG" 2>&1; then
    g rebase --abort >>"$LOG" 2>&1 || true
    log "pre-push pull failed — commit kept locally, next run retries"
    notify "pun-update: $origin committed locally, push deferred"
    exit 0
  fi
  if ! g push origin "HEAD:$PUBLISH_REF" >>"$LOG" 2>&1; then
    log "push failed — commit kept locally, next run retries"
    notify "pun-update: $origin committed locally, push deferred"
    exit 0
  fi
  log "published: $origin ($status, drift $drift)"
  notify "pun-update: $origin published (status $status, drift $drift)"
}

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  main "$@"
fi
