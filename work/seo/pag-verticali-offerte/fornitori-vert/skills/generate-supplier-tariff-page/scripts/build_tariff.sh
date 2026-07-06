#!/bin/bash
# Orchestrator Skill B: assemble + schema_inject + run_gates per fornitore × tariff axis.
#
# Usage: ./build_tariff.sh <fornitore-slug> <snap-date YYYY-MM-DD> [italy-mese-anno]
# Example: ./build_tariff.sh a2a 2026-05-04 "maggio 2026"
#
# Prerequisites (one-time per fornitore):
#   - work/seo/arera/<various dates>/PO_Offerte_{E,G}_MLIBERO_*.xml exist
#   - {fornitore}/input/offerte_extracted.json exists (from Skill A pipeline P1)
#   - {fornitore}/input/historical_prices.json (run extract_history.py first if missing)
#   - {fornitore}/input/reviews.json exists
#   - {fornitore}/.validation/seo_frame_{prezzo-fisso,prezzo-variabile}.json exist
#   - {fornitore}/schemas/{prezzo-fisso,prezzo-variabile}_option_A.json exist
#   - _data/fornitori-master.json has entry with `piva` field
set -euo pipefail

FORN="${1:?missing fornitore slug}"
SNAP="${2:?missing snap date YYYY-MM-DD}"
ITALY_MY="${3:-}"

ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
SKILL_B="$ROOT/skills/generate-supplier-tariff-page"
SKILL_A="$ROOT/skills/generate-supplier-page"

cd "$ROOT"

# Ensure historical prices exist; extract if missing
HIST="$FORN/input/historical_prices.json"
if [ ! -f "$HIST" ]; then
  echo "[hist] generating $HIST..."
  python3 "$SKILL_B/scripts/extract_history.py" \
    --fornitore "$FORN" \
    --master _data/fornitori-master.json \
    --arera-root ../../arera \
    --out "$HIST"
fi

for AXIS in prezzo-fisso prezzo-variabile; do
  echo
  echo "=== AXIS $AXIS ==="
  BUILD="$FORN/builds/$AXIS"
  SEO="$FORN/.validation/seo_frame_${AXIS}.json"
  if [ ! -f "$SEO" ]; then
    echo "  SKIP: $SEO not found"
    continue
  fi

  if [ -n "$ITALY_MY" ]; then
    python3 "$SKILL_B/scripts/assemble_tariff.py" \
      --fornitore "$FORN" --axis "$AXIS" \
      --master _data/fornitori-master.json \
      --offerte "$FORN/input/offerte_extracted.json" \
      --historical "$HIST" \
      --reviews "$FORN/input/reviews.json" \
      --seo "$SEO" \
      --out-dir "$BUILD" \
      --italy-mese-anno "$ITALY_MY"
  else
    python3 "$SKILL_B/scripts/assemble_tariff.py" \
      --fornitore "$FORN" --axis "$AXIS" \
      --master _data/fornitori-master.json \
      --offerte "$FORN/input/offerte_extracted.json" \
      --historical "$HIST" \
      --reviews "$FORN/input/reviews.json" \
      --seo "$SEO" \
      --out-dir "$BUILD"
  fi

  python3 "$SKILL_A/scripts/schema_inject.py" \
    --build-dir "$BUILD" \
    --schema-variant A \
    --schemas-dir "$FORN/schemas" \
    --axis "$AXIS" \
    --offerte "$FORN/input/offerte_extracted.json" \
    --master _data/fornitori-master.json \
    --fornitore "$FORN"

  python3 "$SKILL_A/scripts/run_gates.py" \
    --build-dir "$BUILD" \
    --master _data/fornitori-master.json \
    --fornitore "$FORN"

  python3 "$SKILL_B/scripts/build_preview.py" --build-dir "$BUILD"
done

echo
echo "=== DONE $FORN prezzo-fisso + prezzo-variabile ==="
echo "Output: $FORN/builds/{prezzo-fisso,prezzo-variabile}/"
