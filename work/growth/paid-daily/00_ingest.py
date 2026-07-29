"""Stage 00 — validate, fingerprint and load the immutable exports."""
import sys
from paid_daily import stage_ingest
if __name__ == "__main__":
    stage_ingest(sys.argv[sys.argv.index("--config") + 1])
