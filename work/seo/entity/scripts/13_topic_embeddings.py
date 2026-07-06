#!/usr/bin/env python3
"""Step 13 — compute sentence embeddings for all pages across map_v3 files."""

import json
import glob
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer

DATA_DIR = Path(__file__).parent.parent / "data"
TMP_DIR = Path(__file__).parent.parent / ".tmp"

def load_pages():
    pages = []
    for path in sorted(DATA_DIR.glob("*_map_v3.json")):
        d = json.loads(path.read_text())
        for p in d.get("pages", []):
            pages.append({
                "url": p["url"],
                "title": p.get("title") or "",
                "h1": p.get("h1") or "",
                "cluster": d.get("cluster", ""),
                "source_file": path.name,
            })
    return pages

def build_texts(pages):
    texts = []
    for p in pages:
        parts = [p["title"], p["h1"]]
        texts.append(" ".join(x for x in parts if x).strip() or p["url"])
    return texts

def main():
    TMP_DIR.mkdir(exist_ok=True)

    pages = load_pages()
    print(f"Pages loaded: {len(pages)}")

    texts = build_texts(pages)

    model = SentenceTransformer("all-MiniLM-L6-v2")
    embeddings = model.encode(texts, show_progress_bar=True, convert_to_numpy=True)

    print(f"Embedding matrix shape: {embeddings.shape}")

    np.save(TMP_DIR / "topic_embeddings.npy", embeddings)
    with open(TMP_DIR / "topic_pages_meta.json", "w") as f:
        json.dump(pages, f, ensure_ascii=False, indent=2)

    print(f"Saved: .tmp/topic_embeddings.npy, .tmp/topic_pages_meta.json")

if __name__ == "__main__":
    main()
