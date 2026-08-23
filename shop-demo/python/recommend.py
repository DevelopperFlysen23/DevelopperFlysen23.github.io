"""Item-item collaborative recommender.

Builds an interaction matrix from interactions.csv, then computes
cosine similarity between products to recommend alternatives.
"""

import csv
from pathlib import Path

import numpy as np

BASE_DIR = Path(__file__).resolve().parent
INTERACTIONS_FILE = BASE_DIR / "interactions.csv"


def load_interactions(path: Path = INTERACTIONS_FILE) -> "list[dict]":
    rows = []
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            rows.append(
                {
                    "customer_id": int(row["customer_id"]),
                    "product_id": int(row["product_id"]),
                    "rating": float(row["rating"]),
                }
            )
    return rows


def build_matrix(rows):
    customers = sorted({r["customer_id"] for r in rows})
    products = sorted({r["product_id"] for r in rows})
    c_index = {c: i for i, c in enumerate(customers)}
    p_index = {p: i for i, p in enumerate(products)}

    matrix = np.zeros((len(customers), len(products)), dtype=float)
    for r in rows:
        matrix[c_index[r["customer_id"]], p_index[r["product_id"]]] = r["rating"]
    return matrix, products


def cosine_similarity(matrix):
    norms = np.linalg.norm(matrix, axis=0)
    safe = np.where(norms == 0, 1.0, norms)
    normalized = matrix / safe
    return normalized.T @ normalized


def recommend(product_id: int, top_n: int = 3):
    rows = load_interactions()
    matrix, products = build_matrix(rows)
    if product_id not in products:
        raise ValueError("unknown product_id")
    sim = cosine_similarity(matrix)
    idx = products.index(product_id)
    scores = sim[idx]
    ranked = sorted(
        ((products[i], scores[i]) for i in range(len(products)) if i != idx),
        key=lambda x: x[1],
        reverse=True,
    )
    return ranked[:top_n]


if __name__ == "__main__":
    for product_id in (1, 4):
        print(f"Recommendations for product {product_id}:")
        for pid, score in recommend(product_id):
            print(f"  product {pid} (similarity {score:.3f})")
