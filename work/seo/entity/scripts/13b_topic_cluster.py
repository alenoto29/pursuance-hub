#!/usr/bin/env python3
"""Step 13b — UMAP + HDBSCAN clustering on topic embeddings."""

import json
import numpy as np
import umap
import hdbscan
from collections import Counter, defaultdict
from pathlib import Path

TMP_DIR = Path(__file__).parent.parent / ".tmp"

UMAP_N_COMPONENTS = 15
UMAP_N_NEIGHBORS = 15
UMAP_MIN_DIST = 0.05

HDBSCAN_MIN_CLUSTER_SIZE = 8
HDBSCAN_MIN_SAMPLES = 3


def top_keywords(texts, n=5):
    stop = {
        "di", "del", "della", "dei", "degli", "delle", "il", "lo", "la", "i", "gli",
        "le", "un", "una", "e", "in", "a", "da", "su", "per", "con", "tra", "fra",
        "che", "come", "se", "non", "è", "si", "al", "nel", "alla", "agli",
        "the", "of", "and", "to", "is", "it", "for", "on", "with",
    }
    words = []
    for t in texts:
        for w in t.lower().split():
            w = w.strip(".,;:!?\"'()-")
            if len(w) > 3 and w not in stop:
                words.append(w)
    return [w for w, _ in Counter(words).most_common(n)]


def main():
    embeddings = np.load(TMP_DIR / "topic_embeddings.npy")
    pages = json.loads((TMP_DIR / "topic_pages_meta.json").read_text())
    print(f"Embeddings shape: {embeddings.shape}")

    print("Running UMAP...")
    reducer = umap.UMAP(
        n_components=UMAP_N_COMPONENTS,
        n_neighbors=UMAP_N_NEIGHBORS,
        min_dist=UMAP_MIN_DIST,
        metric="cosine",
        random_state=42,
    )
    reduced = reducer.fit_transform(embeddings)
    print(f"Reduced shape: {reduced.shape}")

    print("Running HDBSCAN...")
    clusterer = hdbscan.HDBSCAN(
        min_cluster_size=HDBSCAN_MIN_CLUSTER_SIZE,
        min_samples=HDBSCAN_MIN_SAMPLES,
        metric="euclidean",
    )
    labels = clusterer.fit_predict(reduced)

    unique_labels = set(labels)
    n_noise = int((labels == -1).sum())
    n_clusters = len(unique_labels - {-1})

    print(f"\nn_clusters: {n_clusters}")
    print(f"n_noise: {n_noise}")

    cluster_texts = defaultdict(list)
    for page, label in zip(pages, labels):
        if label != -1:
            cluster_texts[int(label)].append(f"{page['title']} {page['h1']}")

    cluster_sizes = {k: len(v) for k, v in cluster_texts.items()}
    top5 = sorted(cluster_sizes.items(), key=lambda x: -x[1])[:5]

    print("\nTop 5 clusters by size:")
    for cid, size in top5:
        kw = top_keywords(cluster_texts[cid])
        print(f"  cluster {cid:3d} | size {size:3d} | {kw}")

    cluster_keywords_cache = {}
    result = []
    for page, label in zip(pages, labels):
        label = int(label)
        if label not in cluster_keywords_cache:
            texts = cluster_texts.get(label, [])
            cluster_keywords_cache[label] = top_keywords(texts) if texts else []
        result.append({
            "url": page["url"],
            "source_file": page["source_file"],
            "topic_id": label,
            "topic_keywords": cluster_keywords_cache[label],
        })

    (TMP_DIR / "topic_clusters.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2)
    )
    print(f"\nSaved: .tmp/topic_clusters.json ({len(result)} entries)")

    if not (5 <= n_clusters <= 100):
        print(f"\n⚠️  GATE FAIL: n_clusters={n_clusters} outside [5, 100] — stop.")
        raise SystemExit(1)
    print(f"✓ Gate passed: n_clusters={n_clusters} in [5, 100]")


if __name__ == "__main__":
    main()
