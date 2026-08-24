"""Run the whole pipeline: 00 -> 03."""
import sys
from paid_daily import stage_ingest, stage_normalize, stage_analyze, stage_render

if __name__ == "__main__":
    config = sys.argv[sys.argv.index("--config") + 1]
    for stage in (stage_ingest, stage_normalize, stage_analyze, stage_render):
        result = stage(config)
        print(f"{stage.__name__}: ok")
    print(f"daily rows: {len(result['daily_rows'])} | period rows: {len(result['period_rows'])}")
    print("outputs/ -> daily_latest.csv, period_campaign.csv, daily_latest.json, dashboard.html, cohort.html")
