from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Optional, Tuple
import numpy as np


InitMethod = Literal["random", "kmeans++"]


@dataclass
class KMeansResult:
    centroids: np.ndarray  # (k, d)
    labels: np.ndarray     # (n,)
    inertia: float         # SSE (sum of squared distances)
    n_iter: int


def _squared_euclidean(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """
    Pairwise squared euclidean distances between a (n,d) and b (k,d) -> (n,k)
    """
    # ||a-b||^2 = ||a||^2 + ||b||^2 - 2 a b^T
    a2 = np.sum(a * a, axis=1, keepdims=True)            # (n,1)
    b2 = np.sum(b * b, axis=1, keepdims=True).T          # (1,k)
    return a2 + b2 - 2.0 * (a @ b.T)


def _init_random(X: np.ndarray, k: int, rng: np.random.Generator) -> np.ndarray:
    idx = rng.choice(X.shape[0], size=k, replace=False)
    return X[idx].copy()


def _init_kmeans_pp(X: np.ndarray, k: int, rng: np.random.Generator) -> np.ndarray:
    n, d = X.shape
    centroids = np.empty((k, d), dtype=float)

    # 1) pick first centroid randomly
    centroids[0] = X[rng.integers(0, n)]

    # 2) pick next centroids with prob proportional to distance^2
    closest_dist2 = _squared_euclidean(X, centroids[:1]).reshape(-1)  # (n,)
    for i in range(1, k):
        probs = closest_dist2 / np.sum(closest_dist2)
        cdf = np.cumsum(probs)
        r = rng.random()
        j = int(np.searchsorted(cdf, r))
        centroids[i] = X[j]
        dist2_new = _squared_euclidean(X, centroids[i:i+1]).reshape(-1)
        closest_dist2 = np.minimum(closest_dist2, dist2_new)
    return centroids


def fit_kmeans(
    X: np.ndarray,
    k: int,
    *,
    init: InitMethod = "kmeans++",
    max_iters: int = 300,
    tol: float = 1e-4,
    seed: Optional[int] = None,
) -> KMeansResult:
    """
    Fit K-Means (self-implemented). No third-party clustering library is used.

    Parameters
    ----------
    X : (n,d) array
    k : number of clusters
    init : "random" or "kmeans++"
    max_iters : maximum iterations
    tol : centroid shift threshold for stopping
    seed : random seed
    """
    if k < 2:
        raise ValueError("k must be >= 2")
    X = np.asarray(X, dtype=float)
    n, d = X.shape
    if k > n:
        raise ValueError("k cannot exceed number of samples")

    rng = np.random.default_rng(seed)

    if init == "random":
        centroids = _init_random(X, k, rng)
    elif init == "kmeans++":
        centroids = _init_kmeans_pp(X, k, rng)
    else:
        raise ValueError(f"unknown init method: {init}")

    labels = np.full(n, -1, dtype=int)

    for it in range(1, max_iters + 1):
        dist2 = _squared_euclidean(X, centroids)          # (n,k)
        new_labels = np.argmin(dist2, axis=1)

        # update centroids
        new_centroids = np.empty_like(centroids)
        for j in range(k):
            mask = (new_labels == j)
            if not np.any(mask):
                # empty cluster -> reinitialize to a random point
                new_centroids[j] = X[rng.integers(0, n)]
            else:
                new_centroids[j] = X[mask].mean(axis=0)

        shift = np.sqrt(np.sum((new_centroids - centroids) ** 2, axis=1)).max()
        centroids = new_centroids
        labels_changed = not np.array_equal(new_labels, labels)
        labels = new_labels

        if (shift < tol) and (not labels_changed):
            break

    final_dist2 = _squared_euclidean(X, centroids)
    inertia = float(np.sum(np.min(final_dist2, axis=1)))
    return KMeansResult(centroids=centroids, labels=labels, inertia=inertia, n_iter=it)


def fit_kmeans_best_of_n(
    X: np.ndarray,
    k: int,
    *,
    n_init: int = 10,
    init: InitMethod = "kmeans++",
    max_iters: int = 300,
    tol: float = 1e-4,
    seed: Optional[int] = None,
) -> KMeansResult:
    """
    Run K-Means multiple times (different seeds) and return the best (lowest inertia) solution.
    """
    best: Optional[KMeansResult] = None
    base_seed = seed if seed is not None else 0
    for i in range(n_init):
        res = fit_kmeans(X, k, init=init, max_iters=max_iters, tol=tol, seed=base_seed + i)
        if best is None or res.inertia < best.inertia:
            best = res
    assert best is not None
    return best
