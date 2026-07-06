#!/usr/bin/env python3
"""Analyzer agent — cleans and preprocesses scraped Instagram comments.

Usage:
    python3 agents/analyzer_agent.py              # process all raw_data/ files
    python3 agents/analyzer_agent.py --force      # reprocess even if already cleaned
"""

import sys
import os
import json
import re
import argparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from langdetect import detect, LangDetectException

from tools.storage_tools import (
    ensure_dirs, setup_logging, load_registry, update_registry,
    RAW_DATA_DIR, PROCESSED_DIR
)

CLEANED_CSV = os.path.join(PROCESSED_DIR, "cleaned_comments.csv")
MIN_WORDS = 5
SPAM_PATTERNS = [
    r"lien dans (?:ma |la )?bio",
    r"suivez[- ]moi",
    r"follow me",
    r"dm (?:pour|for) (?:info|more)",
    r"check (?:my|the) (?:link|bio)",
    r"https?://(?!www\.instagram\.com)",
    r"promo code",
    r"giveaway",
]
SPAM_REGEX = re.compile("|".join(SPAM_PATTERNS), re.IGNORECASE)
EMOJI_ONLY = re.compile(
    r"^[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF"
    r"\U0001F1E0-\U0001F1FF\U00002702-\U000027B0\U0000FE00-\U0000FE0F"
    r"\U0000200D\U00002640-\U00002642\s❤️✨🔥💯👏🙏😂😭💀🤣🤮🤡]+$"
)


def detect_language(text: str) -> str | None:
    """Detect language, return 'fr'/'en' or None."""
    try:
        lang = detect(text)
        return lang if lang in ("fr", "en") else None
    except LangDetectException:
        return None


def is_spam(text: str) -> bool:
    """Check if comment matches spam patterns."""
    return bool(SPAM_REGEX.search(text))


def is_emoji_only(text: str) -> bool:
    """Check if comment is only emojis/symbols."""
    return bool(EMOJI_ONLY.match(text.strip()))


def clean_text(text: str) -> str:
    """Basic text cleaning."""
    text = re.sub(r"\s+", " ", text).strip()
    return text


def process_raw_files(force: bool = False) -> pd.DataFrame:
    """Process all raw JSON files into a cleaned DataFrame."""
    registry = load_registry()
    processed_files = {e["filename"] for e in registry.get("processed_files", [])}

    all_comments = []

    raw_files = sorted(f for f in os.listdir(RAW_DATA_DIR) if f.endswith(".json"))

    if not raw_files:
        raise FileNotFoundError(f"Nessun file JSON in {RAW_DATA_DIR}")

    for filename in raw_files:
        if not force and filename in processed_files:
            continue

        filepath = os.path.join(RAW_DATA_DIR, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        post_url = data.get("post_url", "")
        source_account = data.get("source_account", "")
        scraped_at = data.get("scraped_at", "")

        raw_count = len(data.get("comments", []))

        for comment in data.get("comments", []):
            text = comment.get("text", "").strip()
            if not text:
                continue

            cleaned = clean_text(text)
            word_count = len(cleaned.split())

            # Filters
            if word_count < MIN_WORDS:
                continue
            if is_emoji_only(text):
                continue
            if is_spam(text):
                continue

            lang = detect_language(cleaned)
            if lang is None:
                continue

            all_comments.append({
                "comment_id": comment.get("id", ""),
                "post_url": post_url,
                "source_account": source_account,
                "text_original": text,
                "text_clean": cleaned,
                "word_count": word_count,
                "language": lang,
                "username": comment.get("username", ""),
                "likes": comment.get("likes", 0),
                "scraped_date": scraped_at[:10] if scraped_at else "",
            })

        # Update registry
        update_registry({
            "filename": filename,
            "post_url": post_url,
            "comments_scraped": raw_count,
            "comments_after_cleaning": len([c for c in all_comments if c["post_url"] == post_url]),
            "processed_date": scraped_at[:10] if scraped_at else "",
        })

    if not all_comments:
        raise ValueError("Nessun commento valido dopo il cleaning")

    df = pd.DataFrame(all_comments)

    # Deduplicate
    before_dedup = len(df)
    df = df.drop_duplicates(subset=["text_clean"], keep="first")
    after_dedup = len(df)

    return df, before_dedup - after_dedup


def main():
    parser = argparse.ArgumentParser(description="Clean and preprocess scraped comments")
    parser.add_argument("--force", action="store_true", help="Reprocess all files")
    args = parser.parse_args()

    logger = setup_logging()
    ensure_dirs()

    logger.info("=" * 50)
    logger.info("ANALYZER AGENT — Cleaning & Preprocessing")
    logger.info("=" * 50)

    df, duplicates_removed = process_raw_files(force=args.force)

    # Save
    df.to_csv(CLEANED_CSV, index=False, encoding="utf-8")

    # Stats
    logger.info("")
    logger.info("=" * 50)
    logger.info("CLEANING COMPLETATO")
    logger.info(f"Commenti validi: {len(df)}")
    logger.info(f"Duplicati rimossi: {duplicates_removed}")
    logger.info(f"Lingue: {df['language'].value_counts().to_dict()}")
    logger.info(f"Post coperti: {df['post_url'].nunique()}")
    logger.info(f"Output: {CLEANED_CSV}")
    logger.info("=" * 50)


if __name__ == "__main__":
    main()
