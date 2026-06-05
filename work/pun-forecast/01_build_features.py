import yaml
from pathlib import Path
import pandas as pd
from lib.features import build_features

HERE = Path(__file__).parent


def main():
    cfg = yaml.safe_load((HERE / "config.yaml").read_text())
    daily = pd.read_csv(HERE / cfg["paths"]["pun_daily"])
    feats = build_features(daily, horizon=cfg["horizon_days"])
    out = HERE / cfg["paths"]["features"]
    out.parent.mkdir(parents=True, exist_ok=True)
    feats.to_csv(out, index=False)
    print(f"OK: {len(feats)} feature rows -> {out}")


if __name__ == "__main__":
    main()
