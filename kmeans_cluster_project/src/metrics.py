from __future__ import annotations

import numpy as np


def pairwise_distances(X: np.ndarray) -> np.ndarray:
    """
    Compute full pairwise Euclidean distance matrix (n,n).
    n=736 is acceptable for this experiment.
    """
    X = np.asarray(X, dtype=float)
    # squared distances via (x-y)^2 identity
    x2 = np.sum(X * X, axis=1, keepdims=True)
    dist2 = x2 + x2.T - 2.0 * (X @ X.T)
    dist2 = np.maximum(dist2, 0.0)
    return np.sqrt(dist2)


def silhouette_score(X: np.ndarray, labels: np.ndarray) -> float:
    """
    Average silhouette coefficient (self-implemented).

    For each sample i:
      a(i) = mean distance to points in same cluster
      b(i) = min over other clusters of mean distance to that cluster
      s(i) = (b(i)-a(i))/max(a(i), b(i))
    """
    X = np.asarray(X, dtype=float)
    labels = np.asarray(labels, dtype=int)
    n = X.shape[0]
    D = pairwise_distances(X)

    unique = np.unique(labels)
    if unique.size < 2:
        return 0.0

    # precompute indices per cluster
    cluster_indices = {c: np.where(labels == c)[0] for c in unique}

    s = np.zeros(n, dtype=float)
    for i in range(n):
        c = labels[i]
        in_idx = cluster_indices[c]
        if in_idx.size <= 1:
            s[i] = 0.0
            continue

        # a(i): mean distance within cluster (exclude self)
        a = (np.sum(D[i, in_idx]) - 0.0) / (in_idx.size - 1)  # D[i,i]=0

        # b(i): minimum mean distance to other clusters
        b = np.inf
        for c2 in unique:
            if c2 == c:
                continue
            idx2 = cluster_indices[c2]
            b = min(b, float(np.mean(D[i, idx2])))

        denom = max(a, b)
        s[i] = 0.0 if denom == 0.0 else (b - a) / denom

    return float(np.mean(s))


def sse(X: np.ndarray, centroids: np.ndarray, labels: np.ndarray) -> float:
    """
    Sum of squared errors (SSE).
    """
    X = np.asarray(X, dtype=float)
    centroids = np.asarray(centroids, dtype=float)
    labels = np.asarray(labels, dtype=int)
    dif = X - centroids[labels]
    return float(np.sum(dif * dif))
