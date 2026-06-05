import json
import pandas as pd


def write_outputs(forecast_obj, features_df, xlsx_path, dashboard_json_path):
    """Write the 5-sheet xlsx and dashboard.json from a run_all_models result."""
    history = pd.DataFrame(forecast_obj["history"])
    fa = pd.DataFrame(forecast_obj["forecast_a"])
    fb = pd.DataFrame(forecast_obj["forecast_b"])
    met = pd.DataFrame(forecast_obj["metrics"]).T.reset_index().rename(
        columns={"index": "model"})

    with pd.ExcelWriter(xlsx_path, engine="xlsxwriter") as xw:
        history.to_excel(xw, sheet_name="raw_daily", index=False)
        features_df.to_excel(xw, sheet_name="features", index=False)
        fa.to_excel(xw, sheet_name="forecast_A", index=False)
        fb.to_excel(xw, sheet_name="forecast_B", index=False)
        met.to_excel(xw, sheet_name="metrics", index=False)

    dashboard_json_path.write_text(json.dumps(forecast_obj, indent=2))
