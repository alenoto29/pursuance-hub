"""Step 03: embed painpoints + HDBSCAN cluster + LLM cluster labeling."""
from __future__ import annotations
import argparse
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _lib import atomic_write_json

PROJECT_ROOT = Path(__file__).parent.parent
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
LABEL_MODEL_ID = "claude-sonnet-4-6"


def load_painpoints(painpoints_dir: Path) -> dict[str, dict]:
    """row_id → painpoint extraction dict."""
    out = {}
    for f in painpoints_dir.glob("*.json"):
        try:
            out[f.stem] = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return out


def collect_painpoint_texts(painpoints: dict[str, dict]) -> tuple[list[str], list[dict]]:
    """Estrae tutti i painpoint.text + questions_asked + info_missing come stringhe.

    Ritorna (texts, source_map) dove source_map[i] = {row_id, kind, original_text}.
    """
    texts: list[str] = []
    source: list[dict] = []
    for row_id, ext in painpoints.items():
        for pp in ext.get("painpoints", []):
            texts.append(pp["text"])
            source.append({"row_id": row_id, "kind": "painpoint", "text": pp["text"],
                           "category": pp.get("category"), "evidence_span": pp.get("evidence_span")})
        for q in ext.get("questions_asked", []):
            texts.append(q)
            source.append({"row_id": row_id, "kind": "question", "text": q})
        for im in ext.get("info_missing", []):
            texts.append(im)
            source.append({"row_id": row_id, "kind": "info_missing", "text": im})
    return texts, source


def embed(texts: list[str]):
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(EMBEDDING_MODEL)
    return model.encode(texts, show_progress_bar=True, convert_to_numpy=True, normalize_embeddings=True)


def cluster(embeddings, min_cluster_size: int = 3):
    import hdbscan
    clusterer = hdbscan.HDBSCAN(min_cluster_size=min_cluster_size, metric="euclidean",
                                  cluster_selection_method="eom")
    labels = clusterer.fit_predict(embeddings)
    return labels.tolist()


def label_cluster_with_llm(client, cluster_examples: list[str]) -> str:
    """Sintesi cluster label da top-5 painpoint esempi."""
    if not cluster_examples:
        return "Empty cluster"
    sample = cluster_examples[:5]
    prompt = f"""Questi sono pain point estratti da chiamate di customer service:

{chr(10).join(f'- {s}' for s in sample)}

Sintetizza in UNA frase italiana breve (max 6 parole) il tema comune. Esempio output: "Disdetta contratto morosità", "Problema fatturazione errata", "Allaccio nuovo contratto".

Rispondi SOLO con la frase, niente prefisso, niente virgolette."""

    try:
        resp = client.messages.create(
            model=LABEL_MODEL_ID,
            max_tokens=100,
            messages=[{"role": "user", "content": prompt}],
        )
    except Exception as e:
        # SDK already retried (max_retries=5 below). Fallback label rather than crash mid-loop.
        return f"Cluster senza label ({type(e).__name__})"
    text = "".join(b.text for b in resp.content if hasattr(b, "text")).strip()
    return text or "Cluster senza label"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--painpoints-dir", type=Path, default=PROJECT_ROOT / "data" / "02_painpoints")
    parser.add_argument("--out", type=Path, default=PROJECT_ROOT / "data" / "03_topics.json")
    parser.add_argument("--min-cluster-size", type=int, default=3)
    args = parser.parse_args()

    print(f"Loading painpoints from {args.painpoints_dir}")
    painpoints = load_painpoints(args.painpoints_dir)
    print(f"  {len(painpoints)} extraction files loaded")

    texts, source = collect_painpoint_texts(painpoints)
    print(f"  {len(texts)} text units totali (painpoint + question + info_missing)")
    if not texts:
        print("ERROR: nessun texts.")
        sys.exit(1)

    print(f"Embedding ({EMBEDDING_MODEL})...")
    embs = embed(texts)

    print(f"Clustering (HDBSCAN min_cluster_size={args.min_cluster_size})...")
    labels = cluster(embs, args.min_cluster_size)

    cluster_map: dict[int, list[int]] = defaultdict(list)
    for i, lbl in enumerate(labels):
        cluster_map[lbl].append(i)

    print(f"  {len(cluster_map)} cluster (incluso -1 outlier)")

    print("Labeling clusters via Sonnet...")
    import anthropic
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERROR: ANTHROPIC_API_KEY non impostato.", file=sys.stderr)
        sys.exit(1)
    client = anthropic.Anthropic(api_key=api_key, max_retries=5)

    clusters = []
    sorted_ids = sorted(cluster_map.keys(), key=lambda c: (-len(cluster_map[c]) if c != -1 else -1, c))
    for cid in sorted_ids:
        member_idxs = cluster_map[cid]
        members_row_ids = list({source[i]["row_id"] for i in member_idxs})
        member_texts = [source[i]["text"] for i in member_idxs]

        if cid == -1:
            label = "Pain point unici (singleton / outlier)"
        else:
            label = label_cluster_with_llm(client, member_texts)

        # categoria modale del cluster
        cats = [source[i].get("category") for i in member_idxs if source[i].get("category")]
        from collections import Counter
        cat_modal = Counter(cats).most_common(1)
        category = cat_modal[0][0] if cat_modal else "other"

        clusters.append({
            "cluster_id": cid,
            "label": label,
            "size": len(member_idxs),
            "category": category,
            "members_row_ids": members_row_ids,
            "examples": member_texts[:5],
        })
        print(f"  cluster {cid:>3} (n={len(member_idxs):>4}): {label}")

    total_units = len(texts)
    sum_sizes = sum(c["size"] for c in clusters)
    assert sum_sizes == total_units, f"size sum mismatch: {sum_sizes} != {total_units}"

    outlier_pct = (cluster_map.get(-1, []).__len__() / total_units * 100) if total_units else 0
    if outlier_pct > 30:
        print(f"WARNING: cluster -1 ({outlier_pct:.1f}%) sopra soglia 30%. Considera ritrain o aumenta min_cluster_size.")

    result = {
        "embedding_model": EMBEDDING_MODEL,
        "min_cluster_size": args.min_cluster_size,
        "total_text_units": total_units,
        "n_clusters": len(clusters),
        "outlier_pct": round(outlier_pct, 2),
        "clusters": clusters,
        "source_map": source,  # per drill-down successivo (index → row_id + text + kind)
    }
    atomic_write_json(args.out, result)
    print(f"\nSaved {args.out}")


if __name__ == "__main__":
    main()
