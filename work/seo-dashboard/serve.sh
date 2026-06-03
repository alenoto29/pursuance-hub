#!/usr/bin/env bash
# Server locale per la dashboard. Va lanciato dalla ROOT del repo (pursuance-hub)
# cosi gli iframe (graphify-out, new-transcript) sono raggiungibili.
set -e
cd "$(dirname "$0")/../.."   # -> pursuance-hub
PORT="${1:-8080}"
echo "SEO Dashboard -> http://localhost:${PORT}/work/seo-dashboard/"
echo "Ctrl+C per fermare."
python3 -m http.server "$PORT"
