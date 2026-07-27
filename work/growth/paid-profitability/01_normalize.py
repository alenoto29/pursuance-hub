from paid_profitability import stage_normalize
import argparse
if __name__ == "__main__":
 p=argparse.ArgumentParser(); p.add_argument("--config", required=True); stage_normalize(p.parse_args().config)
