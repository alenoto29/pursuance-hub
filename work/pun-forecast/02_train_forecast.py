import json
import yaml
from pathlib import Path
import pandas as pd
from lib.run_forecast import run_all_models

HERE = Path(__file__).parent
FEATURES = ["dow", "month", "doy", "year", "is_weekend", "lag_30", "lag_365", "roll_30"]


def main():
    cfg = yaml.safe_load((HERE / "config.yaml").read_text())
    daily = pd.read_csv(HERE / cfg["paths"]["pun_daily"])
    if len(daily) < cfg["history_min_days"]:
        raise SystemExit(f"Need >= {cfg['history_min_days']} days, have {len(daily)}.")
    out = run_all_models(daily, cfg, features=FEATURES)
    dest = HERE / cfg["paths"]["forecast"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, indent=2))
    print(f"OK: forecast + metrics -> {dest}")
    print(f"  metrics: {out['metrics']}")


if __name__ == "__main__":
    main()
