#!/usr/bin/env bash
# Server locale per la dashboard, CON compressione gzip (vedi serve.py).
# Va lanciato dalla ROOT del repo (pursuance-hub) cosi gli iframe
# (graphify-out, new-transcript) sono raggiungibili.
set -e
HERE="$(dirname "$0")"
cd "$HERE/../.."            # -> pursuance-hub
PORT="${1:-8080}"
python3 "work/seo/seo-dashboard/serve.py" "$PORT"
