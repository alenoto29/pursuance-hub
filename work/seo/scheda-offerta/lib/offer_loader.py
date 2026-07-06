"""Offer config loader for the multi-offer scheda-offerta pipeline.

Each offer lives in its own folder under scheda-offerta/ with:
  <offer_folder>/offer_config.json
  <offer_folder>/input/
  <offer_folder>/.tmp/
  <offer_folder>/output/
  <offer_folder>/landing-page/

The legacy Plenitude Fixa Time offer lives at the project root with
plenitude-fixa-time-offer-config.json + the root-level input/, .tmp/, output/,
landing-page/ folders. Tools called without --offer default to that layout
to preserve backward compatibility.

Usage in a tool:

    import argparse
    from lib.offer_loader import load_offer, add_offer_arg

    parser = argparse.ArgumentParser()
    add_offer_arg(parser)
    args = parser.parse_args()

    config, paths = load_offer(args.offer)
    input_csv = paths.input_dir / "ahrefs_keywords.csv"
    with open(input_csv, encoding="utf-8") as f:
        ...
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LEGACY_CONFIG_FILE = PROJECT_ROOT / "plenitude-fixa-time-offer-config.json"


@dataclass
class OfferPaths:
    root: Path
    input_dir: Path
    tmp_dir: Path
    output_dir: Path
    landing_dir: Path


def load_offer(offer_folder: str | None = None) -> tuple[dict, OfferPaths]:
    """Load the offer config and resolve per-offer paths.

    If offer_folder is None, loads the legacy Plenitude Fixa Time config
    from the project root. Otherwise loads the config from inside
    <project_root>/<offer_folder>/offer_config.json.
    """
    if offer_folder is None:
        config_path = LEGACY_CONFIG_FILE
        offer_root = PROJECT_ROOT
    else:
        offer_root = PROJECT_ROOT / offer_folder
        if not offer_root.is_dir():
            raise FileNotFoundError(
                f"Offer folder not found: {offer_root}"
            )
        config_path = offer_root / "offer_config.json"

    if not config_path.exists():
        raise FileNotFoundError(
            f"offer_config.json not found at {config_path}. "
            f"Create it before running the pipeline for this offer."
        )

    with open(config_path, encoding="utf-8") as f:
        config = json.load(f)

    required_top = ["offer_slug", "brand", "offer", "prices", "seo"]
    missing = [k for k in required_top if k not in config]
    if missing:
        raise ValueError(
            f"{config_path} missing required top-level keys: {missing}"
        )

    paths = OfferPaths(
        root=offer_root,
        input_dir=offer_root / "input",
        tmp_dir=offer_root / ".tmp",
        output_dir=offer_root / "output",
        landing_dir=offer_root / "landing-page",
    )

    paths.tmp_dir.mkdir(parents=True, exist_ok=True)
    paths.output_dir.mkdir(parents=True, exist_ok=True)
    paths.landing_dir.mkdir(parents=True, exist_ok=True)

    return config, paths


def add_offer_arg(parser) -> None:
    """Add the standard --offer argument to an argparse parser."""
    parser.add_argument(
        "--offer",
        default=None,
        help=(
            'Offer folder name (e.g. "acea fix"). If omitted, defaults to '
            "the legacy Plenitude Fixa Time layout at the project root."
        ),
    )
