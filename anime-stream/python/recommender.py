"""Content recommender for the anime streaming platform.

Builds a user/item rating matrix from a CSV and computes item-item
cosine similarity to produce item-based collaborative recommendations.
A lightweight matrix-factorization (ALS-style) refinement is applied
to smooth the similarity estimates.
"""

from __future__ import annotations

import csv
import os
from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np


DEFAULT_RATINGS_PATH = os.path.join(os.path.dirname(__file__), "ratings.csv")


@dataclass
class Rating:
    user_id: str
    anime_id: str
    rating: float


def load_ratings(path: str = DEFAULT_RATINGS_PATH) -> List[Rating]:
    ratings: List[Rating] = []
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            ratings.append(
                Rating(
                    user_id=row["user_id"].strip(),
                    anime_id=row["anime_id"].strip(),
                    rating=float(row["rating"]),
                )
            )
    return ratings


class Recommender:
    """Item-item collaborative recommender backed by a rating matrix."""

    def __init__(self, ratings: List[Rating], factors: int = 8, iterations: int = 20):
        self.ratings = ratings
        self.factors = factors
        self.iterations = iterations
        self.user_index: Dict[str, int] = {}
        self.item_index: Dict[str, int] = {}
        self.matrix: np.ndarray = np.zeros((0, 0), dtype=np.float64)
        self.similarity: np.ndarray = np.zeros((0, 0), dtype=np.float64)
        self._build()
        self._factorize()

    def _build(self) -> None:
        users = sorted({r.user_id for r in self.ratings})
        items = sorted({r.anime_id for r in self.ratings})
        self.user_index = {u: i for i, u in enumerate(users)}
        self.item_index = {a: i for i, a in enumerate(items)}
        self.matrix = np.zeros((len(users), len(items)), dtype=np.float64)
        for r in self.ratings:
            self.matrix[self.user_index[r.user_id], self.item_index[r.anime_id]] = r.rating

    def _factorize(self) -> None:
        """Lightweight alternating least squares refinement of the matrix."""
        n_users, n_items = self.matrix.shape
        if n_users == 0 or n_items == 0:
            self.similarity = np.zeros((n_items, n_items), dtype=np.float64)
            return
        rng = np.random.default_rng(42)
        user_factors = rng.normal(scale=0.1, size=(n_users, self.factors))
        item_factors = rng.normal(scale=0.1, size=(n_items, self.factors))
        mask = self.matrix > 0
        for _ in range(self.iterations):
            for u in range(n_users):
                rated = mask[u]
                if not rated.any():
                    continue
                item_f = item_factors[rated]
                ratings = self.matrix[u, rated]
                gram = item_f.T @ item_f + np.eye(self.factors) * 0.1
                user_factors[u] = np.linalg.solve(gram, item_f.T @ ratings)
            for i in range(n_items):
                rated = mask[:, i]
                if not rated.any():
                    continue
                user_f = user_factors[rated]
                ratings = self.matrix[rated, i]
                gram = user_f.T @ user_f + np.eye(self.factors) * 0.1
                item_factors[i] = np.linalg.solve(gram, user_f.T @ ratings)
        self.item_factors = item_factors
        self.user_factors = user_factors
        self._compute_similarity()

    def _compute_similarity(self) -> None:
        f = self.item_factors
        norms = np.linalg.norm(f, axis=1)
        norms[norms == 0] = 1e-9
        normed = f / norms[:, None]
        self.similarity = normed @ normed.T

    def _reconstruct(self) -> np.ndarray:
        return self.user_factors @ self.item_factors.T

    def recommend_for_user(self, user_id: str, top_n: int = 5) -> List[Tuple[str, float]]:
        if user_id not in self.user_index:
            return []
        u = self.user_index[user_id]
        scores = self._reconstruct()[u]
        known = self.matrix[u] > 0
        scores = scores * (1.0 - known.astype(np.float64))
        order = np.argsort(-scores)
        results: List[Tuple[str, float]] = []
        for idx in order:
            if len(results) >= top_n:
                break
            if scores[idx] > 0:
                anime_id = [a for a, i in self.item_index.items() if i == idx][0]
                results.append((anime_id, float(scores[idx])))
        return results

    def similar_items(self, anime_id: str, top_n: int = 5) -> List[Tuple[str, float]]:
        if anime_id not in self.item_index:
            return []
        i = self.item_index[anime_id]
        sims = self.similarity[i]
        order = np.argsort(-sims)
        results: List[Tuple[str, float]] = []
        for idx in order:
            if idx == i:
                continue
            if len(results) >= top_n:
                break
            other = [a for a, j in self.item_index.items() if j == idx][0]
            results.append((other, float(sims[idx])))
        return results


if __name__ == "__main__":
    rec = Recommender(load_ratings())
    for user in ["u1", "u3", "u5"]:
        print(user, rec.recommend_for_user(user))
