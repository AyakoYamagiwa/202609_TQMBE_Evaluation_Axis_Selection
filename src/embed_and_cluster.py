#!/usr/bin/env python3
"""Embed candidate-description pairs, cluster them, and extract representatives."""

from __future__ import annotations

import argparse
import csv
import os
from pathlib import Path

import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.metrics.pairwise import cosine_distances


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def embed(texts: list[str], model: str, batch_size: int) -> np.ndarray:
    from openai import OpenAI

    client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    vectors = []
    for start in range(0, len(texts), batch_size):
        response = client.embeddings.create(model=model, input=texts[start : start + batch_size])
        vectors.extend(item.embedding for item in response.data)
    return np.asarray(vectors, dtype=np.float32)


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--embeddings", type=Path)
    parser.add_argument("--embedding-model", default="text-embedding-3-small")
    parser.add_argument("--clusters", type=int, default=10)
    parser.add_argument("--random-state", type=int, default=42)
    parser.add_argument("--top-n", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=64)
    args = parser.parse_args()

    rows = read_rows(args.input)
    for row in rows:
        row["embed_text"] = row["axis"].strip() + "：" + row["description"].strip()
    if args.embeddings:
        vectors = np.load(args.embeddings)
    else:
        vectors = embed([row["embed_text"] for row in rows], args.embedding_model, args.batch_size)
    if vectors.shape[0] != len(rows):
        raise ValueError(f"row/vector mismatch: {len(rows)} rows, {vectors.shape[0]} vectors")

    model = KMeans(n_clusters=args.clusters, random_state=args.random_state, n_init="auto")
    labels = model.fit_predict(vectors)
    clustered = []
    for row, label in zip(rows, labels):
        clustered.append(
            {
                "axis": row["axis"],
                "description": row["description"],
                "embed_text": row["embed_text"],
                "cluster": int(label),
            }
        )

    representatives = []
    for cluster in range(args.clusters):
        indices = np.flatnonzero(labels == cluster)
        distances = cosine_distances(vectors[indices], model.cluster_centers_[cluster].reshape(1, -1)).ravel()
        for rank, local_index in enumerate(np.argsort(distances)[: args.top_n], start=1):
            row_index = int(indices[local_index])
            representatives.append(
                {
                    "cluster": cluster,
                    "rank_in_cluster": rank,
                    "axis": rows[row_index]["axis"],
                    "description": rows[row_index]["description"],
                    "distance_to_centroid": float(distances[local_index]),
                }
            )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    np.save(args.output_dir / "embeddings.npy", vectors)
    write_csv(args.output_dir / "clustered.csv", list(clustered[0]), clustered)
    write_csv(args.output_dir / "representatives.csv", list(representatives[0]), representatives)
    score = silhouette_score(vectors, labels) if len(rows) > args.clusters else None
    print(f"rows={len(rows)} shape={vectors.shape} silhouette={score}")


if __name__ == "__main__":
    main()
