from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

from .kmeans import fit_kmeans_best_of_n
from .model_selection import select_k
from .metrics import silhouette_score
from .plotting import plot_elbow, plot_clusters


def _load_xy(csv_path: Path) -> np.ndarray:
    df = pd.read_csv(csv_path)
    if not {"x", "y"}.issubset(df.columns):
        raise ValueError("CSV must contain columns: x, y")
    return df[["x", "y"]].to_numpy(dtype=float)


def _try_sklearn_compare(X: np.ndarray, k: int, seed: Optional[int]) -> Optional[dict]:
    try:
        from sklearn.cluster import KMeans as SKKMeans
    except Exception:
        return None
    km = SKKMeans(n_clusters=k, n_init=10, random_state=seed)
    labels = km.fit_predict(X)
    return {
        "sklearn_inertia": float(km.inertia_),
        "sklearn_silhouette": float(silhouette_score(X, labels)),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Self-implemented K-Means clustering lab project")
    parser.add_argument("--data", type=str, required=True, help="Path to kmeans.csv")
    parser.add_argument("--k", type=str, default="auto", help="k as int, or 'auto'")
    parser.add_argument("--k-min", type=int, default=2)
    parser.add_argument("--k-max", type=int, default=10)
    parser.add_argument("--select", type=str, default="silhouette", choices=["silhouette", "elbow"])
    parser.add_argument("--init", type=str, default="kmeans++", choices=["random", "kmeans++"])
    parser.add_argument("--n-init", type=int, default=10, help="restarts; keep best inertia")
    parser.add_argument("--max-iters", type=int, default=300)
    parser.add_argument("--tol", type=float, default=1e-4)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--compare-sklearn", action="store_true", help="Optional sklearn comparison")
    parser.add_argument("--outdir", type=str, default="outputs")
    args = parser.parse_args()

    data_path = Path(args.data)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    X = _load_xy(data_path)

    if args.k == "auto":
        sel = select_k(
            X,
            k_min=args.k_min,
            k_max=args.k_max,
            method=args.select,
            n_init=args.n_init,
            init=args.init,
            max_iters=args.max_iters,
            tol=args.tol,
            seed=args.seed,
        )
        k = sel.best_k
        per_k = sel.per_k
        plot_elbow(per_k, outdir / "elbow.png")
    else:
        k = int(args.k)
        per_k = None

    res = fit_kmeans_best_of_n(
        X,
        k,
        n_init=args.n_init,
        init=args.init,
        max_iters=args.max_iters,
        tol=args.tol,
        seed=args.seed,
    )

    sil = silhouette_score(X, res.labels)

    plot_clusters(X, res.labels, res.centroids, outdir / "clusters.png")

    summary = {
        "k": int(k),
        "init": args.init,
        "n_init": int(args.n_init),
        "max_iters": int(args.max_iters),
        "tol": float(args.tol),
        "seed": int(args.seed),
        "inertia_sse": float(res.inertia),
        "silhouette": float(sil),
        "n_iter": int(res.n_iter),
    }

    if per_k is not None:
        summary["k_selection_method"] = args.select
        summary["k_search_range"] = {"k_min": args.k_min, "k_max": args.k_max}
        summary["per_k_metrics"] = per_k

    if args.compare_sklearn:
        cmp = _try_sklearn_compare(X, k, args.seed)
        if cmp is None:
            summary["sklearn_compare"] = "scikit-learn not installed; run `pip install scikit-learn`"
        else:
            summary["sklearn_compare"] = cmp

    (outdir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Done. Outputs saved to:", outdir.resolve())
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
