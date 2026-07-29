"""Stage 03 — write CSV, JSON and the standalone dashboard."""
import sys
from paid_daily import stage_render
if __name__ == "__main__":
    stage_render(sys.argv[sys.argv.index("--config") + 1])
