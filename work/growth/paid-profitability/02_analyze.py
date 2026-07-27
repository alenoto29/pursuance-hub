from paid_profitability import stage_analyze
import argparse
if __name__ == "__main__":
 p=argparse.ArgumentParser(); p.add_argument("--config", required=True); stage_analyze(p.parse_args().config)
