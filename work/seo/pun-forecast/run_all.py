"""Run the full PUN v2 pipeline: fetch -> exog -> matrix -> train/forecast -> export."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
STEPS = ["00_fetch_pun.py", "01_fetch_exog.py", "02_build_features.py",
         "03_train_forecast.py", "04_export.py"]


def main():
    for step in STEPS:
        print(f"\n=== {step} ===")
        r = subprocess.run([sys.executable, str(HERE / step)])
        if r.returncode != 0:
            sys.exit(f"FAILED at {step}")
    print("\nPipeline OK. Serve dashboard: python3 -m http.server")


if __name__ == "__main__":
    main()
