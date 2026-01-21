from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional

import numpy as np
import matplotlib.pyplot as plt


def plot_elbow(per_k: Dict[int, Dict[str, float]], outpath: Path) -> None:
    ks = sorted(per_k.keys())
    sses = [per_k[k]["sse"] for k in ks]
    plt.figure()
    plt.plot(ks, sses, marker="o")
    plt.xlabel("k")
    plt.ylabel("SSE (Inertia)")
    plt.title("Elbow Curve (k vs SSE)")
    plt.xticks(ks)
    plt.tight_layout()
    plt.savefig(outpath, dpi=200)
    plt.close()


def plot_clusters(X: np.ndarray, labels: np.ndarray, centroids: Optional[np.ndarray], outpath: Path) -> None:
    X = np.asarray(X, dtype=float)
    labels = np.asarray(labels, dtype=int)
    plt.figure()
    plt.scatter(X[:, 0], X[:, 1], c=labels, s=16, alpha=0.9)
    if centroids is not None:
        c = np.asarray(centroids, dtype=float)
        plt.scatter(c[:, 0], c[:, 1], marker="X", s=120)
    plt.xlabel("x")
    plt.ylabel("y")
    plt.title("K-Means Clustering Result")
    plt.tight_layout()
    plt.savefig(outpath, dpi=200)
    plt.close()
