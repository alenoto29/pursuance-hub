import json
import yaml
from pathlib import Path
import pandas as pd
from lib.export import write_outputs

HERE = Path(__file__).parent


def main():
    cfg = yaml.safe_load((HERE / "config.yaml").read_text())
    forecast_obj = json.loads((HERE / cfg["paths"]["forecast"]).read_text())
    feats = pd.read_csv(HERE / cfg["paths"]["features"])
    # date for filename comes from last history row (no Date.now in scripts is fine here)
    last = forecast_obj["history"][-1]["date"]
    xlsx = HERE / f"pun_forecast_{last}.xlsx"
    djson = HERE / cfg["paths"]["dashboard_json"]
    write_outputs(forecast_obj, feats, xlsx, djson)
    print(f"OK: {xlsx.name} + {djson.name}")


if __name__ == "__main__":
    main()
