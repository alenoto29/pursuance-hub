#!/bin/bash
# Unit test for the parse functions in daily_update.sh (sourced; the
# BASH_SOURCE guard in daily_update.sh keeps main from running).
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/daily_update.sh"

pass_line="OK: dashboard.json — weekly origin 2026-06-26, 9 archived forecasts, gate PASS -> dashboard.json"
fail_line="OK: dashboard.json — weekly origin 2026-07-01, 10 archived forecasts, gate FAIL -> dashboard.json"
multi="$(printf 'walk-forward: 52 origins\n%s\ntrailing noise' "$pass_line")"

t=0; f=0
check() { # desc expected actual
  if [ "$2" = "$3" ]; then t=$((t+1)); else f=$((f+1)); echo "FAIL: $1 (expected '$2', got '$3')"; fi
}
check "origin from PASS line" "2026-06-26" "$(parse_origin "$pass_line")"
check "gate from PASS line"   "PASS"       "$(parse_gate "$pass_line")"
check "origin from FAIL line" "2026-07-01" "$(parse_origin "$fail_line")"
check "gate from FAIL line"   "FAIL"       "$(parse_gate "$fail_line")"
check "origin from multiline" "2026-06-26" "$(parse_origin "$multi")"
check "gate from multiline"   "PASS"       "$(parse_gate "$multi")"
check "missing origin -> empty" "" "$(parse_origin "no export line here")"
check "missing gate -> empty"   "" "$(parse_gate "no export line here")"

echo "$t passed, $f failed"
[ $f -eq 0 ]
