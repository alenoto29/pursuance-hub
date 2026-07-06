"""
04_clean.py
Pulisce e normalizza i raw data da Reddit, YouTube e X.
Output: processed_data/cleaned_comments.csv
"""

import json
import re
import sys
from datetime import datetime
from pathlib import Path
import pandas as pd
from langdetect import detect, LangDetectException

ROOT = Path(__file__).parent.parent

RAW_DIRS = {
    "reddit": ROOT / "raw_data" / "reddit",
    "youtube": ROOT / "raw_data" / "youtube",
    "x": ROOT / "raw_data" / "x"
}
OUTPUT_DIR = ROOT / "processed_data"
OUTPUT_DIR.mkdir(exist_ok=True)
OUTPUT_FILE = OUTPUT_DIR / "cleaned_comments.csv"

MIN_WORDS = 7

# Keyword di rilevanza: teniamo solo commenti che menzionano almeno un termine
# della scelta fisso/variabile — filtra sfogo generico su bollette/governo
RELEVANCE_KEYWORDS = [
    "fisso", "variabile", "tariffa", "offerta", "pun", "kwh", "kw/h",
    "spread", "gestore", "fornitore", "contratto", "prezzo bloccato",
    "mercato libero", "tutelato", "bioraria", "monoraria",
    "octopus", "nen", "plenitude", "sorgenia", "a2a", "iren", "enel",
    "acea", "illumia", "wekiwi", "dolomiti energia"
]


def is_relevant(text: str) -> bool:
    """Restituisce True se il testo menziona almeno un termine della scelta energetica."""
    t = text.lower()
    return any(kw in t for kw in RELEVANCE_KEYWORDS)


def is_italian(text: str) -> bool:
    try:
        return detect(text) == "it"
    except LangDetectException:
        return False


def is_spam(text: str) -> bool:
    # Solo emoji o simboli
    clean = re.sub(r'[\U00010000-\U0010ffff\u2600-\u27BF\s]', '', text)
    if len(clean) < 5:
        return True
    # Link esterni
    if re.search(r'https?://', text):
        return True
    # Pattern ripetuti (es. "ahahahah")
    if re.search(r'(.)\1{5,}', text):
        return True
    return False


records = []

for source, raw_dir in RAW_DIRS.items():
    files = list(raw_dir.glob("*.json"))
    if not files:
        print(f"[WARN] Nessun file in {raw_dir}")
        continue
    for file in sorted(files):
        print(f"[Loading] {file.name}")
        with open(file, encoding="utf-8") as f:
            data = json.load(f)
        for item in data:
            text = item.get("text", "").strip()
            if not text:
                continue
            if len(text.split()) < MIN_WORDS:
                continue
            if is_spam(text):
                continue
            if not is_italian(text):
                continue
            if not is_relevant(text):
                continue
            records.append({
                "source": item.get("source", source),
                "text": text,
                "url": item.get("url") or item.get("video_url", ""),
                "title": item.get("title") or item.get("video_title", ""),
                "author": item.get("author", ""),
                "score": item.get("score") or item.get("likes", 0),
                "query": item.get("query", ""),
                "created_at": item.get("created_at") or item.get("published_at", ""),
                "scraped_date": item.get("scraped_date", "")
            })

df = pd.DataFrame(records)
before = len(df)
df = df.drop_duplicates(subset="text")
after = len(df)

print(f"\n[Cleaning summary]")
print(f"  Totale prima dedup: {before}")
print(f"  Dopo dedup:         {after}")
print(f"  Per source:")
print(df["source"].value_counts().to_string())

df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")
print(f"\n[OK] Salvato in {OUTPUT_FILE}")

if after < 200:
    print(f"\n[WARN] Solo {after} commenti — considera di allargare scope in config.json")
