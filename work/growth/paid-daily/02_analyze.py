"""Stage 02 — join cost with attribution, derive metrics and flags."""
import sys
from paid_daily import stage_analyze
if __name__ == "__main__":
    stage_analyze(sys.argv[sys.argv.index("--config") + 1])
