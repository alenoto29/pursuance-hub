#!/bin/bash
# Tests for scripts/daily_update.sh.
#
# The old suite only exercised the two grep helpers. It passed green for four
# days while the scheduler published nothing at all: the parse functions were
# never the part that broke. What broke was the repo path, the branch it ran
# on, the ignored file it tried to stage, and what it did when GitHub was
# unreachable. Everything below drives the real script against a real (throwaway)
# git repo with a stub pipeline, so those four failures are reproducible.
set -uo pipefail

SCRIPT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/daily_update.sh"
t=0; f=0
check() { # desc expected actual
  if [ "$2" = "$3" ]; then t=$((t+1)); else f=$((f+1)); echo "FAIL: $1"; echo "  expected: '$2'"; echo "  actual:   '$3'"; fi
}
contains() { # desc haystack needle
  if grep -qF -- "$3" <<<"$2"; then t=$((t+1)); else f=$((f+1)); echo "FAIL: $1 (missing '$3')"; fi
}
lacks() { # desc haystack needle
  if grep -qF -- "$3" <<<"$2"; then f=$((f+1)); echo "FAIL: $1 (unexpected '$3')"; else t=$((t+1)); fi
}

# --- unit: output parsing -----------------------------------------------------
# shellcheck source=daily_update.sh
source "$SCRIPT"

line="OK: forecast origin=2026-07-10 status=degraded drift=FAIL -> data/forecasts/2026-07-10.json"
multi="$(printf 'walk-forward: 52 origins\ndrift: FAIL | coverage: [0.75]\n%s\ntrailing noise' "$line")"
check "origin from forecast line" "2026-07-10" "$(parse_origin "$line")"
check "status from forecast line" "degraded"   "$(parse_status "$line")"
check "drift from forecast line"  "FAIL"       "$(parse_drift "$line")"
check "origin from multiline"     "2026-07-10" "$(parse_origin "$multi")"
check "status from multiline"     "degraded"   "$(parse_status "$multi")"
check "drift from multiline"      "FAIL"       "$(parse_drift "$multi")"
check "champion parses"           "champion"   "$(parse_status "forecast origin=2026-07-10 status=champion drift=PASS")"
check "missing origin -> empty"   ""           "$(parse_origin "no forecast line here")"
check "missing status -> empty"   ""           "$(parse_status "no forecast line here")"
check "missing drift -> empty"    ""           "$(parse_drift "no forecast line here")"

# --- integration harness ------------------------------------------------------
# A bare "origin" + a clone pinned to pun-prod, laid out exactly like the repo
# (work/seo/pun-forecast/...) so a wrong-depth path is a test failure, not a
# silent no-op.
REL="work/seo/pun-forecast"
SANDBOX=""
cleanup() { [ -n "$SANDBOX" ] && rm -rf "$SANDBOX"; }
trap cleanup EXIT

setup() { # -> SANDBOX/{origin.git,prod}
  SANDBOX="$(mktemp -d)"
  git init -q --bare "$SANDBOX/origin.git"
  git init -q "$SANDBOX/seed"
  (
    cd "$SANDBOX/seed"
    git config user.email t@t.t; git config user.name t
    mkdir -p "$REL/data/forecasts" "$REL/scripts"
    touch "$REL/data/forecasts/.gitkeep"   # as in the real repo: git has no empty dirs
    printf 'data/raw/\n.tmp/\ndashboard.json\n.venv/\n' >"$REL/.gitignore"
    cp "$SCRIPT" "$REL/scripts/daily_update.sh"
    git add -A >/dev/null && git commit -qm "seed"
    git remote add origin "$SANDBOX/origin.git"
    git push -q origin HEAD:main
  )
  git clone -q "$SANDBOX/origin.git" "$SANDBOX/prod"
  (
    cd "$SANDBOX/prod"
    git config user.email t@t.t; git config user.name t
    git checkout -qb pun-prod origin/main
  )
}

# stub pipeline: writes the snapshot + an ignored dashboard.json, prints the
# line the scheduler parses. $1 origin, $2 status, $3 drift.
stub() {
  local proj="$SANDBOX/prod/$REL"
  cat >"$SANDBOX/pipeline.sh" <<EOF
#!/bin/bash
echo '{"origin":"$1","status":"$2"}' > "$proj/data/forecasts/$1.json"
echo '{"regenerated":true}' > "$proj/dashboard.json"
echo "OK: forecast origin=$1 status=$2 drift=$3 -> data/forecasts/$1.json"
EOF
  chmod +x "$SANDBOX/pipeline.sh"
  echo "$SANDBOX/pipeline.sh"
}

run_scheduler() { # runs the prod copy; env drives branch + stub pipeline
  # cutoff 0 by default: the suite must not depend on the wall clock
  PUN_PIPELINE_CMD="$1" PUN_PROD_BRANCH="${2:-pun-prod}" \
    PUN_CUTOFF_HOUR="${PUN_TEST_CUTOFF:-0}" \
    bash "$SANDBOX/prod/$REL/scripts/daily_update.sh" 2>&1
}

pushed_files() { git -C "$SANDBOX/origin.git" ls-tree -r --name-only main; }
prod_log() { cat "$SANDBOX/prod/$REL/.tmp/daily_update.log" 2>/dev/null; }

# --- 1. happy path: snapshot reaches origin/main ------------------------------
setup
run_scheduler "$(stub 2026-07-10 champion PASS)" >/dev/null
contains "publishes the snapshot to origin main" "$(pushed_files)" "$REL/data/forecasts/2026-07-10.json"
contains "logs the origin"  "$(prod_log)" "origin=2026-07-10 status=champion drift=PASS"
msg="$(git -C "$SANDBOX/origin.git" log -1 --pretty=%s main)"
check "commit message carries status" "add: pun-forecast 2026-07-10 snapshot (champion)" "$msg"
cleanup

# --- 2. pathspec resolves from the project dir, not a hardcoded depth ---------
# This is the regression that stopped four days of publishing. The snapshot
# lives at work/seo/pun-forecast/data/forecasts/; a `../..` root addresses
# work/work/seo/... and stages nothing.
setup
out="$(run_scheduler "$(stub 2026-07-10 champion PASS)")"
lacks "does not report an empty publish" "$(prod_log)" "nothing to push"
check "exactly one snapshot pushed" "1" "$(pushed_files | grep -c 'data/forecasts/.*\.json')"
cleanup

# --- 3. gitignored dashboard.json is never staged -----------------------------
setup
run_scheduler "$(stub 2026-07-10 champion PASS)" >/dev/null
lacks "dashboard.json not pushed" "$(pushed_files)" "dashboard.json"
lacks "no git-add ignore error"   "$(prod_log)" "paths are ignored"
cleanup

# --- 4. wrong branch: refuse to run ------------------------------------------
setup
(cd "$SANDBOX/prod" && git checkout -q -b feature/attribution-flows)
out="$(run_scheduler "$(stub 2026-07-10 champion PASS)")"
rc=$?
check "aborts on a foreign branch" "1" "$rc"
contains "explains the refusal" "$(prod_log)" "refusing to run on branch 'feature/attribution-flows'"
# without the pin the job would run a colleague's WIP code and publish from it
check "nothing published from a foreign branch" "" "$(pushed_files | grep 'data/forecasts/.*json' || true)"
check "pipeline never ran" "" "$(ls "$SANDBOX/prod/$REL/data/forecasts/" | grep json || true)"
cleanup

# --- 5. GitHub unreachable: forecast still produced, push retried later -------
setup
git -C "$SANDBOX/prod" remote set-url origin "$SANDBOX/does-not-exist.git"
run_scheduler "$(stub 2026-07-10 champion PASS)" >/dev/null
rc=$?
check "outage is not a failure" "0" "$rc"
[ -f "$SANDBOX/prod/$REL/data/forecasts/2026-07-10.json" ] \
  && { t=$((t+1)); } || { f=$((f+1)); echo "FAIL: forecast must be generated during an outage"; }
contains "commit kept locally" "$(prod_log)" "committed 2026-07-10"
contains "push deferred, not lost" "$(prod_log)" "commit kept locally, next run retries"
# GitHub comes back: the backlog is pushed on the next run
git -C "$SANDBOX/prod" remote set-url origin "$SANDBOX/origin.git"
run_scheduler "$(stub 2026-07-11 champion PASS)" >/dev/null
contains "backlog pushed after recovery" "$(pushed_files)" "$REL/data/forecasts/2026-07-10.json"
contains "new snapshot pushed too"       "$(pushed_files)" "$REL/data/forecasts/2026-07-11.json"
cleanup

# --- 6. degraded / drift FAIL are published, not withheld ---------------------
setup
run_scheduler "$(stub 2026-07-10 degraded FAIL)" >/dev/null
contains "degraded forecast is published" "$(pushed_files)" "$REL/data/forecasts/2026-07-10.json"
contains "drift FAIL is recorded" "$(prod_log)" "drift FAIL"
contains "publishing anyway"      "$(prod_log)" "publishing anyway"
contains "status recorded"        "$(prod_log)" "status degraded"
cleanup

# --- 7. immutability: a re-generated committed snapshot is restored, not pushed
setup
run_scheduler "$(stub 2026-07-10 champion PASS)" >/dev/null
cat >"$SANDBOX/pipeline2.sh" <<EOF
#!/bin/bash
echo '{"origin":"2026-07-10","tampered":true}' > "$SANDBOX/prod/$REL/data/forecasts/2026-07-10.json"
echo "OK: forecast origin=2026-07-10 status=champion drift=PASS -> x"
EOF
chmod +x "$SANDBOX/pipeline2.sh"
run_scheduler "$SANDBOX/pipeline2.sh" >/dev/null
rc=$?
check "immutability violation fails the run" "1" "$rc"
contains "guard tripped" "$(prod_log)" "immutability guard tripped"
lacks "tampered bytes not committed" \
  "$(git -C "$SANDBOX/prod" show "HEAD:$REL/data/forecasts/2026-07-10.json")" "tampered"
# the restore must actually happen — a no-op restore leaves the tree dirty and
# poisons every later run
check "tampered file restored on disk" "" \
  "$(git -C "$SANDBOX/prod" status --porcelain -- "$REL/data/forecasts/")"
lacks "tampered bytes gone from disk" \
  "$(cat "$SANDBOX/prod/$REL/data/forecasts/2026-07-10.json")" "tampered"
cleanup

# --- 8. pipeline crash: nothing is published ---------------------------------
setup
printf '#!/bin/bash\necho boom >&2\nexit 3\n' >"$SANDBOX/crash.sh"; chmod +x "$SANDBOX/crash.sh"
run_scheduler "$SANDBOX/crash.sh" >/dev/null
rc=$?
check "crash exits non-zero" "1" "$rc"
check "nothing pushed on crash" "" "$(pushed_files | grep 'data/forecasts/.*json' || true)"
contains "crash logged" "$(prod_log)" "pipeline FAILED (exit 3)"
cleanup

# --- 9. same-day re-run is idempotent ----------------------------------------
setup
run_scheduler "$(stub 2026-07-10 champion PASS)" >/dev/null
run_scheduler "$(stub 2026-07-10 champion PASS)" >/dev/null
rc=$?
check "re-run succeeds" "0" "$rc"
contains "re-run stages nothing new" "$(prod_log)" "already committed"
check "still one commit for the origin" "1" \
  "$(git -C "$SANDBOX/prod" log --oneline --grep='2026-07-10 snapshot' | wc -l | tr -d ' ')"
cleanup

# --- 10. pre-cutoff run generates but does not claim the origin --------------
# The 18:30 slot is missed (laptop asleep) and launchd fires at next wake. If
# that run committed, the day would be locked as `degraded` and the evening
# champion forecast would be rejected as an immutability violation.
setup
PUN_TEST_CUTOFF=24 run_scheduler "$(stub 2026-07-10 degraded PASS)" >/dev/null
rc=$?
check "pre-cutoff run succeeds" "0" "$rc"
contains "explains the deferral" "$(prod_log)" "NOT published; the 24:30 run owns this origin"
check "nothing published pre-cutoff" "" "$(pushed_files | grep 'data/forecasts/.*json' || true)"
[ -f "$SANDBOX/prod/$REL/data/forecasts/2026-07-10.json" ] \
  && { t=$((t+1)); } || { f=$((f+1)); echo "FAIL: pre-cutoff run must still generate the forecast"; }
# ...and the cutoff run then commits the champion snapshot over it
run_scheduler "$(stub 2026-07-10 champion PASS)" >/dev/null
contains "cutoff run publishes champion" "$(pushed_files)" "$REL/data/forecasts/2026-07-10.json"
lacks "no immutability violation" "$(prod_log)" "immutability guard tripped"
check "committed as champion" "add: pun-forecast 2026-07-10 snapshot (champion)" \
  "$(git -C "$SANDBOX/origin.git" log -1 --pretty=%s main)"
cleanup

# --- 11. a pre-cutoff re-run of a committed origin leaves the tree clean ------
# Every run rewrites the snapshot and created_utc alone changes the bytes. If a
# pre-cutoff run left that tracked file dirty, the evening run would see an
# immutability violation and publish nothing.
setup
run_scheduler "$(stub 2026-07-10 champion PASS)" >/dev/null    # committed + pushed
cat >"$SANDBOX/pipeline_rerun.sh" <<EOF
#!/bin/bash
echo '{"origin":"2026-07-10","created_utc":"later"}' > "$SANDBOX/prod/$REL/data/forecasts/2026-07-10.json"
echo "OK: forecast origin=2026-07-10 status=degraded drift=PASS -> x"
EOF
chmod +x "$SANDBOX/pipeline_rerun.sh"
PUN_TEST_CUTOFF=24 run_scheduler "$SANDBOX/pipeline_rerun.sh" >/dev/null
rc=$?
check "pre-cutoff re-run succeeds" "0" "$rc"
check "working tree left clean" "" "$(git -C "$SANDBOX/prod" status --porcelain -- "$REL/data/forecasts/")"
lacks "not reported as a violation" "$(prod_log)" "immutability guard tripped"
# the evening run can therefore still publish a fresh origin
run_scheduler "$(stub 2026-07-11 champion PASS)" >/dev/null
contains "evening run still publishes" "$(pushed_files)" "$REL/data/forecasts/2026-07-11.json"
cleanup

echo "$t passed, $f failed"
[ $f -eq 0 ]
