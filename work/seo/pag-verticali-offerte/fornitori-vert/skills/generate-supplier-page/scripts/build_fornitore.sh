#!/usr/bin/env bash
# Single-shot pipeline: rebuild luce+gas for a fornitore from ARERA snapshot.
# Usage: ./build_fornitore.sh <slug> <snap-date> [italy-mese-anno]
# Example: ./build_fornitore.sh a2a 2026-05-04 "maggio 2026"
set -euo pipefail

if [ $# -lt 2 ]; then
    echo "Usage: $0 <fornitore-slug> <snap-date YYYY-MM-DD> [italy-mese-anno]"
    echo "Example: $0 a2a 2026-05-04 \"maggio 2026\""
    exit 1
fi

F="$1"
SNAP="$2"
ITALY_MY="${3:-$(date +"%B %Y" | sed 's/.*/\L&/' | sed 's/January/gennaio/;s/February/febbraio/;s/March/marzo/;s/April/aprile/;s/May/maggio/;s/June/giugno/;s/July/luglio/;s/August/agosto/;s/September/settembre/;s/October/ottobre/;s/November/novembre/;s/December/dicembre/')}"

# Resolve paths from this script location
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(dirname "$SCRIPT_DIR")"
FV_DIR="$(cd "$SKILL_DIR/../.." && pwd)"      # fornitori-vert/
ROOT="$(cd "$FV_DIR/../../.." && pwd)"        # repo root (pursuance-hub)
FORN_DIR="$FV_DIR/$F"
SNAP_NO_DASH="${SNAP//-/}"

if [ ! -d "$FORN_DIR" ]; then
    echo "ERROR: $FORN_DIR not found. Bootstrap fornitore first (folders + master entry + schemas + seo_frame)."
    exit 1
fi

echo "=== Build $F (luce+gas) snap=$SNAP italy=$ITALY_MY ==="

echo "P1 extract offers"
python3 "$SCRIPT_DIR/extract_offers.py" \
    --xml-luce "$ROOT/work/seo/arera/$SNAP/PO_Offerte_E_MLIBERO_${SNAP_NO_DASH}.xml" \
    --xml-gas "$ROOT/work/seo/arera/$SNAP/PO_Offerte_G_MLIBERO_${SNAP_NO_DASH}.xml" \
    --master "$FV_DIR/_data/fornitori-master.json" \
    --fornitore "$F" \
    --snap-date "$SNAP" \
    --out "$FORN_DIR/input/offerte_extracted.json"

echo "P1b enrich sconti"
python3 "$SCRIPT_DIR/enrich_sconti.py" \
    --offerte "$FORN_DIR/input/offerte_extracted.json" \
    --xml-luce "$ROOT/work/seo/arera/$SNAP/PO_Offerte_E_MLIBERO_${SNAP_NO_DASH}.xml" \
    --xml-gas "$ROOT/work/seo/arera/$SNAP/PO_Offerte_G_MLIBERO_${SNAP_NO_DASH}.xml"

for AXIS in luce gas; do
    echo ""
    echo "=== AXIS $AXIS ==="
    echo "B3 assemble"
    python3 "$SCRIPT_DIR/assemble.py" \
        --fornitore "$F" --axis "$AXIS" \
        --master "$FV_DIR/_data/fornitori-master.json" \
        --offerte "$FORN_DIR/input/offerte_extracted.json" \
        --reviews "$FORN_DIR/input/reviews.json" \
        --seo "$FORN_DIR/.validation/seo_frame_${AXIS}.json" \
        --out-dir "$FORN_DIR/builds/$AXIS" \
        --italy-mese-anno "$ITALY_MY"

    echo "B5 schema inject"
    python3 "$SCRIPT_DIR/schema_inject.py" \
        --build-dir "$FORN_DIR/builds/$AXIS" \
        --schema-variant A \
        --schemas-dir "$FORN_DIR/schemas" \
        --axis "$AXIS" \
        --offerte "$FORN_DIR/input/offerte_extracted.json" \
        --master "$FV_DIR/_data/fornitori-master.json" \
        --fornitore "$F"

    # Refresh schema_full.json snapshot
    python3 -c "
import json
m = json.load(open('$FORN_DIR/builds/$AXIS/metadata.json'))
schema = m.get('schema_jsonld')
if schema:
    open('$FORN_DIR/builds/$AXIS/schema_full.json', 'w').write(json.dumps(schema, indent=2, ensure_ascii=False))
"

    echo "B6 gates"
    python3 "$SCRIPT_DIR/run_gates.py" \
        --build-dir "$FORN_DIR/builds/$AXIS" \
        --master "$FV_DIR/_data/fornitori-master.json" \
        --fornitore "$F" 2>&1 | grep -E "^Verdict|^  Result"
done

echo ""
echo "=== DONE $F luce+gas ==="
echo "Output: $FORN_DIR/builds/{luce,gas}/codice_intro.html + codice_testo.html"
