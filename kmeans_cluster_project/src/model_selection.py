from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Literal, Optional, Tuple

import numpy as np

from .kmeans import fit_kmeans_best_of_n, KMeansResult
from .metrics import silhouette_score


SelectMethod = Literal["silhouette", "elbow"]


@dataclass
class KSelectionResult:
    best_k: int
    per_k: Dict[int, Dict[str, float]]  # metrics per k


def _knee_point_elbow(ks: List[int], sses: List[float]) -> int:
    """
    Detect elbow/knee by maximum distance to the line between endpoints.
    (A simple, robust heuristic for this lab.)
    """
    x = np.array(ks, dtype=float)
    y = np.array(sses, dtype=float)

    # normalize for numerical stability
    x_n = (x - x.min()) / (x.max() - x.min() + 1e-12)
    y_n = (y - y.min()) / (y.max() - y.min() + 1e-12)

    # line from first to last
    p1 = np.array([x_n[0], y_n[0]])
    p2 = np.array([x_n[-1], y_n[-1]])
    v = p2 - p1
    v_norm = np.linalg.norm(v) + 1e-12

    # distance from each point to line (p1->p2)
    distances = []
    for xi, yi in zip(x_n, y_n):
        p = np.array([xi, yi])
        # area of parallelogram / base length
        dist = np.abs(np.cross(v, p - p1)) / v_norm
        distances.append(dist)
    idx = int(np.argmax(distances))
    return int(ks[idx])


def select_k(
    X: np.ndarray,
    *,
    k_min: int = 2,
    k_max: int = 10,
    method: SelectMethod = "silhouette",
    n_init: int = 10,
    init: str = "kmeans++",
    max_iters: int = 300,
    tol: float = 1e-4,
    seed: Optional[int] = None,
) -> KSelectionResult:
    """
    Determine k by either silhouette maximization or elbow knee-point detection.
    Uses self-implemented K-Means for all k candidates.
    """
    if k_min < 2:
        raise ValueError("k_min must be >= 2")
    if k_max < k_min:
        raise ValueError("k_max must be >= k_min")

    per_k: Dict[int, Dict[str, float]] = {}
    ks = list(range(k_min, k_max + 1))
    sses: List[float] = []
    sils: List[float] = []

    for k in ks:
        res = fit_kmeans_best_of_n(
            X, k, n_init=n_init, init=init, max_iters=max_iters, tol=tol, seed=seed
        )
        sse_val = float(res.inertia)
        sses.append(sse_val)

        sil = silhouette_score(X, res.labels)
        sils.append(float(sil))

        per_k[k] = {"sse": sse_val, "silhouette": float(sil)}

    if method == "silhouette":
        best_k = int(ks[int(np.argmax(sils))])
    elif method == "elbow":
        best_k = _knee_point_elbow(ks, sses)
    else:
        raise ValueError(f"unknown method: {method}")

    return KSelectionResult(best_k=best_k, per_k=per_k)
