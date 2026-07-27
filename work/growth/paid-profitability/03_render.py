from paid_profitability import stage_render
import argparse
if __name__ == "__main__":
 p=argparse.ArgumentParser(); p.add_argument("--config", required=True); stage_render(p.parse_args().config)
