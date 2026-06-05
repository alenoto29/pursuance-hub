"""Build daily-average PUN CSV from GME MGP yearly XML zips.

Manual data acquisition (GME requires in-browser terms acceptance):
  1. Open https://www.mercatoelettrico.org/Home/Esiti/Elettricita/MGP/Download/Download
  2. Accept terms, select MGP / Prezzi, pick year(s), download the XML zip(s).
  3. Drop the .zip files into data/raw/zips/
  4. Run: python3 00_fetch_pun.py
"""
import sys
import yaml
from pathlib import Path
from lib.ingest import daily_from_zips

HERE = Path(__file__).parent


def main():
    cfg = yaml.safe_load((HERE / "config.yaml").read_text())
    zips_dir = HERE / cfg["paths"]["raw_zips"]
    out = HERE / cfg["paths"]["pun_daily"]
    zips_dir.mkdir(parents=True, exist_ok=True)
    df = daily_from_zips(zips_dir)
    if df.empty:
        print(f"WARN: no PUN rows. Drop GME zips into {zips_dir} (see module docstring).")
        sys.exit(1)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"OK: {len(df)} daily PUN rows {df['date'].iloc[0]}..{df['date'].iloc[-1]} -> {out}")


if __name__ == "__main__":
    main()
