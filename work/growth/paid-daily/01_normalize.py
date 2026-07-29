"""Stage 01 — map sources onto the shared daily/period vocabulary."""
import sys
from paid_daily import stage_normalize
if __name__ == "__main__":
    stage_normalize(sys.argv[sys.argv.index("--config") + 1])
