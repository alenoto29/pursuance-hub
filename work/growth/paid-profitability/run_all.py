#!/usr/bin/env python3
"""User-triggered deterministic paid-acquisition analysis."""
from pathlib import Path
import argparse
import subprocess
import sys

ROOT = Path(__file__).parent

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True, help="Local manifest; never commit absolute source paths.")
    args = parser.parse_args()
    for stage in ("00_ingest.py", "01_normalize.py", "02_analyze.py", "03_render.py"):
        subprocess.run([sys.executable, str(ROOT / stage), "--config", args.config], check=True)

if __name__ == "__main__":
    main()
